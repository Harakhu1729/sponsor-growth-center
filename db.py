"""DB layer. DATABASE_URL -> Postgres (Supabase) else local SQLite app/local.db seeded from data/sponsor_seed.db.
Never touches the original data/sponsor.db."""
import os, re, sqlite3, datetime as dt
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text

HERE = Path(__file__).parent
SEED_DB = HERE / "data" / "sponsor_seed.db"
LOCAL_DB = HERE / "local.db"
SEED_TABLES = ["sponsors", "brands", "contacts", "campaigns", "interactions", "brand_qualification",
               "brand_qualification_latest", "opportunities", "opportunity_history", "opportunity_latest",
               "activations", "targets", "event"]
TASK_COLS = ["task_id", "title", "owner_name", "due_date", "status", "campaign_id", "opportunity_id",
             "brand_name", "signal_key", "notes", "created_at"]
_engine = None

def _secret(name):
    v = os.environ.get(name)
    if v:
        return v
    try:
        import streamlit as st
        return st.secrets.get(name)
    except Exception:
        return None

def get_engine():
    global _engine
    if _engine is None:
        url = _secret("DATABASE_URL")
        if url:
            if url.startswith("postgres://"):
                url = url.replace("postgres://", "postgresql+psycopg2://", 1)
            elif url.startswith("postgresql://"):
                url = url.replace("postgresql://", "postgresql+psycopg2://", 1)
            _engine = create_engine(url, pool_pre_ping=True)
        else:
            _engine = create_engine(f"sqlite:///{os.environ.get('LOCAL_DB', LOCAL_DB)}")
        ensure_seeded(_engine)
    return _engine

def backend():
    return get_engine().dialect.name

def now():
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def seed(engine, force=False):
    """Load original dataset + app tables. force=True drops and reloads everything (reset)."""
    src = sqlite3.connect(SEED_DB)
    with engine.begin() as cx:
        if force:
            for t in SEED_TABLES + ["tasks", "payments"]:
                cx.execute(text(f'DROP TABLE IF EXISTS "{t}"'))
        for t in SEED_TABLES:
            df = pd.read_sql(f"select * from {t}", src)
            if t == "campaigns":
                df["status"] = "active"
                df["notes"] = ""
            df.to_sql(t, cx, index=False, if_exists="replace")
        pd.DataFrame(columns=TASK_COLS).astype(str).to_sql("tasks", cx, index=False, if_exists="replace")
        pd.DataFrame({"payment_id": pd.Series(dtype=str), "opportunity_id": pd.Series(dtype=str), "kind": pd.Series(dtype=str),
                      "amount_inr": pd.Series(dtype=float), "received_at": pd.Series(dtype=str), "status": pd.Series(dtype=str)}
                     ).to_sql("payments", cx, index=False, if_exists="replace")
    src.close()

def ensure_seeded(engine):
    from sqlalchemy import inspect
    if "opportunity_latest" not in inspect(engine).get_table_names():
        seed(engine)

def reset_to_original():
    seed(get_engine(), force=True)

def q(sql, params=None):
    with get_engine().connect() as cx:
        return pd.read_sql(text(sql), cx, params=params or {})

def run(sql, params=None):
    with get_engine().begin() as cx:
        cx.execute(text(sql), params or {})

_BAD = re.compile(r"\b(insert|update|delete|drop|alter|create|attach|pragma|replace|truncate|grant|copy|vacuum)\b", re.I)

def safe_select(sql, limit=200):
    """Read-only SQL for the chatbot: single SELECT/WITH only, row-capped, read-only transaction."""
    s = sql.strip().rstrip(";").strip()
    if ";" in s or not re.match(r"^(select|with)\b", s, re.I) or _BAD.search(s):
        raise ValueError("Only a single read-only SELECT statement is allowed.")
    with get_engine().connect() as cx:
        if cx.dialect.name == "postgresql":
            cx.execute(text("SET TRANSACTION READ ONLY"))
        else:
            cx.execute(text("PRAGMA query_only = ON"))
        df = pd.read_sql(text(s), cx)
        if cx.dialect.name == "sqlite":
            cx.execute(text("PRAGMA query_only = OFF"))
    return df.head(limit)

# ---------- writes used by the UI ----------
def next_id(table, col, prefix, width=2):
    df = q(f'select {col} from {table}')
    nums = [int(re.sub(r"\D", "", str(x)) or 0) for x in df[col]]
    return f"{prefix}{(max(nums) + 1 if nums else 1):0{width}d}"

def add_task(title, owner_name="", due_date="", status="todo", campaign_id="", opportunity_id="",
             brand_name="", signal_key="", notes=""):
    tid = next_id("tasks", "task_id", "T", 3) if len(q("select task_id from tasks")) else "T001"
    run("insert into tasks (task_id,title,owner_name,due_date,status,campaign_id,opportunity_id,brand_name,signal_key,notes,created_at) "
        "values (:a,:b,:c,:d,:e,:f,:g,:h,:i,:j,:k)",
        dict(a=tid, b=title, c=owner_name, d=str(due_date or ""), e=status, f=campaign_id, g=opportunity_id,
             h=brand_name, i=signal_key, j=notes, k=now()))
    return tid

def update_task(task_id, **f):
    allowed = {"title", "owner_name", "due_date", "status", "campaign_id", "opportunity_id", "brand_name", "notes"}
    f = {k: str(v) for k, v in f.items() if k in allowed}
    if f:
        run("update tasks set " + ",".join(f"{k}=:{k}" for k in f) + " where task_id=:tid", {**f, "tid": task_id})

def delete_task(task_id):
    run("delete from tasks where task_id=:t", {"t": task_id})

def add_campaign(name, channel, objective="", audience="", owner_name="", start="", end=""):
    cid = next_id("campaigns", "sponsor_campaign_id", "SC")
    run("insert into campaigns (campaign_name,channel,objective,audience,owner_name,planned_start_at,planned_end_at,created_at,sponsor_campaign_id,status,notes) "
        "values (:a,:b,:c,:d,:e,:f,:g,:h,:i,'active','')",
        dict(a=name, b=channel, c=objective, d=audience, e=owner_name, f=str(start), g=str(end), h=now(), i=cid))
    return cid

def update_campaign(cid, **f):
    allowed = {"campaign_name", "channel", "objective", "audience", "owner_name", "planned_start_at", "planned_end_at", "status", "notes"}
    f = {k: str(v) for k, v in f.items() if k in allowed}
    if f:
        run("update campaigns set " + ",".join(f"{k}=:{k}" for k in f) + " where sponsor_campaign_id=:cid", {**f, "cid": cid})

PROPOSAL_STAGES = {"proposal_sent", "negotiating", "partner_confirmed"}
STAGES = ["prospecting", "contacted", "proposal_sent", "negotiating", "partner_confirmed", "lost", "withdrawn"]

def update_opportunity(opp_id, stage=None, proposed=None, confirmed=None):
    """Edit the deal table; derived flags (ever_proposal, signed) stay consistent so dashboard/chatbot update."""
    cur = q("select * from opportunity_latest where opportunity_id=:o", {"o": opp_id}).iloc[0]
    stage = stage or cur["stage"]
    proposed = float(cur["proposed_value_inr"] or 0) if proposed is None else float(proposed)
    confirmed = float(cur["confirmed_value_inr"] or 0) if confirmed is None else float(confirmed)
    signed = int(stage == "partner_confirmed")
    if not signed:
        confirmed = 0.0
    elif confirmed <= 0:
        confirmed = proposed
    ever = int(bool(cur["ever_proposal"]) or stage in PROPOSAL_STAGES)
    run("update opportunity_latest set stage=:s, proposed_value_inr=:p, confirmed_value_inr=:c, signed=:g, ever_proposal=:e, "
        "ever_signed=:g2, stage_effective_at=:t where opportunity_id=:o",
        dict(s=stage, p=proposed, c=confirmed, g=signed, e=ever, g2=max(signed, int(cur["ever_signed"] or 0)), t=now(), o=opp_id))

def add_payment(opportunity_id, kind, amount_inr, received_at, status="received"):
    """App-entered cash records (the 2025 dataset has none). kind: advance|balance. status: received|never_paid."""
    n = len(q("select payment_id from payments"))
    pid = f"P{n + 1:03d}" if n == 0 else next_id("payments", "payment_id", "P", 3)
    run("insert into payments (payment_id,opportunity_id,kind,amount_inr,received_at,status) values (:a,:b,:c,:d,:e,:f)",
        dict(a=pid, b=opportunity_id, c=kind, d=float(amount_inr), e=str(received_at), f=status))
    return pid

def delete_payment(pid):
    run("delete from payments where payment_id=:p", {"p": pid})
