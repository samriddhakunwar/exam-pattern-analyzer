"""Overview of the demo subject."""
import streamlit as st

import common

st.title("Overview")
st.caption(f"{common.SUBJECT_NAME}. The exam years are unknown, so the paper order has no meaning. "
           "Marks are printed only in paper 2 and imputed elsewhere. Papers 3–5 are unverified typed "
           "copies. Group A is not available.")
common.overview(*common.demo())
