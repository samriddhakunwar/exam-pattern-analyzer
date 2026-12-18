"""Home: the problem, how it works and what the tool does not do."""
import streamlit as st

from common import SUBJECT_NAME

st.title("Exam Pattern Analyzer")
st.markdown("Past papers show which topics carry the most marks, but counting them by hand is slow. "
            "This tool maps past questions to syllabus topics, shows the patterns, and ranks the "
            "topics to study first.")
st.caption(f"Demo subject: {SUBJECT_NAME}, Tribhuvan University BCA, 5 past papers.")

STEPS = [("1. Read", "Questions, marks and syllabus topics are taken from PDFs."),
         ("2. Match", "Each question is matched to one or two topics, then reviewed."),
         ("3. Score", "Topics are ranked by a simple weighted sum that you can see in full."),
         ("4. Test", "Predictions were frozen, then compared with the real Dec 2026 paper.")]
for column, (title, text) in zip(st.columns(4), STEPS):
    with column.container(border=True, height="stretch"):
        st.markdown(f"**{title}**")
        st.write(text)

st.warning("**This is a study-planning tool. It does not predict exact questions.** In the one real "
           "test so far, 6 of 10 predicted topics were asked. That was not a fully blind test, and "
           "there is no good evidence yet that the model beats simply counting past topics.")
