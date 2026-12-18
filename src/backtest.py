"""Leave-one-paper-out check: predict each past paper from the others, against baselines.

Paper order is unknown, so this is not a forecast. It shows how stable topics are.

Metrics (one paper):
  hit@k          share of the topics asked that are in the top k
  coverage@k     share of the paper's marks on the top-k topics
  slots_asked    predicted slots whose topic was asked anywhere (of 10; _b of 7; _c of 3)
  method_match   predicted slots whose topic was the MAIN topic of a question
  type_match     slots whose topic was asked with the predicted kind of question
  group_match    slots whose topic was asked in the predicted group (_c: 10-mark slots only)
  unit_mae       mean absolute error of marks share per unit, in percentage points
"""
import random
from collections import defaultdict

import pandas as pd

from src import config, features, scoring

SHUFFLES = 1000
SEED = 2026


def describe_paper(rows: pd.DataFrame, units: dict[str, str]) -> dict:
    """What a paper really asked, in a form that is quick to score against."""
    marks, unit_share = defaultdict(float), defaultdict(float)
    kinds, groups = defaultdict(set), defaultdict(set)
    total = rows["topic_marks"].sum()
    for r in rows.itertuples():
        marks[r.topic_id] += r.topic_marks / total
        unit_share[units[r.topic_id]] += 100 * r.topic_marks / total
        kinds[r.topic_id].add(r.question_type.split("-")[0])
        groups[r.topic_id].add(r.group)
    return {"marks": dict(marks), "units": dict(unit_share), "kinds": dict(kinds),
            "groups": dict(groups), "main": set(rows.loc[rows["rank"] == 1, "topic_id"])}


def slot_units(slots: dict[str, list[str]], units: dict[str, str]) -> dict[str, float]:
    """Marks share per unit (%) of a predicted paper."""
    share, total = defaultdict(float), sum(scoring.SLOT_MARKS[g] * len(t) for g, t in slots.items())
    for group, chosen in slots.items():
        for topic in chosen:
            share[units[topic]] += 100 * scoring.SLOT_MARKS[group] / total
    return share


def score_prediction(order: list[str], slots: dict[str, list[str]], kind_of: dict,
                     unit_share: dict[str, float], actual: dict,
                     all_units: list[str]) -> dict[str, float]:
    """All metrics for one ranking and its predicted paper."""
    marks, result = actual["marks"], {}
    for k in config.TOP_K:
        top = [t for t in order[:k] if t in marks]
        result[f"hit@{k}"] = len(top) / len(marks)
        result[f"coverage@{k}"] = sum(marks[t] for t in top)
    asked = [(t, g) for g, chosen in slots.items() for t in chosen if t in marks]
    result["slots_asked"] = len(asked)
    result["slots_asked_b"] = sum(g == "B" for _, g in asked)
    result["slots_asked_c"] = sum(g == "C" for _, g in asked)
    result["method_match"] = sum(t in actual["main"] for t, _ in asked)
    result["type_match"] = sum(
        scoring.slot_kind(t, g, kind_of) in actual["kinds"][t] for t, g in asked)
    result["group_match"] = sum(g in actual["groups"][t] for t, g in asked)
    result["group_match_c"] = sum(g == "C" and "C" in actual["groups"][t] for t, g in asked)
    result["unit_mae"] = sum(abs(unit_share.get(u, 0) - actual["units"].get(u, 0))
                             for u in all_units) / len(all_units)
    return result


def evaluate(train: pd.DataFrame, test: pd.DataFrame, topics: pd.DataFrame) -> pd.DataFrame:
    """Model and baselines, trained on `train` and scored on the paper(s) in `test`.

    Baselines have many ties, so each is averaged over 1000 random orders of tied topics.
    """
    table = features.topic_features(train, topics)
    ranked = scoring.rank_topics(table)
    units = table["unit"].to_dict()
    all_units = sorted(set(units.values()))
    actual = describe_paper(test, units)
    kinds = scoring.question_kinds(train)
    no_history = {key: kind for key, kind in kinds.items() if key[0] == ""}
    flat = dict.fromkeys(units, scoring.PRIOR_C)
    chance = scoring.group_c_chance(table)
    hours = (100 * table.groupby("unit")["hours"].sum() / table["hours"].sum()).to_dict()

    model = ranked["score"].to_dict()
    slots = scoring.fill_slots(model, chance)
    results = {"model": score_prediction(list(model), slots, kinds, slot_units(slots, units),
                                         actual, all_units)}
    baselines = {  # score per topic, chance of Group C, usual question kinds, unit shares
        "random": (dict.fromkeys(units, 1.0), flat, no_history, None),
        "syllabus hours": (table["hours"].to_dict(), flat, no_history, hours),
        "frequency": ((table["frequency"] + 1e-9).to_dict(), chance, kinds, None),
    }
    shuffler = random.Random(SEED)
    for name, (scores, chance_c, kind_of, unit_share) in baselines.items():
        total: dict[str, float] = defaultdict(float)
        ids = list(scores)
        for _ in range(SHUFFLES):
            shuffler.shuffle(ids)
            order = sorted(ids, key=lambda t: -scores[t])
            slots = scoring.fill_slots({t: scores[t] for t in order}, chance_c)
            for metric, value in score_prediction(
                    order, slots, kind_of, unit_share or slot_units(slots, units), actual,
                    all_units).items():
                total[metric] += value / SHUFFLES
        results[name] = total
    return pd.DataFrame(results).T.rename_axis("method").reset_index()


def leave_one_out(subject: str, split: str) -> pd.DataFrame:
    """Predict every past paper from the other ones."""
    rows, topics = features.load(subject, split)
    return pd.concat([evaluate(rows[rows["paper"] != p], rows[rows["paper"] == p], topics)
                      .assign(split=split, paper=p) for p in sorted(rows["paper"].unique())])


def run(subject: str) -> None:
    """Write leave_one_out.csv (both marks rules) and print the averages."""
    result = pd.concat([leave_one_out(subject, s) for s in config.TOPIC_MARK_SPLITS])
    out = config.processed_dir(subject) / "leave_one_out.csv"
    result.round(4).to_csv(out, index=False, lineterminator="\n")
    metrics = [c for c in result.columns if c not in ("method", "split", "paper")]
    mean = result.groupby(["split", "method"], sort=False)[metrics].mean().round(3)
    print(mean.T.to_string())
