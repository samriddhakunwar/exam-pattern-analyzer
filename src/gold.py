"""Gold set: a sheet of questions to label by hand, made before any mapping model runs.

    python -m src.gold --subject operating_system --exclude P1-Q8 P2-Q6
    python -m src.gold --subject numerical_methods --per-paper 5 --topics 2
"""
import argparse
from collections.abc import Collection

import pandas as pd

from src import config

LABELS = ["topic_id", "topic_id_2", "topic_id_3"]
SEED = 2026  # fixed, so the random sample can be reproduced


def build_sheet(questions: pd.DataFrame, exclude: Collection[str], per_paper: int | None = None,
                topics: int = len(LABELS)) -> pd.DataFrame:
    """Whole questions (sub-parts joined to their question) with empty label columns.

    `per_paper` takes a random sample of that many questions from each paper.
    """
    whole = questions[questions["parent_id"] == ""]
    if unknown := set(exclude) - set(whole["question_id"]):
        raise ValueError(f"Unknown question IDs: {sorted(unknown)}")
    parts = questions[questions["parent_id"] != ""].groupby("parent_id")["text"].agg(" | ".join)
    whole = whole[~whole["question_id"].isin(exclude)]
    if per_paper:
        whole = whole.groupby("paper").sample(n=per_paper, random_state=SEED).sort_index()
    sheet = whole[["question_id", "text", "marks"]].copy()
    sheet["text"] = [" | ".join(filter(None, [text, parts.get(qid)]))
                     for qid, text in zip(sheet["question_id"], sheet["text"])]
    for column in [*LABELS[:topics], "notes"]:
        sheet[column] = ""
    return sheet


def main() -> None:
    """Write gold_sheet.csv (git-ignored: it has question text); never replace an existing one."""
    parser = argparse.ArgumentParser(description="Create the hand-labelling sheet")
    parser.add_argument("--subject", required=True)
    parser.add_argument("--exclude", nargs="*", default=[], help="question IDs to leave out")
    parser.add_argument("--per-paper", type=int, help="random sample size per paper (default: all)")
    parser.add_argument("--topics", type=int, default=len(LABELS), choices=range(1, len(LABELS) + 1),
                        help="most topics a question can have")
    args = parser.parse_args()
    folder = config.processed_dir(args.subject)
    out = folder / "gold_sheet.csv"
    if out.exists():
        parser.error(f"{out} already exists and may hold your labels, so it was not replaced")
    questions = pd.read_csv(folder / "questions.csv", dtype=str, keep_default_na=False)
    sheet = build_sheet(questions, args.exclude, args.per_paper, args.topics)
    sheet.to_csv(out, index=False, encoding="utf-8-sig")  # -sig so Excel reads it as UTF-8
    print(f"wrote {out.name}: {len(sheet)} questions to label")


if __name__ == "__main__":
    main()
