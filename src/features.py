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


def run(subject: str) -> None:
    """Run this pipeline step for one subject."""
    raise NotImplementedError("features: built in Phase NM-3")
