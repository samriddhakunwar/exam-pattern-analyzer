"""The labelling page must save to disk straight away (checked on made-up data)."""
import pandas as pd
from streamlit.testing.v1 import AppTest

from src import config


def test_answer_is_saved_at_once(monkeypatch, tmp_path):
    folder = tmp_path / "demo"
    folder.mkdir()
    sheet = folder / "gold_sheet.csv"
    pd.DataFrame({"question_id": ["P1-Q1", "P1-Q2"], "text": ["First √x", "Second"], "marks": "5",
                  "topic_id": "", "topic_id_2": "", "notes": ""}
                 ).to_csv(sheet, index=False, encoding="utf-8-sig")
    pd.DataFrame({"topic_id": ["A1", "A2"], "unit": "1. U", "topic_name": ["One", "Two"],
                  "description": ""}).to_csv(folder / "syllabus_topics.csv", index=False)
    monkeypatch.setattr(config, "PROCESSED_DIR", tmp_path)

    def saved():
        return pd.read_csv(sheet, dtype=str, keep_default_na=False, encoding="utf-8-sig")

    app = AppTest.from_file("../app/label_gold.py", default_timeout=30).run()
    assert not app.exception
    app.button[0].click().run()  # no topic chosen: nothing is written
    assert (saved()["topic_id"] == "").all() and app.warning

    app.selectbox(key="demo_topic_id_0").set_value("A2")
    app.button[0].click().run()
    assert not app.exception
    assert saved()["topic_id"].tolist() == ["A2", ""]
    assert saved()["text"][0] == "First √x"

    app.selectbox(key="demo_topic_id_1").set_value("NONE")  # moved to the next question
    app.button[0].click().run()
    assert saved()["topic_id"].tolist() == ["A2", "NONE"]
