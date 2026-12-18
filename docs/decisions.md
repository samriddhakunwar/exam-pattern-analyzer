# Decision log: Operating System (CACS 251)

## Papers
| Date | Decision | Reason |
|---|---|---|
| 2026-12-18 | Papers 4 and 5 marked `is_verified_past_paper=false`. They stay in the data, and the backtest is run with and without them. | They are typed copies from a notes provider, and could be model questions. |
| 2026-12-18 | P1-Q6 marks `[2+3]` and the P4-Q11 allocation row for P0 (`0 0 1 1`) kept. | Confirmed as printed. |
| 2026-12-18 | P3-Q3 and P3-Q5 use 5 marks each. | Their marks are cut off or missing, but the paper prints `[6×5 = 30]` for the group. |
| 2026-12-18 | Full question text is not published (`questions.csv` is git-ignored). | The papers are not ours to redistribute. |
| 2026-12-18 | Papers 4 and 5: 5 marks per Group B question and 10 per Group C question, flagged `marks_imputed=true`. Whole questions only, never sub-parts. | They print no marks. Papers 1–3 all use this format. |
| 2026-12-18 | Paper 1 (2026) is the newest paper. Years of papers 2–5 are still being looked for and stay empty until known. | Only paper 1 prints its year. |

## Gold set
| Date | Decision | Reason |
|---|---|---|
| 2026-12-18 | P1-Q8, P2-Q6, P3-Q9, P4-Q4, P4-Q5 and P4-Q10 are left out. | Their suggested topics were shown to the labeller while T16/T17 were discussed, so their labels would not be independent. |
| 2026-12-18 | All 44 other questions are labelled by hand, not a sample of 40. | Only 4 more to label, and no sampling is needed. |
| 2026-12-18 | Question text stays in a git-ignored sheet. Only question IDs and topic labels are published. | Question text is not redistributed. |

## Evaluation
| Date | Decision | Reason |
|---|---|---|
| 2026-12-18 | If the years are found: rolling backtest with at least 3 earlier papers (all papers), and at least 2 for the verified-only run. | With 3 verified papers, a minimum of 3 would leave nothing to test. |
| 2026-12-18 | If not: the time-ordered test predicts paper 1 from papers 2–5 (verified-only: from papers 2–3), without recency or due features. | Paper 1 is known to be newest, but the order of the others is unknown, so those features cannot be computed. |
| 2026-12-18 | If not: leave-one-paper-out is added as a secondary evaluation, also without recency or due features. | It uses every paper as a test, but may use later papers to predict earlier ones, so it measures how stable topics are, not forecasting. |
| 2026-12-18 | Any result based on one test paper, including the verified-only run, is labelled "single test, illustrative" everywhere. | One paper is not evidence of accuracy. |

## Topics
Starting point: one topic per semicolon-separated clause of the syllabus (32 topics).
Rules: each topic belongs to exactly one unit, about 25–35 topics in total, and no
syllabus item is dropped. IDs of unchanged topics stay the same.

| Date | Change | Reason |
|---|---|---|
| 2026-12-18 | T11 (Deadlocks) split into T11a conditions and modeling, T11b prevention and avoidance, T11c detection and recovery. | One topic covered most of Unit 4, too broad to guide study. The Ostrich algorithm and "method of handling" go in T11b because they are ways of handling deadlock. |
| 2026-12-18 | T31 (Distributed OS) split into T31a basics, T31b communication and RPC, T31c clock synchronization. | One topic covered all of Unit 9. "Process in Distribution System" goes in T31a because it is neither communication nor clock synchronization. |
| 2026-12-18 | T09 (numerical examples on scheduling) merged into T08 (Process Scheduling). | It is a question style, not a separate topic; `question_type` already records it. |
| 2026-12-18 | Thrashing and "numerical examples on page replacement" moved from T17 to T16. T16 renamed "Virtual Memory: Demand Paging, Page Replacement and Thrashing", T17 renamed "Virtual Memory: Segmentation". | Thrashing is caused by excessive page faults, and the numerical examples are a question style. T17 mixed unrelated items. |

**Teaching hours** are estimates: the syllabus gives hours per section, and these are
shared equally between the section's topics (shared again after each split or merge).

**Status: frozen on 2026-12-18 with 35 topics**, before the gold set was made and before any
question was mapped. A test fails if an ID, unit, name or description changes. Keywords
can still be edited.

# Decision log: Numerical Methods (CACS 252)

Plan: `docs/NM_PLAN.md`. Operating System is paused while this is done.

| Date | Decision | Reason |
|---|---|---|
| 2026-12-18 | The Dec 2026 paper is a sealed holdout. `numerical_methods_dec_2026_HOLDOUT.pdf` was already in `data/raw/numerical_methods/` when work started. Only its name and size were seen; it was not opened. The extract step now skips any PDF with "holdout" in its name. | Predictions must be frozen before anything from that paper is used. |
| 2026-12-18 | Papers 1–5 are treated as unordered and older than Dec 2026. | No paper shows its year. |
| 2026-12-18 | Papers 1, 3, 4 and 5: marks imputed as 5 (Group B) and 10 (Group C) on whole questions, `marks_imputed=true`. | Only paper 2 prints marks for each question. |
| 2026-12-18 | Papers 3–5 are `is_verified_past_paper=false`. | They are typed copies from a notes provider. |
| 2026-12-18 | P3-Q8 and P4-Q10 (part a) are `has_missing_data=true`. They are kept and mapped by topic only. | The figure is illegible and the data table is not printed. |
| 2026-12-18 | P4-Q8's parts, printed a), a), b), are labelled a, b, c. | Question IDs must be unique. |
| 2026-12-18 | Question types are numerical, theory or program (algorithm/program), set by simple wording rules. | The predicted paper needs these three types. |

## Topics
**Status: frozen on 2026-12-18 with 35 method-level topics**, before the gold set was made and
before any question was mapped. A test fails if an ID, unit, name or description changes.

| Date | Decision | Reason |
|---|---|---|
| 2026-12-18 | Topics are methods (N01–N35), built from the 38 items in the syllabus text. Every item is covered, and each topic is in one unit. | Questions name methods, so method-level topics are the most useful for study. |
| 2026-12-18 | The numerical integration item is split into trapezoidal, Simpson's 1/3 and Simpson's 3/8. Difference and divided-difference interpolation, Jacobi and Gauss-Seidel, and Laplace and Poisson are also separate. | They are asked as separate methods. |
| 2026-12-18 | "Basics" topics added: N06, N18, N25 and N33. | The syllabus lists these items, and they are not tied to one method. |
| 2026-12-18 | Matrix inverse is part of N19 (Gauss elimination), systems of nonlinear equations part of N04 (Newton-Raphson), and types of equation part of N01. Boundary value problems and the shooting method are one topic (N32). | Keeps the list at 35. The syllabus itself ties matrix inverse to Gauss elimination. |
| 2026-12-18 | Teaching hours are estimates: each unit's hours shared equally between its topics. | The syllabus only gives hours per unit. |
| 2026-12-18 | Limitation: papers 1–5 had been read before the topics and keywords were written. | Mapping accuracy on these papers may be slightly higher than on an unseen paper. |

## Gold set
| Date | Decision | Reason |
|---|---|---|
| 2026-12-18 | 25 questions, 5 chosen at random from each paper (fixed seed), up to 2 topics each. | Set in the plan. Sampling by paper keeps all five represented. |
| 2026-12-18 | Six labels are marked `low-confidence`. Accuracy is reported with and without them. | Keeps uncertain labels from hiding or inflating errors. |
| 2026-12-18 | The labels were drafted with an AI assistant from the question text and reviewed by the project owner, not labelled from scratch by hand as first planned. | They are independent of this project's mapping model, but the README must say how they were made. |

## Mapping
| Date | Decision | Reason |
|---|---|---|
| 2026-12-18 | Mapping uses keywords first, then embeddings (`all-MiniLM-L6-v2` through `fastembed`) for questions that name no method. Rules and cut-offs were set before scoring and were not changed afterwards. | Tuning on 25 labels would overstate accuracy. |
| 2026-12-18 | Main topic correct: 20 of 25 (80%), or 16 of 19 (84%) without low-confidence labels. Main topic in the top two: 24 of 25 (96%), or 18 of 19 (95%). | Measured once. Full table in `mapping_accuracy.csv`. |
| 2026-12-18 | Embeddings alone: 20 of 25 (80%) main topic, 25 of 25 in the top two. Not a clear winner, so the planned keyword-first method is kept. | All 25 gold questions matched a keyword, so the gold set does not test the embedding fallback. |
| 2026-12-18 | Known weakness: longer keywords score more, so an introductory part ("ill condition") can outrank the method carrying most marks ("Jacobi"). | All 5 main-topic errors are about which of two or three named topics comes first. Every mapping is reviewed by hand, so final labels do not depend on this. |
| 2026-12-18 | Where a gold label exists, it replaces the model's answer (`method=gold`). | Reviewed labels are the source of truth. |
| 2026-12-18 | The other 25 mappings were reviewed. 20 were accepted and 5 changed (`method=reviewed`): P1-Q4 to N07; P2-Q2 to N02, N01; P3-Q10 to N29, N25; P4-Q10 to N11, N21; P5-Q5 to N13, N01. All rows are `verified=y`. | The model picked an introductory part or missed a second method. The accuracy figures above are for the model before this review. |

## Scoring rules
Fixed on 2026-12-18, before any prediction was scored. Nothing here changes after the freeze.

| Date | Decision | Reason |
|---|---|---|
| 2026-12-18 | Two-topic questions in paper 2 use the printed marks: P2-Q2 N02 4, N01 1; P2-Q3 N09 4, N06 1; P2-Q9 N22 8, N18 2; P2-Q10 N07 8, N11 2; P2-Q11 N04 6, N05 4. | The paper prints marks for each part. |
| 2026-12-18 | All other two-topic questions, including the Dec 2026 holdout: 75% of the marks to the main topic, 25% to the second. | Close to paper 2, where the main topic carries 76% on average. |
| 2026-12-18 | Robustness check: everything is also computed with 50/50 for every two-topic question, paper 2 included. 75/25 is the main result, and one line states whether 50/50 changes the conclusion. | Shows whether results depend on the sharing rule. |
| 2026-12-18 | Score weights: frequency 0.40, average marks 0.20, Group C share 0.15, syllabus hours 0.25. | Set by judgement, not tuned. Frequency across papers is the most direct evidence; syllabus hours help topics not asked in only 5 papers. |
| 2026-12-18 | Group C slots go to the 3 topics with the highest score × chance of Group C, then Group B to the next 7 by score × chance of Group B. That chance is pulled towards 3 in 10 when a topic has little history. No topic is used twice. | Simple, and uses each topic's group history without trusting one or two questions too much. |
| 2026-12-18 | Confidence: High if asked in 3 or more papers, Medium if 2, Low otherwise. | Based only on how much evidence there is. |
| 2026-12-18 | Metrics are defined at the top of `src/backtest.py`. Baselines are averaged over 1000 random orders of tied topics. The syllabus baseline uses hours directly for unit shares. | Ties would otherwise be decided by topic order, and the baselines should be as strong as possible. |

## Leave-one-paper-out results
Run on 2026-12-18 after the rules above were fixed. Nothing was tuned afterwards.

| Date | Finding | Consequence |
|---|---|---|
| 2026-12-18 | Model vs frequency baseline: topics in the top 10, 38% vs 41%; marks covered by the top 10, 40% vs 40%; predicted slots asked, 5.2 vs 5.4 of 10. Random: 29%, 29%, 3.8. | The model beats random but is not clearly better than counting how often topics appear. Reported as it is. |
| 2026-12-18 | 50/50 marks rule: the conclusion is the same. 9 of the top 10 topics match, and one predicted slot changes (trapezoidal rule instead of bisection). | 75/25 stays the main result. |
| 2026-12-18 | The predicted paper has no integration question, although the trapezoidal rule is in 4 of 5 papers, and has both Laplace and Poisson, which never appear in the same past paper. | Known weaknesses of the slot rule. Not changed, because fixing them after seeing results would be tuning. |

## Dec 2026 holdout
Scored once on 2026-12-18 against the tag `predictions-dec-2026`. Any later change to the model is
logged here, and its numbers are labelled "after seeing the holdout".

| Date | Decision or finding | Reason |
|---|---|---|
| 2026-12-18 | Four mappings corrected after review and before scoring: Q4 N11 only; Q7 N30; Q8 N35; Q11 N21 then N18. | "RK" and the misspelled "poison's" matched no topic keyword, and Q4 asks nothing about interpolation. Q11 follows the paper 2 Q9 rule: the later part carries more marks. |
| 2026-12-18 | The report also shows results for 50/50 marks and for the Q11 topics in the other order. | Both choices affect the score. |
| 2026-12-18 | Result: 6 of 10 predicted topics asked, against 4.7 for frequency and 3.2 for random. | One paper, not fully blind. No good evidence that the model beats frequency. |
| 2026-12-18 | The owner and the AI assistant in a separate chat had seen the paper before the predictions were made. | Disclosed in `reports/holdout_report_dec_2026.md`. |

## App
| Date | Decision | Reason |
|---|---|---|
| 2026-12-18 | The app reads `question_marks.csv` (question IDs, topics and marks), written by a new `export` step. | `questions.csv` has the question text and is not published, so a deployed app would not have it. |
| 2026-12-18 | Charts use Altair instead of the planned Plotly. | It comes with Streamlit and has the tooltips needed, so there is one less dependency. |
| 2026-12-18 | The optional AI practice paper page is not built. | It needs a paid API key, and the predicted paper already has original sample questions. |
| 2026-12-18 | No subject selector yet. | Only Numerical Methods has results. |
| 2026-12-18 | No `packages.txt` and no `secrets.toml.example`. | The deployed app does no OCR and uses no API key. |
