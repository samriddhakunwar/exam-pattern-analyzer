"""Topic heatmap of the demo subject."""
import streamlit as st

import common

st.title("Topic heatmap")
st.caption(f"{common.SUBJECT_NAME}. The exam years are unknown, so papers are numbered, not dated. "
           "When a question covers two topics, its marks are shared between them.")
common.topic_heatmap(*common.demo(), key="demo")
