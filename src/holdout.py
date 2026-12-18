"""Parse and map the sealed Dec 2026 paper, using the frozen parser, topics and mapping rules.

    python -m src.holdout

Refuses to run unless the predictions tag exists and the frozen files still match it.
Writes holdout_topics.csv (IDs only) for review. It does not score anything.
"""
import subprocess

import pandas as pd
import pdfplumber

from src import config, mapping, parse

SUBJECT = "numerical_methods"
TAG = "predictions-dec-2026"
PDF = config.RAW_DIR / SUBJECT / "numerical_methods_dec_2026_HOLDOUT.pdf"
FOLDER = config.PROCESSED_DIR / SUBJECT
TEXT_FOLDER = FOLDER / "holdout"  # git-ignored: it has question text
FROZEN = ["predictions", "src/config.py", "src/features.py", "src/scoring.py", "src/backtest.py",
          "src/mapping.py", "src/parse.py", "src/predict.py",
          "data/processed/numerical_methods/syllabus_topics.csv",
          "data/processed/numerical_methods/question_topics.csv"]
INFO = {"paper": "2026", "year": "2026", "exam_type": "", "group_b_marks": "5",
        "group_c_marks": "10", "marks_imputed": "true", "is_verified_past_paper": "true"}


def check_frozen() -> str:
    """Return the tagged commit, or stop if anything frozen has changed since."""
    commit = subprocess.check_output(["git", "rev-parse", f"{TAG}^{{commit}}"], text=True,
                                     cwd=config.ROOT).strip()
    changed = subprocess.check_output(["git", "diff", "--name-only", TAG, "--", *FROZEN],
                                      text=True, cwd=config.ROOT).split()
    if changed:
        raise RuntimeError(f"Changed since {TAG}: {changed}")
    return commit


def main() -> None:
    """Write the parsed questions (local only) and the proposed topics."""
    print("frozen at", check_frozen())
    with pdfplumber.open(PDF) as pdf:
        pages = [page.extract_text() for page in pdf.pages]
    lines = [x for x in "\n".join(pages).splitlines() if "(SEALED HOLDOUT) Page" not in x]
    rows = parse.parse_questions("\n".join(lines), INFO)
    questions = pd.DataFrame([r | {"subject": SUBJECT, "source_file": PDF.name} for r in rows],
                             columns=parse.QUESTION_COLS)
    TEXT_FOLDER.mkdir(exist_ok=True)
    questions.to_csv(TEXT_FOLDER / "questions.csv", index=False, lineterminator="\n")

    topics = pd.read_csv(FOLDER / "syllabus_topics.csv", dtype=str, keep_default_na=False)
    mapped = mapping.map_questions(questions, topics)
    kinds = questions.set_index("question_id")["question_type"]
    groups = questions.set_index("question_id")["group"]
    out = []
    for row in mapped.to_dict("records"):
        chosen = mapping.choose(row["hybrid"], row["method"])
        out += [{"question_id": row["question_id"], "group": groups[row["question_id"]],
                 "question_type": kinds[row["question_id"]], "topic_id": t, "rank": i,
                 "confidence": mapping.confidence(row["hybrid"], row["method"]),
                 "method": row["method"], "verified": "n"} for i, t in enumerate(chosen, 1)]
    parse.save_csv(out, FOLDER / "holdout_topics.csv", list(out[0]))


if __name__ == "__main__":
    main()
