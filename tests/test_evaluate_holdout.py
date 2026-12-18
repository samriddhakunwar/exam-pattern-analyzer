"""Holdout tables on made-up data (never the real paper)."""
import pandas as pd

from src import evaluate_holdout as eh

TEST = pd.DataFrame({"question_id": ["Q2", "Q9", "Q9"], "group": ["B", "C", "C"],
                     "question_type": ["theory-short", "numerical-long", "numerical-long"],
                     "topic_id": ["A", "B", "C"], "rank": [1, 1, 2], "topic_marks": [5, 7.5, 2.5]})
RANKED = pd.DataFrame({"rank": [1, 2, 3, 4], "topic_id": list("ABCD"), "topic_name": list("abcd"),
                       "unit": ["1", "1", "2", "2"]})
PAPER = pd.DataFrame({"q_number": [2, 3, 9], "group": ["B", "B", "C"], "topic_id": ["A", "B", "D"],
                      "method": ["a", "b", "d"], "question_type": ["numerical", "numerical", "theory"],
                      "marks": [5, 5, 10]})


def test_question_table():
    table = eh.question_table(TEST, RANKED, PAPER)
    assert table["predicted_rank"].tolist() == [1, 2, 3]
    assert table["predicted_slot"].tolist() == ["Q2", "Q3", ""]


def test_slot_table():
    table = eh.slot_table(TEST, PAPER).set_index("slot")
    assert table["asked_in"].tolist() == ["Q2", "Q9", ""]
    assert table["type_match"].tolist() == [False, True, False]
    assert table["group_match"].tolist() == [True, False, False]


def test_units():
    topics = pd.DataFrame({"unit": ["1", "2"], "teaching_hours": ["3", "1"]})
    table = eh.compare_units(TEST, RANKED, PAPER, topics).set_index("unit")
    assert table["predicted"].tolist() == [50, 50] and table["syllabus_hours"].tolist() == [75, 25]
    assert round(table.loc["1", "actual"], 1) == 83.3
