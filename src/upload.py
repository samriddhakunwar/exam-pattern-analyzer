"""Run the pipeline's parser and topic mapping on uploaded PDFs, in memory. Nothing is saved."""
import io
import re

import pandas as pd
import pdfplumber

from src import mapping, parse
from src.extract import MIN_PAGE_CHARS
from src.gold import build_sheet

GROUP_LINE = re.compile(
    r"^[ \t]*(?:group|section)[ \t]*[-–:]?[ \t]*[\"'“]?([A-C])[\"'”]?[ \t]*:?[ \t]*$", re.I | re.M)


def read_pdf(data: bytes) -> tuple[str, int]:
    """(text, number of pages that look scanned). Raises ValueError if it is not a usable PDF."""
    try:
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            pages = [page.extract_text() or "" for page in pdf.pages]
    except Exception as err:  # pdf libraries raise many types; any of them means "cannot read"
        raise ValueError("this file could not be read as a PDF") from err
    text = GROUP_LINE.sub(lambda m: f"Group {m[1].upper()}", "\n\f\n".join(pages))
    return text, sum(len(page.strip()) < MIN_PAGE_CHARS for page in pages)


def find_topics(texts: list[str], separators: str) -> pd.DataFrame:
    """Topics of the first text with a syllabus. Raises ValueError if none can be read."""
    for text in texts:
        if "Course Contents" in text:
            try:
                rows = parse.parse_syllabus(text, separators)
            except (IndexError, ValueError):
                rows = []
            if rows:
                return pd.DataFrame(rows)
    raise ValueError("No syllabus topics found. The syllabus needs a 'Course Contents' heading and "
                     "unit lines such as 'Unit 1 Introduction 5 Hrs.'")


def find_questions(files: dict[str, str], group_b: str, group_c: str) -> pd.DataFrame:
    """Group B and C questions of every paper. A file may hold one paper, or several under
    'PAST PAPER n' headings. The given marks are used only where none are printed."""
    rows, number = [], 0
    for name, text in files.items():
        papers = list(parse.split_papers(text).values())
        for body in papers or ([] if "Course Contents" in text else [text]):
            info = parse.paper_info(str(number + 1), body)
            printed = bool(info["group_b_marks"] and info["group_c_marks"])
            info |= {"group_b_marks": info["group_b_marks"] or group_b,
                     "group_c_marks": info["group_c_marks"] or group_c,
                     "marks_imputed": str(not printed).lower()}
            found = [q for q in parse.parse_questions(body, info) if q["group"] in "BC"]
            if found:
                number += 1
                rows += [q | {"subject": "upload", "source_file": name} for q in found]
    if not rows:
        raise ValueError("No questions found. Papers need 'Group B' and 'Group C' headings and "
                         "numbered questions.")
    return pd.DataFrame(rows, columns=parse.QUESTION_COLS)


def suggest_topics(questions: pd.DataFrame, topics: pd.DataFrame) -> pd.DataFrame:
    """One row per question with up to two suggested topics, least certain first.

    Questions that match no keyword use embeddings; if those are unavailable the topic is blank.
    """
    sheet = build_sheet(questions, [])[["question_id", "text"]]
    ranked = [mapping.keyword_rank(text, topics) for text in sheet["text"]]
    methods = ["keyword" if r else "embedding" for r in ranked]
    missing = [i for i, r in enumerate(ranked) if not r]
    if missing:
        try:
            found = mapping.embedding_ranks([sheet["text"].iloc[i] for i in missing], topics)
            for i, result in zip(missing, found):
                ranked[i] = result
        except Exception as err:  # the model is downloaded on first use, so many errors are possible
            print(f"embeddings unavailable: {err}")
    chosen = [mapping.choose(r, m) + ["", ""] for r, m in zip(ranked, methods)]
    sheet["topic"], sheet["second_topic"] = [c[0] for c in chosen], [c[1] for c in chosen]
    sheet["confidence"] = [mapping.confidence(r, m) for r, m in zip(ranked, methods)]
    info = questions.set_index("question_id")[["paper", "group", "question_type", "marks"]]
    sheet = sheet.join(info, on="question_id")
    sheet["marks"] = pd.to_numeric(sheet["marks"], errors="coerce")
    order = sheet["confidence"].map({"low": 0, "medium": 1, "high": 2})
    return sheet.iloc[order.argsort(kind="stable")].reset_index(drop=True)


def check_review(sheet: pd.DataFrame) -> list[str]:
    """Problems to fix in the reviewed table before it can be analysed."""
    problems = []
    for rule, message in (
            (sheet["topic"] == "", "no main topic"),
            (~(sheet["marks"] > 0), "no marks"),
            ((sheet["topic"] == sheet["second_topic"]) & (sheet["topic"] != ""),
             "the same topic twice")):
        if rule.any():
            problems.append(f"{', '.join(sheet.loc[rule, 'question_id'])}: {message}")
    return problems


def to_mapping(sheet: pd.DataFrame) -> pd.DataFrame:
    """The reviewed table in the format of question_topics.csv."""
    return pd.DataFrame([{"question_id": row.question_id, "topic_id": topic, "rank": rank}
                         for row in sheet.itertuples()
                         for rank, topic in enumerate((row.topic, row.second_topic), 1) if topic])
