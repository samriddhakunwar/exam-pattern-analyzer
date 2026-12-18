"""The labelling sheet must be complete and must not hint at any answer."""
import pandas as pd
import pytest

from src import gold

QUESTIONS = pd.DataFrame(
    [("P1-Q1", "", "Short notes", "5"), ("P1-Q1a", "P1-Q1", "Alpha", ""),
     ("P1-Q1b", "P1-Q1", "Beta", ""), ("P1-Q2", "", "Plain", "5"), ("P1-Q3", "", "Seen", "5")],
    columns=["question_id", "parent_id", "text", "marks"])


def test_sheet():
    sheet = gold.build_sheet(QUESTIONS, ["P1-Q3"])
    assert sheet["question_id"].tolist() == ["P1-Q1", "P1-Q2"]
    assert sheet["text"].tolist() == ["Short notes | Alpha | Beta", "Plain"]
    assert (sheet[gold.LABELS] == "").all().all()


def test_sample_per_paper():
    many = pd.DataFrame({"question_id": [f"P{p}-Q{q}" for p in (1, 2) for q in range(1, 9)],
                         "paper": ["1"] * 8 + ["2"] * 8, "parent_id": "", "text": "x", "marks": "5"})
    sheet = gold.build_sheet(many, [], per_paper=3, topics=2)
    assert sheet["question_id"].str[:2].value_counts().to_dict() == {"P1": 3, "P2": 3}
    assert "topic_id_3" not in sheet and sheet.equals(gold.build_sheet(many, [], 3, 2))


def test_unknown_exclusion_is_an_error():
    with pytest.raises(ValueError):
        gold.build_sheet(QUESTIONS, ["P9-Q9"])
