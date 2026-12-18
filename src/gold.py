"""Gold set: a sheet of questions to label by hand, made before any mapping model runs.

    python -m src.gold --subject operating_system --exclude P1-Q8 P2-Q6
"""
import argparse
from collections.abc import Collection

import pandas as pd

from src import config

LABELS = ["topic_id", "topic_id_2", "topic_id_3"]


def build_sheet(questions: pd.DataFrame, exclude: Collection[str]) -> pd.DataFrame:
    """Whole questions (sub-parts joined to their question) with empty label columns."""
    whole = questions[questions["parent_id"] == ""]
    if unknown := set(exclude) - set(whole["question_id"]):
        raise ValueError(f"Unknown question IDs: {sorted(unknown)}")
    parts = questions[questions["parent_id"] != ""].groupby("parent_id")["text"].agg(" | ".join)
    sheet = whole.loc[~whole["question_id"].isin(exclude), ["question_id", "text", "marks"]].copy()
    extra = sheet["question_id"].map(parts)
    sheet["text"] = sheet["text"].where(extra.isna(), sheet["text"] + " | " + extra.fillna(""))
    for column in [*LABELS, "notes"]:
        sheet[column] = ""
    return sheet


def main() -> None:
    """Write gold_sheet.csv (git-ignored: it has question text); never replace an existing one."""
    parser = argparse.ArgumentParser(description="Create the hand-labelling sheet")
    parser.add_argument("--subject", required=True)
    parser.add_argument("--exclude", nargs="*", default=[], help="question IDs to leave out")
    args = parser.parse_args()
    folder = config.processed_dir(args.subject)
    out = folder / "gold_sheet.csv"
    if out.exists():
        parser.error(f"{out} already exists and may hold your labels, so it was not replaced")
    questions = pd.read_csv(folder / "questions.csv", dtype=str, keep_default_na=False)
    sheet = build_sheet(questions, args.exclude)
    sheet.to_csv(out, index=False, encoding="utf-8-sig")  # -sig so Excel reads it as UTF-8
    print(f"wrote {out.name}: {len(sheet)} questions to label")


if __name__ == "__main__":
    main()
