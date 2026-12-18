"""Mapping rules on made-up topics and questions (no model download needed)."""
import pandas as pd

from src import config, mapping

TOPICS = pd.DataFrame({"topic_id": ["A", "B", "C"],
                       "keywords": ["bisection", "newton-raphson; n-r method", "simpson's 3/8"]})


def test_keywords_ignore_case_hyphens_and_brackets():
    rank = lambda text: [t for t, _ in mapping.keyword_rank(text, TOPICS)]  # noqa: E731
    assert rank("Use the Newton - Raphson method") == ["B"]
    assert rank("Derive Simpson’s (3/8) formula") == ["C"]
    assert rank("Something else") == []


def test_last_mentioned_topic_wins_a_tie():
    topics = TOPICS.assign(keywords=["bisection", "euler", "x"])
    assert [t for t, _ in mapping.keyword_rank("Define Euler. Solve by bisection", topics)] == ["A", "B"]


def test_second_topic_needs_a_close_score():
    assert mapping.choose([("A", 2), ("B", 1)], "keyword") == ["A", "B"]
    assert mapping.choose([("A", 3), ("B", 1)], "keyword") == ["A"]
    assert mapping.choose([("A", 0.5), ("B", 0.3)], "embedding") == ["A"]


def test_evaluate_counts():
    mapped = pd.DataFrame({"question_id": ["q1", "q2"], "method": ["keyword", "embedding"],
                           "keyword": [[("A", 1.0), ("B", 1.0)], []],
                           "embedding": [[("B", .9), ("A", .1)], [("C", .9), ("A", .1)]],
                           "hybrid": [[("A", 1.0), ("B", 1.0)], [("C", .9), ("A", .1)]]})
    gold = pd.DataFrame({"question_id": ["q1", "q2"], "topic_id": ["B", "C"],
                         "topic_id_2": ["", ""], "notes": ["low-confidence", ""]})
    result = mapping.evaluate(mapped, gold).set_index(["gold_set", "method"])
    assert result.loc[("all labels", "hybrid"), ["top1_correct", "top2_correct"]].tolist() == [1, 2]
    assert result.loc[("all labels", "keyword"), "top2_correct"] == 1
    assert result.loc[("without low-confidence labels", "hybrid"), "questions"] == 1


def test_reviewed_numerical_methods_mapping():
    folder = config.processed_dir("numerical_methods")
    mapped = pd.read_csv(folder / "question_topics.csv", dtype=str)
    topics = pd.read_csv(folder / "syllabus_topics.csv", dtype=str)
    assert mapped["question_id"].nunique() == 50
    assert mapped["topic_id"].isin(topics["topic_id"]).all()
    assert (mapped["verified"] == "y").all()
    assert not mapped.duplicated(["question_id", "topic_id"]).any()
    assert mapped.groupby("question_id").size().max() <= 2
