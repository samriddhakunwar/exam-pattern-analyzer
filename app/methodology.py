"""Methodology and limitations."""
import pandas as pd
import streamlit as st

import common
from src import config

st.title("Methodology and limitations")
st.subheader("Data")
st.markdown("""
- **Papers:** 5 Tribhuvan University BCA papers for Numerical Methods (CACS 252), obtained via Uni
  Bytes. Full question text is not published here, only topics and marks.
- **Topics:** 35 methods from the syllabus, fixed before the mapping was measured.
- **Marks:** printed only in paper 2. Elsewhere they are imputed: 5 per Group B question and 10 per
  Group C question. If a question covers two topics, 75% goes to the main one, unless the paper
  prints the split.
""")

st.subheader("Matching questions to topics")
st.write("Keywords are tried first. Questions that match none use a small sentence-embedding model. "
         "Accuracy was measured on 25 labelled questions, and all 50 mappings were then reviewed.")
table = common.read(f"data/processed/{common.SUBJECT}/mapping_accuracy.csv")
table = table[table["gold_set"] == "all labels"]
names = {"keyword": "Keywords", "embedding": "Embeddings",
         "hybrid": "Keywords, then embeddings (used)"}
st.table(pd.DataFrame({
    "Method": table["method"].map(names),
    "Main topic correct": (100 * table["top1_accuracy"]).map("{:.0f}%".format),
    "Main topic in top two": (100 * table["top2_accuracy"]).map("{:.0f}%".format),
}).set_index("Method"))
st.caption("The labels were drafted with an AI assistant and reviewed by the project owner. On the "
           "Dec 2026 paper, the main topic was right for 7 of 10 questions before review.")

st.subheader("Score")
st.write("Each topic gets four values from 0 to 1. The score is their weighted sum. The weights were "
         "set by judgement and were not tuned on results.")
st.table(pd.DataFrame({
    "Part": [common.WHY[f"c_{name}"] for name in config.SCORE_WEIGHTS],
    "Weight": [f"{weight:.2f}" for weight in config.SCORE_WEIGHTS.values()]}).set_index("Part"))

st.subheader("Limitations")
st.markdown("""
- **Very little data.** With 5 past papers and one test paper, small differences mean little.
- **Not a fully blind test.** The project owner had sat the Dec 2026 exam, and an AI assistant that
  had seen the paper helped with the plan, labels and weights.
- **No clear win over a simple rule.** There is no good evidence yet that the score beats counting
  how often topics appear.
- **Unknown years.** Recent papers cannot be given more weight, and trends over time cannot be shown.
- **Unverified papers.** Papers 3–5 are typed copies that may not be real past papers.
- **Examiners choose freely.** A new syllabus or a new examiner can break any pattern.
""")
