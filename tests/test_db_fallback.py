"""DB fallback + Gemini 404 tests. Run: LOCAL_DB=$(mktemp -d)/x.db python tests/test_db_fallback.py"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["LOCAL_DB"] = os.path.join(tempfile.mkdtemp(), "x.db")
for k in ("ANTHROPIC_API_KEY", "GEMINI_API_KEY", "GEMINI_MODEL"): os.environ.pop(k, None)
USER, PW, HOST = "zqhelen", "s3cretPw99", "10.254.9.9"
os.environ["DATABASE_URL"] = f'  "postgresql://{USER}:{PW}@{HOST}:1/x"  '   # quotes + whitespace as pasted into secrets
import db, ui, llm

n = [0, 0]
def chk(name, ok, info=""):
    n[0 if ok else 1] += 1
    print(("PASS " if ok else "FAIL ") + name, info if not ok else "")

# fallback + flag
eng = db.get_engine()
chk("fallback-sqlite", eng.dialect.name == "sqlite")
fb = db.fallback_info()
chk("fallback-flag", bool(fb) and "hint" in fb and "reason" in fb, str(fb))
chk("data-usable", len(db.q("select * from campaigns")) > 0)
chk("writes-work", db.add_task("t1") and len(db.q("select * from tasks")) == 1)
blob = " ".join(map(str, [fb["hint"], fb["reason"], db.DB_BANNER]))
for secret in (USER, PW, HOST, "postgresql", "@"):
    chk(f"no-leak:{secret}", secret not in blob, blob)
chk("hint-category", fb["hint"] in ("connection refused (check port)", "timeout", "host unreachable (IPv6?)", "other"), fb["hint"])

# simple bogus url from the brief: u / p / 127.0.0.1
e = Exception('connection to server at "127.0.0.1", port 1 failed: Connection refused')
s = db._sanitise(e, "postgresql+psycopg2://u:p@127.0.0.1:1/x")
chk("sanitise-brief", all(t not in s for t in ("u:p", "127.0.0.1", "@")) and "Exception" in s, s)
h = db._hint(e, "postgresql+psycopg2://u:p@127.0.0.1:1/x")
chk("hint-brief", h == "connection refused (check port)" and "127.0.0.1" not in h and "u:p" not in h, h)

# hint categories
cases = {"FATAL: Tenant or user not found": "tenant or user not found", "FATAL: password authentication failed for user x": "authentication failed",
         "connection to server failed: Network is unreachable": "host unreachable (IPv6?)", "timeout expired": "timeout", "boom": "other"}
for txt, want in cases.items():
    chk("hint:" + want, db._hint(Exception(txt), "postgresql://a:b@h/x") == want, db._hint(Exception(txt)))
chk("hint-at-twice", db._hint(Exception("boom"), "postgresql://usr:pa@ss@host:5432/postgres").endswith("password may need URL-encoding"))
chk("hint-at-once", "encoding" not in db._hint(Exception("boom"), "postgresql://usr:pass@host:5432/postgres"))
chk("clean-url", db._clean_url(' "postgres://a:b@h/x" ') == "postgresql+psycopg2://a:b@h/x")

# banner on every page (ui.sidebar) -- stub streamlit
import streamlit as st
calls = []
class Ctx:
    def __enter__(s): return s
    def __exit__(s, *a): return False
    def __getattr__(s, n): return lambda *a, **k: None
st.warning = lambda m, *a, **k: calls.append(m)
st.sidebar = Ctx(); st.caption = lambda *a, **k: None; st.expander = lambda *a, **k: Ctx()
st.text_input = lambda *a, **k: ""; st.button = lambda *a, **k: False
ui.sidebar()
chk("banner-shown", any(db.DB_BANNER in c and fb["hint"] in c for c in calls), str(calls))
chk("banner-no-secret", not any(t in " ".join(calls) for t in (USER, PW, HOST)))

# Gemini 404 -> plain message, no key, no body
class R:
    status_code = 404
    text = "models/gemini-2.0-flash is no longer available. KEYLEAK"
    def json(self): return {}
out = llm._gemini([{"role": "user", "content": "x"}], [], [], "SECRETKEY", post=lambda *a, **k: R())
chk("gemini-404", "GEMINI_MODEL" in out and "SECRETKEY" not in out and "Traceback" not in out and "KEYLEAK" not in out, out)
class R500(R):
    status_code = 500; text = "oops"
chk("gemini-500-all-models-busy", llm._gemini([{"role": "user", "content": "x"}], [], [], "k", post=lambda *a, **k: R500()) == llm.BUSY)
class ROK(R):
    status_code = 200; text = ""
    def json(self): return {"candidates": [{"content": {"parts": [{"text": "fallback ok"}]}}]}
_seen = []
def _p503_then_ok(url, **k):
    _seen.append(url); return R500() if llm.GEMINI_MODEL in url else ROK()
chk("gemini-503-falls-back-to-next-model", llm._gemini([{"role": "user", "content": "x"}], [], [], "k", post=_p503_then_ok) == "fallback ok" and len(_seen) == 3, _seen)
chk("gemini-default-model", llm.GEMINI_MODEL == "gemini-3.8-flash", llm.GEMINI_MODEL)
print(f"{n[0]} passed, {n[1]} failed"); sys.exit(1 if n[1] else 0)
