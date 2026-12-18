"""Scoring, slot filling and metrics on made-up data."""
import pandas as pd
import pytest

from src import backtest, config, features, scoring

TOPICS = pd.DataFrame({"topic_id": [f"T{i:02d}" for i in range(12)], "topic_name": "x",
                       "unit": ["1. A"] * 6 + ["2. B"] * 6, "teaching_hours": "1", "active": "y"})


def paper(number: str, ids: list[int]) -> pd.DataFrame:
    """Ten one-topic questions: seven in Group B, three in Group C."""
    return pd.DataFrame({"question_id": [f"P{number}-Q{i}" for i in range(2, 12)],
                         "topic_id": [f"T{i:02d}" for i in ids], "rank": 1, "paper": number,
                         "group": ["B"] * 7 + ["C"] * 3, "topic_marks": [5.0] * 7 + [10.0] * 3,
                         "question_type": ["theory-short"] * 7 + ["numerical-long"] * 3})


def test_perfect_prediction():
    ids = list(range(10))
    train = pd.concat([paper("1", ids), paper("2", ids)])
    row = backtest.evaluate(train, paper("3", ids), TOPICS).set_index("method").loc["model"]
    assert row["hit@10"] == 1 and row["coverage@10"] == pytest.approx(1)
    assert row["slots_asked"] == row["type_match"] == row["group_match"] == 10
    assert row["group_match_c"] == 3 and row["unit_mae"] == pytest.approx(0)


def test_random_baseline_matches_theory():
    train = paper("1", list(range(10)))
    row = backtest.evaluate(train, paper("2", list(range(10))), TOPICS).set_index("method")
    assert row.loc["random", "hit@5"] == pytest.approx(5 / 12, abs=0.02)


def test_prediction_ignores_the_test_paper():
    """No leakage: features come only from the rows passed in as training papers."""
    train, test = paper("1", list(range(10))), paper("2", [11] * 10)
    table = features.topic_features(train, TOPICS)
    assert table.loc["T11", "papers_asked"] == 0
    both = features.topic_features(pd.concat([train, test]), TOPICS)
    assert both.loc["T11", "papers_asked"] == 1


def test_score_is_the_sum_of_its_contributions():
    ranked = scoring.rank_topics(features.topic_features(paper("1", list(range(10))), TOPICS))
    parts = ranked[[f"c_{n}" for n in config.SCORE_WEIGHTS]].sum(axis=1)
    assert ranked["score"].equals(parts) and ranked["score"].is_monotonic_decreasing


def test_slots_never_repeat_a_topic():
    scores = {f"T{i:02d}": 1 - i / 20 for i in range(12)}
    slots = scoring.fill_slots(scores, dict.fromkeys(scores, 0.3))
    assert (len(slots["B"]), len(slots["C"])) == (7, 3)
    assert len(set(slots["B"] + slots["C"])) == 10
