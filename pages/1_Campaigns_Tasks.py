import datetime as dt
import streamlit as st
import pandas as pd
import db, ui

st.set_page_config(page_title="Campaigns & Tasks", layout="wide")
ui.sidebar()
st.title("Campaigns, tasks and deals")
owners = sorted(db.q("select distinct owner_name from brands")["owner_name"].dropna().tolist())
camps = db.q("select * from campaigns order by sponsor_campaign_id")
t_camp, t_task, t_opp, t_pay = st.tabs(["Campaigns", "Tasks", "Opportunities (edit stage / value)", "Payments (cash)"])

with t_camp:
    st.dataframe(camps[["sponsor_campaign_id", "campaign_name", "channel", "owner_name", "planned_start_at", "planned_end_at", "status", "notes"]], hide_index=True, width="stretch")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Edit / close a campaign**")
        cid = st.selectbox("Campaign", camps.sponsor_campaign_id, format_func=lambda x: f"{x} {camps.set_index('sponsor_campaign_id').loc[x,'campaign_name']}")
        cur = camps.set_index("sponsor_campaign_id").loc[cid]
        with st.form("edit_camp"):
            name = st.text_input("Name", cur.campaign_name)
            own = st.selectbox("Owner", owners, index=owners.index(cur.owner_name) if cur.owner_name in owners else 0)
            status = st.selectbox("Status", ["active", "paused", "closed"], index=["active", "paused", "closed"].index(cur.status) if cur.status in ["active", "paused", "closed"] else 0)
            notes = st.text_area("Notes", cur.notes or "")
            if st.form_submit_button("Save campaign"):
                db.update_campaign(cid, campaign_name=name, owner_name=own, status=status, notes=notes)
                st.success("Saved"); st.rerun()
    with c2:
        st.markdown("**New campaign**")
        with st.form("new_camp", clear_on_submit=True):
            name = st.text_input("Name")
            ch = st.selectbox("Channel", ["email", "introduction", "linkedin", "web_inbound", "other"])
            obj = st.text_input("Objective")
            aud = st.text_input("Audience")
            own = st.selectbox("Owner", owners, key="nc_owner")
            s, e = st.columns(2)
            start = s.date_input("Start", dt.date.today()); end = e.date_input("End", dt.date.today() + dt.timedelta(days=30))
            if st.form_submit_button("Create campaign") and name:
                db.add_campaign(name, ch, obj, aud, own, start, end)
                st.success("Created"); st.rerun()

with t_task:
    tasks = db.q("select * from tasks order by created_at desc")
    st.markdown("**New task**")
    opps = db.q("select opportunity_id, opportunity_name, brand_name from opportunity_latest order by opportunity_name")
    with st.form("new_task", clear_on_submit=True):
        a, b, c = st.columns(3)
        title = a.text_input("Title")
        own = b.selectbox("Owner", [""] + owners)
        due = c.date_input("Due date", dt.date.today() + dt.timedelta(days=7))
        d, e, f = st.columns(3)
        camp = d.selectbox("Linked campaign", [""] + camps.sponsor_campaign_id.tolist())
        opp = e.selectbox("Linked opportunity", [""] + opps.opportunity_id.tolist(), format_func=lambda x: x if not x else f"{x} {opps.set_index('opportunity_id').loc[x,'opportunity_name'][:40]}")
        notes = f.text_input("Notes")
        if st.form_submit_button("Add task") and title:
            brand = opps.set_index("opportunity_id").loc[opp, "brand_name"] if opp else ""
            db.add_task(title, own, due, "todo", camp, opp, brand, "", notes)
            st.success("Task added"); st.rerun()
    st.markdown("**Task list (edit cells, then Save)**")
    if tasks.empty:
        st.info("No tasks yet. Add one above, or click 'Open task' on an amber/red signal on the dashboard.")
    else:
        show = st.selectbox("Filter status", ["all", "todo", "doing", "done"])
        view = tasks if show == "all" else tasks[tasks.status == show]
        edited = st.data_editor(view, hide_index=True, width="stretch", key="task_ed",
                                disabled=["task_id", "created_at", "signal_key"],
                                column_config={"status": st.column_config.SelectboxColumn(options=["todo", "doing", "done"]),
                                               "owner_name": st.column_config.SelectboxColumn(options=[""] + owners)})
        c1, c2 = st.columns(2)
        if c1.button("Save task edits"):
            for _, r in edited.iterrows():
                db.update_task(r.task_id, **{k: ("" if pd.isna(r[k]) else r[k]) for k in ("title", "owner_name", "due_date", "status", "campaign_id", "opportunity_id", "brand_name", "notes")})
            st.success("Saved"); st.rerun()
        dele = c2.selectbox("Delete task", [""] + tasks.task_id.tolist())
        if dele and c2.button("Delete"):
            db.delete_task(dele); st.rerun()

with t_opp:
    st.caption("Changing a stage or value updates the funnel, committed Rs and signals immediately. Moving to partner_confirmed counts as signed and stamps the signing date as today (used by signals 3 and 5; days are measured from the brand's first touch in the 2025 dataset).")
    opps = db.q("select opportunity_id, opportunity_name, brand_name, industry, channel, stage, proposed_value_inr, confirmed_value_inr, signed from opportunity_latest order by opportunity_id")
    st.dataframe(opps, hide_index=True, width="stretch")
    oid = st.selectbox("Opportunity", opps.opportunity_id, format_func=lambda x: f"{x} {opps.set_index('opportunity_id').loc[x,'opportunity_name']}")
    cur = opps.set_index("opportunity_id").loc[oid]
    with st.form("edit_opp"):
        stage = st.selectbox("Stage", db.STAGES, index=db.STAGES.index(cur.stage))
        prop = st.number_input("Proposed value (Rs)", min_value=0.0, value=float(cur.proposed_value_inr or 0), step=5000.0)
        conf = st.number_input("Confirmed value (Rs, only when partner_confirmed; 0 = use proposed)", min_value=0.0, value=float(cur.confirmed_value_inr or 0), step=5000.0)
        if st.form_submit_button("Save opportunity"):
            if stage == "partner_confirmed" and (conf or prop) <= 0:
                st.error("A signed (partner_confirmed) deal needs a confirmed or proposed value above Rs 0.")
            else:
                try:
                    db.update_opportunity(oid, stage, prop, conf)
                    st.success("Saved. Dashboard and chatbot now use the new values."); st.rerun()
                except ValueError as e:
                    st.error(str(e))

with t_pay:
    st.caption("The 2025 dataset has no cash data. Record payments here; signals 4 and 5 and the dashboard cash line update immediately.")
    signed = db.q("select opportunity_id, opportunity_name, confirmed_value_inr from opportunity_latest where signed=1 order by opportunity_id")
    with st.form("new_pay", clear_on_submit=True):
        a, b, c2, d, e = st.columns(5)
        po = a.selectbox("Signed deal", signed.opportunity_id, format_func=lambda x: f"{x} {signed.set_index('opportunity_id').loc[x,'opportunity_name'][:30]}")
        kind = b.selectbox("Kind", ["advance", "balance"])
        amt = c2.number_input("Amount (Rs)", min_value=0.0, step=5000.0)
        when = d.date_input("Received on", dt.date.today())
        stt = e.selectbox("Status", ["received", "never_paid"])
        if st.form_submit_button("Add payment"):
            db.add_payment(po, kind, amt, when, stt); st.success("Recorded"); st.rerun()
    pay = db.q("select * from payments order by payment_id")
    st.dataframe(pay, hide_index=True, width="stretch")
    if not pay.empty:
        dp = st.selectbox("Delete payment", [""] + pay.payment_id.tolist())
        if dp and st.button("Delete payment"):
            db.delete_payment(dp); st.rerun()
