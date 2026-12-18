"""Write the Dec 2026 predictions: every topic ranked, and a predicted paper in the TU format.

Sample questions are original templates in the style of past papers. They illustrate a slot;
they are not a forecast of the wording.
"""
from difflib import SequenceMatcher

import pandas as pd

from src import config, features, scoring
from src.mapping import normalise

OUT_DIR = config.ROOT / "predictions"
SUBJECT = "numerical_methods"
MAX_SIMILARITY = 0.8  # a sample question closer than this to a past one is rejected

# (topic, kind) -> sample question
TEMPLATES = {
    ("N01", "numerical"): "Define absolute, relative and percentage error. If 22.4567 is rounded "
                          "to 22.46, find its absolute and relative errors.",
    ("N02", "numerical"): "Use the bisection method to find the root of x³ + x − 5 = 0 that lies "
                          "between 1 and 2, correct to two decimal places.",
    ("N04", "numerical"): "Explain the Newton-Raphson method and the conditions under which it "
                          "fails. Use it to find a root of cos x − x = 0, correct to four decimal "
                          "places, starting from x = 0.5.",
    ("N08", "theory"): "State Newton's backward difference interpolation formula. Explain, with a "
                       "difference table, when you would choose it instead of the forward formula.",
    ("N11", "numerical"): "What is regression? Fit the line y = a + bx to the data below by least "
                          "squares and estimate y at x = 6. (x: 1, 2, 3, 4, 5; "
                          "y: 3.1, 4.9, 7.2, 8.8, 11.1)",
    ("N20", "numerical"): "Solve by the Gauss-Jordan method: x + 2y + z = 8, 2x + 3y + 4z = 20, "
                          "4x + 3y + 2z = 16.",
    ("N21", "numerical"): "How does LU factorization solve a linear system? Apply Doolittle's "
                          "method to 2x + y + z = 7, 4x + 3y + z = 13, 2x + 3y + 5z = 23.",
    ("N28", "numerical"): "Given dy/dx = x − y and y(0) = 2, estimate y(0.3) by Euler's method "
                          "with step size 0.1.",
    ("N34", "numerical"): "A square plate is divided into 3 × 3 equal cells. Its top edge is kept "
                          "at 100°C and the other three edges at 0°C. Use Laplace's equation to "
                          "find the temperature at the four interior points.",
    ("N35", "numerical"): "Solve ∇²u = x + y on the square 0 ≤ x, y ≤ 3 with u = 0 on the "
                          "boundary, using a grid of step size 1.",
}


def build(split: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(all topics ranked, predicted slots), from all past papers."""
    train, topics = features.load(SUBJECT, split)
    table = features.topic_features(train, topics)
    ranked = scoring.rank_topics(table)
    chance = scoring.group_c_chance(table)
    slots = scoring.fill_slots(ranked["score"].to_dict(), chance)
    kinds = scoring.question_kinds(train)
    rows = []
    for group, chosen in slots.items():
        for number, topic in zip(scoring.SLOTS[group], sorted(chosen)):  # syllabus order
            rows.append({"group": group, "q_number": number, "marks": scoring.SLOT_MARKS[group],
                         "topic_id": topic, "method": ranked.at[topic, "topic_name"],
                         "question_type": scoring.slot_kind(topic, group, kinds),
                         "topic_rank": ranked.at[topic, "rank"],
                         "confidence": ranked.at[topic, "confidence"]})
    paper = pd.DataFrame(rows)
    slot_of = {t: f"{g}" for g, chosen in slots.items() for t in chosen}
    ranked["predicted_group"] = [slot_of.get(t) or ("C" if chance[t] >= 0.5 else "B")
                                 for t in ranked.index]
    number_of = dict(zip(paper["topic_id"], "Q" + paper["q_number"].astype(str)))
    ranked["predicted_slot"] = [number_of.get(t, "") for t in ranked.index]
    return ranked, paper


def most_similar(sample: str, past: pd.DataFrame) -> tuple[float, str]:
    """(similarity 0-1, question_id) of the closest past question."""
    return max((SequenceMatcher(None, normalise(sample), normalise(text)).ratio(), qid)
               for qid, text in zip(past["question_id"], past["text"]))


def paper_markdown(paper: pd.DataFrame) -> str:
    """The predicted paper as a readable document."""
    lines = ["# Numerical Methods (CACS 252): predicted paper, Dec 2026", "",
             "> **Predicted paper, not an official exam.** It was produced by a scoring model from "
             "the syllabus and 5 past papers. The topics are the prediction; the questions are "
             "original examples of how each topic could be asked.", "",
             "Format: BCA Semester IV, Full Marks 60, Time 3 hours. Group A (10 multiple-choice "
             "marks) is not predicted, because no past paper in the data includes it.", ""]
    rules = {"B": "Attempt any SIX questions. [6×5 = 30]", "C": "Attempt any TWO questions. [2×10 = 20]"}
    for group, part in paper.groupby("group"):
        lines += [f"## Group {group}", "", f"*{rules[group]}*", ""]
        for row in part.itertuples():
            lines += [f"**{row.q_number}.** {row.sample_question} **[{row.marks}]**  ",
                      f"*{row.topic_id} {row.method} · {row.question_type} · topic rank "
                      f"{row.topic_rank} · {row.confidence.lower()} confidence*", ""]
    return "\n".join(lines)


def run(subject: str) -> None:
    """Write predictions_dec_2026.csv and predicted_paper_dec_2026.{csv,md}."""
    if subject != SUBJECT:
        raise NotImplementedError(f"predict: only set up for {SUBJECT}")
    ranked, paper = build("main")
    paper["sample_question"] = [TEMPLATES[key] for key in zip(paper["topic_id"], paper["question_type"])]
    past = pd.read_csv(config.processed_dir(subject) / "questions.csv", dtype=str,
                       keep_default_na=False)
    for row in paper.itertuples():
        similarity, qid = most_similar(row.sample_question, past)
        print(f"Q{row.q_number}: closest past question {qid}, similarity {similarity:.2f}")
        if similarity >= MAX_SIMILARITY:
            raise ValueError(f"Sample question for Q{row.q_number} is too close to {qid}")

    OUT_DIR.mkdir(exist_ok=True)
    columns = ["rank", "topic_name", "unit", "score",
               *(f"c_{name}" for name in config.SCORE_WEIGHTS), "papers_asked",
               "predicted_group", "predicted_slot", "confidence"]
    ranked[columns].round(4).to_csv(OUT_DIR / "predictions_dec_2026.csv", lineterminator="\n")
    paper.to_csv(OUT_DIR / "predicted_paper_dec_2026.csv", index=False, lineterminator="\n")
    (OUT_DIR / "predicted_paper_dec_2026.md").write_text(
        paper_markdown(paper), encoding="utf-8", newline="\n")

    other, other_paper = build("robustness")
    for k in config.TOP_K:
        same = len(set(ranked.index[:k]) & set(other.index[:k]))
        print(f"50/50 marks rule: {same} of the top {k} topics are the same")
    slots = lambda p: set(zip(p["group"], p["topic_id"]))  # noqa: E731
    print("50/50 marks rule, predicted paper: only 75/25", sorted(slots(paper) - slots(other_paper)),
          "only 50/50", sorted(slots(other_paper) - slots(paper)))
