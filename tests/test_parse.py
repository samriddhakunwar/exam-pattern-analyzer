"""Parser checks on made-up text (not real exam questions)."""
import pytest

from src import extract, parse

PAPER = """Year: 2001 · Batch: 1999
Group B
Attempt any SIX questions. [6×5 = 30]
2. First line of a question with the marks in the right column [1+4]
continues here.
3. Marks cut off [1+?]
4. No marks at all
Group C
Attempt any TWO questions. [2×10 = 20]
9. Use the table to calculate the result: [2+8]
a) Alpha
b) Beta (quantum=2)
Process Burst
P1 7 1 3
P2 4 3 1
CACS 251 Operating System — transcribed raw material Page 6
10. Allocation [A,B,C,D] table
a) A sub-part that is so long that the printed line wraps on to the next line of the
page and ends here.
Closing sentence of the question. [9]
"""


@pytest.fixture
def rows():
    info = parse.paper_info("1", PAPER)
    assert info["year"] == "2001"
    assert (info["group_b_marks"], info["group_c_marks"]) == ("5", "10")
    return {r["question_id"]: r for r in parse.parse_questions(PAPER, info)}


def test_numbering_and_parents(rows):
    assert list(rows) == ["P1-Q2", "P1-Q3", "P1-Q4", "P1-Q9", "P1-Q9a", "P1-Q9b",
                          "P1-Q10", "P1-Q10a"]
    assert rows["P1-Q9b"]["parent_id"] == "P1-Q9"


def test_marks(rows):
    assert rows["P1-Q2"]["marks"] == "5" and rows["P1-Q2"]["parse_warning"] == ""
    assert rows["P1-Q2"]["text"].endswith("right column continues here.")
    assert rows["P1-Q3"]["marks"] == "5" and "unreadable" in rows["P1-Q3"]["parse_warning"]
    assert "not printed" in rows["P1-Q4"]["parse_warning"]
    assert "differ" in rows["P1-Q10"]["parse_warning"]


def test_text_after_sub_parts(rows):
    assert rows["P1-Q9b"]["text"] == "Beta (quantum=2)"
    assert rows["P1-Q9"]["text"].endswith("P2 4 3 1")
    assert rows["P1-Q10a"]["text"].endswith("page and ends here.")
    assert rows["P1-Q10"]["text"].endswith("Closing sentence of the question.")


def test_question_type(rows):
    assert rows["P1-Q9"]["question_type"] == "numerical-long"
    assert rows["P1-Q2"]["question_type"] == "theory-short"


def test_unknown_marks_stay_empty():
    text = "Group B\nAttempt any SIX questions\n2. Something?"
    row = parse.parse_questions(text, parse.paper_info("4", text))[0]
    assert row["marks"] == "" and "left empty" in row["parse_warning"]
    assert row["year"] == ""


def test_imputed_marks_are_flagged_on_whole_questions_only():
    text = "Group B\nAttempt any SIX questions\n2. Something?\na) Part\n3. Printed? [2+3]"
    info = parse.paper_info("4", text) | {"group_b_marks": "5", "marks_imputed": "true"}
    question, part, printed = parse.parse_questions(text, info)
    assert (question["marks"], question["marks_imputed"]) == ("5", "true")
    assert (part["marks"], part["marks_imputed"]) == ("", "")
    assert (printed["marks"], printed["marks_imputed"]) == ("5", "false")


def test_inline_parts_missing_data_and_repeated_labels():
    text = """Group C
Attempt any TWO questions.
9. a) Fit something to the following made-up set of numbers using some kind of
Method.
[No data is printed in the source for part a)]
b) Solve the equations:
x+y=1
x-y=2
10. Short note on:
a) One
a) Two
b) Three
11. Distance at time 2.37 [2.5+7.5]
[Figure: made-up mesh; values
not legible]"""
    rows = {r["question_id"]: r for r in parse.parse_questions(text, parse.paper_info("1", text))}
    assert list(rows) == ["P1-Q9", "P1-Q9a", "P1-Q9b", "P1-Q10", "P1-Q10a", "P1-Q10b",
                          "P1-Q10c", "P1-Q11"]
    assert rows["P1-Q9a"]["text"].endswith("some kind of Method.")
    assert rows["P1-Q9b"]["text"] == "Solve the equations: x+y=1 x-y=2"
    missing = [i for i, r in rows.items() if r["has_missing_data"] == "true"]
    assert missing == ["P1-Q9", "P1-Q9a", "P1-Q11"]
    assert "printed as 'a)' is labelled b" in rows["P1-Q10"]["parse_warning"]
    assert rows["P1-Q11"]["marks"] == "10"


@pytest.mark.parametrize("text, kind", [
    ("Write an algorithm and program for X.", "program"),
    ("Find a root of x=1", "numerical"),
    ("Define X. Explain its types.", "theory")])
def test_question_kind(text, kind):
    assert parse.question_type(text, "") == kind


def test_holdout_is_never_listed(tmp_path):
    for name in ("a.pdf", "a_HOLDOUT.pdf", "holdout_b.pdf"):
        (tmp_path / name).touch()
    assert [p.name for p in extract.list_pdfs(tmp_path)] == ["a.pdf"]


def test_comma_separated_syllabus():
    topics = parse.parse_syllabus("""Course Contents
Unit 1 Basics 3 Hrs.
Introduction, Apples (Red, Green); Pears, Plums.
Laboratory Works""", ";,")
    assert [t["description"] for t in topics] == ["Apples (Red, Green)", "Pears", "Plums"]


def test_syllabus():
    topics = parse.parse_syllabus("""Course Contents
Unit 1 Basics 2 Hrs.
Introduction, Apples (Red and
Green).
Unit 2 Advanced 6 Hrs.
Pears (2 Hrs.): Background, Juicy-
Pears; Dry Pears.
Plums (4 Hours): Plum Jam.
Laboratory Works""")
    assert [t["topic_name"] for t in topics] == ["Basics", "Pears: Juicy-Pears",
                                                 "Pears: Dry Pears", "Plums"]
    assert [t["teaching_hours"] for t in topics] == ["2.0", "1.0", "1.0", "4.0"]


def test_edited_csv_is_never_overwritten(tmp_path):
    path = tmp_path / "x.csv"
    parse.save_csv([{"a": "1"}], path, ["a"])
    path.write_text("a\nedited\n", encoding="utf-8")
    parse.save_csv([{"a": "2"}], path, ["a"])
    assert path.read_text(encoding="utf-8") == "a\nedited\n"
    assert (tmp_path / "x.new.csv").read_text(encoding="utf-8") == "a\n2\n"
