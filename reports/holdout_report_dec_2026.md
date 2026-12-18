# Holdout report: Numerical Methods (CACS 252), Dec 2026

**The predicted paper got 6 of its 10 topics right.** Random picking averages 3.2, and simply
counting how often topics appeared in past papers averages 4.7. This is one paper, it was not a fully
blind test, and the lead over counting shrinks or disappears when the marks rule changes. So it does
not show that the model is better than that simple baseline.

| | |
|---|---|
| Predictions frozen | tag `predictions-dec-2026`, commit `a2c53b72c2e858185c23ed80488d74e65fdc1269`, 18 Dec 2026, 15:35 (Nepal time) |
| Scored | once, on 18 Dec 2026, with the metrics code frozen at the same tag |
| Data | [metrics](holdout/metrics.csv), [questions](holdout/questions.csv), [slots](holdout/slots.csv), [units](holdout/units.csv) |

## Who had seen the paper

This was **not a fully blind test**. The predictions were frozen before they were compared with the
paper, but some people and tools involved had already seen it.

- **Project owner.** I sat this exam earlier in December 2026, so I had seen the paper before the
  project started. I did not use it for any decision. I did approve the topics, gold labels,
  mapping corrections and weights.
- **AI assistant in a separate chat (Claude).** It had seen a transcription of this paper from 15:00
  on 18 Dec 2026, before most of the Numerical Methods work. It advised the owner throughout, as
  listed below.
- **Claude Code.** It built the topics, mapping and predictions without opening the paper, and
  checked that the tagged files were unchanged before opening it. The PDF was in the project folder
  during the early work, where its name and size were visible. It was removed before the gold labels
  were entered and any mapping was run.

What the chat assistant did after seeing the paper (times as reported by the owner):

| Time | What it did |
|---|---|
| 15:02 | Wrote the Numerical Methods plan, including an example list of method-level topics. Claude Code had read that plan before it built the topic list from the syllabus, so the list likely drew on it. |
| 15:17 | Drafted the gold labels for papers 1–5, which the owner reviewed. These labels are part of the data behind the predictions. |
| 15:22 | Reviewed all 50 topic mappings and recommended accepting the corrections Claude Code had proposed. |
| 15:25 | Recommended the 75/25 split Claude Code had proposed, with printed marks used where available, and the 50/50 check. |
| 15:28 | Recommended score weights matching the values Claude Code had already proposed and the owner had committed (`e183c0b`). |
| 15:41 | Recommended accepting Claude Code's four changes to this paper's mapping, before scoring. |

Before 15:00 it had only transcribed the syllabus and papers 1–5 and written the general project
plan. The owner reports that it did not comment on how this paper compared with the older papers or
with the predictions.

**What this means:** the score itself is a fixed formula applied to papers 1–5, and the
reasons recorded for the choices above do not refer to this paper. But the topic list, labels and marks rules were
shaped or approved by people and tools that had seen it, so some influence, even unintended, cannot
be ruled out. The results should be read with that in mind.

## How good was the ranking?

11 different topics were asked. "Marks" means marks on all 10 questions (65), because which ones
students skip is unknown.

| | Model | Frequency only | Syllabus hours only | Random |
|---|---|---|---|---|
| Asked topics in the top 5 | **36%** | 18% | 18% | 15% |
| Asked topics in the top 10 | 36% | 36% | 35% | 29% |
| Asked topics in the top 15 | 55% | **59%** | 55% | 43% |
| Marks covered by the top 5 | **42%** | 23% | 23% | 15% |
| Marks covered by the top 10 | **42%** | 38% | 37% | 29% |
| Marks covered by the top 15 | **65%** | 59% | 54% | 43% |

The model put four asked topics in its top 5: Newton-Raphson, bisection, least squares and LU
factorization. Nothing it ranked 6 to 10 was asked.

Baselines are averages over 1000 random orders of tied topics.

## How close was the predicted paper?

| | Model | Frequency only | Syllabus hours only | Random |
|---|---|---|---|---|
| Predicted topics that were asked (of 10) | **6** | 4.7 | 3.8 | 3.2 |
| – from Group B slots (of 7) | **3** | 1.7 | 2.6 | 2.2 |
| – from Group C slots (of 3) | 3 | 3.0 | 1.2 | 1.0 |
| Exact method matches: topic was a question's main topic | **6** | 4.7 | 3.6 | 2.9 |
| Question type also matched | **5** | 3.5 | 2.8 | 2.6 |
| Asked in the predicted group | **5** | 2.7 | 2.3 | 1.8 |
| Predicted and asked as a 10-mark question (of 3) | **2** | 1.0 | 0.6 | 0.4 |

| Slot | Predicted topic | Asked? | Type | Group |
|---|---|---|---|---|
| Q2 (B) | Errors in Computing | no | | |
| Q3 (B) | Bisection | **yes**, Q2 | ✓ | ✓ |
| Q4 (B) | Newton Forward/Backward Difference | no | | |
| Q5 (B) | Gauss-Jordan | no | | |
| Q6 (B) | Euler | **yes**, Q6 | ✓ | ✓ |
| Q7 (B) | Laplace | no | | |
| Q8 (B) | Poisson | **yes**, Q8 | ✓ | ✓ |
| Q9 (C) | Newton-Raphson | **yes**, Q9 | ✗ predicted numerical, asked as a program | ✓ |
| Q10 (C) | Least Squares | **yes**, Q4 | ✓ | ✗ asked in Group B |
| Q11 (C) | LU Factorization | **yes**, Q11 | ✓ | ✓ |

## Marks per unit

| Unit | Predicted | Actual | Error (points) |
|---|---|---|---|
| 1. Nonlinear equations | 30.8% | 23.1% | +7.7 |
| 2. Interpolation | 23.1% | 15.4% | +7.7 |
| 3. Differentiation and integration | 0.0% | 15.4% | −15.4 |
| 4. Linear equations | 23.1% | 23.1% | 0.0 |
| 5. ODEs | 7.7% | 15.4% | −7.7 |
| 6. PDEs | 15.4% | 7.7% | +7.7 |

Mean absolute error: model **7.7** points, random 9.2, frequency 10.9, **syllabus hours 2.0**.
Teaching hours alone predict how marks are split between units far better than the model does.

## Every question

| Actual question | Topic | Marks | Model rank | Predicted slot |
|---|---|---|---|---|
| Q2 (B) | Bisection | 5 | 2 | Q3 |
| Q3 (B) | Newton Divided Difference | 5 | 24 | none |
| Q4 (B) | Least Squares | 5 | 4 | Q10 |
| Q5 (B) | Power Method | 5 | 15 | none |
| Q6 (B) | Euler | 5 | 21 | Q6 |
| Q7 (B) | Runge-Kutta | 5 | 27 | none |
| Q8 (B) | Poisson | 5 | 19 | Q8 |
| Q9 (C) | Newton-Raphson | 10 | 1 | Q9 |
| Q10 (C) | Simpson's 3/8 | 10 | 14 | none |
| Q11 (C), main topic | LU Factorization | 7.5 | 5 | Q11 |
| Q11 (C), second topic | Matrix Properties, Consistency | 2.5 | 22 | none |

## What it missed

- **Asked, but ranked low:** Runge-Kutta (27), Newton divided difference (24) and matrix
  properties (22). The divided difference question uses the same data table as one in paper 2, so a
  repeated question was missed.
- **Predicted, but not asked:** errors, Newton forward/backward difference, Gauss-Jordan and
  Laplace. Errors was the surest-looking topic, as it is in all five past papers.
- **No integration question was predicted**, and Simpson's 3/8 was worth 10 marks. This weakness was
  written down before the freeze, when the predicted paper had nothing from Unit 3.

## Does the result depend on our choices?

- **50/50 marks rule:** yes, partly. The model falls to 5 of 10 slots (frequency 4.7), ties with
  frequency on marks in the top 10 (38% each) and is behind in the top 15 (53.8% vs 57.5%).
- **Order of the two topics in Q11:** LU factorization is counted as the main topic, and consistency
  as the second. This follows the rule used for paper 2 Q9 (Jacobi main, conditioning second), where
  the printed marks `[2+8]` give more to the later part. The rule was in the tagged code before
  Claude Code opened this paper, but after the owner and the chat assistant had seen it. The frozen
  mapping itself put consistency first. With the order swapped, the model still gets 6 slots, with 5
  exact method matches, but covers fewer marks in its top 10 than frequency (35% vs 38%).

## How well did the mapping work on an unseen paper?

Before review, the automatic mapping got the main topic right for **7 of 10 questions**, against 20
of 25 (80%) on the gold set. It failed on "RK" (not in the keyword list), "poison's" (misspelled)
and the order of the two topics in Q11. One extra topic was also removed from Q4. All four
corrections were reviewed before scoring.

## Limits

- **Not fully blind.** See "Who had seen the paper" above.
- **One paper.** A single question more or less would change these figures noticeably.
- **The years of papers 1–5 are unknown**, so recency could not be used.
- **Marks are imputed** for this paper and for papers 1, 3, 4 and 5 (5 for Group B, 10 for Group C).
- **Papers 3–5 are unverified** typed copies and may not be real past papers.
- **Group A** (multiple choice, 10 marks) is not available for any paper.
- **The topic list** was built from the syllabus after papers 1–5 had been read, and likely drew on the
  example list written by the chat assistant, which had seen this paper.
- **The weights were not tuned**, and neither the model nor the predictions were
  changed after this paper was opened. Four mappings of this paper's questions were corrected before
  scoring.

## Conclusion

On this paper, the predictions would have been a useful study guide: the top 5 topics covered 42% of
the marks, and 6 of 10 predicted topics came up. In the earlier check on past papers, the model was also not clearly better
than counting how often topics appear (5.2 slots against 5.4). Taken together, **there is no good
evidence yet that the weighted score beats simple frequency**. More verified papers with known years
would be needed to tell.
