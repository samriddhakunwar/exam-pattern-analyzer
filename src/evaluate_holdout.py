"""Compare the tagged Dec 2026 predictions with the real paper. Meant to run ONCE.

    python -m src.evaluate_holdout

Metrics and baselines are those of src/backtest.py, which is frozen at the tag. Results go to
reports/holdout/ and an existing result is never replaced.
"""
import io
import subprocess

import pandas as pd

from src import backtest, config, features, scoring
from src.holdout import FOLDER, SUBJECT, TAG, TEXT_FOLDER, check_frozen

OUT = config.ROOT / "reports" / "holdout"


def tagged_csv(name: str) -> pd.DataFrame:
    """A predictions file exactly as it was when tagged."""
    text = subprocess.check_output(["git", "show", f"{TAG}:predictions/{name}"], cwd=config.ROOT)
    return pd.read_csv(io.BytesIO(text))


def question_table(test: pd.DataFrame, ranked: pd.DataFrame, paper: pd.DataFrame) -> pd.DataFrame:
    """Each actual question and topic, with its predicted rank and slot."""
    table = test[["question_id", "group", "question_type", "topic_id", "rank", "topic_marks"]].copy()
    table = table.rename(columns={"rank": "topic_order", "group": "asked_group"})
    by_topic, slots = ranked.set_index("topic_id"), paper.set_index("topic_id")
    table["topic_name"] = table["topic_id"].map(by_topic["topic_name"])
    table["predicted_rank"] = table["topic_id"].map(by_topic["rank"])
    table["predicted_slot"] = table["topic_id"].map("Q" + slots["q_number"].astype(str)).fillna("")
    table["predicted_group"] = table["topic_id"].map(slots["group"]).fillna("")
    table["predicted_type"] = table["topic_id"].map(slots["question_type"]).fillna("")
    return table


def slot_table(test: pd.DataFrame, paper: pd.DataFrame) -> pd.DataFrame:
    """Each predicted slot, with what was actually asked on its topic."""
    kind = test["question_type"].str.split("-").str[0]
    rows = []
    for slot in paper.itertuples():
        asked = test["topic_id"] == slot.topic_id
        rows.append({"slot": f"Q{slot.q_number}", "group": slot.group, "topic_id": slot.topic_id,
                     "method": slot.method, "predicted_type": slot.question_type,
                     "asked_in": ", ".join(test.loc[asked, "question_id"]),
                     "main_topic": bool((asked & (test["rank"] == 1)).any()),
                     "type_match": bool((asked & (kind == slot.question_type)).any()),
                     "group_match": bool((asked & (test["group"] == slot.group)).any())})
    return pd.DataFrame(rows)


def compare_units(test: pd.DataFrame, ranked: pd.DataFrame, paper: pd.DataFrame,
                  topics: pd.DataFrame) -> pd.DataFrame:
    """Marks share (%) per unit: predicted paper, real paper and syllabus hours."""
    units = ranked.set_index("topic_id")["unit"]
    share = pd.DataFrame({
        "predicted": paper.groupby(paper["topic_id"].map(units))["marks"].sum(),
        "actual": test.groupby(test["topic_id"].map(units))["topic_marks"].sum(),
        "syllabus_hours": topics["teaching_hours"].astype(float).groupby(topics["unit"]).sum(),
    }).fillna(0)
    share = 100 * share / share.sum()
    return share.assign(error=share["predicted"] - share["actual"]).rename_axis("unit").reset_index()


def main() -> None:
    """Score once: main 75/25 rule, 50/50 check, and the other topic order for Q11."""
    if OUT.exists():
        raise SystemExit(f"{OUT} exists: the holdout has already been scored")
    commit = check_frozen()
    ranked, paper = tagged_csv("predictions_dec_2026.csv"), tagged_csv("predicted_paper_dec_2026.csv")
    questions = pd.read_csv(TEXT_FOLDER / "questions.csv", dtype=str, keep_default_na=False)
    mapping = pd.read_csv(FOLDER / "holdout_topics.csv", dtype=str, keep_default_na=False)
    if not (mapping["verified"] == "y").all():
        raise SystemExit("The holdout mapping has not been reviewed")
    swapped = mapping.copy()
    q11 = swapped["question_id"] == "P2026-Q11"
    swapped.loc[q11, "rank"] = swapped.loc[q11, "rank"].map({"1": "2", "2": "1"})

    results = []
    for label, labels, split in (("main 75/25", mapping, "main"), ("50/50", mapping, "robustness"),
                                 ("Q11 order swapped", swapped, "main")):
        train, topics = features.load(SUBJECT, split)
        test = features.topic_marks(questions, labels, SUBJECT, split)
        results.append(backtest.evaluate(train, test, topics).assign(run=label))
        if label == "main 75/25":
            # The model scored here must be the one that was tagged.
            table = scoring.rank_topics(features.topic_features(train, topics))
            slots = scoring.fill_slots(table["score"].to_dict(), scoring.group_c_chance(table))
            assert table.index.tolist() == ranked["topic_id"].tolist()
            assert set(slots["B"] + slots["C"]) == set(paper["topic_id"])
            tables = {"questions": question_table(test, ranked, paper),
                      "slots": slot_table(test, paper),
                      "units": compare_units(test, ranked, paper, topics)}
    OUT.mkdir(parents=True)
    tables["metrics"] = pd.concat(results)
    for name, table in tables.items():
        table.round(4).to_csv(OUT / f"{name}.csv", index=False, lineterminator="\n")
        print(f"\n== {name}\n{table.round(3).to_string(index=False)}")
    print("\nscored against", commit)


if __name__ == "__main__":
    main()
