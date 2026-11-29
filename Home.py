import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import db, metrics, config, ui

st.set_page_config(page_title="Sponsor Growth Center", layout="wide")
ui.sidebar()
st.title("Sponsor Growth Center")
st.caption("Funnel, campaigns and signals from the live database. Edits on the Campaigns & Tasks page update this page.")

f = metrics.funnel_by(None)
d = metrics.deal_stats()
cash = metrics.cash_stats()
floor = dict(value=config.val("target.floor_inr"), tag=config.tag("target.floor_inr"))
stretch = dict(value=config.val("target.stretch_inr"), tag=config.tag("target.stretch_inr"))

st.page_link("pages/3_Bets_and_Timeline.py", label="Ranked bets (4 live, 1 rejected), test targets, day 0-16 timeline and survey-rate gap")
st.subheader("Measure: funnel")
labels = ["Prospects", "Conversations", "Proposals", "Signed"]
vals = [f["prospects"], f["conversations"], f["proposals"], f["signed"]]
c1, c2 = st.columns([3, 2])
with c1:
    fig = go.Figure(go.Funnel(y=labels, x=vals, textinfo="value+percent previous", marker=dict(color=["#94a3b8", "#64748b", "#0f766e", "#115e59"])))
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=300)
    st.plotly_chart(fig, width="stretch")
    sv = config.group("survey.days_signed_to_cash.")
    st.markdown("**Cash collected:** " + (ui.inr(cash["collected_inr"]) if cash["collected_inr"] is not None else "no data yet")
                + f" | survey range signed-to-cash {sv.get('min'):.0f}-{sv.get('max'):.0f} days [SRC, n={config.val('survey.n')}]")
    st.caption("The 2025 dataset has no payment fields; confirmed value is a reported commitment [S: data/SCHEMA.md]. Enter cash on Campaigns & Tasks > Payments.")
with c2:
    k1, k2 = st.columns(2)
    k1.metric("Prospect to conversation", ui.pct(f["conv_rate"]))
    k2.metric("Conversation to proposal", ui.pct(f["proposal_rate"]))
    k1.metric("Proposal to signed", ui.pct(f["close_rate"]))
    k2.metric("Prospect to signed", ui.pct(f["signed_rate"]))
    k1.metric("Median deal (signed)", ui.inr(d["median_deal_inr"]))
    k2.metric("Median days touch to signed", f"{d['median_cycle_days']:.1f}" if d["median_cycle_days"] else "no data")
    st.caption("[S] computed live from sponsors + opportunity_latest.")

st.subheader("Target vs actual: committed Rs")
committed = f["committed_inr"]
base_t, str_t = config.val("base.committed_inr"), config.val("stretch.committed_inr")
lakh = lambda v: f"Rs {v/100000:.1f}L"
def vs(t, name):
    return f"{(committed - t)/100000:+.1f}L vs {name}"
m1, m4 = st.columns(2)
m1.metric("Committed (signed)", ui.inr(committed))
m4.metric("Open pipeline (proposed)", ui.inr(d["open_pipeline_proposed_inr"]), f"{d['open_pipeline_n']} deals")
t1, t2, t3 = st.columns(3)
t1.metric("Floor target", ui.inr(floor["value"]), vs(floor["value"], "floor"))
t2.metric("Base target", lakh(base_t), vs(base_t, "base"))
t3.metric("Stretch target", lakh(str_t), vs(str_t, "stretch"))
bar = go.Figure(go.Bar(x=["Committed", "Floor", "Base target", "Stretch target"], y=[committed, floor["value"], base_t, str_t],
                       marker_color=["#0f766e", "#475569", "#64748b", "#94a3b8"]))
bar.update_layout(height=220, margin=dict(l=0, r=0, t=10, b=0))
st.plotly_chart(bar, width="stretch")
gap = base_t - committed
need = -(-gap // d["median_deal_inr"]) if gap > 0 and d["median_deal_inr"] else 0
st.caption(f"Base target = {config.val('base.signed')} signed x median deal; stretch = {config.val('stretch.signed')} signed, both at 2025 rates {config.tag('base.committed_inr')}. "
           f"2025 floor {floor['tag']} | numbers source: {config.load()['source']}"
           + (f" | gap to base {ui.inr(gap)} = {int(need)} more median-size deals" if gap > 0 else " | base target reached"))
bs, ss_ = config.val("base.signed"), config.val("stretch.signed")
st.caption(f"Signed deals: actual {f['signed']} vs base plan {bs} {config.tag('base.signed')} vs stretch plan {ss_} {config.tag('stretch.signed')}")

st.subheader("Diagnose: by channel and by sector")
cols = ["prospects", "conversations", "proposals", "signed", "committed_inr", "conv_rate", "proposal_rate", "close_rate"]
fmt = {c: "{:.1%}" for c in ("conv_rate", "proposal_rate", "close_rate")} | {"committed_inr": "{:,.0f}"}
t1, t2 = st.tabs(["By channel", "By sector"])
for tab, dim in ((t1, "channel"), (t2, "industry")):
    with tab:
        df = metrics.funnel_by(dim)
        st.dataframe(df.set_index(dim)[cols].style.format(fmt, na_rep="-"), width="stretch")
        best = df.sort_values("committed_inr", ascending=False).iloc[0]
        worst = df[df.prospects >= 10].sort_values("signed_rate").iloc[0]
        st.write(f"Best by committed Rs: **{best[dim]}** ({ui.inr(best.committed_inr)}). Weakest prospect-to-signed (>=10 prospects): **{worst[dim]}** ({ui.pct(worst.signed_rate)}).")
        ch = go.Figure(go.Bar(x=df[dim], y=df.signed_rate * 100, marker_color="#0f766e"))
        ch.update_layout(height=220, yaxis_title="prospect to signed %", margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(ch, width="stretch")

st.subheader("Campaigns")
ct = metrics.campaign_table()
st.dataframe(ct, width="stretch", hide_index=True)
st.caption("Campaign association is observational, not causal. Opps per campaign come from opportunity_latest.sponsor_campaign_id.")

st.subheader("Decide: signals (scale / change / stop)")
colour = {"green": "🟢", "amber": "🟠", "red": "🔴", "no data": "⚪"}
verdict = {"green": "Scale / keep going", "amber": "Change: tune it this week", "red": "Stop or change now", "no data": "Enter data to activate"}
for s in metrics.signals():
    a, b, c = st.columns([4, 4, 2])
    v = s["value"]
    shown = "no data" if v is None else (f"{v*100:.1f}%" if s["fmt"] == "pct" else f"{v:.1f} days")
    g, r = s["green"], s["red"]
    rule = (f"green at {g*100:.0f}%+, red below {r*100:.0f}%" if s["fmt"] == "pct" and s["direction"] == "higher" else f"green at {g:g} days or less, red at {r:g}+ days")
    a.markdown(f"**{s['label']}**  \n<small>thresholds {s['tag']}: {rule}{'; ' + s['extra'] if s.get('extra') else ''}</small>", unsafe_allow_html=True)
    b.markdown(f"{colour[s['status']]} **{s['status'].upper()}**: {shown}  \n<small>{verdict[s['status']]}" + (f"; benchmark {s['benchmark']} [SRC]" if s.get("benchmark") and s["status"] == "no data" else "") + (f"  \n{s['definition']}" if s.get("definition") else "") + "</small>", unsafe_allow_html=True)
    if s["status"] in ("amber", "red"):
        c.caption("Opens a task: owner = brand owner with most open deals, due in 3 days [A]")
        if c.button("Open task", key=f"sig_{s['key']}"):
            act = s["action_red"] if s["status"] == "red" else "Review and tune"
            dup = db.q("select task_id from tasks where signal_key=:k and status in ('todo','doing') order by task_id", {"k": s["key"]})
            if len(dup):
                c.info(f"Already open: task {dup.task_id[0]}")
            else:
                dflt = db.signal_task_defaults()
                tid = db.add_task(f"{act}: {s['label']} is {s['status']} ({shown})" + ("" if dflt["owner_name"] else " - assign owner"),
                                  owner_name=dflt["owner_name"], due_date=dflt["due_date"], signal_key=s["key"], status="todo",
                                  notes=f"Auto-created from dashboard signal {s['key']}. {rule}. Due = today + 3 days [A]; "
                                        + ("owner = brand owner with most open deals [A]." if dflt["owner_name"] else "no owner could be derived: assign an owner."))
                c.success(f"Task {tid} created: owner {dflt['owner_name'] or 'unassigned - assign owner'}, due {dflt['due_date']}")
    if s.get("detail"):
        with b.expander("by channel"):
            st.dataframe(pd.DataFrame(s["detail"]).T, width="stretch")
