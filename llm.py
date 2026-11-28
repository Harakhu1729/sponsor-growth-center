"""Provider-pluggable analyst. Anthropic (claude-sonnet-5-5) -> Gemini -> clear 'no key' message.
Grounding = tool calls over the LIVE db. Plain HTTPS (requests), no SDK needed."""
import json, os
import requests
import db, metrics, config

ANTHROPIC_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5-5")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-2.0-flash")

TOOLS = [
    dict(name="run_sql", description="Run ONE read-only SELECT on the live database (max 200 rows). Use for any figure not in get_dashboard_metrics. Join on IDs, not names.",
         parameters=dict(type="object", properties=dict(query=dict(type="string")), required=["query"])),
    dict(name="get_dashboard_metrics", description="Funnel (overall, by channel, by industry), deal stats, signal statuses (green/amber/red) and targets, exactly as shown on the dashboard.",
         parameters=dict(type="object", properties={})),
    dict(name="calculate", description="Evaluate an arithmetic expression (+-*/**, parentheses, round, min, max, abs). Use for every calculation instead of mental math.",
         parameters=dict(type="object", properties=dict(expression=dict(type="string")), required=["expression"])),
    dict(name="propose_task", description="Propose a task for the user to confirm. It is NOT created until the user clicks Confirm in the UI.",
         parameters=dict(type="object", properties=dict(title=dict(type="string"), owner_name=dict(type="string"), due_date=dict(type="string", description="YYYY-MM-DD"),
                                                        brand_name=dict(type="string"), opportunity_id=dict(type="string"), notes=dict(type="string")), required=["title"])),
]

def system_prompt():
    return f"""You are the sponsorship growth analyst for CampusFest (fictional dataset, Jan-Apr 2025). Answer ONLY from the live database via tools.
Rules:
- Always call tools before quoting a number. Never invent numbers. Do arithmetic with the calculate tool.
- After the answer add a line "Data used:" listing the SQL queries or metric names you used.
- If the data cannot answer (cash collected beyond the payments table, collection rates with no payments, costs/budget, sponsor tier), say exactly: "The data can't answer this" and explain which field is missing. The 2025 dataset has no payment fields; confirmed_value_inr is a reported commitment, not cash received. Cash exists only if rows are in the app-entered payments table (check it).
- To create a task, call propose_task and tell the user to press Confirm. Never claim a task was created.
- Funnel: prospects=brands touched, conversations=positive/neutral reply or web_inbound or meeting_held, proposals=opportunities that ever reached proposal_sent, signed=latest stage partner_confirmed.
- Targets (numbers.json): floor Rs {config.val('target.floor_inr'):,.0f} {config.tag('target.floor_inr')}; stretch Rs {config.val('target.stretch_inr'):,.0f} {config.tag('target.stretch_inr')}; base plan {config.val('base.signed')} signed, stretch {config.val('stretch.signed')} {config.tag('stretch.signed')}. Signal thresholds [A] come from get_dashboard_metrics (signals list, green/red fields): scale if green, change if amber, stop/change if red. Survey benchmarks are SRC with n=2.
- Tables: {', '.join(db.SEED_TABLES)}, tasks (app-created tasks), payments (app-entered cash: kind advance/balance, status received/never_paid). Key tables: sponsors (1 row/brand: industry, channel_first, touched, conversation, ever_proposal, signed), opportunity_latest (deal table: stage, proposed_value_inr, confirmed_value_inr, signed, ever_proposal, channel, industry, sponsor_campaign_id), campaigns, interactions, tasks. Dialect: {db.backend()}.
- Be concise; use Indian rupee notation (Rs / lakh) and say the data is fictional when relevant. Follow-up questions refer to earlier turns."""

def _safe_calc(expr):
    import ast, operator as op
    ops = {ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul, ast.Div: op.truediv, ast.Pow: op.pow, ast.USub: op.neg, ast.Mod: op.mod}
    fns = {"round": round, "min": min, "max": max, "abs": abs}
    def ev(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)): return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in ops: return ops[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in ops: return ops[type(n.op)](ev(n.operand))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in fns: return fns[n.func.id](*[ev(a) for a in n.args])
        raise ValueError("unsupported expression")
    return ev(ast.parse(expr, mode="eval").body)

def run_tool(name, args, proposals):
    """Execute one tool. proposals: list collected for UI confirmation. Returns JSON-serialisable result."""
    try:
        if name == "run_sql":
            df = db.safe_select(args["query"])
            return dict(rows=json.loads(df.to_json(orient="records")), row_count=len(df))
        if name == "get_dashboard_metrics":
            return json.loads(json.dumps(metrics.snapshot(), default=float))
        if name == "calculate":
            return dict(result=_safe_calc(args["expression"]))
        if name == "propose_task":
            proposals.append({k: v for k, v in args.items() if v})
            return dict(status="proposed, waiting for the user to confirm in the UI; NOT created yet")
        return dict(error=f"unknown tool {name}")
    except Exception as e:
        return dict(error=str(e)[:300])

def provider():
    from db import _secret
    if _secret("ANTHROPIC_API_KEY"): return "anthropic"
    if _secret("GEMINI_API_KEY"): return "gemini"
    return None

NO_KEY = ("No LLM key configured. Set ANTHROPIC_API_KEY (model claude-sonnet-5-5) or GEMINI_API_KEY (free, Google AI Studio) "
          "in the environment or Streamlit secrets, then reload. See app/SETUP.md.")

def _anthropic(messages, proposals, trace, key, post=requests.post):
    tools = [dict(name=t["name"], description=t["description"], input_schema=t["parameters"]) for t in TOOLS]
    msgs = [dict(role=m["role"], content=m["content"]) for m in messages]
    for _ in range(8):
        r = post("https://api.anthropic.com/v1/messages", timeout=90,
                 headers={"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
                 json=dict(model=ANTHROPIC_MODEL, max_tokens=1500, system=system_prompt(), tools=tools, messages=msgs))
        if r.status_code != 200:
            return f"LLM error {r.status_code}: {r.text[:200]}"
        d = r.json()
        msgs.append(dict(role="assistant", content=d["content"]))
        uses = [b for b in d["content"] if b["type"] == "tool_use"]
        if not uses:
            return "".join(b.get("text", "") for b in d["content"] if b["type"] == "text")
        res = []
        for u in uses:
            out = run_tool(u["name"], u["input"], proposals)
            trace.append(dict(tool=u["name"], args=u["input"], result=out))
            res.append(dict(type="tool_result", tool_use_id=u["id"], content=json.dumps(out, default=str)[:12000]))
        msgs.append(dict(role="user", content=res))
    return "Stopped after too many tool steps."

def _gemini(messages, proposals, trace, key, post=requests.post):
    decl = [dict(name=t["name"], description=t["description"],
                 **({"parameters": {**t["parameters"], "type": "OBJECT", "properties": {k: {**v, "type": v["type"].upper()} for k, v in t["parameters"]["properties"].items()}}} if t["parameters"]["properties"] else {})) for t in TOOLS]
    contents = [dict(role="user" if m["role"] == "user" else "model", parts=[dict(text=m["content"])]) for m in messages]
    for _ in range(8):
        r = post(f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent", timeout=90,
                 headers={"x-goog-api-key": key}, json=dict(systemInstruction=dict(parts=[dict(text=system_prompt())]),
                 tools=[dict(functionDeclarations=decl)], contents=contents))
        if r.status_code != 200:
            return f"LLM error {r.status_code}: {r.text[:200]}"
        parts = (r.json().get("candidates") or [{}])[0].get("content", {}).get("parts", [])
        calls = [p["functionCall"] for p in parts if "functionCall" in p]
        contents.append(dict(role="model", parts=parts))
        if not calls:
            return "".join(p.get("text", "") for p in parts)
        resp = []
        for c in calls:
            out = run_tool(c["name"], c.get("args", {}), proposals)
            trace.append(dict(tool=c["name"], args=c.get("args", {}), result=out))
            resp.append(dict(functionResponse=dict(name=c["name"], response=dict(result=out))))
        contents.append(dict(role="user", parts=resp))
    return "Stopped after too many tool steps."

def ask(messages):
    """messages: [{role, content(str)}]. Returns (answer, trace, proposals)."""
    from db import _secret
    prov, trace, proposals = provider(), [], []
    if prov == "anthropic":
        ans = _anthropic(messages, proposals, trace, _secret("ANTHROPIC_API_KEY"))
    elif prov == "gemini":
        ans = _gemini(messages, proposals, trace, _secret("GEMINI_API_KEY"))
    else:
        ans = NO_KEY
    return ans, trace, proposals
