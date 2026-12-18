# Decision log: Operating System (CACS 251)

## Papers
| Date | Decision | Reason |
|---|---|---|
| 2026-12-18 | Papers 4 and 5 marked `is_verified_past_paper=false`. They stay in the data, and the backtest is run with and without them. | They are typed copies from a notes provider, and could be model questions. |
| 2026-12-18 | P1-Q6 marks `[2+3]` and the P4-Q11 allocation row for P0 (`0 0 1 1`) kept. | Confirmed as printed. |
| 2026-12-18 | P3-Q3 and P3-Q5 use 5 marks each. | Their marks are cut off or missing, but the paper prints `[6×5 = 30]` for the group. |
| 2026-12-18 | Full question text is not published (`questions.csv` is git-ignored). | The papers are not ours to redistribute. |

## Topics
Starting point: one topic per semicolon-separated clause of the syllabus (32 topics).
Rules: each topic belongs to exactly one unit, about 25–35 topics in total, and no
syllabus item is dropped. IDs of unchanged topics stay the same.

| Date | Change | Reason |
|---|---|---|
| 2026-12-18 | T11 (Deadlocks) split into T11a conditions and modeling, T11b prevention and avoidance, T11c detection and recovery. | One topic covered most of Unit 4, too broad to guide study. The Ostrich algorithm and "method of handling" go in T11b because they are ways of handling deadlock. |
| 2026-12-18 | T31 (Distributed OS) split into T31a basics, T31b communication and RPC, T31c clock synchronization. | One topic covered all of Unit 9. "Process in Distribution System" goes in T31a because it is neither communication nor clock synchronization. |
| 2026-12-18 | T09 (numerical examples on scheduling) merged into T08 (Process Scheduling). | It is a question style, not a separate topic; `question_type` already records it. |

**Teaching hours** are estimates: the syllabus gives hours per section, and these are
shared equally between the section's topics (shared again after each split or merge).

**Status:** not frozen yet. T17 is still under discussion.
