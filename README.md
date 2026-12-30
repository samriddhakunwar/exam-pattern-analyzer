# Exam Pattern Analyzer

[![tests](https://github.com/samriddhakunwar/exam-pattern-analyzer/actions/workflows/tests.yml/badge.svg)](https://github.com/samriddhakunwar/exam-pattern-analyzer/actions/workflows/tests.yml)

**Which topics should I study first?** Given a syllabus and past exam papers, this project shows how
often each topic is asked, how many marks it carries, and which topics are most likely to come up
next. Every rank is explained, and the ranking is tested against simple baselines. It is a
study-planning tool and does not predict exact questions.

**[Open the live demo](https://exam-pattern-analyzer.streamlit.app)** (it may take a minute to wake up)

![Walkthrough of the app](docs/media/demo.gif)

*1-minute walkthrough, sped up ([full video](docs/media/demo.mp4)).*

## Key results

The subject is Numerical Methods (CACS 252, Tribhuvan University BCA): 5 past papers, 50 questions
and 35 syllabus topics.

- **A few topics keep coming back.** Errors in computing is in all 5 papers. Bisection,
  Newton-Raphson, Gauss-Jordan and the trapezoidal rule are in 4 of 5. Five topics were never asked.
- **Marks mostly follow teaching hours.** Each unit's share of marks is within 4 points of its share
  of hours.
- **6 of 10 predicted topics were asked** in the real Dec 2026 paper, against 4.7 for counting past
  topics and 3.2 for random picking. The predictions were frozen at a git tag before scoring.
- **The model is not shown to beat simple counting.** On past papers, counting did about as well
  (5.4 of 10, against 5.2).

The Dec 2026 result is one paper and **not a fully blind test**: I had already sat the exam, and an AI
assistant that helped with the project had seen the paper. [Details below](#test-on-the-dec-2026-paper).

![Marks per topic in each paper](reports/figures/nm_topic_heatmap.png)

## How it works

```mermaid
flowchart LR
    A[Syllabus and<br>past papers, PDF] --> B[Extract and<br>parse questions]
    B --> C[Match questions<br>to topics]
    C --> D[Review<br>by hand]
    D --> E[Score and<br>rank topics]
    E --> F[Test against<br>baselines]
    F --> G[Streamlit app]
```

1. **Extract and parse:** pdfplumber reads the PDFs, and rules split them into questions, marks and
   syllabus topics.
2. **Match:** each question gets one or two topics. Keywords are tried first, and a small
   sentence-embedding model handles questions that match none. I then review the matches.
3. **Score:** each topic gets a weighted sum of four values. The weights were set by judgement before
   any result was seen, and were not tuned.

   | Part of the score | Weight |
   |---|---|
   | Share of past papers with the topic | 0.40 |
   | Teaching hours | 0.25 |
   | Average marks when asked | 0.20 |
   | Share of its questions in Group C (10 marks each) | 0.15 |

4. **Test:** the ranking is compared with random picking, teaching hours and simple counting.

**Built with:** Python 3.11, pandas, pdfplumber, fastembed, Streamlit, Altair, matplotlib, pytest and
GitHub Actions.

## The app

| Page | What it shows |
|---|---|
| Overview | Marks per unit in each paper, marks against teaching hours, topics never asked |
| Topic heatmap | Marks per topic in each paper, with unit and question type filters |
| Predictions | The frozen Dec 2026 ranking, why each topic has its rank, and the predicted paper |
| Model accuracy | The Dec 2026 test and the check on past papers, against three baselines |
| Upload your own (beta) | Reads your syllabus and papers, lets you correct the topics, then shows the same charts |
| Methodology | Data, matching, score and limitations |

Uploads are processed in memory and not saved. They need selectable text and the Tribhuvan
University layout (Group B, Group C). Rankings for uploaded subjects are not tested.

<details>
<summary>Screenshots</summary>

![Overview page of the app](reports/figures/app_overview.png)

![Topic heatmap page](reports/figures/app_heatmap.png)

![Model accuracy page](reports/figures/app_accuracy.png)

</details>

## Run it yourself

You need Python 3.11. These commands are for Windows PowerShell. The app works straight after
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

<details>
<summary>Run the pipeline on your own PDFs</summary>

The original PDFs are not in the repository. Put your own in `data/raw/<subject>/`, then run one step
at a time:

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

</details>

<details>
<summary>Re-record the demo video</summary>

Start the app with `streamlit run app/streamlit_app.py --client.toolbarMode viewer`, then run
`python scripts/record_demo.py` (needs Playwright with Chromium, and ffmpeg).

</details>

## Project structure

```text
app/              Streamlit pages
src/              Pipeline steps, scoring and evaluation
tests/            Automated tests
data/raw/         Syllabus and papers (not published)
data/processed/   Topics, marks and matches, by question ID
notebooks/        Analysis notebook
predictions/      Frozen Dec 2026 predictions
reports/          Holdout report and figures
scripts/          Demo recording
docs/             Decision log, plan and demo video
run_pipeline.py   Runs the pipeline steps
```

Good places to start: the [analysis notebook](notebooks/eda_numerical_methods.ipynb), the
[decision log](docs/decisions.md) with the reason for each data choice, the
[ranking of all 35 topics](predictions/predictions_dec_2026.csv) and the
[predicted paper](predictions/predicted_paper_dec_2026.md) (not an official exam).

## Evaluation

### Matching questions to topics

On 25 labelled questions, the main topic was right for **20 (80%)** and in the top two for 24 (96%).
Embeddings alone gave 20 and 25. On the new Dec 2026 paper, 7 of 10 were right before review.

- **How the labels were made:** an AI assistant drafted them from the question text and I reviewed
  them. They are independent of the project's matching model. Without the 6 labels marked
  low-confidence, the main topic was right for 16 of 19 (84%).
- **Not tested here:** every labelled question matched a keyword, so these figures say nothing about
  the embedding step.
- **Likely optimistic:** the keywords were written after reading these papers.

### Check on past papers

Each of the 5 papers is predicted from the other 4 (averages):

| | Asked topics in the top 10 | Marks covered by the top 10 | Predicted topics asked (of 10) |
|---|---|---|---|
| **Model** | 38% | 40% | 5.2 |
| Frequency only | 41% | 40% | 5.4 |
| Syllabus hours only | 34% | 36% | 4.5 |
| Random | 29% | 29% | 3.8 |

**The model beats random, but is not clearly better than counting how often each topic appears.** The
exam years are unknown, so later papers may be used to predict earlier ones. This shows how stable
topics are, not how well the model forecasts.

### Test on the Dec 2026 paper

The predictions were frozen at the tag `predictions-dec-2026`, then compared once with the real paper.

| | Predicted topics asked (of 10) | Marks covered by the top 10 | Asked topics in the top 15 | Error in marks share per unit (points, lower is better) |
|---|---|---|---|---|
| **Model** | 6 | 42% | 55% | 7.7 |
| Frequency only | 4.7 | 38% | 59% | 10.9 |
| Syllabus hours only | 3.8 | 37% | 55% | 2.0 |
| Random | 3.2 | 29% | 43% | 9.2 |

- **One paper:** a single question more or less would change these figures noticeably.
- **Not fully blind:** I had sat this exam before the project started. The AI assistant that wrote
  the Numerical Methods plan, drafted the labels and advised on the weights had also seen the paper.
  The predictions were built by a separate AI coding assistant that had not opened it.
- **Depends on the marks rule:** when a question covers two topics, its marks are split 75/25 unless
  the paper prints them. With a 50/50 split, the model gets 5 topics and only ties with frequency on
  marks in the top 10.
- **Missed:** no integration question was predicted, but Simpson's 3/8 was asked for 10 marks.

The [full report](reports/holdout_report_dec_2026.md) has every question, all measures and
[who had seen the paper](reports/holdout_report_dec_2026.md#who-had-seen-the-paper).

## What I learned

- **A simple baseline can be hard to beat.** Without the counting baseline, "6 of 10" would have
  looked like a success. Five papers are too few to show whether the other parts of the score help.
- **Accuracy on familiar data can flatter a method.** Matching got 80% on papers read before the
  keywords were written, but 7 of 10 on a new one. It missed "RK" (the keywords had "Runge-Kutta" and
  "rk4") and the misspelling "poison's". With 10 questions the drop could be chance, but the errors
  show what to fix.
- **A model can be good at one thing and poor at another.** It ranked useful topics near the top, but
  teaching hours alone predicted each unit's share of the marks much better.
- **Freezing predictions is not the same as a blind test.** The git tag records what was predicted. It
  cannot remove the influence of people and tools that had already seen the paper.

## Limitations

- **Very little data:** 5 past papers and one test paper, so small differences mean little.
- **Unknown exam years:** recent papers cannot be given more weight, and trends over time cannot be
  shown.
- **Unverified papers:** papers 3–5 are typed copies that may not be real past papers.
- **Imputed marks:** only paper 2 prints marks per question. The others use 5 per Group B question
  and 10 per Group C question.
- **Group A is missing:** the multiple choice section (10 marks) is not available for any paper.
- **Examiners choose freely:** a new syllabus or a new examiner can break any pattern.

## Future work

- Find more verified papers with known years, then run a true year-by-year backtest.
- Test predictions on another paper that nobody involved has seen.
- Match abbreviations and misspellings, which caused errors on the new paper.
- Finish Operating System (CACS 251) as a second subject. It is paused and has no results yet; the
  data decisions and evaluation plan are in the [decision log](docs/decisions.md).

## Data source

Question papers: Tribhuvan University, FOHSS (BCA, CACS 251 and CACS 252). Copies obtained via Uni
Bytes. Full question text is not redistributed; only derived topic-level data is published.

Made by [Samriddha Kunwar](https://github.com/samriddhakunwar).
