# Exam Pattern Analyzer

Given a syllabus and past exam papers for a subject, this project shows topic trends and
marks weightage, and ranks the topics most likely to appear in the next exam. Each ranking
comes with an explanation and a backtested accuracy figure.

It is a study-planning tool. It does not predict exact questions.

**Status:** questions from 5 Numerical Methods (CACS 252) papers are parsed and mapped to
topics. Predictions come next. Operating System (CACS 251) is paused.

## Setup (Windows, Python 3.11)

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python -m pytest
```

Put the syllabus and papers in `data/raw/<subject>/`, then run a step:

```powershell
python run_pipeline.py extract --subject <subject>
```

## Mapping questions to topics (Numerical Methods)

Each question gets one or two of 35 syllabus topics. Keywords are tried first, and a small
sentence-embedding model handles questions that match none. On 25 gold-labelled questions:

| Method | Main topic correct | Main topic in top two |
|---|---|---|
| Keywords | 20 of 25 (80%) | 24 of 25 (96%) |
| Embeddings | 20 of 25 (80%) | 25 of 25 (100%) |
| Keywords, then embeddings (used) | 20 of 25 (80%) | 24 of 25 (96%) |

Without the 6 labels marked low-confidence, the method used gets 16 of 19 (84%) and 18 of 19
(95%). Every gold question matched a keyword, so the embedding step is not tested here. All
50 mappings were then reviewed, and 5 of the 25 outside the gold set were corrected.

Gold labels were drafted with an AI assistant from the question text and reviewed by me; they
are independent of the project's mapping model. Keywords were written after reading papers
1–5, so accuracy on new papers may be lower. The Dec 2026 holdout is the first unseen test of
the mapping.

**Why mapping is hard**

- **The method is not named (paper 4, Q7).** The question asks for steady-state temperatures
  in a plate and never says "Laplace". It was mapped correctly only because "steady-state
  temperature" had been added as a keyword after reading the papers.
- **One question, several topics (paper 4, Q8).** A short-notes question where students choose
  two of three unrelated subjects. No single topic is right, and the limit of two topics
  leaves one out.

## Data notes (Operating System)

- The data covers 5 papers. Papers 4 and 5 are typed copies that have not been verified as
  real past papers, so results are reported with and without them.
- Papers 4 and 5 print no marks. Their marks are **imputed** from the format of papers 1–3
  (5 per Group B question, 10 per Group C question) and flagged `marks_imputed=true`.
- Group A (multiple choice, 10 marks) is not available for any paper.

## Evaluation plan (Operating System)

Paper 1 (2026) is the newest. The years of papers 2–5 are not known yet.

- **If the years are found:** a rolling backtest predicts each paper from earlier ones only,
  with at least 3 earlier papers (2 for the run on verified papers only).
- **If not:**
  - *Main test:* predict paper 1 from papers 2–5.
  - *Secondary test:* leave-one-paper-out, predicting each paper from the other four. This
    can use later papers to predict earlier ones, so it is not a forecast.
  - Neither uses recency or "due" features, which need the order of the papers.

Any result based on one test paper is labelled **single test, illustrative**.

## Data source

Question papers: Tribhuvan University, FOHSS (BCA, CACS 251 and CACS 252). Copies obtained via Uni
Bytes. Full question text is not redistributed; only derived topic-level data is published.
