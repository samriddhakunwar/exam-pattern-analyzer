NEW TASK: Numerical Methods (CACS 252) — predict the Dec 2026 paper and measure accuracy.
Pause operating_system where it is. Save this whole message as docs/NM_PLAN.md (stage it,
I'll commit), then follow it phase by phase. All rules in PLAN.md still apply, especially
rule 7 (git: you do everything except commits; no attribution anywhere) and rule 2 (never
invent exam data). Stop at every CHECKPOINT.

## Goal
From the syllabus + 5 past papers, the project must:
1. analyse topic and marks patterns,
2. produce a ranked list of likely topics AND a predicted question paper in the TU format,
3. freeze both (commit + tag) BEFORE seeing the Dec 2026 paper,
4. then compare against the real Dec 2026 paper and write an honest accuracy report.

## Input data
- data/raw/numerical_methods/numerical_methods_raw.pdf: text PDF (no OCR needed).
  Page 1 has transcription notes; read them first.
- Syllabus: 6 units, 45 hrs (U1 Nonlinear eqns 10, U2 Interpolation 8, U3 Diff & Integration 5,
  U4 Linear systems 10, U5 ODE 7, U6 PDE 5).
- 5 papers, Groups B and C only (Group A MCQs missing): 50 marks per paper.
- Years: unknown for all 5. Treat them as unordered, all older than Dec 2026.
  If I give years later, add recency features as an extra run, never replacing this one.
- Marks: only paper 2 prints per-question marks. For the others impute 5 (Group B) and
  10 (Group C) at whole-question level, marks_imputed=true.
- Known gaps: paper 3 Q8's figure is illegible; paper 4 Q10a has no data. Keep both
  questions, map them by topic only, flag them.
- Papers 3–5 are typed copies from a notes provider: is_verified_past_paper=false for now.
- The Dec 2026 paper is a SEALED HOLDOUT. It is NOT in the repo. Don't search for it or
  ask for it until Phase NM-4 step 3 is done.

## Phase NM-1: Parse
- Parse the syllabus and the 5 papers into data/processed/numerical_methods/
  (syllabus_topics.csv, questions.csv) with the same schema as PLAN.md, plus columns:
  group (B/C), marks_imputed, is_verified_past_paper, has_missing_data.
- Split multi-part questions (e.g. "10. a) ... b) ...") into sub-questions linked to the parent.
- Validation: per paper, 7 Group B + 3 Group C questions, 50 marks total.
- CHECKPOINT NM-1: show the per-paper summary and any warnings.

## Phase NM-2: Topics and mapping
- Topics at METHOD level, because NM questions name methods. Examples: Errors; Bisection;
  False position; Newton-Raphson; Fixed point iteration; Lagrange interpolation; Newton
  forward/backward differences; Divided differences; Cubic spline; Least squares
  (linear/non-linear); Numerical differentiation; Trapezoidal; Simpson 1/3; Simpson 3/8;
  Romberg; Double integration; Gauss elimination; Gauss-Jordan; Matrix inverse;
  LU / factorization; Jacobi; Gauss-Seidel; Power method (eigenvalues); Taylor series;
  Picard; Euler; Heun; Runge-Kutta; Higher-order ODEs; BVP / Shooting; Laplace; Poisson.
  Derive the final list from the syllabus text. Every topic maps to exactly one unit;
  keep about 25–35 topics. Add a "concept/theory" flag where a question only asks to
  define or compare.
- Gold set: I hand-label about 25 questions BEFORE you run the mapping (same rule as PLAN.md).
- Mapping: keyword/method-name matching first (it should work well here), then embeddings
  for the rest. A question can map to up to 2 topics. Report accuracy on the gold set.
- I review low-confidence mappings. Log topic decisions in docs/decisions.md.
- Freeze the topic list after my approval.
- CHECKPOINT NM-2: gold-set accuracy and the mapping table for my review.

## Phase NM-3: Analysis and predictions (papers 1–5 only)
- EDA (notebooks/eda_numerical_methods.ipynb): topic × paper heatmap, marks share per unit
  vs teaching-hours share (weightage gap), most repeated topics and methods, never-asked
  topics, numerical vs theory mix, Group B vs Group C topic patterns, near-duplicate
  questions across papers.
- Scoring (years unknown, so no recency/due features): frequency across papers,
  average marks, Group C share (likelihood of a 10-mark question), syllabus hours weight.
  Default weights in config.py. No tuning on anything after the freeze.
- Internal check before the freeze: leave-one-paper-out on papers 1–5 (predict each
  paper from the other four), reported with the same metrics and baselines as below.
- Outputs:
  1. predictions/predictions_dec_2026.csv: every topic with rank, score, feature
     contributions, predicted_group (B/C), confidence.
  2. predictions/predicted_paper_dec_2026.md: a predicted question paper in the exact TU
     format (Group B: Q2–Q8, "attempt any six", 6×5; Group C: Q9–Q11, "attempt any two",
     2×10). Fill each slot with a top-ranked topic for that group, avoiding the same topic
     twice. For each slot record topic_id, method, question type (numerical/theory/
     algorithm-program) and a sample question written in the style of past papers. Mark it
     "Predicted paper, not an official exam". Use an LLM only if a key is configured;
     otherwise build questions from templates based on past question patterns.
     Never copy a past question word for word.
  3. predictions/predicted_paper_dec_2026.csv: the same slots in table form.
- CHECKPOINT NM-3: show the top 15 topics, the predicted paper, and the
  leave-one-paper-out results.

## Phase NM-4: Freeze, then compare with Dec 2026
1. Stage the predictions CSV, the predicted paper (md + csv), config.py and the code that
   produced them. I commit.
2. You tag: git tag -a predictions-dec-2026 -m "NM predictions frozen before Dec 2026 paper"
   and push the tag. Show me the tag and the commit hash.
3. Only now ask me for the holdout. I'll put it at
   data/raw/numerical_methods/numerical_methods_dec_2026_HOLDOUT.pdf (2026, Batch 2024,
   Groups B and C only, impute 5/10 marks).
4. Parse it and map it with the FROZEN topic list. Show me the mapping and wait for my
   review before scoring. Mapping fixes are allowed; model changes are not.
5. Run src/evaluate_holdout.py ONCE against the tagged predictions. It must report:
   - Topic level: hit rate @5/10/15 (share of actual topics in the top k) and marks
     coverage @5/10/15 (share of actual marks covered by the top-k topics).
   - Predicted paper vs actual paper: how many of the 10 predicted slots' topics were
     asked (overall, Group B, Group C); exact method matches; question-type matches;
     group matches (predicted as a 10-marker and asked as a 10-marker).
   - Unit level: predicted vs actual marks share per unit, with mean absolute error.
   - Baselines on all the same metrics: random (mean of 1000 shuffles), syllabus hours
     only, frequency only.
   - A per-question table: actual question → topic → was it predicted? (rank, slot).
   - Misses: actual topics the model ranked low, and predicted topics that didn't appear.
6. Write reports/holdout_report_dec_2026.md with all of the above in plain English, the
   tag and commit hash, and these caveats: single paper, years unknown, imputed marks,
   unverified papers 3–5, and that the topic list was built from the syllabus and
   papers 1–5 only.
7. Add an "Accuracy (Dec 2026 holdout)" page to the Streamlit app and a "Holdout test"
   section to the README with the headline numbers vs baselines and a link to the report.
   Report results exactly as they come out, even if they're poor. Any change after this
   point goes in docs/decisions.md, and its numbers are labelled "after seeing the holdout".
- CHECKPOINT NM-4: show me the report before staging it.
