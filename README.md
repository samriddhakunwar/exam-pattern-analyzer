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

## Data source

Question papers: Tribhuvan University, FOHSS (BCA, CACS 251). Copies obtained via Uni
Bytes. Full question text is not redistributed; only derived topic-level data is published.
