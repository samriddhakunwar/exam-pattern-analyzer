"""Every app page must run, keep its caveats and agree with the pipeline."""
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from src import config, features

APP = Path(__file__).parent.parent / "app"
FOLDER = config.processed_dir("numerical_methods")


def page(name: str, monkeypatch) -> AppTest:
    """Run one page the way streamlit_app.py does, with app/ importable."""
    monkeypatch.syspath_prepend(str(APP))
    app = AppTest.from_file(str(APP / name)).run(timeout=30)
    assert not app.exception
    return app


@pytest.mark.parametrize("name", sorted(p.name for p in APP.glob("*.py")
                                        if p.name not in ("common.py", "label_gold.py")))
def test_page_runs(name, monkeypatch):
    page(name, monkeypatch)


def test_accuracy_page_is_honest(monkeypatch):
    app = page("accuracy.py", monkeypatch)
    assert "6 of its 10 topics" in app.markdown[0].value
    assert "not a fully blind test" in app.warning[0].value
    assert "no good evidence" in app.warning[0].value


def test_heatmap_filters(monkeypatch):
    app = page("heatmap.py", monkeypatch)
    app.toggle[0].set_value(True).run()
    assert not app.exception and not app.info
    # Unit 6 (PDEs) has no program question in any paper.
    app.multiselect[0].select(app.multiselect[0].options[5])
    app.multiselect[1].select("program").run()
    assert not app.exception and "No questions match" in app.info[0].value


def test_ranking_slider_and_reasons(monkeypatch):
    app = page("predictions.py", monkeypatch)
    for k in (1, 35):
        app.slider[0].set_value(k).run()
        assert not app.exception and len(app.dataframe[0].value) == k


def test_published_marks_match_the_features():
    marks = pd.read_csv(FOLDER / "question_marks.csv")
    topics = pd.read_csv(FOLDER / "syllabus_topics.csv", dtype=str, keep_default_na=False)
    saved = pd.read_csv(FOLDER / "topic_features.csv", index_col="topic_id")
    built = features.topic_features(marks, topics)[saved.columns]
    pd.testing.assert_frame_equal(built.round(4), saved, check_dtype=False)
