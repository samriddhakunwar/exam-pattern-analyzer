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
