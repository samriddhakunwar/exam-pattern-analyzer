"""Model accuracy: the Dec 2026 holdout test, then the check on past papers.

Reads saved results only and never rescores anything.
"""
from pathlib import Path

import pandas as pd
import streamlit as st

import common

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

st.title("Model accuracy")
st.header("Test on the real Dec 2026 paper")
st.markdown(
    f"**The predicted paper got {main.at['model', 'slots_asked']:.0f} of its 10 topics right.** "
    f"Random picking averages {main.at['random', 'slots_asked']:.1f}, and counting how often topics "
    f"appeared in past papers averages {main.at['frequency', 'slots_asked']:.1f}.")
st.warning("**This is one paper and not a fully blind test.** There is no good evidence yet that the "
           "model beats simple frequency. The predictions were frozen before scoring, but the "
           "project owner had sat this exam, and an AI assistant that had seen the paper helped "
           f"with the plan, labels and weights. [Full report and disclosure]({REPORT})")

common.bars(main["slots_asked"].rename(index=NAMES).rename_axis("name").reset_index(name="value"),
            "Predicted topics that were asked (of 10)", 10, highlight="Model")

with st.expander("What do the measures mean?"):
    st.markdown("""
- **Asked topics in the top 10:** of all topics in the real paper, the share ranked 1–10.
- **Marks on topics in the top 10:** the share of the paper's marks on those topics.
- **Predicted topics asked:** how many of the 10 topics in the predicted paper appeared.
- **Exact method matches:** the same, but the topic must be a question's main topic.
- **Frequency only** ranks topics by how many past papers had them, **Syllabus hours only** by
  teaching hours, and **Random** shuffles them. A useful model should beat all three.
""")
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

st.header("Check on past papers")
st.write("Each of the 5 past papers was predicted from the other 4. These are the averages.")
past = common.read(f"data/processed/{common.SUBJECT}/leave_one_out.csv")
past = past[past["split"] == "main"].groupby("method")[["hit@10", "coverage@10", "slots_asked"]].mean()
past = past.loc[list(NAMES)].rename(index=NAMES).rename_axis("Method")
st.table(pd.DataFrame({
    "Asked topics in the top 10": (100 * past["hit@10"]).map("{:.0f}%".format),
    "Marks on topics in the top 10": (100 * past["coverage@10"]).map("{:.0f}%".format),
    "Predicted topics asked (of 10)": past["slots_asked"].map("{:.1f}".format)}))
st.write("The model beats random, but is not clearly better than frequency. The exam years are "
         "unknown, so later papers may be used to predict earlier ones. This shows how stable topics "
         "are, not how well the model forecasts.")
