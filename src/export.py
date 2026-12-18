"""Publishable data for the app: marks per question and topic, without any question text."""
from src import config, features

COLUMNS = ["question_id", "paper", "group", "question_type", "topic_id", "rank", "topic_marks"]


def run(subject: str) -> None:
    """Write question_marks.csv. The app needs it because questions.csv is never published."""
    marks, _ = features.load(subject)
    out = config.processed_dir(subject) / "question_marks.csv"
    marks[COLUMNS].to_csv(out, index=False, lineterminator="\n")
    print(f"wrote {out.name} ({len(marks)} rows)")
