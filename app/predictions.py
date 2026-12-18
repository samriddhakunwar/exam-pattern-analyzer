"""The frozen Dec 2026 predictions. Read from file, never recalculated."""
import streamlit as st

import common

st.title("Predictions for Dec 2026")
st.info("These predictions were frozen before they were compared with the real paper. The Model "
        "accuracy page shows how they did.")
topics, paper = st.tabs(["Ranked topics", "Predicted paper"])
with topics:
    common.ranking(common.read("predictions/predictions_dec_2026.csv"), 5, "demo",
                   "predictions_dec_2026.csv")
with paper:
    text = (common.ROOT / "predictions" / "predicted_paper_dec_2026.md").read_text(encoding="utf-8")
    st.markdown(text.split("\n", 1)[1])  # without its heading: the page has a title
