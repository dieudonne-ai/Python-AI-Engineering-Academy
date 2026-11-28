# Progress Log

A dated record of every development session: what was built, which files changed,
which commits were made, which tests ran, and what comes next.

## Summary

| Metric | Value |
|--------|-------|
| Modules started | 1 (Module 01 — Python Foundations) |
| Lessons completed | 2 / 9 in Module 01 |
| Automated tests | 85 passing |
| Notebooks (executed) | 2 |
| Diagrams | 6 |
| PDF handouts | 2 |

## Sessions

### 2026-11-28 — Session 1: Academy bootstrap, Lessons 01-02

**Lessons completed**
- Module 01 · Lesson 01 — Variables, data types and operators
- Module 01 · Lesson 02 — Control flow: conditions and loops

**Files created**
- Repository: `README.md`, `ROADMAP.md`, `PROGRESS.md`, `pyproject.toml`,
  `requirements.txt`, `.gitignore`, `.github/workflows/ci.yml`
- `modules/01-python-foundations/README.md`
- Lesson 01 and Lesson 02 folders, each with `lesson.md`, `examples.py`,
  `exercises.py`, `solutions.py`, `notebook.ipynb` and `diagrams/` (3 PNGs each)
- Tooling: `tools/build_diagrams.py`, `tools/build_notebooks.py`, `tools/build_pdfs.py`
- Docs: `docs/pdf/` with two lesson handouts and an index
- Tests: `tests/conftest.py`, `tests/test_m01_l01_variables_and_types.py`,
  `tests/test_m01_l02_control_flow.py`, `tests/test_notebooks.py`, `tests/test_docs.py`

**Commits**
1. Bootstrap academy: README, roadmap, progress log, tooling and CI
2. Add Module 01 overview and Lesson 01: variables, data types and operators
3. Add Lesson 02: control flow — conditions, loops and loop patterns
4. Add reproducible diagram generator and six lesson diagrams
5. Add executed Jupyter notebooks for Lessons 01-02 and notebook tests
6. Add pure-Python PDF handout builder and PDFs for Lessons 01-02
7. Update roadmap and progress log for session 1 (this entry)

**Tests and quality checks executed**
- `ruff check .` — all checks passed
- `ruff format --check .` — all files formatted
- `pytest` — 85 passed (solutions, notebook structure, diagrams, PDFs, PDF converter)
- `python tools/build_notebooks.py --check` — both notebooks execute without errors
- Both `examples.py` scripts run cleanly
- `ACADEMY_TARGET=exercises pytest` fails as expected on the unimplemented stubs
  (the learner's workspace)

**Notes**
- The GitHub repository was empty at the start of the session; this session
  created its initial history.
- Real-world contexts used: mobile-money fees, currency conversion, BMI for
  community-health apps, crop yields, tiered electricity tariffs, USSD menus,
  fraud screening, early stopping in model training.

**Planned for next session**
- Lesson 03 — Functions, scope and docstrings
- Lesson 04 — Strings and text processing (multilingual SMS cleaning)
- Diagrams, notebooks, PDFs and tests for both
