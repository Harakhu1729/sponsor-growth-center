import streamlit as st
import db, llm, ui

st.set_page_config(page_title="AI Analyst", layout="wide")
ui.sidebar()
st.title("AI analyst")
st.caption(f"Provider: {llm.provider() or 'none configured'} ({llm.LLM_VERSION}). Answers come from tool calls on the live database, so your edits change the answers. Tasks are created only after you press Confirm.")
if not llm.provider():
    st.warning(llm.NO_KEY)

ss = st.session_state
ss.setdefault("chat", [])
ss.setdefault("pending", [])
examples = ["Which channel converts best and which is worst?", "Are we on track for the floor and stretch targets?", "Compare Food and beverage vs Mobility.",
            "How much cash have we collected?", "What should we scale, change or stop?"]
cols = st.columns(len(examples))
clicked = None
for c, e in zip(cols, examples):
    if c.button(e, width="stretch"):
        clicked = e
for m in ss.chat:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        for t in m.get("trace", []):
            with st.expander(f"Tool: {t['tool']}"):
                st.json({"args": t["args"], "result": t["result"]}, expanded=False)
prompt = st.chat_input("Ask about the funnel, campaigns, deals...") or clicked
CAP = int(db._secret("CHAT_TURN_CAP") or 40)
if prompt and sum(1 for m in ss.chat if m["role"] == "user") >= CAP:
    st.warning(f"Chat limit reached for this session ({CAP} questions). Reload the page to start a new session.")
    prompt = None
if prompt:
    ss.chat.append({"role": "user", "content": prompt})
    with st.spinner("Querying the data..."):
        ans, trace, props = llm.ask([{"role": m["role"], "content": m["content"]} for m in ss.chat])
    ss.chat.append({"role": "assistant", "content": ans, "trace": trace})
    ss.pending += props
    st.rerun()
if ss.pending:
    st.subheader("Proposed tasks (not created yet)")
    for i, p in enumerate(list(ss.pending)):
        st.info(f"**{p.get('title')}** | owner: {p.get('owner_name','-')} | due: {p.get('due_date','-')} | {p.get('brand_name','')} {p.get('opportunity_id','')}")
        a, b = st.columns(2)
        if a.button("Confirm and create", key=f"ok{i}"):
            tid = db.add_task(p.get("title"), p.get("owner_name", ""), p.get("due_date", ""), "todo", "", p.get("opportunity_id", ""), p.get("brand_name", ""), "chatbot", p.get("notes", ""))
            ss.pending.pop(i); st.success(f"Created {tid}"); st.rerun()
        if b.button("Discard", key=f"no{i}"):
            ss.pending.pop(i); st.rerun()
