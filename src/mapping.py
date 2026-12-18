"""Question -> syllabus topic (at most two), with a confidence label.

1. Keywords: a topic scores the number of words in each of its keywords found in the question.
2. Embeddings: cosine similarity between the question and the topic's name and keywords.
3. Hybrid (used): keywords when any match, embeddings for the rest.
Ties go to the topic mentioned last: printed marks such as [1+4] and [2+8] put most marks on
the later part of a question. A second topic is kept if it scores at least half as much
(keywords) or nearly as much (embeddings) as the first.
"""
import re

import numpy as np
import pandas as pd

from src import config, parse
from src.gold import build_sheet

MODEL = "sentence-transformers/all-MiniLM-L6-v2"
KEYWORD_SECOND = 0.5  # second topic's score as a share of the first's
EMBEDDING_MARGIN = 0.05  # largest similarity gap to the first topic
COLUMNS = ["question_id", "topic_id", "rank", "confidence", "method", "concept_only", "verified"]


def normalise(text: str) -> str:
    """Lower case, no punctuation except '/', hyphens as spaces."""
    text = re.sub(r"['’]", "", text.lower())
    return " ".join(re.sub(r"[^\w/]+", " ", text).split())


def keyword_rank(text: str, topics: pd.DataFrame) -> list[tuple[str, float]]:
    """(topic_id, score) of every topic with a keyword in the text, best first."""
    text, found = normalise(text), []
    for topic in topics.itertuples():
        score, last = 0, -1
        for keyword in filter(None, map(normalise, topic.keywords.split(";"))):
            if hits := list(re.finditer(rf"\b{re.escape(keyword)}", text)):
                score += len(keyword.split())
                last = max(last, hits[-1].start())
        if score:
            found.append((topic.topic_id, float(score), last))
    return [(t, s) for t, s, _ in sorted(found, key=lambda f: (-f[1], -f[2]))]


def embedding_ranks(texts: list[str], topics: pd.DataFrame) -> list[list[tuple[str, float]]]:
    """For each text, every (topic_id, cosine similarity), best first."""
    from fastembed import TextEmbedding  # slow import, only needed here

    # ponytail: only the model is cached; cache vectors too if there are ever many questions
    model = TextEmbedding(MODEL, cache_dir=str(config.ROOT / ".cache"))
    unit = lambda rows: (m := np.array(list(model.embed(rows)))) / np.linalg.norm(  # noqa: E731
        m, axis=1, keepdims=True)
    similarity = unit(texts) @ unit((topics["topic_name"] + ": " + topics["keywords"]).tolist()).T
    ids = topics["topic_id"].to_numpy()
    return [[(ids[i], float(row[i])) for i in np.argsort(-row)] for row in similarity]


def choose(ranked: list[tuple[str, float]], method: str) -> list[str]:
    """The first topic, plus the second if it scores close enough."""
    if len(ranked) < 2:
        return [t for t, _ in ranked]
    (first, best), (second, score) = ranked[:2]
    close = score >= KEYWORD_SECOND * best if method == "keyword" else \
        best - score <= EMBEDDING_MARGIN
    return [first, second] if close else [first]


def map_questions(questions: pd.DataFrame, topics: pd.DataFrame) -> pd.DataFrame:
    """One row per question: the ranked topics of each method, and the hybrid choice."""
    sheet = build_sheet(questions, [])
    active = topics[topics["active"] == "y"]
    sheet["keyword"] = [keyword_rank(t, active) for t in sheet["text"]]
    sheet["embedding"] = embedding_ranks(sheet["text"].tolist(), active)
    sheet["method"] = ["keyword" if k else "embedding" for k in sheet["keyword"]]
    sheet["hybrid"] = [row[row["method"]] for _, row in sheet.iterrows()]
    return sheet[["question_id", "text", "keyword", "embedding", "method", "hybrid"]]


def confidence(ranked: list[tuple[str, float]], method: str) -> str:
    """low: no method named. medium: two topics score the same. high: clear first topic."""
    if method == "embedding":
        return "low"
    return "medium" if len(ranked) > 1 and ranked[0][1] == ranked[1][1] else "high"


def evaluate(mapped: pd.DataFrame, gold: pd.DataFrame) -> pd.DataFrame:
    """Accuracy of each method on the gold labels, with and without low-confidence labels."""
    rows = []
    joined = gold.merge(mapped, on="question_id", validate="one_to_one")
    for label, part in (("all labels", joined), ("without low-confidence labels",
                                                 joined[joined["notes"] != "low-confidence"])):
        for method in ("keyword", "embedding", "hybrid"):
            top1 = top2 = hit = predicted = actual = 0
            for row in part.to_dict("records"):
                ranked = row[method]
                used = row["method"] if method == "hybrid" else method
                truth = {row["topic_id"], row["topic_id_2"]} - {""}
                chosen = choose(ranked, used)
                top1 += bool(ranked) and ranked[0][0] == row["topic_id"]
                top2 += row["topic_id"] in [t for t, _ in ranked[:2]]
                hit += len(truth & set(chosen))
                predicted += len(chosen)
                actual += len(truth)
            n = len(part)
            rows.append({"gold_set": label, "method": method, "questions": n,
                         "top1_correct": top1, "top1_accuracy": round(top1 / n, 3),
                         "top2_correct": top2, "top2_accuracy": round(top2 / n, 3),
                         "topic_precision": round(hit / max(predicted, 1), 3),
                         "topic_recall": round(hit / actual, 3)})
    return pd.DataFrame(rows)


def is_concept_only(text: str, kind: str) -> str:
    """'y' if the question only asks to define, explain or compare (no derivation)."""
    return "y" if kind.startswith("theory") and not re.search(r"\bderive\b", text, re.I) else "n"


def run(subject: str) -> None:
    """Map every question; gold labels replace the model's answer where they exist."""
    folder = config.processed_dir(subject)
    read = lambda name: pd.read_csv(folder / name, dtype=str, keep_default_na=False)  # noqa: E731
    questions, topics = read("questions.csv"), read("syllabus_topics.csv")
    mapped = map_questions(questions, topics)
    gold = {}
    if (folder / "gold_labels.csv").exists():
        labels = read("gold_labels.csv")
        result = evaluate(mapped, labels)
        result.to_csv(folder / "mapping_accuracy.csv", index=False, lineterminator="\n")
        print(result.to_string(index=False))
        gold = {g["question_id"]: g for g in labels.to_dict("records")}
    kinds = dict(zip(questions["question_id"], questions["question_type"]))

    rows = []
    for row in mapped.to_dict("records"):
        qid = row["question_id"]
        chosen, sure, how = (choose(row["hybrid"], row["method"]),
                             confidence(row["hybrid"], row["method"]), row["method"])
        if label := gold.get(qid):
            chosen = [t for t in (label["topic_id"], label["topic_id_2"]) if t]
            sure, how = ("low" if label["notes"] else "high"), "gold"
        rows += [{"question_id": qid, "topic_id": t, "rank": str(i), "confidence": sure,
                  "method": how, "concept_only": is_concept_only(row["text"], kinds[qid]),
                  "verified": "y" if label else "n"} for i, t in enumerate(chosen, 1)]
    parse.save_csv(rows, folder / "question_topics.csv", COLUMNS)
