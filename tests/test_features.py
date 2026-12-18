"""Marks sharing between a question's topics."""
import pandas as pd
import pytest

from src import config, features

QUESTIONS = pd.DataFrame(
    [("P2-Q9", "", "10"), ("P3-Q1", "", "10"), ("P3-Q1a", "P3-Q1", ""), ("P3-Q2", "", "5")],
    columns=["question_id", "parent_id", "marks"]).assign(paper="x", group="C", question_type="t")
MAPPING = pd.DataFrame([("P2-Q9", "A", "1"), ("P2-Q9", "B", "2"), ("P3-Q1", "A", "1"),
                        ("P3-Q1", "B", "2"), ("P3-Q2", "C", "1")],
                       columns=["question_id", "topic_id", "rank"])


@pytest.mark.parametrize("split, expected", [("main", [8, 2, 7.5, 2.5, 5]),
                                             ("robustness", [5, 5, 5, 5, 5])])
def test_marks_are_shared(split, expected):
    rows = features.topic_marks(QUESTIONS, MAPPING, "numerical_methods", split)
    assert rows["topic_marks"].tolist() == expected
    assert rows["topic_marks"].sum() == 25  # sharing never adds or loses marks


def test_fixed_rules_are_consistent():
    assert sum(config.SCORE_WEIGHTS.values()) == pytest.approx(1)
    assert all(sum(s) == 1 for s in config.TOPIC_MARK_SPLITS.values())
    mapped = pd.read_csv(config.processed_dir("numerical_methods") / "question_topics.csv", dtype=str)
    two = mapped.groupby("question_id").size().loc[lambda n: n == 2].index
    printed = config.PRINTED_TOPIC_MARKS["numerical_methods"]
    assert set(printed) == {q for q in two if q.startswith("P2")}
