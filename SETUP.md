# Sponsor Growth Center: setup

Streamlit app (dashboard, campaigns/tasks/deals manager, AI analyst). Data is the FICTIONAL CampusFest 2025 sponsor dataset.

## Run locally (no accounts needed)
```
cd app
/opt/anaconda3/bin/python3 -m pip install -r requirements.txt   # or any python >=3.10
streamlit run Home.py
```
First run creates `app/local.db` (SQLite) from `app/data/sponsor_seed.db`. `data/sponsor.db` is never modified. Reset any time with the sidebar button, or `python seed.py --force`.
Tests: `python tests/test_flow.py` (edit a deal, KPIs and chatbot SQL change, persistence, reset, read-only guard, QA regressions B1-B10).

## Environment variables (env or Streamlit secrets; never commit)
| name | purpose |
|---|---|
| `DATABASE_URL` | Supabase Postgres URI (use the pooler URI, `postgresql://...`). Unset = local SQLite |
| `ANTHROPIC_API_KEY` | chatbot, model `claude-sonnet-5-5` (override `ANTHROPIC_MODEL`) |
| `GEMINI_API_KEY` | free fallback (Google AI Studio), default model `gemini-3.8-flash` (override with the `GEMINI_MODEL` secret if Google retires it; a 404 shows a message telling you to do this) |
| `APP_PASSWORD` | optional. If set, the sidebar "Confirm reset" button needs this password. Everything else stays open to anyone with the link |
| `CHAT_TURN_CAP` | optional, default 40. Max questions per browser session on the AI page (limits LLM spend) |
If `DATABASE_URL` is set but unreachable, the app falls back to bundled demo SQLite and every page shows a warning with a sanitised hint (no URL, user, password or host is ever printed). `python tests/test_db_fallback.py` covers this.
Anthropic wins if both are set. With neither, the chat page shows a "no key" message; the rest works.

## Targets and thresholds
`app/config.py` reads `app/data/numbers.json` (identical copy of the locked `work/strategist/numbers.json`; never edit it here). Flat dotted keys, each `{value, unit, tag, source}`. Keys the app uses:
- `target.floor_inr`, `target.stretch_inr`, `stretch.committed_inr` (what the stretch funnel delivers), `base.signed`, `stretch.signed`
- `threshold.s1.*` to `threshold.s5.*` (green/red limits for the five signals)
- `survey.*` (SRC benchmarks, n=2) and `survey_gap.*` (survey-rate gap card)
- `bets` (5 ranked bets), `bet1.*` to `bet5.*` (test targets), `timeline.*` (day 0-16 milestones): shown on the "Bets and Timeline" page and seeded as campaigns SC07-SC11.
Refresh: `cp work/strategist/numbers.json app/data/numbers.json`.

## Data model notes
- `sponsors` is a VIEW (brand facts in `sponsors_base`, deal columns recomputed live from `opportunity_latest`). Deal facts live only in `opportunity_latest`.
- The chatbot SQL runs on a read-only connection (SQLite `mode=ro`; Postgres `READ ONLY` transaction, 5 s statement timeout, `search_path=public`, other schemas and `pg_*` functions refused). The Postgres path has not been tested; check it after deploy.
- Moving a deal to `partner_confirmed` stamps `first_partner_confirmed_at` = now (signals 3 and 5 include it).
- An older `local.db` is migrated automatically (stale `sponsors` table replaced by the view; your edits are kept). Use Reset for a clean copy.

## Deploy (OWNER GATES, needs your logins)
1. Supabase: new project (free) > Project Settings > Database > copy the connection string (Session pooler). That is `DATABASE_URL`.
2. GitHub: create a PRIVATE repo, push the contents of `app/` as the repo root (`git init; git add .; git commit; git remote add origin ...; git push`). `.gitignore` already excludes local.db and secrets.
3. share.streamlit.io > New app > pick the repo, main file `Home.py`, Advanced settings > Secrets:
```
DATABASE_URL = "postgresql://USER:PASS@HOST:6543/postgres"
ANTHROPIC_API_KEY = "..."      # or GEMINI_API_KEY
APP_PASSWORD = "..."           # optional, gates the reset button
```
4. First load seeds Postgres automatically (about 20 s). Edit a deal, reload in a private window, confirm it persisted.
Cold start: free Streamlit Cloud sleeps after inactivity; first visit takes 30 to 60 s to wake. Open the link before submitting.
Do not use local SQLite on Streamlit Cloud: it loses edits on restart.
