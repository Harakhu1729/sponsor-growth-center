import streamlit as st
import db, llm

def sidebar():
    with st.sidebar:
        st.caption(f"DB: {db.backend()} | LLM: {llm.provider() or 'none'}")
        st.caption("Data is FICTIONAL (CampusFest 2025). Tags: [S] source data, [SRC] external source, [A] assumption.")
        with st.expander("Reset to original data"):
            st.warning("Deletes all edits, tasks and new campaigns.")
            if st.button("Confirm reset", key="reset_btn"):
                db.reset_to_original()
                st.session_state.clear()
                st.rerun()

def inr(v):
    if v is None: return "no data"
    return f"Rs {v/100000:.2f}L" if abs(v) >= 100000 else f"Rs {v:,.0f}"

def pct(v):
    return "no data" if v is None else f"{v*100:.1f}%"
