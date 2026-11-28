"""Targets and thresholds come only from numbers.json (flat dotted keys, each {value, tag}).
Source of truth: work/strategist/numbers.json, copied to app/data/numbers.json for deploy."""
import json
from pathlib import Path
HERE = Path(__file__).parent
CANDIDATES = [HERE / "data" / "numbers.json", HERE.parent / "work" / "strategist" / "numbers.json"]

def load():
    for p in CANDIDATES:
        if p.exists():
            raw = json.loads(p.read_text())
            return {"raw": raw, "source": str(p.relative_to(HERE.parent)) if p.is_relative_to(HERE.parent) else p.name}
    return {"raw": {}, "source": "numbers.json MISSING"}

def val(key, default=None):
    r = load()["raw"].get(key)
    return r["value"] if isinstance(r, dict) else default

def tag(key):
    r = load()["raw"].get(key)
    return f"[{r.get('tag','?')}]" if isinstance(r, dict) else "[?]"

def group(prefix):
    """All keys under prefix, e.g. group('survey.reply_rate.') -> {'min':..,'max':..,'median':..}"""
    return {k[len(prefix):]: v["value"] for k, v in load()["raw"].items() if k.startswith(prefix) and isinstance(v, dict)}
