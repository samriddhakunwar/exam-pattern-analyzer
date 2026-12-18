"""Upload logic on made-up text (not real exam questions)."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src import mapping, upload

SYLLABUS = """Course Contents
Unit 1 Sorting 6 Hrs.
Bubble sort; Merge sort
Unit 2 Graphs 4 Hrs.
Shortest path; Spanning tree
Laboratory Works
"""
PAPER = """GROUP - B
Attempt any SIX questions
2. Explain bubble sort.
3. Explain something unrelated.
Section "C"
9. Compare merge sort with a spanning tree.
"""


@pytest.fixture
def sheet(monkeypatch):
    def offline(*_):
        raise OSError("no network")
    monkeypatch.setattr(mapping, "embedding_ranks", offline)
    text = upload.GROUP_LINE.sub(lambda m: f"Group {m[1].upper()}", PAPER)
    topics = upload.find_topics([text, SYLLABUS], ";")
    questions = upload.find_questions({"syllabus": SYLLABUS, "a": text, "b": text}, "5", "10")
    return upload.suggest_topics(questions, topics)


def test_questions_and_topics(sheet):
    assert sorted(sheet["question_id"]) == ["P1-Q2", "P1-Q3", "P1-Q9", "P2-Q2", "P2-Q3", "P2-Q9"]
    row = sheet.set_index("question_id").loc["P1-Q9"]
    assert row["marks"] == 10 and {row["topic"], row["second_topic"]} == {"T02", "T04"}


def test_unmatched_question_comes_first_and_must_be_fixed(sheet):
    assert sheet["question_id"].tolist()[:2] == ["P1-Q3", "P2-Q3"]
    assert upload.check_review(sheet) == ["P1-Q3, P2-Q3: no main topic"]
    fixed = sheet.assign(topic=sheet["topic"].replace("", "T01"))
    assert upload.check_review(fixed) == []
    assert len(upload.to_mapping(fixed)) == 8


def test_bad_files_give_clear_errors():
    with pytest.raises(ValueError, match="could not be read"):
        upload.read_pdf(b"not a pdf")
    with pytest.raises(ValueError, match="No syllabus"):
        upload.find_topics(["Course Contents but no units", "nothing"], ";")
    with pytest.raises(ValueError, match="No questions"):
        upload.find_questions({"a": "just text"}, "5", "10")


def test_upload_page(monkeypatch):
    """Wrong file, no file, then a full run on made-up text standing in for PDF content."""
    app_dir = Path(__file__).parent.parent / "app"
    monkeypatch.syspath_prepend(str(app_dir))
    app = AppTest.from_file(str(app_dir / "upload.py")).run(timeout=30)

    def send(*files):
        app.file_uploader[0].set_value([(n, d, "application/pdf") for n, d in files])
        app.button[0].click().run(timeout=30)
        assert not app.exception

    send(("bad.pdf", b"not a pdf"))
    assert "could not be read" in app.error[0].value
    send()
    assert "Choose at least one PDF" in app.error[0].value
    paper = PAPER.replace("3. Explain something unrelated.\n", "").replace(
        "GROUP - B", "Group B").replace('Section "C"', "Group C")
    monkeypatch.setattr(upload, "read_pdf", lambda data: (data.decode(), 0))
    send(("syllabus.pdf", SYLLABUS.encode()), ("a.pdf", paper.encode()))
    assert not app.error and "has not been tested" in app.warning[0].value
    assert [m.value for m in app.metric] == ["1", "2", "3 of 4", "1"]
