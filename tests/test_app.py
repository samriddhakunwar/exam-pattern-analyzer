"""The app pages must run, and the accuracy page must keep its caveats."""
from streamlit.testing.v1 import AppTest


def test_home_runs():
    assert not AppTest.from_file("../app/streamlit_app.py").run(timeout=30).exception


def test_accuracy_page_is_honest():
    app = AppTest.from_file("../app/accuracy.py").run(timeout=30)
    assert not app.exception
    assert "6 of its 10 topics" in app.markdown[0].value
    assert "not a fully blind test" in app.warning[0].value
    assert "no good evidence" in app.warning[0].value
