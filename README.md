# Exam Pattern Analyzer

Given a syllabus and past exam papers for a subject, this project shows topic trends and
marks weightage, and ranks the topics most likely to appear in the next exam. Each ranking
comes with an explanation and a backtested accuracy figure.

It is a study-planning tool. It does not predict exact questions.

**Status:** project setup. No results yet.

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

## Data notes

- The data covers 5 papers. Papers 4 and 5 are typed copies that have not been verified as
  real past papers, so results are reported with and without them.
- Papers 4 and 5 print no marks. Their marks are **imputed** from the format of papers 1–3
  (5 per Group B question, 10 per Group C question) and flagged `marks_imputed=true`.
- Group A (multiple choice, 10 marks) is not available for any paper.

## Evaluation plan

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
