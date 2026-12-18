"""Streamlit entry point. The other pages are built in Phase 5."""
import streamlit as st


def home() -> None:
    """Short introduction until the Phase 5 pages exist."""
    st.title("Exam Pattern Analyzer")
    st.write("Finds patterns in past exam papers and ranks the topics likely to come up. "
             "It is a study-planning tool and does not predict exact questions.")
    st.info("More pages are under construction. The accuracy page shows how the Numerical Methods "
            "predictions compared with the real Dec 2026 paper.")


st.set_page_config(page_title="Exam Pattern Analyzer", layout="wide")
st.navigation([st.Page(home, title="Home"),
               st.Page("accuracy.py", title="Accuracy (Dec 2026 holdout)")]).run()
