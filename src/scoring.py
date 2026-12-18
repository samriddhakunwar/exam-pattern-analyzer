"""Explainable likelihood score, and a predicted paper in the TU format."""
import pandas as pd

from src import config

SLOTS = {"B": range(2, 9), "C": range(9, 12)}  # question numbers in each group
SLOT_MARKS = {"B": 5, "C": 10}
PRIOR_C = 0.3  # 3 of the 10 slots are Group C; used for topics with little or no history


def rank_topics(features: pd.DataFrame) -> pd.DataFrame:
    """Add each feature's contribution, the score and the rank (ties: syllabus order)."""
    table = features.copy()
    for name, weight in config.SCORE_WEIGHTS.items():
        table[f"c_{name}"] = weight * table[name]
    table["score"] = table[[f"c_{name}" for name in config.SCORE_WEIGHTS]].sum(axis=1)
    table = table.sort_values("score", ascending=False, kind="stable")
    table["rank"] = range(1, len(table) + 1)
    table["confidence"] = pd.cut(table["papers_asked"], [-1, 1, 2, 99],
                                 labels=["Low", "Medium", "High"]).astype(str)
    return table


def group_c_chance(features: pd.DataFrame) -> dict[str, float]:
    """Chance that a topic is a Group C question, pulled towards 3 in 10 when data is thin."""
    return ((features["group_c_questions"] + PRIOR_C) / (features["questions"] + 1)).to_dict()


def fill_slots(scores: dict[str, float], chance_c: dict[str, float]) -> dict[str, list[str]]:
    """Group C gets the 3 best topics by score x chance of C, Group B the next 7 by score x
    chance of B. No topic is used twice. Ties keep the order of `scores`."""
    group_c = sorted(scores, key=lambda t: -scores[t] * chance_c[t])[:len(SLOTS["C"])]
    rest = [t for t in scores if t not in group_c]
    group_b = sorted(rest, key=lambda t: -scores[t] * (1 - chance_c[t]))[:len(SLOTS["B"])]
    return {"B": group_b, "C": group_c}


def question_kinds(train: pd.DataFrame) -> dict[tuple[str, str], str]:
    """Most common question kind per (topic, group); '' stands for any topic or any group."""
    kind = train["question_type"].str.split("-").str[0]
    overall = kind.value_counts()
    both = pd.concat([train.assign(kind=kind, topic_id=t, group=g) for t, g in (
        (train["topic_id"], train["group"]), (train["topic_id"], ""), ("", train["group"]))])
    return {key: max(sorted(part.unique()), key=lambda k: ((part == k).sum(), overall[k]))
            for key, part in both.groupby(["topic_id", "group"])["kind"]}


def slot_kind(topic: str, group: str, kinds: dict[tuple[str, str], str]) -> str:
    """The topic's usual kind in that group, else in any group, else the group's usual kind."""
    return kinds.get((topic, group)) or kinds.get((topic, "")) or kinds[("", group)]
