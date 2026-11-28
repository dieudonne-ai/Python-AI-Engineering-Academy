# Progress Log

A dated record of every development session: what was built, which files changed,
which commits were made, which tests ran, and what comes next.

## Summary

| Metric | Value |
|--------|-------|
| Modules started | 1 (Module 01 — Python Foundations) |
| Lessons completed | 4 / 9 in Module 01 |
| Automated tests | 195 passing |
| Notebooks (executed) | 4 |
| Diagrams | 12 |
| PDF handouts | 4 |

## Sessions

### 2026-11-28 — Session 2: Lessons 03-04 and material quality checks

**Lessons completed**
- Module 01 · Lesson 03 — Functions, scope and docstrings
- Module 01 · Lesson 04 — Strings and text processing (multilingual SMS cleaning)

**Files created**
- `modules/01-python-foundations/lesson-03-functions/` — `lesson.md`, `examples.py`,
  `exercises.py` (12 exercises), `solutions.py`, `notebook.ipynb`, `diagrams/`
  (`parameter_kinds.png`, `legb_scope.png`, `closure_factory.png`)
- `modules/01-python-foundations/lesson-04-strings/` — `lesson.md`, `examples.py`,
  `exercises.py` (13 exercises), `solutions.py`, `notebook.ipynb`, `diagrams/`
  (`string_indexing.png`, `text_cleaning_pipeline.png`, `unicode_encoding.png`)
- `docs/pdf/01-python-foundations--lesson-03-functions.pdf`,
  `docs/pdf/01-python-foundations--lesson-04-strings.pdf`
- `tests/test_m01_l03_functions.py`, `tests/test_m01_l04_strings.py`,
  `tests/test_lesson_quality.py`

**Files modified**
- `tools/build_diagrams.py` — six new diagram functions
- `tools/build_notebooks.py` — Lesson 03/04 notebooks; new `--only` filter
- `tools/build_pdfs.py` — NFC-normalises text so Yoruba and other accented letters
  render as precomposed glyphs
- `modules/01-python-foundations/README.md`, `docs/pdf/README.md`, `ROADMAP.md`,
  `PROGRESS.md`

**Commits**
1. Add Lesson 03: functions, scope and docstrings
2. Add Lesson 04: strings and multilingual text processing
3. Add cross-lesson quality tests for teaching materials
4. Update roadmap and progress log for session 2 (this entry)

**Tests and quality checks executed**
- `ruff check .` — all checks passed
- `ruff format --check .` — all files formatted
- `pytest` — 195 passed (was 85): 32 new for Lesson 03, 54 for Lesson 04, 16
  cross-lesson quality checks, plus notebook/diagram/PDF checks for the new lessons
- `python tools/build_notebooks.py --check` — all four notebooks execute without errors
- Both new `examples.py` scripts run cleanly (now also enforced by a test)
- Docstring examples (`doctest`) in both new solution files pass (enforced by tests)
- `ACADEMY_TARGET=exercises pytest` on the new lessons fails as expected on the
  unimplemented stubs (the learner's workspace)

**Notes**
- Bug caught while writing Lesson 04: a naive `isalnum()` punctuation filter deletes
  Yoruba tone marks (combining characters such as U+0300 have no precomposed form
  after a dot-below letter). The solution, the lesson text and a regression test now
  keep combining marks; this became a teaching point in the lesson.
- Diagrams avoid Ge'ez and emoji glyphs because DejaVu Sans (the bundled font) lacks
  them; the lesson text still discusses Ge'ez script.
- Real-world contexts used: mobile-money fees with caps, currency converters,
  loan amortisation, activation registries, threshold classifiers for fraud vs
  malaria screening, E.164 phone normalisation for Kenya/Rwanda/Nigeria, phone
  masking under the Kenya DPA 2019 and Nigeria NDPA 2023, payment-SMS parsing, bulk
  SMS cost (GSM-7 vs UCS-2), Swahili/English language identification with trigrams.

**Planned for next session**
- Lesson 05 — Lists and tuples (sorting, slicing, copying, list comprehensions
  preview; market-price series)
- Lesson 06 — Dictionaries and sets (counting, grouping, lookups; vocabulary
  building for NLP)
- Diagrams, notebooks, PDFs and tests for both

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
