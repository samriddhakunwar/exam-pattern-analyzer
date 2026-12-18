"""Local page for hand-labelling the gold set. Every answer is saved to gold_sheet.csv at once.

    streamlit run app/label_gold.py

It never shows a suggested topic, so the labels stay independent of any model.
"""
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from src import config  # noqa: E402

NONE = "NONE"


def read(path: Path) -> pd.DataFrame:
    """CSV with every value as text."""
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


st.set_page_config(page_title="Label the gold set", layout="wide")
st.title("Label the gold set")
subjects = sorted(p.parent.name for p in config.PROCESSED_DIR.glob("*/gold_sheet.csv"))
if not subjects:
    st.error("No gold_sheet.csv found. Create one with: python -m src.gold --subject <subject>")
    st.stop()
subject = st.selectbox("Subject", subjects)
path = config.processed_dir(subject) / "gold_sheet.csv"
sheet = read(path)
topics = read(config.processed_dir(subject) / "syllabus_topics.csv")
names = dict(zip(topics["topic_id"], topics["topic_id"] + " · " + topics["topic_name"]))
names |= {"": "(not set)", NONE: "NONE: nothing in the syllabus fits"}
label_columns = [c for c in sheet.columns if c.startswith("topic_id")]

done = int((sheet["topic_id"] != "").sum())
st.progress(done / len(sheet), text=f"{done} of {len(sheet)} labelled")
unlabelled = sheet.index[sheet["topic_id"] == ""]
if len(unlabelled) == 0:
    st.success("All questions are labelled and saved.")

key = f"row_{subject}"
if key not in st.session_state:
    st.session_state[key] = int(unlabelled[0]) if len(unlabelled) else 0
row = st.selectbox(
    "Question", sheet.index, key=key,
    format_func=lambda i: f"{sheet.at[i, 'question_id']}  {'✓' if sheet.at[i, 'topic_id'] else ''}")

st.subheader(f"{sheet.at[row, 'question_id']} ({sheet.at[row, 'marks']} marks)")
st.text(sheet.at[row, "text"].replace(" | ", "\n\n"))  # plain text: maths is not markdown


def save(row: int) -> None:
    """Write this question's answer to disk, then move to the next unlabelled question."""
    current = read(path)
    values = [st.session_state[f"{subject}_{c}_{row}"] for c in label_columns]
    chosen = [v for v in values if v]
    if not values[0]:
        st.session_state["message"] = "Not saved: choose a main topic first."
        return
    if len(chosen) != len(set(chosen)) or (NONE in chosen and len(chosen) > 1):
        st.session_state["message"] = "Not saved: topics must differ, and NONE stands alone."
        return
    current.loc[row, label_columns] = values
    current.loc[row, "notes"] = st.session_state[f"{subject}_notes_{row}"]
    current.to_csv(path, index=False, encoding="utf-8-sig")
    st.session_state["message"] = f"Saved {current.at[row, 'question_id']}."
    left = current.index[current["topic_id"] == ""]
    if len(left):
        st.session_state[key] = int(next((i for i in left if i > row), left[0]))


with st.form(f"form_{subject}_{row}"):
    for number, column in enumerate(label_columns, 1):
        options = ["", *topics["topic_id"], NONE] if number == 1 else ["", *topics["topic_id"]]
        st.selectbox("Main topic (most marks)" if number == 1 else f"Topic {number} (optional)",
                     options, index=options.index(sheet.at[row, column]),
                     format_func=names.get, key=f"{subject}_{column}_{row}")
    st.text_input("Notes (optional, e.g. unsure)", sheet.at[row, "notes"],
                  key=f"{subject}_notes_{row}")
    st.form_submit_button("Save and next", on_click=save, args=(row,), type="primary")
if message := st.session_state.pop("message", ""):
    (st.warning if message.startswith("Not") else st.success)(message)

with st.expander("Syllabus topics"):
    st.dataframe(topics[["topic_id", "unit", "topic_name", "description"]], hide_index=True)
