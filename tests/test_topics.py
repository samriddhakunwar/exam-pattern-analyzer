"""Rules the hand-edited topic lists must keep."""
import hashlib

import pandas as pd
import pytest

from src import config

# Hours per unit, from each syllabus.
UNIT_HOURS = {
    "operating_system": {1: 2, 2: 2, 3: 15, 4: 4, 5: 7, 6: 4, 7: 2, 8: 3, 9: 4, 10: 2},
    "numerical_methods": {1: 10, 2: 8, 3: 5, 4: 10, 5: 7, 6: 5},
}
# Topics were frozen before each gold set was made (see docs/decisions.md). Keywords may change.
FROZEN = {
    "operating_system": "f6fcb56307dabd30054bfe52308a1a4e7f5e175d87ad71459938ec2a6c6c9405",
    "numerical_methods": "fcb430d789db650992f9eeb034f7c190e86f6bdfa6e615f6865d146b89b252a0",
}


def load(subject: str) -> pd.DataFrame:
    path = config.processed_dir(subject) / "syllabus_topics.csv"
    return pd.read_csv(path, dtype=str, keep_default_na=False)


@pytest.mark.parametrize("subject", FROZEN)
def test_topics_are_frozen(subject):
    text = load(subject)[["topic_id", "unit", "topic_name", "description"]].to_csv(
        index=False, lineterminator="\n")
    assert hashlib.sha256(text.encode()).hexdigest() == FROZEN[subject]


@pytest.mark.parametrize("subject", UNIT_HOURS)
def test_topic_rules(subject):
    topics = load(subject)
    assert topics["topic_id"].is_unique and topics["topic_name"].is_unique
    assert 25 <= len(topics) <= 35
    units = topics["unit"].str.split(".").str[0].astype(int)
    hours = topics["teaching_hours"].astype(float).groupby(units).sum()
    assert hours.to_dict() == pytest.approx(UNIT_HOURS[subject], abs=0.05)
