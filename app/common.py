"""Data loading and the dashboards shared by the demo pages and the upload page."""
import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src import config  # noqa: E402

SUBJECT = "numerical_methods"  # ponytail: one finished subject; add a selector with the second
SUBJECT_NAME = "Numerical Methods (CACS 252)"
BLUE, GREY, TEXT = "#2a78d6", "#a9a9a9", "#808080"  # TEXT is readable on light and dark
WHY = {"c_frequency": "Share of papers with the topic", "c_syllabus_weight": "Teaching hours",
       "c_avg_marks": "Average marks when asked", "c_group_c_share": "Share of questions in Group C"}


@st.cache_data
def read(path: str) -> pd.DataFrame:
    """A CSV from the repository, with empty text kept as ''."""
    return pd.read_csv(ROOT / path, keep_default_na=False)


def demo() -> tuple[pd.DataFrame, pd.DataFrame]:
    """(marks per question and topic, syllabus topics) of the demo subject."""
    folder = f"data/processed/{SUBJECT}"
    return read(f"{folder}/question_marks.csv"), read(f"{folder}/syllabus_topics.csv")


def bars(data: pd.DataFrame, title: str, top: float, number: str = ".1f",
         highlight: str = "") -> None:
    """Horizontal bars from columns `name` and `value`, in row order. `top` ends the axis."""
    base = alt.Chart(data, title=title).encode(
        y=alt.Y("name:N", sort=None, title=None, axis=alt.Axis(labelLimit=320, ticks=False)),
        x=alt.X("value:Q", title=None, scale=alt.Scale(domain=[0, top]), axis=alt.Axis(tickCount=5)),
        tooltip=[alt.Tooltip("name:N", title="Name"),
                 alt.Tooltip("value:Q", title="Value", format=number)])
    color = alt.condition(alt.datum.name == highlight, alt.value(BLUE), alt.value(GREY)) \
        if highlight else alt.value(BLUE)
    st.altair_chart(base.mark_bar(size=20, cornerRadiusEnd=4).encode(color=color)
                    + base.mark_text(align="left", dx=6, fontSize=13, color=TEXT).encode(
                        text=alt.Text("value:Q", format=number)), height=34 * len(data) + 70)


def heat(data: pd.DataFrame, rows: list[str], title: str) -> None:
    """Marks by `row` and `paper`. Every name in `rows` is shown, even without marks."""
    papers = [f"Paper {p}" for p in sorted(data["paper"].astype(int).unique())]
    table = data.groupby(["row", "paper"], as_index=False)["topic_marks"].sum()
    table["paper"] = "Paper " + table["paper"].astype(str)
    base = alt.Chart(table, title=title).encode(
        x=alt.X("paper:N", title=None, scale=alt.Scale(domain=papers),
                axis=alt.Axis(orient="top", labelAngle=0, ticks=False, labelFlush=False)),
        y=alt.Y("row:N", title=None, scale=alt.Scale(domain=rows),
                axis=alt.Axis(labelLimit=340, ticks=False, labelFlush=False)),
        tooltip=[alt.Tooltip("row:N", title="Name"), alt.Tooltip("paper:N", title="Paper"),
                 alt.Tooltip("topic_marks:Q", title="Marks")])
    middle = float(table["topic_marks"].max()) / 2
    st.altair_chart(
        base.mark_rect(stroke=TEXT, strokeWidth=0.3).encode(color=alt.Color(
            "topic_marks:Q", legend=None,
            scale=alt.Scale(range=["#cfe2f8", "#0d3b78"], domainMin=0)))
        + base.mark_text(fontSize=12).encode(
            text=alt.Text("topic_marks:Q", format=".4~g"),
            color=alt.condition(alt.datum.topic_marks > middle, alt.value("white"),
                                alt.value("#111111"))),
        height=26 * len(rows) + 100)


def overview(marks: pd.DataFrame, topics: pd.DataFrame) -> None:
    """Key numbers, marks by unit in each paper, marks against teaching hours, question types."""
    topics = topics[topics["active"] == "y"]
    asked = topics["topic_id"].isin(marks["topic_id"])
    numbers = {"Papers": marks["paper"].nunique(), "Questions": marks["question_id"].nunique(),
               "Topics asked": f"{asked.sum()} of {len(topics)}", "Never asked": int((~asked).sum())}
    for column, (label, value) in zip(st.columns(4), numbers.items()):
        column.metric(label, value, border=True)

    data = marks.assign(row=marks["topic_id"].map(topics.set_index("topic_id")["unit"]))
    units = list(dict.fromkeys(topics["unit"]))
    heat(data, units, "Marks per unit in each paper")

    st.subheader("Do marks follow teaching hours?")
    share = pd.DataFrame({
        "Share of marks": data.groupby("row")["topic_marks"].sum(),
        "Share of teaching hours": topics["teaching_hours"].astype(float).groupby(topics["unit"]).sum(),
    }).reindex(units).fillna(0)
    share = 100 * share / share.sum()
    share["Difference (points)"] = share["Share of marks"] - share["Share of teaching hours"]
    st.dataframe(share.rename_axis("Unit"), column_config={
        c: st.column_config.NumberColumn(format="%+.1f" if "points" in c else "%.1f%%")
        for c in share})

    left, right = st.columns(2)
    kinds = marks.drop_duplicates("question_id")["question_type"].str.split("-").str[0].value_counts()
    with left:
        bars(kinds.rename_axis("name").reset_index(name="value"), "Questions by type",
             float(kinds.max()) * 1.15, "d")
    with right:
        st.markdown("**Syllabus topics never asked in these papers**")
        st.markdown("\n".join(f"- {name}" for name in topics.loc[~asked, "topic_name"])
                    or "Every topic has been asked.")


def topic_heatmap(marks: pd.DataFrame, topics: pd.DataFrame, key: str) -> None:
    """Topic by paper heatmap with unit and question type filters."""
    topics = topics[topics["active"] == "y"]
    topics = topics.assign(row=topics["topic_id"] + "  " + topics["topic_name"])
    kind = marks["question_type"].str.split("-").str[0]
    left, right = st.columns(2)
    units = left.multiselect("Units", list(dict.fromkeys(topics["unit"])), key=f"{key}_units",
                             placeholder="All units")
    kinds = right.multiselect("Question types", sorted(kind.unique()), key=f"{key}_kinds",
                              placeholder="All types")
    hide = st.toggle("Hide topics with no marks", key=f"{key}_hide")
    if units:
        topics = topics[topics["unit"].isin(units)]
    data = marks[kind.isin(kinds)] if kinds else marks
    data = data.merge(topics[["topic_id", "row"]], on="topic_id")
    if data.empty:
        st.info("No questions match these filters.")
        return
    if hide:
        topics = topics[topics["topic_id"].isin(data["topic_id"])]
    heat(data, topics["row"].tolist(), "Marks per topic in each paper (blank = none)")


def ranking(ranked: pd.DataFrame, papers: int, key: str, file_name: str) -> None:
    """Ranked topics with a slider, a download and the reasons behind one topic's score."""
    count = len(ranked)
    top = ranked.head(st.slider("Number of topics", 1, count, min(10, count), key=f"{key}_k")
                      if count > 1 else 1)
    st.dataframe(
        top[["rank", "topic_name", "unit", "score", "papers_asked", "confidence"]],
        hide_index=True, column_config={
            "rank": "Rank", "topic_name": "Topic",
            "unit": st.column_config.TextColumn("Unit", width=150),
            "score": st.column_config.ProgressColumn("Score", format="%.2f", min_value=0,
                                                     max_value=1),
            "papers_asked": st.column_config.NumberColumn(f"Papers (of {papers})", format="%d"),
            "confidence": st.column_config.TextColumn(
                "Confidence", help="High: asked in 3 or more papers. Medium: 2. Low: 0 or 1.")})
    st.download_button("Download as CSV", top.to_csv(index=False).encode("utf-8-sig"), file_name,
                       "text/csv", key=f"{key}_download")
    st.caption("The score only ranks topics. It is not the probability that a topic is asked.")

    st.subheader("Why this rank?")
    names = dict(zip(top["topic_id"], top["rank"].astype(str) + ". " + top["topic_name"]))
    chosen = st.selectbox("Topic", list(names), format_func=names.get, key=f"{key}_topic")
    row = top.set_index("topic_id").loc[chosen]
    weight = {part: config.SCORE_WEIGHTS[part.removeprefix("c_")] for part in WHY}
    bars(pd.DataFrame({"name": [f"{label} (up to {weight[c]:.2f})" for c, label in WHY.items()],
                       "value": [float(row[c]) for c in WHY]}),
         f"Score {row['score']:.2f} = the sum of these four parts", max(weight.values()) * 1.1, ".2f")
