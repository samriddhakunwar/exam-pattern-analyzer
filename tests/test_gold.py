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


def test_unknown_exclusion_is_an_error():
    with pytest.raises(ValueError):
        gold.build_sheet(QUESTIONS, ["P9-Q9"])
