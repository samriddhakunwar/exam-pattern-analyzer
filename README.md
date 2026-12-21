# Exam Pattern Analyzer

[![tests](https://github.com/samriddhakunwar/exam-pattern-analyzer/actions/workflows/tests.yml/badge.svg)](https://github.com/samriddhakunwar/exam-pattern-analyzer/actions/workflows/tests.yml)

**Which topics should I study first?** Given a syllabus and past exam papers, this project shows
how often each topic is asked and how many marks it carries, and ranks the topics most likely to
appear in the next exam. Rankings are explained and checked against simple baselines. It is a
study-planning tool and does not predict exact questions.

**[Open the live demo](https://exam-pattern-analyzer.streamlit.app)** (it may take a minute to wake up)

![Walkthrough of the app](docs/media/demo.gif)

*1-minute walkthrough (sped up). [Full video, MP4](docs/media/demo.mp4)*

**Contents:** [Key results](#key-results) · [How it works](#how-it-works) · [The app](#the-app) ·
[Run it yourself](#run-it-yourself) · [Project structure](#project-structure) ·
[Method and evaluation](#method-and-evaluation) · [What I learned](#what-i-learned) ·
[Limitations](#limitations) ·
[Future work](#future-work) · [Data source](#data-source)

## Key results

The subject is Numerical Methods (CACS 252): 5 past papers, 50 questions and 35 syllabus topics.
Predictions for the Dec 2026 paper were frozen at a git tag, then compared once with the real paper.

| Question | Answer |
|---|---|
| Were the predicted topics asked? | **6 of 10** were, against 4.7 for counting past topics and 3.2 for random picking |
| Is the model better than simple counting? | **Not shown.** On past papers, counting did about as well (5.4 of 10, against 5.2) |
| Are questions matched to the right topic? | Main topic right for **20 of 25** labelled questions (80%), and 7 of 10 on the new paper |
| Do marks follow teaching hours? | Mostly. Each unit's share of marks is within 4 points of its share of hours |

This was one test paper and **not a fully blind test**, because I had already sat the exam.
[Details below](#holdout-test-dec-2026).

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

Each step is a small module that reads and writes plain files, so results can be traced back. Data
decisions and their reasons are logged in [docs/decisions.md](docs/decisions.md).

**Built with:** Python 3.11, pandas, pdfplumber (PDF text), fastembed (sentence embeddings),
Streamlit and Altair (app), matplotlib (notebook charts), pytest and GitHub Actions (tests).

## The app

| Page | What it shows |
|---|---|
| Overview | Marks per unit in each paper, marks against teaching hours, topics never asked |
| Topic heatmap | Marks per topic in each paper, with unit and question type filters |
| Predictions | The frozen Dec 2026 ranking, why each topic has its rank, and the predicted paper |
| Model accuracy | The Dec 2026 test and the check on past papers, against three baselines |
| Upload your own (beta) | Reads a syllabus and papers (PDF), lets you correct the topics, then shows the same charts |
| Methodology | Data, matching, score and limitations |

Uploads are processed in memory and not saved. They need selectable text and the Tribhuvan
University layout (Group B, Group C). Rankings for uploaded subjects are not tested.

<details>
<summary>More screenshots</summary>

![Overview page of the app](reports/figures/app_overview.png)

![Topic heatmap page](reports/figures/app_heatmap.png)

![Model accuracy page](reports/figures/app_accuracy.png)

</details>

## Run it yourself

These commands are for Windows PowerShell and need Python 3.11. The app works straight after
cloning, because the topic-level data is in the repository.

```powershell
git clone https://github.com/samriddhakunwar/exam-pattern-analyzer.git
cd exam-pattern-analyzer
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
streamlit run app/streamlit_app.py
```

Run the tests with `python -m pytest`.

To re-record the demo, start the app with
`streamlit run app/streamlit_app.py --client.toolbarMode viewer`, then run
`python scripts/record_demo.py` (needs Playwright with Chromium, and ffmpeg).

### The pipeline

The pipeline needs the original PDFs, which are not in the repository. Put your own in
`data/raw/<subject>/`, then run one step at a time:

```powershell
python run_pipeline.py extract --subject <subject>
```

| Step | What it does |
|---|---|
| `extract` | Reads the text from the PDFs |
| `parse` | Splits it into papers, questions, marks and syllabus topics |
| `map` | Matches each question to one or two topics |
| `features` | Calculates each topic's frequency, marks and teaching hours |
| `backtest` | Predicts each past paper from the others and compares with the baselines |
| `predict` | Ranks the topics and writes the predicted paper (Numerical Methods only) |
| `export` | Writes the question data the app needs, without question text |

Review the topics after `parse` and the matches after `map` before going on.

## Project structure

```text
app/              Streamlit pages
src/              Pipeline steps, scoring and evaluation
tests/            Automated tests
data/raw/         Syllabus and papers (not published)
data/processed/   Topics, marks and matches, by question ID
notebooks/        Analysis notebooks
predictions/      Frozen Dec 2026 predictions
reports/          Holdout report and figures
docs/             Decision log and plan
run_pipeline.py   Runs the pipeline steps
```

## Method and evaluation

### Matching questions to topics

Each question gets one or two of 35 syllabus topics. Keywords are tried first, and a small
sentence-embedding model handles questions that match none. On 25 gold-labelled questions:

| Method | Main topic correct | Main topic in top two |
|---|---|---|
| Keywords | 20 of 25 (80%) | 24 of 25 (96%) |
| Embeddings | 20 of 25 (80%) | 25 of 25 (100%) |
| **Keywords, then embeddings (used)** | 20 of 25 (80%) | 24 of 25 (96%) |

- **Uncertain labels:** without the 6 labels marked low-confidence, the method used gets 16 of 19
  (84%) and 18 of 19 (95%).
- **Not tested here:** every gold question matched a keyword, so these figures say nothing about the
  embedding step.
- **Review:** all 50 matches were then reviewed, and 5 of the 25 outside the gold set were corrected.
- **How the labels were made:** an AI assistant drafted them from the question text and I reviewed
  them. They are independent of the project's matching model.
- **New papers:** the keywords were written after reading papers 1–5, so accuracy may be lower
  elsewhere. On the Dec 2026 paper, 7 of 10 main topics were right before review.

<details>
<summary>Why matching is hard: two examples</summary>

- **The method is not named (paper 4, Q7).** The question asks for steady-state temperatures
  in a plate and never says "Laplace". It was matched correctly only because "steady-state
  temperature" had been added as a keyword after reading the papers.
- **One question, several topics (paper 4, Q8).** A short-notes question where students choose
  two of three unrelated subjects. No single topic is right, and the limit of two topics
  leaves one out.

</details>

### Scoring topics

| Part of the score | Weight |
|---|---|
| Share of past papers with the topic | 0.40 |
| Teaching hours | 0.25 |
| Average marks | 0.20 |
| Share of its questions in Group C (10 marks each) | 0.15 |

The weights were set by judgement before any result was seen, and were not tuned. The results for
Dec 2026 are the [ranking of all 35 topics](predictions/predictions_dec_2026.csv), showing what each
part adds, and a [predicted paper](predictions/predicted_paper_dec_2026.md) (not an official exam).
The [analysis notebook](notebooks/eda_numerical_methods.ipynb) explores the data behind them.

![Marks per topic in each paper](reports/figures/nm_topic_heatmap.png)

### Check on past papers

Each of the 5 papers is predicted from the other 4 (averages):

| | Topics asked that were in the top 10 | Marks covered by the top 10 | Predicted topics asked (of 10) |
|---|---|---|---|
| **Model** | 38% | 40% | 5.2 |
| Frequency only | 41% | 40% | 5.4 |
| Syllabus hours only | 34% | 36% | 4.5 |
| Random | 29% | 29% | 3.8 |

**The model beats random, but is not clearly better than counting how often each topic
appears.** With 5 papers, the differences are too small to mean much. The years are unknown, so
later papers may be used to predict earlier ones: this shows how stable topics are, not how well
the model forecasts. When a question covers two topics, its marks are split 75/25 unless the paper
prints them. Splitting 50/50 instead does not change this conclusion.

### Holdout test (Dec 2026)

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
seen the paper.

## What I learned

- **A simple baseline can be hard to beat.** My weighted score did about as well as counting how
  often each topic appeared: 5.2 against 5.4 topics of 10 on past papers, and 6 against 4.7 on the
  Dec 2026 paper. Frequency is already the largest part of the score, and 5 papers are too few to
  show whether the other parts help. Without the baseline, "6 of 10" would have looked like a success.
- **Accuracy on familiar data can flatter a method.** Topic matching got 20 of 25 (80%) on papers
  that had been read before the keywords were written, but 7 of 10 on a new one. It missed "RK" (the
  keywords had "Runge-Kutta" and "rk4") and the misspelling "poison's", and put the two topics of one question in the wrong
  order. With 10 questions, the drop itself could be chance, but the errors show what to fix.
- **A model can be good at one thing and poor at another.** It ranked useful topics near the top, but
  teaching hours alone predicted each unit's share of the marks much better (average error of 2.0
  points, against 7.7). It also predicted no integration question, and one was worth 10 marks.
- **Freezing predictions is not the same as a blind test.** The git tag records what was predicted
  before scoring. It cannot remove the influence of people and tools that had already seen
  the paper, so next time I would use a paper nobody involved has seen.

## Limitations

- **Very little data:** 5 past papers and one test paper. Small differences mean little.
- **Not a fully blind test:** see [who had seen the paper](reports/holdout_report_dec_2026.md#who-had-seen-the-paper).
- **Unknown exam years:** recent papers cannot be given more weight, and trends over time cannot be
  shown.
- **Unverified papers:** papers 3–5 are typed copies that may not be real past papers.
- **Imputed marks:** only paper 2 prints marks per question. The others use 5 per Group B question
  and 10 per Group C question.
- **Group A is missing:** the multiple choice section (10 marks) is not available for any paper.
- **Examiners choose freely:** a new syllabus or a new examiner can break any pattern.

## Future work

- Find more verified papers with known years, then run a true year-by-year backtest.
- Test predictions for another paper that nobody involved has seen.
- Match abbreviations and misspellings ("RK", "poison's"), which caused errors on the new paper.
- Finish Operating System (CACS 251) as a second subject.

<details>
<summary>Operating System: current state and evaluation plan</summary>

Work on this subject is paused, and it has no results yet.

**Data**

- There are 5 papers. Papers 4 and 5 are typed copies that have not been verified as real past
  papers, so results will be reported with and without them.
- Papers 4 and 5 print no marks. Their marks are **imputed** from the format of papers 1–3
  (5 per Group B question, 10 per Group C question) and flagged `marks_imputed=true`.
- Group A (multiple choice, 10 marks) is not available for any paper.

**Evaluation plan**

Paper 1 (2026) is the newest. The years of papers 2–5 are not known yet.

- **If the years are found:** a rolling backtest predicts each paper from earlier ones only,
  with at least 3 earlier papers (2 for the run on verified papers only).
- **If not:**
  - *Main test:* predict paper 1 from papers 2–5.
  - *Secondary test:* leave-one-paper-out, predicting each paper from the other four. This
    can use later papers to predict earlier ones, so it is not a forecast.
  - Neither uses recency or "due" features, which need the order of the papers.

Any result based on one test paper is labelled **single test, illustrative**.

</details>

## Data source

Question papers: Tribhuvan University, FOHSS (BCA, CACS 251 and CACS 252). Copies obtained via Uni
Bytes. Full question text is not redistributed; only derived topic-level data is published.

Made by [Samriddha Kunwar](https://github.com/samriddhakunwar).
