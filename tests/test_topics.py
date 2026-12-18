"""Rules the hand-edited topic list must keep."""
import hashlib

import pandas as pd
import pytest

from src import config

UNIT_HOURS = {1: 2, 2: 2, 3: 15, 4: 4, 5: 7, 6: 4, 7: 2, 8: 3, 9: 4, 10: 2}  # from the syllabus
# Topics were frozen before the gold set was made (see docs/decisions.md). Keywords may change.
FROZEN = "f6fcb56307dabd30054bfe52308a1a4e7f5e175d87ad71459938ec2a6c6c9405"


def test_topics_are_frozen():
    topics = pd.read_csv(config.processed_dir("operating_system") / "syllabus_topics.csv",
                         dtype=str, keep_default_na=False)
    text = topics[["topic_id", "unit", "topic_name", "description"]].to_csv(
        index=False, lineterminator="\n")
    assert hashlib.sha256(text.encode()).hexdigest() == FROZEN


def test_operating_system_topics():
    topics = pd.read_csv(config.processed_dir("operating_system") / "syllabus_topics.csv")
    assert topics["topic_id"].is_unique and topics["topic_name"].is_unique
    assert 25 <= len(topics) <= 35
    hours = topics.groupby(topics["unit"].str.split(".").str[0].astype(int))["teaching_hours"].sum()
    assert hours.to_dict() == pytest.approx(UNIT_HOURS, abs=0.05)
