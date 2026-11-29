# Progress Log

A dated record of every development session: what was built, which files changed,
which commits were made, which tests ran, and what comes next.

## Summary

| Metric | Value |
|--------|-------|
| Modules started | 1 (Module 01 — Python Foundations) |
| Lessons completed | 6 / 9 in Module 01 |
| Automated tests | 337 passing |
| Notebooks (executed) | 6 |
| Diagrams | 18 |
| PDF handouts | 6 |

## Sessions

### 2026-11-29 — Session 3: Lessons 05-06 and lesson-structure checks

**Lessons completed**
- Module 01 · Lesson 05 — Lists and tuples (price series, copies, sorting, batching)
- Module 01 · Lesson 06 — Dictionaries and sets (hashing, set algebra, vocabularies)

**Files created**
- `modules/01-python-foundations/lesson-05-lists-and-tuples/` — `lesson.md`,
  `examples.py`, `exercises.py` (13 exercises), `solutions.py`, `notebook.ipynb`,
  `diagrams/` (`sliding_window.png`, `list_aliasing.png`, `batches_and_split.png`)
- `modules/01-python-foundations/lesson-06-dicts-and-sets/` — `lesson.md`,
  `examples.py`, `exercises.py` (14 exercises), `solutions.py`, `notebook.ipynb`,
  `diagrams/` (`hash_table.png`, `set_operations.png`, `vocabulary_pipeline.png`)
- `docs/pdf/01-python-foundations--lesson-05-lists-and-tuples.pdf`,
  `docs/pdf/01-python-foundations--lesson-06-dicts-and-sets.pdf`
- `tests/test_m01_l05_lists_and_tuples.py`, `tests/test_m01_l06_dicts_and_sets.py`,
  `tests/test_lesson_structure.py`

**Files modified**
- `tools/build_diagrams.py` (six new diagrams), `tools/build_notebooks.py` (two new
  notebooks), `tools/build_pdfs.py` (escaped pipes in tables), `tests/test_docs.py`
- `modules/01-python-foundations/README.md`, `docs/pdf/README.md`, `ROADMAP.md`,
  `PROGRESS.md`

**Commits**
1. Add Lesson 05: lists and tuples for price series and ML batching
2. Support GitHub-style escaped pipes in PDF table conversion
3. Add Lesson 06: dictionaries and sets, from hashing to vocabularies
4. Add structural tests for lesson Markdown and course indexes
5. Update roadmap and progress log for session 3 (this entry)

**Tests and quality checks executed**
- `ruff check .` — all checks passed
- `ruff format --check .` — all files formatted (including code blocks in `lesson.md`)
- `pytest` — 337 passed (was 195): 37 for Lesson 05, 34 for Lesson 06, 54 lesson-
  structure checks, 1 new PDF-converter test, plus the per-lesson notebook, diagram,
  PDF and material-quality checks for the two new lessons
- `python tools/build_notebooks.py --check` — all six notebooks execute without errors
- Both new `examples.py` scripts run cleanly; doctests in both solution files pass
- `ACADEMY_TARGET=exercises pytest` on the new lessons fails as expected on the
  unimplemented stubs (the learner's workspace)
- The new structural tests were checked to fail on a deliberately broken lesson (an
  orphan diagram and an undescribed exercise), then the lesson was restored

**Notes**
- The first draft of the structure test flagged `relu`, `sigmoid` and `identity` in
  Lesson 03 as undescribed exercises; they are provided helpers, so the test now
  considers only functions that are still stubs.
- The PDF builder printed a stray backslash for `\|` in Markdown tables (needed on
  GitHub for the set-union operator); fixed and tested.
- Pedagogical points added: `round()` uses banker's rounding (affects split sizes);
  `1`, `1.0` and `True` collapse to one dict key; string hashes are randomised per
  process; `isdisjoint` as a train/test leakage check.
- Real-world contexts used: Kenyan maize market prices, moving averages and
  percentage changes for price alerts, chronological splits for demand forecasting,
  monthly customer retention and churn, duplicate mobile-money transaction codes,
  validating USSD/API payloads, Swahili SMS vocabularies and the agglutination
  argument for subword tokenizers.

**Planned for next session**
- Lesson 07 — Errors and exceptions (robust parsing of payloads and transaction
  records)
- Lesson 08 — Files, paths, CSV and JSON (market-price CSVs, saving a vocabulary)
- Diagrams, notebooks, PDFs and tests for both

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
