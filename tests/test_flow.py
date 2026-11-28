"""Run: /opt/anaconda3/bin/python3 app/tests/test_flow.py  (uses a throwaway SQLite file; never touches data/)."""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ["LOCAL_DB"] = os.path.join(tempfile.mkdtemp(), "t.db")
os.environ.pop("DATABASE_URL", None)
import db, metrics, llm

def check(c, msg):
    print(("PASS " if c else "FAIL ") + msg)
    if not c: sys.exit(1)

f = metrics.funnel_by(None)
check((f["prospects"], f["conversations"], f["proposals"], f["signed"], f["committed_inr"]) == (180, 102, 46, 24, 2240000.0), f"baseline matches analyst facts {f['prospects']}/{f['conversations']}/{f['proposals']}/{f['signed']}")
# edit: confirm an open deal -> KPI moves
opp = db.q("select * from opportunity_latest where stage='negotiating' limit 1").iloc[0]
db.update_opportunity(opp.opportunity_id, "partner_confirmed", opp.proposed_value_inr, 0)
f2 = metrics.funnel_by(None)
check(f2["signed"] == 25 and f2["committed_inr"] == 2240000 + opp.proposed_value_inr, f"edit negotiating->confirmed: signed 25, committed +{opp.proposed_value_inr:.0f}")
sig = {s["key"]: s["status"] for s in metrics.signals()}
check(set(sig) == {"s1", "s2", "s3", "s4", "s5"} and sig["s4"] == "no data" and sig["s5"] == "no data", f"5 signals, cash ones no data: {sig}")
pid = db.add_payment(opp.opportunity_id, "advance", 90000, "2025-04-20")
sig2 = {s["key"]: s["status"] for s in metrics.signals()}
check(sig2["s4"] != "no data" and metrics.cash_stats()["collected_inr"] == 90000, f"payment entry activates signal 4: {sig2['s4']}")
db.delete_payment(pid)
# chatbot tool sees the edit
r = llm.run_tool("run_sql", {"query": "select sum(signed) s, sum(confirmed_value_inr) c from opportunity_latest"}, [])
check(r["rows"][0]["s"] == 25, "chatbot run_sql sees live edit")
# read-only guard
for bad in ["delete from tasks", "select 1; drop table tasks", "update opportunity_latest set signed=0"]:
    check("error" in llm.run_tool("run_sql", {"query": bad}, []), f"blocked: {bad}")
check(llm.run_tool("calculate", {"expression": "(2240000/180)*2"}, [])["result"] > 0, "calculate tool")
# task: propose does not write; add_task does
props = []
llm.run_tool("propose_task", {"title": "x"}, props)
check(len(db.q("select * from tasks")) == 0 and len(props) == 1, "propose_task writes nothing")
tid = db.add_task("Follow up", "Kabir Shah", "2026-12-01"); db.update_task(tid, status="done")
check(db.q("select status from tasks").status[0] == "done", "task create+edit persists")
# campaign
cid = db.add_campaign("Test", "email"); db.update_campaign(cid, status="closed")
check(db.q("select status from campaigns where sponsor_campaign_id=:c", {"c": cid}).status[0] == "closed", f"campaign {cid} create+close")
# persistence across engine reload
db._engine = None
check(metrics.funnel_by(None)["signed"] == 25 and len(db.q("select * from tasks")) == 1, "persists after engine reload")
# reset
db.reset_to_original()
check(metrics.funnel_by(None)["signed"] == 24 and len(db.q("select * from tasks")) == 0, "reset to original data")
# no key
os.environ.pop("ANTHROPIC_API_KEY", None); os.environ.pop("GEMINI_API_KEY", None)
check(llm.ask([{"role": "user", "content": "hi"}])[0] == llm.NO_KEY, "no-key message")
# fake anthropic loop: tool_use then text
calls = []
class R:
    def __init__(s, d): s.d = d; s.status_code = 200; s.text = ""
    def json(s): return s.d
def fake(url, **kw):
    calls.append(kw["json"]["messages"][-1])
    if len(calls) == 1:
        return R({"content": [{"type": "tool_use", "id": "1", "name": "run_sql", "input": {"query": "select count(*) n from brands"}}]})
    return R({"content": [{"type": "text", "text": "180 brands"}]})
tr = []
check(llm._anthropic([{"role": "user", "content": "how many brands"}], [], tr, "k", post=fake) == "180 brands" and tr[0]["result"]["rows"][0]["n"] == 180, "tool loop with fake provider")
print("ALL PASS")
