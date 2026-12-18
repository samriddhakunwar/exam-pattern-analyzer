"""Per-topic features, computed from training papers only (no leakage)."""
import pandas as pd

from src import config


def topic_marks(questions: pd.DataFrame, mapping: pd.DataFrame, subject: str,
                split: str = "main") -> pd.DataFrame:
    """One row per question and topic, with that topic's share of the question's marks.

    split "main": printed marks where known, otherwise 75/25. "robustness": always 50/50.
    """
    whole = questions.loc[questions["parent_id"] == "",
                          ["question_id", "paper", "group", "question_type", "marks"]]
    rows = mapping[["question_id", "topic_id", "rank"]].merge(
        whole, on="question_id", validate="many_to_one")
    rows["rank"] = rows["rank"].astype(int)
    rows["marks"] = rows["marks"].astype(float)
    topics = rows.groupby("question_id")["topic_id"].transform("size")
    share = rows["rank"].map(dict(enumerate(config.TOPIC_MARK_SPLITS[split], 1)))
    rows["topic_marks"] = rows["marks"] * share.where(topics > 1, 1.0)
    if split == "main":
        printed = config.PRINTED_TOPIC_MARKS.get(subject, {})
        for i, row in rows[rows["question_id"].isin(printed)].iterrows():
            rows.loc[i, "topic_marks"] = printed[row["question_id"]][row["rank"] - 1]
    return rows


def topic_features(train: pd.DataFrame, topics: pd.DataFrame) -> pd.DataFrame:
    """Features of every active topic, each on a 0-1 scale. `train` comes from topic_marks().

    frequency: share of training papers with the topic. avg_marks: marks per paper when asked.
    group_c_share: share of the topic's questions in Group C. syllabus_weight: teaching hours.
    No recency features: the order of the papers is unknown.
    """
    table = topics.loc[topics["active"] == "y", ["topic_id", "topic_name", "unit"]].copy()
    table["hours"] = topics["teaching_hours"].astype(float)
    table = table.set_index("topic_id")
    by_topic = train.groupby("topic_id")
    table["papers_asked"] = by_topic["paper"].nunique()
    table["questions"] = by_topic.size()
    table["group_c_questions"] = train[train["group"] == "C"].groupby("topic_id").size()
    table["marks"] = by_topic["topic_marks"].sum()
    table = table.fillna(0)
    asked = table["papers_asked"].clip(lower=1)
    table["frequency"] = table["papers_asked"] / train["paper"].nunique()
    table["avg_marks"] = table["marks"] / asked
    table["avg_marks"] /= table["avg_marks"].max()
    table["group_c_share"] = table["group_c_questions"] / table["questions"].clip(lower=1)
    table["syllabus_weight"] = table["hours"] / table["hours"].max()
    return table


def load(subject: str, split: str = "main") -> tuple[pd.DataFrame, pd.DataFrame]:
    """(question-topic marks, syllabus topics) of a subject's past papers."""
    folder = config.processed_dir(subject)
    questions, mapping, topics = (
        pd.read_csv(folder / f"{name}.csv", dtype=str, keep_default_na=False)
        for name in ("questions", "question_topics", "syllabus_topics"))
    return topic_marks(questions, mapping, subject, split), topics


def run(subject: str) -> None:
    """Write the features of all past papers to topic_features.csv."""
    out = config.processed_dir(subject) / "topic_features.csv"
    topic_features(*load(subject)).round(4).to_csv(out, lineterminator="\n")
    print(f"wrote {out.name}")
