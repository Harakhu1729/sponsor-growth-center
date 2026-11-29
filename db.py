"""DB layer. DATABASE_URL -> Postgres (Supabase) else local SQLite app/local.db seeded from data/sponsor_seed.db.
Never touches the original data/sponsor.db."""
import os, re, sqlite3, logging, datetime as dt
from pathlib import Path
import pandas as pd
from sqlalchemy import create_engine, text, inspect
import config

HERE = Path(__file__).parent
SEED_DB = HERE / "data" / "sponsor_seed.db"
LOCAL_DB = HERE / "local.db"
# "sponsors" is a VIEW over sponsors_base + live opportunity_latest, so deal facts can never go stale (see seed()).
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

FALLBACK = None   # set when DATABASE_URL is configured but unusable: {"hint": str, "reason": str} (both sanitised)
DB_BANNER = "Database not reachable: running on temporary demo data. Edits will NOT persist."
log = logging.getLogger("db")

def _clean_url(url):
    """Strip whitespace and wrapping quotes pasted into the secret; normalise the scheme for SQLAlchemy + psycopg2."""
    url = str(url).strip().strip("'\"").strip()
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg2://", 1)
    elif url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg2://", 1)
    return url

def _at_count(url):
    """Number of '@' in the authority part (between '://' and the first '/'); more than one means an un-encoded '@' in the password."""
    rest = url.split("://", 1)[-1]
    return re.split(r"[/?#]", rest, 1)[0].count("@")

def _secret_tokens(url):
    """Pieces of the URL that must never be printed: user, password, host, the whole authority."""
    rest = url.split("://", 1)[-1]
    auth = re.split(r"[/?#]", rest, 1)[0]
    toks = {auth}
    if "@" in auth:
        cred, host = auth.rsplit("@", 1)
        toks |= {cred, host.split(":")[0].strip("[]")}
        toks |= set(cred.split(":", 1)) | {cred.split(":", 1)[0]} | set(cred.replace("@", ":").split(":"))
    return {t for t in toks if t}

def _sanitise(exc, url=""):
    """exception class + libpq message with URLs, quoted strings, IPs, hostnames and the URL's user/password/host removed."""
    msg = " ".join(str(exc).split())
    for t in sorted(_secret_tokens(url), key=len, reverse=True):
        msg = re.sub(r"(?<!\w)" + re.escape(t) + r"(?!\w)", "<x>", msg) if len(t) < 4 else msg.replace(t, "<x>")
    msg = re.sub(r"\w[\w+.-]*://\S+", "<url>", msg)
    msg = re.sub(r'"[^"]*"|\'[^\']*\'|\([^)]*\)', "<x>", msg)
    msg = re.sub(r"\b(?:\d{1,3}\.){3}\d{1,3}\b|\b[0-9a-f]*:[0-9a-f:]{2,}\b", "<ip>", msg, flags=re.I)
    msg = re.sub(r"\b[\w-]+(?:\.[\w-]+)+\b", "<host>", msg)
    msg = re.sub(r"\(Background on this error at: .*", "", msg)
    return f"{type(exc).__name__}: {msg.strip()[:300]}"

def _hint(exc, url=""):
    t = str(exc).lower()
    if "tenant or user not found" in t: h = "tenant or user not found"
    elif "authentication failed" in t: h = "authentication failed"
    elif any(k in t for k in ("network is unreachable", "no route to host", "cannot assign requested address")): h = "host unreachable (IPv6?)"
    elif "timeout" in t or "timed out" in t: h = "timeout"
    elif any(k in t for k in ("could not translate host", "name or service not known", "nodename nor servname")): h = "host name not found"
    elif "connection refused" in t: h = "connection refused (check port)"
    elif "could not parse" in t or "argumenterror" in type(exc).__name__.lower(): h = "URL could not be parsed"
    else: h = "other"
    if _at_count(url) > 1:
        h += "; password may need URL-encoding"
    return h

def _fallback_engine(url, exc):
    global FALLBACK
    FALLBACK = dict(hint=_hint(exc, url), reason=_sanitise(exc, url))
    log.warning("DATABASE_URL set but unusable (%s). Falling back to bundled SQLite demo data. Reason: %s", FALLBACK["hint"], FALLBACK["reason"])
    eng = create_engine(f"sqlite:///{os.environ.get('LOCAL_DB', LOCAL_DB)}")
    ensure_seeded(eng)
    return eng

def fallback_info():
    """None when healthy; else {"hint","reason"} (sanitised) after falling back to demo data."""
    get_engine()
    return FALLBACK

def get_engine():
    global _engine
    if _engine is None:
        raw = _secret("DATABASE_URL")
        url = _clean_url(raw) if raw and str(raw).strip().strip("'\"").strip() else ""
        if url:
            try:
                eng = create_engine(url, pool_pre_ping=True, connect_args={"connect_timeout": 10})
                with eng.connect() as cx:
                    cx.execute(text("select 1"))
                ensure_seeded(eng)
                _engine = eng
            except Exception as e:   # any connect/parse/seed failure: keep the pages alive on demo data
                _engine = _fallback_engine(url, e)
        else:
            _engine = create_engine(f"sqlite:///{os.environ.get('LOCAL_DB', LOCAL_DB)}")
            ensure_seeded(_engine)
    return _engine

def backend():
    return get_engine().dialect.name

def now():
    return dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# Deal columns of the source `sponsors` table: they never updated after an edit, so they are NOT stored.
# The `sponsors` view recomputes them from opportunity_latest (per-brand counts / sums).
_DEAL_COLS = {"signed", "ever_proposal", "confirmed_value_inr", "proposed_value_inr", "opp_stage", "support_type",
              "opportunity_id", "has_opportunity"}

def _bet_campaigns(existing_cols):
    """The ranked bets (numbers.json `bets`) as campaigns SC07-SC11; the rejected one is closed. Notes = KPI test and kill rule."""
    rows = []
    for b in config.val("bets", []) or []:
        rows.append({"campaign_name": f"Bet {b['rank']}: {b['name']}", "channel": "bet", "objective": b.get("budget_timeline", ""),
                     "audience": "", "owner_name": b.get("owner", ""), "planned_start_at": "", "planned_end_at": "", "created_at": now(),
                     "sponsor_campaign_id": f"SC{6 + int(b['rank']):02d}", "owner_id": "", "status": "closed" if b.get("verdict") == "REJECT" else "active",
                     "notes": f"KPI test: {b.get('kpi_test', '')} | Kill: {b.get('kill', '')}"})
    return pd.DataFrame(rows, columns=existing_cols) if rows else None

def _drop_all(cx, engine):
    insp = inspect(engine)
    if "sponsors" in insp.get_view_names():
        cx.execute(text('DROP VIEW IF EXISTS "sponsors"'))
    for t in SEED_TABLES + ["sponsors_base", "tasks", "payments"]:
        if t == "sponsors" and "sponsors" in insp.get_view_names():
            continue
        cx.execute(text(f'DROP TABLE IF EXISTS "{t}"'))

def _build_sponsors(cx, df, engine):
    """Store brand-level facts in sponsors_base and expose `sponsors` as a view with LIVE deal columns."""
    insp = inspect(engine)
    if "sponsors" in insp.get_view_names():
        cx.execute(text('DROP VIEW IF EXISTS "sponsors"'))
    elif "sponsors" in insp.get_table_names():
        cx.execute(text('DROP TABLE "sponsors"'))   # legacy stale table from an older build
    keep = [c for c in df.columns if c not in _DEAL_COLS]
    df[keep].to_sql("sponsors_base", cx, index=False, if_exists="replace")
    cols = ", ".join(f"b.{c}" for c in keep)
    cx.execute(text(f"""CREATE VIEW sponsors AS SELECT {cols},
        COALESCE(d.n_opps, 0) AS opportunities, COALESCE(d.ever_proposal, 0) AS ever_proposal, COALESCE(d.signed, 0) AS signed,
        COALESCE(d.proposed_value_inr, 0) AS proposed_value_inr, COALESCE(d.confirmed_value_inr, 0) AS confirmed_value_inr
        FROM sponsors_base b LEFT JOIN (SELECT brand_id, COUNT(*) AS n_opps, SUM(ever_proposal) AS ever_proposal, SUM(signed) AS signed,
        SUM(proposed_value_inr) AS proposed_value_inr, SUM(confirmed_value_inr) AS confirmed_value_inr
        FROM opportunity_latest GROUP BY brand_id) d ON d.brand_id = b.brand_id"""))

def seed(engine, force=False):
    """Load original dataset + app tables. force=True drops and reloads everything (reset)."""
    src = sqlite3.connect(SEED_DB)
    with engine.begin() as cx:
        if force:
            _drop_all(cx, engine)
        for t in SEED_TABLES[1:] + SEED_TABLES[:1]:   # sponsors view last (needs opportunity_latest)
            df = pd.read_sql(f"select * from {t}", src)
            if t == "campaigns":
                df["status"] = "active"
                df["notes"] = ""
                bets = _bet_campaigns(list(df.columns))
                if bets is not None:
                    df = pd.concat([df, bets], ignore_index=True)
            if t == "sponsors":
                _build_sponsors(cx, df, engine)
                continue
            df.to_sql(t, cx, index=False, if_exists="replace")
        pd.DataFrame(columns=TASK_COLS).astype(str).to_sql("tasks", cx, index=False, if_exists="replace")
        pd.DataFrame({"payment_id": pd.Series(dtype=str), "opportunity_id": pd.Series(dtype=str), "kind": pd.Series(dtype=str),
                      "amount_inr": pd.Series(dtype=float), "received_at": pd.Series(dtype=str), "status": pd.Series(dtype=str)}
                     ).to_sql("payments", cx, index=False, if_exists="replace")
    src.close()

def ensure_seeded(engine):
    insp = inspect(engine)
    if "opportunity_latest" not in insp.get_table_names():
        seed(engine)
    elif "sponsors" not in insp.get_view_names():       # older local DB: migrate only the stale sponsors table, keep user edits
        src = sqlite3.connect(SEED_DB)
        with engine.begin() as cx:
            _build_sponsors(cx, pd.read_sql("select * from sponsors", src), engine)
        src.close()

def reset_to_original():
    seed(get_engine(), force=True)

def q(sql, params=None):
    with get_engine().connect() as cx:
        return pd.read_sql(text(sql), cx, params=params or {})

def run(sql, params=None):
    with get_engine().begin() as cx:
        cx.execute(text(sql), params or {})

# Statement keywords that must not appear OUTSIDE string literals/comments. The real guard is the read-only
# connection (sqlite mode=ro / postgres READ ONLY transaction); this list is a second line of defence only.
_BAD = re.compile(r"\b(insert|update|delete|drop|alter|create|attach|detach|pragma|truncate|grant|revoke|vacuum|reindex)\b", re.I)
# Postgres only: functions/schemas a read-only session could still abuse (file access, other schemas, sleeping).
_PG_BAD = re.compile(r"\b(pg_\w+|lo_\w+|dblink\w*|set_config|current_setting|query_to_xml\w*)\s*\(|\b(auth|storage|vault|extensions|realtime|pg_catalog|information_schema)\s*\.", re.I)
STATEMENT_TIMEOUT_MS = 5000
_ro_engines = {}

def _strip_literals(s):
    """Remove comments, 'string literals' and "quoted identifiers" so keyword checks only see real SQL."""
    s = re.sub(r"/\*.*?\*/", " ", s, flags=re.S)
    s = re.sub(r"--[^\n]*", " ", s)
    s = re.sub(r"'(?:[^']|'')*'", "''", s)
    return re.sub(r'"(?:[^"]|"")*"', '""', s)

def _readonly_engine():
    """SQLite: a separate engine opened with mode=ro, so a failed chatbot query can never leave the app connection read-only."""
    path = str(os.environ.get("LOCAL_DB", LOCAL_DB))
    if path not in _ro_engines:
        from sqlalchemy.pool import NullPool
        _ro_engines[path] = create_engine(f"sqlite:///file:{path}?mode=ro&uri=true", poolclass=NullPool)
    return _ro_engines[path]

def safe_select(sql, limit=200):
    """Read-only SQL for the chatbot: one SELECT/WITH only, row-capped, executed on a read-only connection."""
    s = sql.strip().rstrip(";").strip()
    bare = _strip_literals(s)
    if ";" in bare or not re.match(r"^\s*(select|with)\b", bare, re.I) or _BAD.search(bare):
        raise ValueError("Only a single read-only SELECT statement is allowed.")
    eng = get_engine()
    if eng.dialect.name == "postgresql":
        if _PG_BAD.search(bare):
            raise ValueError("That function or schema is not available to the analyst; query the app tables only.")
        with eng.connect() as cx:
            try:
                cx.execute(text("SET TRANSACTION READ ONLY"))
                cx.execute(text(f"SET LOCAL statement_timeout = {int(STATEMENT_TIMEOUT_MS)}"))
                cx.execute(text("SET LOCAL search_path = public"))
                df = pd.read_sql(text(s), cx)
            finally:
                cx.rollback()
        return df.head(limit)
    with _readonly_engine().connect() as cx:
        df = pd.read_sql(text(s), cx)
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

def suggest_owner():
    """Brand owner with the most open deals (not signed/lost/withdrawn); '' when none can be derived."""
    d = q("select b.owner_name o, count(*) n from opportunity_latest x join brands b on b.brand_id=x.brand_id "
          "where x.stage not in ('partner_confirmed','lost','withdrawn') and coalesce(b.owner_name,'')<>'' group by 1 order by n desc, o")
    return str(d.o[0]) if len(d) else ""

def signal_task_defaults(today=None):
    """Owner + due date for a task opened from an amber/red signal: due today+3 days [A], owner = suggest_owner() or unassigned."""
    today = today or dt.date.today()
    return dict(owner_name=suggest_owner(), due_date=(today + dt.timedelta(days=3)).isoformat())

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
    """Edit the deal table; derived flags (ever_proposal, signed) stay consistent so dashboard/chatbot update.
    Entering partner_confirmed stamps first_partner_confirmed_at (now) so signals 3 and 5 count app-signed deals;
    leaving it clears the stamp. Raises ValueError for negative values or a signed deal worth Rs 0."""
    cur = q("select * from opportunity_latest where opportunity_id=:o", {"o": opp_id}).iloc[0]
    stage = stage or cur["stage"]
    proposed = float(cur["proposed_value_inr"] or 0) if proposed is None else float(proposed)
    confirmed = float(cur["confirmed_value_inr"] or 0) if confirmed is None else float(confirmed)
    if proposed < 0 or confirmed < 0:
        raise ValueError("Values cannot be negative.")
    signed = int(stage == "partner_confirmed")
    if not signed:
        confirmed = 0.0
    elif confirmed <= 0:
        confirmed = proposed
    if signed and confirmed <= 0:
        raise ValueError("A signed (partner_confirmed) deal needs a confirmed or proposed value above Rs 0.")
    ever = int(bool(cur["ever_proposal"]) or stage in PROPOSAL_STAGES)
    was_signed = int(cur["signed"] or 0)
    ts = now()
    if signed and not was_signed:
        fpc = ts
    elif not signed:
        fpc = None
    else:
        fpc = None if pd.isna(cur["first_partner_confirmed_at"]) else cur["first_partner_confirmed_at"]
    run("update opportunity_latest set stage=:s, proposed_value_inr=:p, confirmed_value_inr=:c, signed=:g, ever_proposal=:e, "
        "ever_signed=:g2, stage_effective_at=:t, first_partner_confirmed_at=:f where opportunity_id=:o",
        dict(s=stage, p=proposed, c=confirmed, g=signed, e=ever, g2=max(signed, int(cur["ever_signed"] or 0)), t=ts, f=fpc, o=opp_id))

def add_payment(opportunity_id, kind, amount_inr, received_at, status="received"):
    """App-entered cash records (the 2025 dataset has none). kind: advance|balance. status: received|never_paid."""
    n = len(q("select payment_id from payments"))
    pid = f"P{n + 1:03d}" if n == 0 else next_id("payments", "payment_id", "P", 3)
    run("insert into payments (payment_id,opportunity_id,kind,amount_inr,received_at,status) values (:a,:b,:c,:d,:e,:f)",
        dict(a=pid, b=opportunity_id, c=kind, d=float(amount_inr), e=str(received_at), f=status))
    return pid

def delete_payment(pid):
    run("delete from payments where payment_id=:p", {"p": pid})
