# Exam Pattern Analyzer

[![tests](https://github.com/samriddhakunwar/exam-pattern-analyzer/actions/workflows/tests.yml/badge.svg)](https://github.com/samriddhakunwar/exam-pattern-analyzer/actions/workflows/tests.yml)

Given a syllabus and past exam papers for a subject, this project shows topic trends and
marks weightage, and ranks the topics most likely to appear in the next exam. Each ranking
comes with an explanation and a backtested accuracy figure.

It is a study-planning tool. It does not predict exact questions.

**Status:** questions from 5 Numerical Methods (CACS 252) papers are parsed and mapped to
topics, and predictions for the Dec 2026 paper were frozen and then
[compared with the real paper](#holdout-test-dec-2026). Operating System (CACS 251) is paused.

**Live demo:** coming soon. Until then, see [Setup](#setup-windows-python-311) to run it locally.

![Overview page of the app](reports/figures/app_overview.png)

## Results in short

- **Matching questions to topics:** the main topic was right for 20 of 25 labelled questions (80%),
  and for 7 of 10 on a new paper.
- **Dec 2026 test:** 6 of 10 predicted topics were asked, against 4.7 for simply counting past topics
  and 3.2 for random picking.
- **What that means:** this was one paper and not a fully blind test. There is no good evidence yet
  that the model beats simple counting. [Details](#holdout-test-dec-2026)

## How it works

```mermaid
flowchart LR
    A[Syllabus and<br>past papers, PDF] --> B[Extract text]
    B --> C[Parse questions,<br>marks and topics]
    C --> D[Match questions<br>to topics]
    D --> E[Review<br>by hand]
    E --> F[Features<br>and score]
    F --> G[Check against<br>baselines]
    F --> H[Freeze<br>predictions]
    H --> I[Compare with<br>the real paper]
    G --> J[Streamlit app]
    I --> J
```

Each step is a small module in `src/` that reads and writes CSV files, so every result can be traced
back. Data decisions and their reasons are in [docs/decisions.md](docs/decisions.md).

**Built with:** Python 3.11, pandas, pdfplumber (PDF text), fastembed (sentence embeddings),
Streamlit and Altair (app), matplotlib (notebook charts), pytest and GitHub Actions (tests).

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

## The app

```powershell
streamlit run app/streamlit_app.py
```

| Page | What it shows |
|---|---|
| Overview | Marks per unit in each paper, marks against teaching hours, topics never asked |
| Topic heatmap | Marks per topic in each paper, with unit and question type filters |
| Predictions | The frozen Dec 2026 ranking, why each topic has its rank, and the predicted paper |
| Model accuracy | The Dec 2026 test and the check on past papers, against three baselines |
| Upload your own (beta) | Reads a syllabus and papers (PDF), lets you correct the topics, then shows the same charts |
| Methodology | Data, matching, score and limitations |

![Topic heatmap page](reports/figures/app_heatmap.png)

![Model accuracy page](reports/figures/app_accuracy.png)

Uploads are processed in memory and not saved. They need selectable text and the Tribhuvan
University layout (Group B, Group C). Rankings for uploaded subjects are not tested.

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
1–5, so accuracy on new papers may be lower. On the Dec 2026 paper, the first one not used to
write the keywords, the main topic was right for 7 of 10 questions before review.

**Why mapping is hard**

- **The method is not named (paper 4, Q7).** The question asks for steady-state temperatures
  in a plate and never says "Laplace". It was mapped correctly only because "steady-state
  temperature" had been added as a keyword after reading the papers.
- **One question, several topics (paper 4, Q8).** A short-notes question where students choose
  two of three unrelated subjects. No single topic is right, and the limit of two topics
  leaves one out.

## Predictions for Dec 2026 (Numerical Methods)

- [Predicted paper](predictions/predicted_paper_dec_2026.md) (not an official exam)
- [All 35 topics ranked](predictions/predictions_dec_2026.csv), with what each feature adds
- [Analysis notebook](notebooks/eda_numerical_methods.ipynb)

Score = 0.40 × share of papers with the topic + 0.25 × teaching hours + 0.20 × average marks +
0.15 × share of its questions in Group C. The weights were set by judgement before any result
was seen, and were not tuned.

**Leave-one-paper-out check.** Each of the 5 papers is predicted from the other 4 (averages):

| | Topics asked that were in the top 10 | Marks covered by the top 10 | Predicted slots asked (of 10) |
|---|---|---|---|
| **Model** | 38% | 40% | 5.2 |
| Frequency only | 41% | 40% | 5.4 |
| Syllabus hours only | 34% | 36% | 4.5 |
| Random | 29% | 29% | 3.8 |

**The model beats random, but is not clearly better than counting how often each topic
appears.** With 5 papers, the differences are too small to mean much. The years are unknown, so
later papers may be used to predict earlier ones: this shows how stable topics are, not how well
the model forecasts. Splitting two-topic marks 50/50 instead of 75/25 does not change this
conclusion.

![Marks per topic in each paper](reports/figures/nm_topic_heatmap.png)

Marks are printed only in paper 2. For the other papers they are imputed (5 per Group B question,
10 per Group C). Papers 3–5 are typed copies that have not been verified as real past papers.

## Holdout test (Dec 2026)

The predictions were frozen at the tag `predictions-dec-2026`, then compared once with the real
paper. **6 of the 10 predicted topics were asked.**

| | Predicted topics asked (of 10) | Marks covered by the top 10 | Asked topics in the top 15 | Error in marks share per unit (points, lower is better) |
|---|---|---|---|---|
| **Model** | 6 | 42% | 55% | 7.7 |
| Frequency only | 4.7 | 38% | 59% | 10.9 |
| Syllabus hours only | 3.8 | 37% | 55% | 2.0 |
| Random | 3.2 | 29% | 43% | 9.2 |

**There is no good evidence yet that the model beats simply counting how often topics appear.**

- **One paper:** a single question more or less would change these figures noticeably.
- **Not fully blind:** I had sat this exam before the project started. The AI assistant that wrote
  the Numerical Methods plan, drafted the gold labels and advised on the weights had also seen the
  paper. The predictions were built by a separate AI coding assistant that had not opened it.
- **Depends on the marks rule:** with 50/50 sharing, the model gets 5 topics and covers the same
  marks in the top 10 as frequency.
- **Missed:** no integration question was predicted, but Simpson's 3/8 was asked for 10 marks.

The [full report](reports/holdout_report_dec_2026.md) has every question, all measures and who had
seen the paper. The same results are on the app's accuracy page:
`streamlit run app/streamlit_app.py`.

## Limitations

- **Very little data:** 5 past papers and one test paper. Small differences mean little.
- **Not a fully blind test:** see [who had seen the paper](reports/holdout_report_dec_2026.md#who-had-seen-the-paper).
- **Unknown exam years:** recent papers cannot be given more weight, and trends over time cannot be
  shown.
- **Unverified papers:** papers 3–5 are typed copies that may not be real past papers.
- **Imputed marks:** only paper 2 prints marks per question.
- **Examiners choose freely:** a new syllabus or a new examiner can break any pattern.

## Future work

- Find more verified papers with known years, then run a true year-by-year backtest.
- Test predictions for another paper that nobody involved has seen.
- Match abbreviations and misspellings ("RK", "poison's"), which caused errors on the new paper.
- Finish Operating System as a second subject.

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
