"""Raw text -> papers.csv, questions.csv and syllabus_topics.csv.

Expected layout: a "SYLLABUS" section, then one section per paper starting "PAST PAPER n".
Anything uncertain goes into `parse_warning`; nothing is guessed.
"""
import difflib
import re
from pathlib import Path

import pandas as pd

from src import config

FOOTER = re.compile(r"transcribed raw material Page \d+$")
PAPER = re.compile(r"^PAST PAPER (\d+)\s*$", re.M)
HEADER_YEAR = re.compile(r"^Year: (\d{4})", re.M)
GROUP = re.compile(r"^Group ([A-Z])$")
GROUP_MARKS = re.compile(r"^Attempt any .*\[\d+\s*[×x*]\s*(\d+)\s*=\s*\d+\]")
QUESTION = re.compile(r"^(?:Q\.?\s*)?(\d{1,2})[.)]\s+(.*)")
PART = re.compile(r"^\(?([a-z])[.)]\s+(.*)")
MARKS = re.compile(r"\s*\[(\d+(?:\.\d+)?(?:\s*\+\s*(?:\d+(?:\.\d+)?|\?))*)\]$")
# Transcriber notes such as "[Figure: ... not legible]" or "[No data is printed ...]"
MISSING_NOTE = re.compile(r"^\[(?:Figure|No data)[^\]]*\]$", re.M)
MISSING = "<missing data>"
WRAPPED = 65  # a printed line at least this long continues on the next line
NUMERICAL_MIN = 5  # questions with this many numbers are calculations
CALCULATION = re.compile(r"=|\b(?:evaluate|estimate|find the)\b", re.I)
PROGRAM = re.compile(r"\bwrite\b[^.?]*\b(?:algorithm|program)\b|\bwith algorithm\b", re.I)
LONG_MARKS = 10
TO_ANSWER = {"B": 6, "C": 2}  # questions a student answers per group

UNIT = re.compile(r"^Unit (\d+) (.+?) (\d+) Hrs?\.?$")
SUBSECTION = re.compile(r"^(.+?) \((\d+) (?:Hrs?\.?|Hours?)\): ?(.*)")
FILLER = {"introduction", "background", "basic concept", "some"}

PAPER_COLS = ["paper", "year", "exam_type", "group_b_marks", "group_c_marks",
              "marks_imputed", "is_verified_past_paper"]
QUESTION_COLS = ["question_id", "subject", "paper", "year", "exam_type", "group", "q_number",
                 "parent_id", "text", "marks", "marks_breakdown", "marks_imputed",
                 "question_type",
                 "is_verified_past_paper", "has_missing_data", "source_file", "parse_warning"]


def clean_lines(text: str) -> list[str]:
    """Non-empty lines without page footers."""
    lines = (line.strip() for line in text.replace("\f", "\n").splitlines())
    return [line for line in lines if line and not FOOTER.search(line)]


def split_papers(text: str) -> dict[str, str]:
    """Map paper number -> text of that paper's section."""
    parts = PAPER.split(text)
    return dict(zip(parts[1::2], parts[2::2]))


def paper_info(number: str, text: str) -> dict[str, str]:
    """What the paper itself prints: year and marks per question of each group."""
    info = dict.fromkeys(PAPER_COLS, "") | {"paper": number}
    if year := HEADER_YEAR.search(text):
        info["year"] = year[1]
    group = ""
    for line in clean_lines(text):
        if match := GROUP.match(line):
            group = match[1].lower()
        elif (match := GROUP_MARKS.match(line)) and f"group_{group}_marks" in info:
            info[f"group_{group}_marks"] = match[1]
    return info


def question_type(text: str, marks: str) -> str:
    """Program, numerical or theory by wording and numbers; short/long by marks (if known)."""
    if PROGRAM.search(text):
        kind = "program"
    elif CALCULATION.search(text) or len(re.findall(r"\d+", text)) >= NUMERICAL_MIN:
        kind = "numerical"
    else:
        kind = "theory"
    if not marks:
        return kind
    return f"{kind}-{'long' if float(marks) >= LONG_MARKS else 'short'}"


def parse_questions(text: str, info: dict[str, str]) -> list[dict[str, str]]:
    """Questions of one paper, each followed by its sub-parts (marks only on the question)."""
    questions: list[dict] = []
    group, previous = "", ""
    target: dict | None = None  # the question or sub-part that wrapped lines belong to
    for line in clean_lines(MISSING_NOTE.sub(MISSING, text)):
        if match := GROUP.match(line):
            group, target = match[1], None
            continue
        if line == MISSING and questions:
            questions[-1]["missing"] = True
            if "letter" in target:
                target["missing"] = True
            continue
        if not group or line.startswith("Attempt any"):
            continue
        marks = MARKS.search(line)
        body = line[:marks.start()] if marks else line
        question, part = QUESTION.match(body), PART.match(body)
        last = questions[-1] if questions else None
        if question and (last is None or int(question[1]) > last["number"]):
            target = {"number": int(question[1]), "group": group, "lines": [question[2]],
                      "parts": [], "marks": [], "warnings": []}
            if last and target["number"] != last["number"] + 1:
                target["warnings"].append("question number skipped")
            questions.append(target)
            if inline := PART.match(question[2]):  # "10. a) ..." has no text of its own
                if inline[1] == "a":
                    target["lines"] = []
                    target = {"letter": "a", "lines": [inline[2]]}
                    questions[-1]["parts"].append(target)
        elif last is None:
            continue
        elif part and (part[1] == "a" or last["parts"]) and \
                part[1] <= (letter := chr(ord("a") + len(last["parts"]))):
            if part[1] != letter:
                last["warnings"].append(f"part printed as '{part[1]})' is labelled {letter}")
            target = {"letter": letter, "lines": [part[2]]}
            last["parts"].append(target)
        else:
            # A short line ends its sub-part, unless the sub-part introduced data with a ":".
            # What follows (e.g. a table) belongs to the question.
            if target is None or ("letter" in target and len(previous) < WRAPPED
                                  and not any(x.endswith(":") for x in target["lines"])):
                target = last
            target["lines"].append(body)
        if marks:
            questions[-1]["marks"].append(marks[1].replace(" ", ""))
        previous = line

    assumed = info.get("marks_imputed", "") == "true"  # group marks are the usual format, not printed
    rows = []
    for q in questions:
        each = info.get(f"group_{q['group'].lower()}_marks", "")
        breakdown = q["marks"][0] if q["marks"] else ""
        total = ""
        if len(q["marks"]) > 1:
            q["warnings"].append(f"several marks found: {q['marks']}")
        if breakdown and "?" not in breakdown:
            total = f"{sum(map(float, breakdown.split('+'))):g}"
            if each and total != each:
                q["warnings"].append(f"marks {total} differ from {each} per question in group")
        else:
            reason = f"marks unreadable [{breakdown}]" if breakdown else "marks not printed"
            total = each
            source = "imputed from the usual format" if assumed else "from the group header"
            q["warnings"].append(f"{reason}, used {each} ({source})" if each
                                 else f"{reason}, left empty")
        stem = " ".join(q["lines"])
        everything = " ".join([stem, *(" ".join(p["lines"]) for p in q["parts"])])
        base = {"paper": info["paper"], "year": info["year"], "exam_type": info["exam_type"],
                "group": q["group"], "q_number": str(q["number"]),
                "is_verified_past_paper": info["is_verified_past_paper"]}
        qid = f"P{info['paper']}-Q{q['number']}"
        rows.append(base | {"question_id": qid, "parent_id": "", "text": stem, "marks": total,
                            "marks_breakdown": breakdown,
                            "marks_imputed": str(bool(assumed and total and not breakdown)).lower(),
                            "question_type": question_type(everything, total),
                            "has_missing_data": str("missing" in q).lower(),
                            "parse_warning": "; ".join(q["warnings"])})
        for p in q["parts"]:
            rows.append(base | {"question_id": qid + p["letter"], "parent_id": qid,
                                "q_number": f"{q['number']}{p['letter']}",
                                "text": " ".join(p["lines"]), "marks": "", "marks_breakdown": "",
                                "marks_imputed": "", "question_type": "",
                                "has_missing_data": str("missing" in p).lower(),
                                "parse_warning": ""})
    return rows


def topic_items(clause: str) -> list[str]:
    """The individual items listed in a syllabus clause, without filler like 'Introduction'."""
    items = (re.sub(r"^and ", "", i.strip(" .")) for i in re.split(r"[,:()]", clause))
    return [i for i in items if i and i.lower() not in FILLER]


def parse_syllabus(text: str, separators: str = ";") -> list[dict[str, str]]:
    """One topic per clause between separators (outside brackets); hours are shared equally."""
    split = re.compile(rf"[{separators}](?![^(]*\))")
    section = text.split("Course Contents", 1)[1].split("Laboratory Works", 1)[0]
    blocks: list[dict] = []  # a unit, or a sub-section of a unit that has its own hours
    unit = ""
    for line in clean_lines(section):
        if match := UNIT.match(line):
            unit = f"{match[1]}. {match[2]}"
            blocks.append({"unit": unit, "name": match[2], "hours": int(match[3]), "text": ""})
        elif match := SUBSECTION.match(line):
            if not blocks[-1]["text"]:  # the unit is fully described by its sub-sections
                blocks.pop()
            blocks.append({"unit": unit, "name": match[1], "hours": int(match[2]),
                           "text": match[3]})
        else:
            old = blocks[-1]["text"]
            blocks[-1]["text"] = old + ("" if old.endswith("-") or not old else " ") + line
    rows = []
    for block in blocks:
        clauses = [c.strip(" .") for c in split.split(block["text"]) if topic_items(c)]
        for clause in clauses:
            items = topic_items(clause)
            name = block["name"] if len(clauses) == 1 else f"{block['name']}: {items[0]}"
            rows.append({"topic_id": f"T{len(rows) + 1:02d}", "unit": block["unit"],
                         "topic_name": name, "description": clause,
                         "keywords": "; ".join(dict.fromkeys(i.lower() for i in items)),
                         "teaching_hours": str(round(block["hours"] / len(clauses), 2)),
                         "active": "y"})
    return rows


def save_csv(rows: list[dict[str, str]], path: Path, columns: list[str]) -> None:
    """Write a CSV, but never overwrite one: a changed result goes to <name>.new.csv."""
    new = pd.DataFrame(rows, columns=columns).to_csv(index=False, lineterminator="\n")
    if not path.exists():
        path.write_text(new, encoding="utf-8", newline="\n")
        print(f"wrote {path.name} ({len(rows)} rows)")
        return
    old = path.read_text(encoding="utf-8-sig")
    if old == new:
        print(f"{path.name}: unchanged")
        return
    other = path.with_name(f"{path.stem}.new.csv")
    other.write_text(new, encoding="utf-8", newline="\n")
    print(f"{path.name} exists and was kept. New result in {other.name}, differences:")
    print("\n".join(difflib.unified_diff(old.splitlines(), new.splitlines(), path.name,
                                         other.name, n=0, lineterm="")))


def summary(rows: list[dict[str, str]], papers: list[dict[str, str]]) -> pd.DataFrame:
    """Per paper: question count, marks parsed vs. expected from the group header, warnings."""
    out = []
    for info in papers:
        qs = [r for r in rows if r["paper"] == info["paper"] and not r["parent_id"]]
        each = [info.get(f"group_{q['group'].lower()}_marks", "") for q in qs]
        printed = [q for q in qs if q["marks_breakdown"] and "?" not in q["marks_breakdown"]]
        out.append({"paper": info["paper"], "year": info["year"] or "MISSING",
                    "group_b": sum(q["group"] == "B" for q in qs),
                    "group_c": sum(q["group"] == "C" for q in qs), "sub_parts": sum(
                        r["paper"] == info["paper"] and bool(r["parent_id"]) for r in rows),
                    "marks_printed": int(sum(sum(map(float, q["marks_breakdown"].split("+")))
                                             for q in printed)),
                    "marks_total": sum(int(q["marks"] or 0) for q in qs),
                    "marks_expected": sum(map(int, each)) if all(each) else "unknown",
                    "marks_to_answer": sum(
                        n * int(info[f"group_{g.lower()}_marks"] or 0) for g, n in TO_ANSWER.items()),
                    "warnings": sum(bool(q["parse_warning"]) for q in qs)})
    return pd.DataFrame(out)


def run(subject: str) -> None:
    """Parse the extracted text of a subject and print a validation summary."""
    folder = config.processed_dir(subject)
    sources = sorted((folder / "raw_text").glob("*.txt"))
    if not sources:
        raise FileNotFoundError(f"No extracted text for {subject}: run the extract step first")
    texts = {path: path.read_text(encoding="utf-8") for path in sources}
    found = [(path, number, body) for path, text in texts.items()
             for number, body in split_papers(text).items()]

    papers_path = folder / "papers.csv"
    if not papers_path.exists():
        save_csv([paper_info(n, body) for _, n, body in found], papers_path, PAPER_COLS)
    papers = pd.read_csv(papers_path, dtype=str, keep_default_na=False,
                         encoding="utf-8-sig").to_dict("records")
    by_number = {p["paper"]: p for p in papers}

    rows = []
    for path, number, body in found:
        for row in parse_questions(body, by_number[number]):
            rows.append(row | {"subject": subject, "source_file": f"{path.stem}.pdf"})
    save_csv(rows, folder / "questions.csv", QUESTION_COLS)

    syllabus = next((t for t in texts.values() if "Course Contents" in t), None)
    if syllabus is None:
        raise ValueError("No syllabus section ('Course Contents') found")
    topics = parse_syllabus(syllabus, config.TOPIC_SEPARATORS.get(subject, ";"))
    save_csv(topics, folder / "syllabus_topics.csv", list(topics[0]))

    print("\n" + summary(rows, papers).to_string(index=False))
