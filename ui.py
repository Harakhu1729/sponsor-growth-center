import streamlit as st
import db, llm

def sidebar():
    fb = db.fallback_info()
    if fb:
        st.warning(f"{db.DB_BANNER} Hint: {fb['hint']}.")
    with st.sidebar:
        st.caption(f"DB: {db.backend()}{' (demo fallback)' if fb else ''} | LLM: {llm.provider() or 'none'}")
        st.caption("Data is FICTIONAL (CampusFest 2025). Tags: [S] sponsor dataset, [SRC] founder survey (n=2, COEP Pune), [A] assumption.")
        with st.expander("Reset to original data"):
            st.warning("Deletes all edits, tasks and new campaigns.")
            need = db._secret("APP_PASSWORD")
            pw_ok = True
            if need:
                pw_ok = st.text_input("Admin password", type="password", key="reset_pw") == str(need)
            if st.button("Confirm reset", key="reset_btn"):
                if not pw_ok:
                    st.error("Wrong or missing admin password.")
                    return
                db.reset_to_original()
                st.session_state.clear()
                st.rerun()

def inr(v):
    if v is None: return "no data"
    return f"Rs {v/100000:.2f}L" if abs(v) >= 100000 else f"Rs {v:,.0f}"

def pct(v):
    return "no data" if v is None else f"{v*100:.1f}%"
