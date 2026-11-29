from decimal import Decimal, ROUND_HALF_UP
import streamlit as st
import pandas as pd
import db, metrics, config, ui

st.set_page_config(page_title="Bets and timeline", layout="wide")
ui.sidebar()
st.title("Bets, test targets and timeline")
st.caption("Everything on this page is read from numbers.json (single source of truth); tags show source [S], survey [SRC] or assumption [A]. "
           "Each bet is also seeded as a campaign (SC07-SC11; the rejected one is closed) with its KPI test and kill rule in the notes: edit status and owners on Campaigns & Tasks.")
raw = config.load()["raw"]
T, tg = config.val, config.tag

def fmt(key, r):
    v, u = r["value"], r.get("unit", "")
    if u == "INR": return ui.inr(v)
    if u == "ratio": return f"{v*100:.1f}%"
    return f"{v:g}" if isinstance(v, (int, float)) else str(v)

# ---- survey-rate gap card
st.subheader("Survey-rate gap: what the survey benchmarks imply")
g = {k: T(f"survey_gap.{k}") for k in ("prospects", "conversations", "proposals", "signed", "committed_inr", "volume_multiple_vs_2025")}
f = metrics.funnel_by(None)
if None not in g.values():
    a, b, c, d = st.columns(4)
    a.metric("Prospects needed", f"{g['prospects']:,.0f}", f"{g['prospects'] - f['prospects']:+,.0f} vs live funnel ({f['prospects']})", delta_color="off")
    b.metric("Signed deals needed", f"{g['signed']:,.0f}", f"{g['signed'] - f['signed']:+,.0f} vs live ({f['signed']})", delta_color="off")
    c.metric("Committed Rs", ui.inr(g["committed_inr"]))
    d.metric("Volume vs 2025", f"{g['volume_multiple_vs_2025']:.2f}x")
    st.caption(f"Flag, not hidden {tg('survey_gap.prospects')}: using the survey's median deal (Rs {T('survey.deal_typical_inr.median'):,.0f} {tg('survey.deal_typical_inr.median')}) "
               f"and proposal-to-signed ({T('survey.proposal_to_signed.median')*100:.1f}% {tg('survey.proposal_to_signed.median')}, n={T('survey.n')} respondents, anecdotal) "
               f"with 2025 upstream rates, the Rs {T('target.floor_inr')/100000:.1f}L floor needs {g['volume_multiple_vs_2025']:.2f}x the 2025 volume ({g['conversations']:,.0f} conversations, {g['proposals']:,.0f} proposals).")
else:
    st.info("survey_gap.* keys missing from numbers.json.")

# ---- bets
st.subheader("Ranked bets: four live, one rejected")
bets = T("bets", []) or []
camps = db.q("select sponsor_campaign_id, status, owner_name from campaigns").set_index("sponsor_campaign_id")
def lakh(v):
    return f"Rs {Decimal(str(v / 100000)).quantize(Decimal('0.01'), ROUND_HALF_UP)}L"
if not bets:
    st.info("bets missing from numbers.json.")
else:
    st.dataframe(pd.DataFrame([{"Rank": b["rank"], "Bet": b["name"], "ICE": b["ice"], "I x C x E": b["ice_parts"],
                                "Deals base > stretch": f"{b['base_deals']} > {b['stretch_deals']}",
                                "Committed base > stretch": f"{lakh(b['base_inr'])} > {lakh(b['stretch_inr'])}", "Verdict": b["verdict"]} for b in bets]),
                 hide_index=True, width="stretch")
    st.caption(f"Total: {sum(b['base_deals'] for b in bets)} > {sum(b['stretch_deals'] for b in bets)} deals, "
               f"Rs {T('base.committed_inr')/100000:.1f}L > Rs {T('stretch.committed_inr')/100000:.1f}L. "
               f"ICE = impact x confidence x ease, 1-5 each; contribution = deals x median deal, each deal counted once {tg('bets')}.")
LABELS = {"min median deal inr": "min median deal", "stop after days": "stop after (days)"}
def _lab(k):
    k = k.replace("_", " ")
    return LABELS.get(k, k)
for b in bets:
    rank = int(b["rank"]); cid = f"SC{6 + rank:02d}"
    with st.container(border=True):
        h, s = st.columns([4, 1])
        h.markdown(f"**#{rank}. {b['name']}**  \n{b['verdict']} | ICE {b['ice']}")
        status = camps.status.get(cid, "not seeded")
        s.markdown(f"campaign {cid}: **{status}**")
        st.markdown(f"Budget / timeline: {b['budget_timeline']}  \nOwner: {b['owner']}  \nKPI test {tg('bets')}: **{b['kpi_test']}**  \n"
                    f"Keep: {b['keep']}  \nKill: {b['kill']}")
        tgt = {k[len(f"bet{rank}."):]: fmt(k, v) + " " + tg(k) for k, v in raw.items() if k.startswith(f"bet{rank}.")}
        if tgt:
            st.caption("Test targets: " + "; ".join(f"{_lab(k)} = {v}" for k, v in tgt.items()))

# ---- timeline
W = T("timeline.window_days", 16)
st.subheader(f"Day 0 to {W} timeline {tg('timeline.milestones')}")
c1, c2, c3 = st.columns(3)
c1.metric("Sales window", f"{W} days")
c2.metric("Latest proposal day", f"day {T('timeline.latest_proposal_day')}")
c3.metric("Latest day to open a conversation", f"day {T('timeline.latest_conversation_day')}")
ms = pd.DataFrame(T("timeline.milestones", []) or [])
if not ms.empty:
    ms = ms.rename(columns={"day": "Day", "milestone": "Milestone"})
    ms["Day"] = ms["Day"].astype(str)
    st.dataframe(ms, hide_index=True, width="stretch")
