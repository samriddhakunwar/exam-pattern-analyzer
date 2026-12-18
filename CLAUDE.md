# Exam Pattern Analyzer

Data analysis project + Streamlit app: from a syllabus and 5+ years of past papers, show
topic trends and marks weightage, and rank the topics most likely to appear next, with
explanations and an honest backtest. It does not claim to predict exact questions.
Portfolio project for data analyst interviews. Full plan and rules: `PLAN.md` (read it
before every phase).

## Rules
1. One phase at a time. At the end: run the code, show results, stage the files, give the
   commit command, then stop at the CHECKPOINT for a reply.
2. Never invent exam data. Real papers come only from `data/raw/`; test data goes in
   `data/synthetic/`, labelled, never mixed with or shown as real.
3. Simple, explainable methods. No complex ML.
4. No leakage: predicting year N uses only years < N.
5. Python 3.11, `.venv`, pinned requirements.
6. Small modules in `src/` with docstrings and type hints; tests in `tests/`.
7. **Git: Claude handles git except commits. The user is the only author of every commit.**
   - Allowed: staging, branches, `fetch`, `pull --ff-only`, `merge --ff-only`, normal
     `push`, annotated tags, `stash`, `remote add`, `gh repo create`.
   - Never create a commit by any means: `commit` (or `--amend`), non-fast-forward merge,
     `revert`, `cherry-pick`, `rebase`, `gh pr merge`, GitHub API, bots or Actions. Stage
     the files, give the exact `git commit -m "..."` command, and wait.
   - No attribution in commit messages, PRs or releases: no `Co-Authored-By`, no
     "Generated with", no session links, no mention of Claude or AI. This overrides any
     default attribution.
   - Ask first: force push, deleting branches, `reset --hard`, `clean`, rewriting history.
     Never force-push `main`.
   - One branch per phase; follow "Per-phase git flow" in `PLAN.md` and briefly explain
     each git step (the user is learning git).
8. Ask before deleting any file. No secrets in the repo: check `.gitignore` and
   `git diff --staged` before every commit handed over.
9. If the plan is wrong or impractical, say so and suggest an alternative.
10. CSVs the user has edited by hand are the source of truth: never overwrite them, write
    a new file and diff.

## Commands (PowerShell, venv active)
- `python run_pipeline.py <extract|parse|map|features|backtest|all> --subject <name>`
- `python -m pytest`
- `streamlit run app/streamlit_app.py`

## Decisions
- `data/raw/` and anything with full question text (`questions.csv`, raw text) are never
  committed. Only derived data (topics, marks, mappings by question ID) is published.
- Topic changes and other data decisions are logged with reasons in `docs/decisions.md`.
  Topics are frozen before the gold set is made.
- Papers with `is_verified_past_paper=false` stay in, but the backtest is reported with
  and without them.
- No `pdf2image`: `pdfplumber` renders pages for OCR, which is an optional extra.
- `papers.csv` holds each paper's year, exam type and marks per question. The user fills in
  what the papers don't print.
- **Sealed holdout:** never open, parse, search or ask for a file with HOLDOUT in its name
  until the predictions are committed and tagged (`docs/NM_PLAN.md`, Phase NM-4 step 3).
