"""Rules the hand-edited topic list must keep."""
import pandas as pd
import pytest

from src import config

UNIT_HOURS = {1: 2, 2: 2, 3: 15, 4: 4, 5: 7, 6: 4, 7: 2, 8: 3, 9: 4, 10: 2}  # from the syllabus


def test_operating_system_topics():
    topics = pd.read_csv(config.processed_dir("operating_system") / "syllabus_topics.csv")
    assert topics["topic_id"].is_unique and topics["topic_name"].is_unique
    assert 25 <= len(topics) <= 35
    hours = topics.groupby(topics["unit"].str.split(".").str[0].astype(int))["teaching_hours"].sum()
    assert hours.to_dict() == pytest.approx(UNIT_HOURS, abs=0.05)
