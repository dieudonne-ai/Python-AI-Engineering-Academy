# Module 01 — Python Foundations

**Goal:** write small, correct, readable Python programs and understand *why* they
behave the way they do. Everything in later modules (NumPy, pandas, PyTorch, LLM
applications) is built on the ideas introduced here.

## Prerequisites
- A computer with Python 3.10+ installed (`python --version`).
- A text editor (VS Code is recommended) and a terminal.
- No prior programming experience is assumed.

## Lessons

| # | Lesson | Key ideas |
|---|--------|-----------|
| 01 | [Variables, data types and operators](lesson-01-variables-and-types/lesson.md) | names vs objects, `int`/`float`/`str`/`bool`/`None`, operators, conversion, `Decimal` for money |
| 02 | [Control flow: conditions and loops](lesson-02-control-flow/lesson.md) | `if/elif/else`, truthiness, `for`, `while`, `range`, `break`/`continue`, loop patterns |
| 03 | [Functions, scope and docstrings](lesson-03-functions/lesson.md) | parameters, `*args`/`**kwargs`, keyword-only, mutable defaults, LEGB, closures, registries, pure functions, docstrings |
| 04 | [Strings and text processing](lesson-04-strings/lesson.md) | slicing, methods, f-string format specs, Unicode/UTF-8, NFC, SMS cleaning pipelines, n-grams |
| 05 | [Lists and tuples](lesson-05-lists-and-tuples/lesson.md) | slicing, mutation vs new objects, aliasing and copies, unpacking, key functions, stable sort, Big-O, sliding windows, batching, chronological splits |
| 06 | [Dictionaries and sets](lesson-06-dicts-and-sets/lesson.md) | `get`/`setdefault`, insertion order, hashing and hashable keys, counting/grouping/inverting, set algebra, O(1) membership, vocabularies, encoding, bag-of-words |
| 07 | [Errors and exceptions](lesson-07-errors-and-exceptions/lesson.md) | tracebacks, the exception hierarchy, `try`/`except`/`else`/`finally`, LBYL vs EAFP, custom exceptions, `raise ... from`, quarantining bad records, collecting validation errors, retry with backoff, fail-fast config |
| 08 | [Files, paths, CSV and JSON](lesson-08-files-csv-json/lesson.md) | `pathlib`, file modes, `with`, UTF-8, streaming lines, `csv.DictReader`/`DictWriter` and quoting, JSON round trips, JSON Lines logs, atomic writes, `rglob`, SHA-256 data fingerprints |
| 09 | Mini-project: mobile-money ledger CLI | _planned_ |

## How to study each lesson
1. Read `lesson.md` (or the PDF in `docs/pdf/`).
2. Run `examples.py` and change things to see what happens.
3. Open `notebook.ipynb` to experiment interactively.
4. Implement the functions in `exercises.py`.
5. Run `ACADEMY_TARGET=exercises pytest tests/<lesson test file>` until green.
6. Only then compare with `solutions.py`.
