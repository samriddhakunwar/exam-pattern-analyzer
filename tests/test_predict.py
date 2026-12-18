"""The published predictions must match the code, the format and the rules."""
import pandas as pd
import pytest

from src import config, predict

PAPER = pd.read_csv(predict.OUT_DIR / "predicted_paper_dec_2026.csv")
RANKED = pd.read_csv(predict.OUT_DIR / "predictions_dec_2026.csv")


def test_paper_format():
    assert PAPER["q_number"].tolist() == list(range(2, 12))
    assert PAPER["group"].tolist() == ["B"] * 7 + ["C"] * 3
    assert PAPER["marks"].tolist() == [5] * 7 + [10] * 3
    assert PAPER["topic_id"].is_unique
    text = (predict.OUT_DIR / "predicted_paper_dec_2026.md").read_text(encoding="utf-8")
    assert "Predicted paper, not an official exam" in text


def test_every_topic_is_ranked():
    assert RANKED["rank"].tolist() == list(range(1, 36)) and RANKED["topic_id"].is_unique


@pytest.mark.skipif(not (config.processed_dir(predict.SUBJECT) / "questions.csv").exists(),
                    reason="question text is not published, so this only runs locally")
def test_published_files_match_the_code():
    ranked, paper = predict.build("main")
    assert ranked.index.tolist() == RANKED["topic_id"].tolist()
    assert ranked["score"].round(4).tolist() == pytest.approx(RANKED["score"].tolist())
    assert paper["topic_id"].tolist() == PAPER["topic_id"].tolist()
