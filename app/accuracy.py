"""Accuracy page: the frozen predictions against the real Dec 2026 paper.

Reads the saved results in reports/holdout/ and never rescores anything.
"""
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

FOLDER = Path(__file__).resolve().parent.parent / "reports" / "holdout"
REPORT = ("https://github.com/samriddhakunwar/exam-pattern-analyzer/blob/main/reports/"
          "holdout_report_dec_2026.md")
NAMES = {"model": "Model", "frequency": "Frequency only", "syllabus hours": "Syllabus hours only",
         "random": "Random"}
COUNTS = {"slots_asked": "Predicted topics asked (of 10)",
          "slots_asked_b": "– from Group B slots (of 7)",
          "slots_asked_c": "– from Group C slots (of 3)",
          "method_match": "Exact method matches (of 10)",
          "type_match": "Question type also matched (of 10)",
          "group_match": "Asked in the predicted group (of 10)",
          "group_match_c": "Predicted and asked as a 10-mark question (of 3)",
          "unit_mae": "Error in marks share per unit (points, lower is better)"}
SHARES = {f"{kind}@{k}": f"{label} in the top {k}" for kind, label in
          (("hit", "Asked topics"), ("coverage", "Marks on topics")) for k in (5, 10, 15)}


@st.cache_data
def load(name: str) -> pd.DataFrame:
    """One saved results table."""
    return pd.read_csv(FOLDER / f"{name}.csv", keep_default_na=False)


metrics = load("metrics")
main = metrics[metrics["run"] == "main 75/25"].set_index("method").loc[list(NAMES)]

st.title("Accuracy: Numerical Methods, Dec 2026")
st.markdown(
    f"**The predicted paper got {main.at['model', 'slots_asked']:.0f} of its 10 topics right.** "
    f"Random picking averages {main.at['random', 'slots_asked']:.1f}, and counting how often topics "
    f"appeared in past papers averages {main.at['frequency', 'slots_asked']:.1f}.")
st.warning("**This is one paper and not a fully blind test.** There is no good evidence yet that the "
           "model beats simple frequency. The predictions were frozen before scoring, but the "
           "project owner had sat this exam, and an AI assistant that had seen the paper helped "
           f"with the plan, labels and weights. [Full report and disclosure]({REPORT})")

bars = main["slots_asked"].rename(index=NAMES).rename_axis("method").reset_index()
base = alt.Chart(bars, title="Predicted topics that were asked (of 10)").encode(
    y=alt.Y("method", sort=None, title=None, axis=alt.Axis(labelLimit=200, ticks=False)),
    x=alt.X("slots_asked", title=None, scale=alt.Scale(domain=[0, 10]),
            axis=alt.Axis(values=[0, 2, 4, 6, 8, 10], format="d")),
    tooltip=[alt.Tooltip("method", title="Method"),
             alt.Tooltip("slots_asked", title="Topics asked", format=".1f")])
st.altair_chart(base.mark_bar(size=22, cornerRadiusEnd=4).encode(
    color=alt.condition("datum.method == 'Model'", alt.value("#2a78d6"), alt.value("#a9a9a9")))
    + base.mark_text(align="left", dx=6, fontSize=13, color="#808080").encode(text=alt.Text("slots_asked", format=".1f")),
    height=220)

st.subheader("All measures")
shares = (100 * main[list(SHARES)].astype(float)).round().astype(int).astype(str) + "%"
counts = main[list(COUNTS)].astype(float).map("{:.1f}".format)
table = pd.concat([shares.rename(columns=SHARES), counts.rename(columns=COUNTS)], axis=1).T
st.table(table.rename(columns=NAMES).rename_axis("Measure"))
st.caption("Baselines are averages over 1000 random orders of tied topics. Marks are imputed: 5 per "
           "Group B question and 10 per Group C question.")

st.subheader("Does it depend on our choices?")
st.write("Yes, partly. With other ways of sharing marks between two topics, the lead over "
         "frequency shrinks or disappears.")
rows = []
for run, label in (("main 75/25", "Main rule (75/25)"), ("50/50", "50/50 marks"),
                   ("Q11 order swapped", "Question 11 topics swapped")):
    part = metrics[metrics["run"] == run].set_index("method")
    row = {"Rule": label}
    for method in ("model", "frequency"):
        row[f"{NAMES[method]}: topics asked"] = f"{part.at[method, 'slots_asked']:.1f}"
        row[f"{NAMES[method]}: marks in top 10"] = f"{100 * part.at[method, 'coverage@10']:.0f}%"
    rows.append(row)
st.table(pd.DataFrame(rows).set_index("Rule"))

st.subheader("Question by question")
questions = load("questions")
st.dataframe(pd.DataFrame({
    "Question": questions["question_id"].str.removeprefix("P2026-"),
    "Group": questions["asked_group"], "Topic": questions["topic_name"],
    "Marks": questions["topic_marks"], "Model rank (of 35)": questions["predicted_rank"],
    "Predicted slot": questions["predicted_slot"].replace("", "not predicted")}),
    hide_index=True, height="content")

slots = load("slots")
missed = slots.loc[slots["asked_in"] == "", "method"]
st.write("**Predicted but not asked:** " + ", ".join(missed) + ".")

st.subheader("Marks per unit")
units = load("units").rename(columns={
    "unit": "Unit", "predicted": "Predicted %", "actual": "Actual %",
    "syllabus_hours": "Teaching hours %", "error": "Error (points)"})
st.dataframe(units.round(1), hide_index=True)
st.caption("Teaching hours alone matched the real split between units far better than the model did.")
