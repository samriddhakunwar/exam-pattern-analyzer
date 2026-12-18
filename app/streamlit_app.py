"""Streamlit entry point: page list and sidebar."""
import streamlit as st

st.set_page_config(page_title="Exam Pattern Analyzer", layout="wide")
page = st.navigation([
    st.Page("home.py", title="Home", icon=":material/home:", default=True),
    st.Page("overview.py", title="Overview", icon=":material/dashboard:"),
    st.Page("heatmap.py", title="Topic heatmap", icon=":material/grid_on:"),
    st.Page("predictions.py", title="Predictions", icon=":material/format_list_numbered:"),
    st.Page("accuracy.py", title="Model accuracy", icon=":material/fact_check:"),
    st.Page("upload.py", title="Upload your own (beta)", icon=":material/upload_file:"),
    st.Page("methodology.py", title="Methodology", icon=":material/menu_book:"),
])
st.sidebar.markdown("Made by **Samriddha Kunwar**  \n"
                    "[Code on GitHub](https://github.com/samriddhakunwar/exam-pattern-analyzer)")
page.run()
