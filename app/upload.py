"""Upload your own (beta): PDFs -> parsed questions -> reviewed topics -> the same dashboards."""
import pandas as pd
import streamlit as st

import common
from src import features, scoring, upload

st.title("Upload your own papers (beta)")
st.markdown("Works with **Tribhuvan University style papers**: a syllabus with a *Course Contents* "
            "section and lines like *Unit 1 Introduction 5 Hrs.*, and papers with *Group B* and "
            "*Group C* headings. Scanned PDFs without selectable text are not supported.")
st.caption("Files are processed in memory for this session and are not saved. Group A is ignored.")

with st.form("files"):
    files = st.file_uploader("Syllabus and past papers (PDF)", type="pdf", accept_multiple_files=True)
    commas = st.radio("How does the syllabus separate topics?",
                      ["Semicolons", "Commas or semicolons"], horizontal=True) != "Semicolons"
    left, right = st.columns(2)
    group_b = left.number_input("Marks per Group B question, if not printed", 1, 50, 5)
    group_c = right.number_input("Marks per Group C question, if not printed", 1, 50, 10)
    start = st.form_submit_button("Read the files", type="primary")

if start:
    st.session_state.pop("upload", None)
    texts = {}
    for number, file in enumerate(files, 1):
        try:
            text, scanned = upload.read_pdf(file.getvalue())
        except ValueError as err:
            st.error(f"{file.name}: {err}.")
            continue
        if scanned:
            st.warning(f"{file.name}: {scanned} page(s) have almost no text and may be scans. "
                       "Any questions on them are missing.")
        texts[f"{number}. {file.name}"] = text
    if not files:
        st.error("Choose at least one PDF first.")
    elif texts:
        try:
            with st.spinner("Finding questions and matching topics…"):
                topics = upload.find_topics(list(texts.values()), ";," if commas else ";")
                questions = upload.find_questions(texts, str(group_b), str(group_c))
                sheet = upload.suggest_topics(questions, topics)
            # A new key each time, so edits to an earlier upload are not applied to this one.
            run = st.session_state["upload_run"] = st.session_state.get("upload_run", 0) + 1
            st.session_state["upload"] = {"topics": topics, "sheet": sheet, "run": run}
        except ValueError as err:
            st.error(str(err))

if "upload" not in st.session_state:
    st.stop()

state = st.session_state["upload"]
topics, sheet = state["topics"], state["sheet"]
names = dict(zip(topics["topic_id"], topics["topic_id"] + " · " + topics["topic_name"]))
ids = {name: topic for topic, name in names.items()}
st.subheader("Check the questions")
st.write(f"Found **{len(sheet)} questions** in **{sheet['paper'].nunique()} paper(s)** and "
         f"**{len(topics)} topics**. The least certain matches come first. Correct any wrong topic "
         "or marks, and the results below update.")
shown = sheet.assign(topic=sheet["topic"].map(names), second_topic=sheet["second_topic"].map(names))
edited = st.data_editor(
    shown[["question_id", "text", "topic", "second_topic", "marks", "confidence"]],
    hide_index=True, key=f"review_{state['run']}", disabled=["question_id", "text", "confidence"],
    column_config={
        "question_id": "Question", "text": st.column_config.TextColumn("Text", width=260),
        "topic": st.column_config.SelectboxColumn("Main topic", options=list(ids), width=170),
        "second_topic": st.column_config.SelectboxColumn("Second topic", options=list(ids),
                                                         width=170),
        "marks": st.column_config.NumberColumn("Marks", min_value=0.5, max_value=100.0),
        "confidence": "Confidence"})
reviewed = sheet.assign(topic=edited["topic"].map(ids).fillna(""),
                        second_topic=edited["second_topic"].map(ids).fillna(""),
                        marks=pd.to_numeric(edited["marks"]))
if problems := upload.check_review(reviewed):
    st.warning("Fix these to see the results:\n" + "\n".join(f"- {p}" for p in problems))
    st.stop()

marks = features.topic_marks(reviewed.assign(parent_id=""), upload.to_mapping(reviewed), "upload")
ranked = scoring.rank_topics(features.topic_features(marks, topics)).reset_index()
papers = marks["paper"].nunique()
st.subheader("Results")
st.warning(f"This ranking uses {papers} paper(s) and **has not been tested for your subject**. The "
           "weights are the same as in the demo. Use it to plan study time, not to skip topics.")
overview, heatmap, ranking = st.tabs(["Overview", "Topic heatmap", "Ranked topics"])
with overview:
    common.overview(marks, topics)
with heatmap:
    common.topic_heatmap(marks, topics, key="upload")
with ranking:
    common.ranking(ranked, papers, "upload", "ranked_topics.csv")
