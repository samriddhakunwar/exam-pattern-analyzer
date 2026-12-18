# PLAN.md — Exam Pattern Analyzer (build plan for Claude Code)

## What we're building
A data analysis project + Streamlit app: given a **syllabus** and **past exam papers**
(5+ years) for a subject, it shows topic trends and marks weightage, and produces a
**ranked, backtested list of topics most likely to appear in the next exam**.

It does NOT claim to predict the exact questions. It's a study-planning tool, and
every prediction must come with an explanation and an honest accuracy figure.

This is a **portfolio project for data analyst interviews**, so prioritise:
clean data pipeline, explainable methods, honest evaluation, clear visuals, good README.

## Rules for Claude (read before every phase)
1. Work **one phase at a time**. At the end of each phase: run the code, show me the
   results, stage the files and give me the commit command (rule 7), and **stop at the
   CHECKPOINT** until I reply.
2. **Never invent exam data.** Real papers come only from `data/raw/`. If you need test
   data to build the pipeline before I add real papers, generate it into
   `data/synthetic/`, label it clearly as synthetic, and never mix it with real data
   or show it as real in the app/README.
3. Keep methods **simple and explainable**. With only ~5 years of data, avoid complex ML.
4. **No data leakage:** when predicting year N, use only data from years < N.
5. Python 3.11, a virtual environment, pinned versions in `requirements.txt`.
6. Small, focused modules in `src/` with docstrings and type hints; unit tests in `tests/`.
7. **Git: you handle git, except commits. I am the only author of every commit.**
   - **You MAY:** `git init`, `git status`/`diff`/`log`, `git add`/`git restore --staged`,
     create and switch branches (`git switch -c`, `git switch`), `git remote add`,
     `git fetch`, `git pull --ff-only`, `git push` (normal pushes, including `-u` and tags),
     `git merge --ff-only`, `git tag -a`, `git stash`, and `gh repo create` if I'm logged in
     to the GitHub CLI.
   - **You must NEVER create a commit in any way.** That means no `git commit` (including
     `--amend`), and also none of the commands that create commits behind the scenes:
     a merge that isn't fast-forward (`git merge` / `git merge --no-ff`), `git revert`,
     `git cherry-pick`, `git rebase`, `gh pr merge`, or writing files through the GitHub
     API or a bot/Action. When a commit is needed, **stage the files and give me the exact
     `git commit -m "..."` command to run**, then wait until I say I've run it.
   - **Never add attribution to commit messages you suggest:** no `Co-Authored-By:`
     trailer, no "Generated with Claude Code" line, no session links, no mention of Claude
     or AI. A `Co-Authored-By` line is what would list Claude as a contributor on GitHub.
     The same goes for any Pull Request or release text you write.
   - **Ask me first before anything destructive:** `git push --force`, deleting branches
     (local or on GitHub), `git reset --hard`, `git clean`, or rewriting history.
     Never force-push `main`.
   - Each phase works on its own branch (`phase-1-extraction`, `phase-2-mapping`, ...).
     Follow the per-phase git flow below.
8. Ask before deleting any file. Never let API keys or `.streamlit/secrets.toml` get
   into the repo: check `.gitignore` and `git diff --staged` before every commit you
   hand to me.
9. If something in this plan turns out to be wrong or impractical, tell me and suggest
   an alternative instead of silently changing course.

### Per-phase git flow
**At the start of a phase (you):**
```bash
git switch main
git pull --ff-only origin main
git switch -c <phase-branch>             # e.g. phase-2-mapping
```

**When work is ready to commit (you, then me).** You can split a phase into a few small
commits (e.g. extraction, parser, tests) instead of one big one. For each commit:
1. You run `git status` and `git diff --staged` checks, stage only the right files
   with `git add <files...>` (no secrets, no large raw files, no caches), and confirm
   tests pass.
2. You give me the command in a block like this, with one short comment explaining it
   (I'm learning git):
   ```bash
   # Save the staged changes as a commit under my name
   git commit -m "feat: parse questions and marks from PDFs"
   ```
   The message must be plain: one line in `<type>: <summary>` form
   (`feat`, `fix`, `data`, `test`, `docs`, `chore`, `refactor`), with no trailers or
   attribution of any kind (rule 7).
3. You wait until I say I've run it, then check with `git log -1 --format="%an <%ae>%n%B"`
   that the commit is under my name and contains no attribution.

Also commit my manual data edits separately when I make them (e.g. after Checkpoint 1
and Checkpoint 2), with messages like `data: manual corrections to questions.csv`.

**At the checkpoint, after my commits (you):**
```bash
git push -u origin <phase-branch>        # back up the phase branch on GitHub
```
**After I approve the phase (you):**
```bash
git switch main
git pull --ff-only origin main
git merge --ff-only <phase-branch>       # fast-forward: moves main forward, creates NO commit
git push origin main
```
If `--ff-only` refuses (main has moved), don't make a merge commit and don't rebase.
Tell me what happened and give me the commands to run.

At each step, tell me briefly what you ran and what it did, so I learn the workflow.

---

## Phase 0 — Project setup
- Create the repo structure:
  ```
  exam-pattern-analyzer/
  ├── data/
  │   ├── raw/<subject>/            # syllabus + past papers (PDF/images), added by me
  │   ├── processed/<subject>/      # CSVs produced by the pipeline
  │   └── synthetic/                # test-only data, clearly labelled
  ├── src/
  │   ├── extract.py      # PDF / image → raw text
  │   ├── parse.py        # raw text → questions + marks; syllabus → topics
  │   ├── mapping.py      # question → syllabus topic
  │   ├── features.py     # per-topic, per-year features
  │   ├── scoring.py      # likelihood score
  │   ├── backtest.py     # rolling evaluation + baselines
  │   └── config.py       # paths, thresholds, default weights
  ├── notebooks/eda.ipynb
  ├── app/streamlit_app.py  (+ app/pages/ if multipage)
  ├── tests/
  ├── reports/figures/
  ├── requirements.txt, requirements-dev.txt
  ├── .gitignore, README.md, CLAUDE.md
  ```
- Write a short `CLAUDE.md` summarising the project goal and the rules above
  (especially rule 7: Claude handles git except commits; no attribution anywhere).
- Create `.claude/settings.json` so the commit rules are enforced by Claude Code itself,
  not just by instructions:
  ```json
  {
    "attribution": false,
    "permissions": {
      "deny": [
        "Bash(git commit)",
        "Bash(git commit *)",
        "Bash(git revert *)",
        "Bash(git cherry-pick *)",
        "Bash(git rebase *)",
        "Bash(git merge --no-ff *)",
        "Bash(git push --force *)",
        "Bash(git push -f *)",
        "Bash(gh pr merge *)",
        "Bash(gh api *)"
      ],
      "ask": [
        "Bash(git reset *)",
        "Bash(git clean *)",
        "Bash(git branch -D *)",
        "Bash(git push origin --delete *)"
      ]
    }
  }
  ```
  `"attribution": false` turns off the Co-Authored-By trailer and PR attribution that
  Claude Code would otherwise add. The `ask` rules make Claude Code ask me before
  destructive commands. If your Claude Code version rejects any of this, tell me
  instead of silently dropping it.
- After `git init` (below), set these repo-level options so git itself refuses to make
  merge commits, even by accident:
  ```bash
  git config merge.ff only      # every merge must be a fast-forward (no merge commits)
  git config pull.ff only       # pulls never create merge commits either
  ```
- Add a `Makefile` or `run_pipeline.py` with steps: `extract → parse → map → features → backtest`,
  each runnable on its own for a given `--subject`.
- Write a `.gitignore` (venv, `__pycache__`, `.ipynb_checkpoints`, `.env`,
  `.streamlit/secrets.toml`, embedding caches, large OCR intermediates). Ask me whether
  raw papers in `data/raw/` should be committed (fine if small and not copyrighted
  material I'm unsure about) or ignored.
- **CHECKPOINT 0:** show me the structure. Ask me which subject I'm starting with and
  confirm I've put the syllabus and papers in `data/raw/<subject>/`.
  Then do the **one-time git setup** together with me:
  1. **Check my identity first (you):** run `git config user.name` and
     `git config user.email` and show me the result. If they're empty or wrong, give me
     the `git config --global user.name "..."` / `user.email "..."` commands to run, and
     remind me the email must be one that's added to my GitHub account, so the commits
     count as mine.
  2. **You:** `git init`, `git branch -M main`, the two `git config` lines above, then
     stage the setup files (`git add .gitignore README.md CLAUDE.md PLAN.md .claude/settings.json requirements*.txt src tests ...`).
  3. **Me:** run the commit command you give me (`git commit -m "chore: project setup"`).
  4. **You:** create the GitHub repo. If I'm logged in to the GitHub CLI, run
     `gh repo create exam-pattern-analyzer --public --source . --remote origin`
     (ask me first: public or private?). Otherwise, ask me to create an empty repo on
     github.com (no README) and give you the URL, then run
     `git remote add origin <url>`.
  5. **You:** `git push -u origin main`, check with `git remote -v` and
     `git log --oneline`, then `git switch -c phase-1-extraction`.

## Phase 1 — Extraction & parsing
**1a. Text extraction (`extract.py`)**
- Text-based PDFs: `pdfplumber`.
- Scanned PDFs/images: OCR with `pytesseract` (convert PDF pages to images with
  `pdf2image`). Detect automatically: if a page has almost no extractable text, OCR it.
- Save raw text per file to `data/processed/<subject>/raw_text/` so we never re-OCR.
- Infer year + exam type (regular/back) from file names; ask me for a naming convention
  if file names are inconsistent.

**1b. Question parsing (`parse.py`)**
- Split text into questions and sub-questions using numbering patterns
  (`1.`, `Q.1`, `2)`, `(a)`, `b.`, roman numerals). Keep a parent/child link.
- Extract marks (`[5]`, `(10)`, `5 marks`, `10×2=20`, marks in a right-hand column).
- Classify question type with simple rules: numerical (has numbers/units/"calculate",
  "find", "solve"), theory, short/long (by marks).
- Output `questions.csv`:
  `question_id, subject, year, exam_type, q_number, parent_id, text, marks, question_type, source_file, parse_warning`
- Flag anything uncertain in `parse_warning` (missing marks, odd numbering, OCR noise)
  instead of guessing.

**1c. Syllabus parsing**
- Parse the syllabus into units and topics. Output `syllabus_topics.csv`:
  `topic_id, unit, topic_name, description, keywords, teaching_hours, active`
- Auto-suggest `keywords` (key nouns from the topic description); I'll edit them.
- `active` = topic is in the current syllabus (for handling syllabus changes).

**Validation**
- Print a per-year summary: number of questions, total marks parsed vs. full marks of the
  paper, number of warnings. Totals that don't match = parsing problem to fix.
- Unit tests for the numbering/marks regex on tricky examples.
- **CHECKPOINT 1:** show the per-year summary and the 15 rows with the most warnings.
  I'll fix the CSVs by hand where needed. Treat my edited CSVs as the source of truth
  from now on (don't overwrite them on re-run; write to a new file and diff instead).

## Phase 2 — Mapping questions to syllabus topics
**2a. Gold set first (to measure accuracy honestly)**
- Before running any model, create `gold_labels.csv` with a random sample of ~40
  questions (stratified by year) and empty `topic_id` columns. **I label these by hand**
  without seeing the model's output. Stop and wait for me to fill it in.

**2b. Methods (`mapping.py`)**
1. **Keyword baseline:** TF-IDF / keyword overlap between question text and topic
   name + description + keywords.
2. **Embeddings:** a small sentence-embedding model (e.g. `all-MiniLM-L6-v2` via
   `sentence-transformers`, or a lighter ONNX option like `fastembed` if it deploys more
   easily on Streamlit Cloud). Cosine similarity question ↔ topic.
   - Assign the top topic; also assign the 2nd if its score is within a small margin
     (questions can span two topics). Store `confidence`.
   - Cache embeddings to disk.
3. Evaluate both methods on the gold set: top-1 accuracy, top-2 accuracy, and a short
   list of typical errors. Pick the better one (or a blend) and record the numbers.

**2c. Review**
- Output `question_topics.csv`:
  `question_id, topic_id, rank, confidence, method, verified`
- Build a simple review screen (a small Streamlit page or an export sorted by lowest
  confidence first) so I can correct mappings quickly. Mark corrected rows `verified=y`.
- **CHECKPOINT 2:** report gold-set accuracy for each method and how many low-confidence
  mappings need my review. Wait while I review them.

## Phase 3 — Exploratory data analysis (`notebooks/eda.ipynb`)
Answer each question with a chart + 1–2 sentence finding (save charts to `reports/figures/`):
1. Questions and marks per year; paper structure over time.
2. **Topic × year heatmap** of marks (the key chart).
3. Top topics by frequency and by total marks; units by share of marks.
4. **Weightage gap:** each topic/unit's share of exam marks vs. share of syllabus
   (by teaching hours if available, otherwise by topic count).
5. **Never asked** active topics; topics that were dropped from the syllabus.
6. **Recurrence:** gap (in years) between appearances per topic; "due" topics.
7. Question type mix (theory vs numerical, short vs long) over the years.
8. Repeated questions: near-duplicate questions across years (text similarity) and how
   often exact repeats happen.
- End the notebook with a "Key findings" section in plain English.
- **CHECKPOINT 3:** give me the key findings summary.

## Phase 4 — Likelihood scoring & backtest
**4a. Features (`features.py`)** — computed per topic using only training years:
- `frequency` (share of training years the topic appeared), `avg_marks`, `total_marks_share`,
- `recency` (decay-weighted appearances, recent years count more),
- `years_since_last` / `due_gap` (compared with the topic's typical recurrence gap),
- `syllabus_weight` (teaching hours or topic share), `active` flag.
- Normalise features to 0–1.

**4b. Score (`scoring.py`)**
- `score = Σ wᵢ · featureᵢ`, default weights in `config.py`, inactive topics excluded.
- Return a ranked table with each feature's contribution, so the app can explain
  *why* a topic ranks high.
- Confidence label (High/Medium/Low) from score and data availability.

**4c. Backtest (`backtest.py`)**
- Rolling-origin evaluation: train on years ≤ N−1, test on year N, for every N that has
  at least 3 prior years.
- Metrics per test year and averaged:
  - **Topic hit rate @k** (k = 5, 10, 15): share of the test year's topics in the top k.
  - **Marks coverage @k**: share of the test year's marks covered by the top-k topics.
- Baselines: random ranking (average over 1000 shuffles), syllabus weight only,
  frequency only, "same as last year".
- Weight tuning: small grid search over weights using the backtest, but **report both
  default and tuned results**, and warn about overfitting given the tiny sample.
- Save results to `data/processed/<subject>/backtest_results.csv` + a comparison chart.
- Unit tests that prove there is no leakage (features for year N never use year N data).
- **CHECKPOINT 4:** show model vs. baselines. Be honest if the model barely beats them,
  and suggest why.

## Phase 5 — Streamlit app (`app/`)
- **Demo mode:** my real, cleaned subject preloaded from `data/processed/`, so the app
  works instantly in an interview. Subject selector if there are several.
- Pages:
  1. **Home:** problem, how it works (one diagram or 4 steps), disclaimer.
  2. **Overview:** KPIs (papers, years, questions, topics covered / never asked),
     marks by unit per year.
  3. **Topic heatmap:** interactive topic × year heatmap (Plotly), filter by unit/type.
  4. **Predictions:** ranked topic table with score, confidence and a per-topic
     "why" breakdown (feature contributions bar). Slider for k. Download as CSV.
  5. **Model accuracy:** backtest table + chart vs. baselines, with plain-English
     explanation of the metrics.
  6. **Upload your own (beta):** upload syllabus + papers → runs the pipeline → shows a
     review step for parsed questions and low-confidence mappings → then the same
     dashboards. Handle errors gracefully (bad OCR, no questions found).
  7. **Practice paper (optional):** uses an LLM API (key from `st.secrets`, model name in
     config) to draft a mock paper from the top-ranked topics in the same format/marks
     structure as past papers. Clearly label it "AI-generated practice, not a prediction".
     The app must work fully without the API key (hide this page if no key).
  8. **Methodology & limitations:** data sources, mapping accuracy, scoring formula,
     backtest results, limitations (small sample, syllabus changes, examiner randomness).
- Clean look: `.streamlit/config.toml` theme, consistent colours, wide layout,
  `@st.cache_data` for data loading, a header with my name and GitHub link.
- **CHECKPOINT 5:** run `streamlit run app/streamlit_app.py`, click through every page
  (including empty/edge cases), fix all errors, then give me a summary and screenshots
  instructions.

## Phase 6 — Tests & deployment prep
- `pytest` passes; add a GitHub Actions workflow running tests on push.
- Deployment prep for Streamlit Community Cloud:
  - lean `requirements.txt` for the app; dev/notebook deps in `requirements-dev.txt`,
  - `packages.txt` with `tesseract-ocr` and `poppler-utils` if OCR runs in the app,
  - check memory: if the embedding model is too heavy, precompute embeddings for demo
    subjects and use the lightest model for uploads,
  - `.streamlit/secrets.toml.example` for the optional LLM key; real secrets in `.gitignore`.
- README: live demo link placeholder, screenshot placeholders, problem, data pipeline
  diagram, method, **mapping accuracy + backtest results with real numbers**, limitations,
  how to run locally, tech stack, future work.
- **CHECKPOINT 6:** show me test results and the README, then follow the usual per-phase
  git flow (I commit, you push and merge).

## Phase 7 — Final push & release (you run it, I commit)
1. **Pre-push check (you run these checks and report):**
   - `git status` is clean apart from the expected changes; all phase branches are merged
     (`git branch --merged main`).
   - No secrets or keys anywhere in the repo: search the files for things like `api_key`,
     `sk-`, `token`, `password`, and confirm `.streamlit/secrets.toml` and `.env` are ignored.
   - No large files that shouldn't be in git (`git ls-files` + sizes; flag anything > 10 MB).
   - Tests pass and the app starts.
   - Every commit is mine and none mentions Claude: run
     `git log --format="%an <%ae>%n%b" | grep -i -E "claude|co-authored|anthropic"` and
     report anything it finds. If something needs fixing in an existing commit, don't
     rewrite history yourself: explain the problem and give me the commands.
2. **Push and tag the release (you)**, telling me what each command does:
   ```bash
   git switch main
   git pull --ff-only origin main        # make sure local main is up to date
   git status                            # should say "nothing to commit, working tree clean"
   git log --oneline --graph -20         # show me the history of all phases
   git push origin main                  # push the final main to GitHub
   git tag -a v1.0 -m "v1.0: first public version"   # mark this release (a tag is not a commit)
   git push origin v1.0                  # push the tag
   ```
   Then **ask me** whether to delete the merged phase branches. Only if I say yes:
   `git branch -d <branch>` locally and `git push origin --delete <branch>` on GitHub.
3. **Give me a short git cheat sheet** for when I make changes on my own later, including how to:
   - make a small fix (new branch → commit → push → merge, or a Pull Request on GitHub),
   - see what I changed (`git diff`, `git diff --staged`),
   - unstage a file (`git restore --staged <file>`), discard local changes to a file
     (`git restore <file>`, warn that this can't be undone),
   - fix the last commit message (`git commit --amend`, only before pushing),
   - what to do if `git push` is rejected (pull first, resolve conflicts, push again),
   - what to do if I accidentally committed a secret (rotate the key immediately; removing
     it from history alone is not enough).
- **CHECKPOINT 7:** confirm the push and tag reached GitHub (`git ls-remote --heads --tags origin`),
  give me the repo URL, and ask me to open it and check the README renders correctly
  (links, images) and that the Contributors section shows only me. Fix anything I report.

## Phase 8 — Deploy & interview prep
- **FINAL CHECKPOINT** — give me:
  1. Step-by-step Streamlit Cloud deploy instructions (Python 3.11 in Advanced settings,
     adding secrets, custom subdomain). Once it's deployed and I give you the link,
     update the README with the live demo link, stage it, give me the commit command,
     then push after I've committed.
  2. A 2-minute interview walkthrough script: problem → data challenges (OCR, parsing,
     mapping) → method → backtest results vs baselines → limitations → next steps,
     using the real numbers from my data.
  3. 5 likely interview questions about this project with suggested answers.
