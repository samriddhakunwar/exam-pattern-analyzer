"""Project paths. Thresholds and default score weights are added by the phases that use them."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"

# Syllabus punctuation that separates topics. Numerical Methods lists one method per comma.
TOPIC_SEPARATORS = {"numerical_methods": ";,"}


def check_subject(subject: str) -> str:
    """Return `subject` if it is a safe folder name (lowercase letters, digits, - and _)."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", subject):
        raise ValueError(f"Invalid subject {subject!r}: use lowercase letters, digits, '-' or '_'")
    return subject


def raw_dir(subject: str) -> Path:
    """Folder holding the real syllabus and past papers of a subject."""
    return RAW_DIR / check_subject(subject)


def processed_dir(subject: str) -> Path:
    """Folder holding the pipeline's CSV output for a subject."""
    return PROCESSED_DIR / check_subject(subject)

# --- Numerical Methods predictions. Fixed before any prediction was scored (docs/decisions.md). ---

# How a two-topic question's marks are shared: (main topic, second topic).
TOPIC_MARK_SPLITS = {"main": (0.75, 0.25), "robustness": (0.5, 0.5)}
# Paper 2 prints marks for each part, so the "main" split uses those instead of 75/25.
PRINTED_TOPIC_MARKS = {
    "numerical_methods": {"P2-Q2": (4, 1), "P2-Q3": (4, 1), "P2-Q9": (8, 2),
                          "P2-Q10": (8, 2), "P2-Q11": (6, 4)},
}
# Score = sum of weight x feature, each feature scaled to 0-1. Not tuned.
SCORE_WEIGHTS = {"frequency": 0.40, "avg_marks": 0.20, "group_c_share": 0.15,
                 "syllabus_weight": 0.25}
TOP_K = (5, 10, 15)
