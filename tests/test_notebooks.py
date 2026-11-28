"""Structural checks for the committed lesson notebooks.

Full execution happens in ``python tools/build_notebooks.py --check``; these fast
tests make sure every lesson ships a valid notebook with no error outputs.
"""

from __future__ import annotations

from pathlib import Path

import nbformat
import pytest

MODULES = Path(__file__).resolve().parents[1] / "modules"
LESSON_DIRS = sorted(p for p in MODULES.glob("*/lesson-*") if p.is_dir())


@pytest.mark.parametrize("lesson", LESSON_DIRS, ids=lambda p: p.name)
def test_lesson_has_required_files(lesson):
    for name in ["lesson.md", "examples.py", "exercises.py", "solutions.py", "notebook.ipynb"]:
        assert (lesson / name).is_file(), f"{lesson.name} is missing {name}"


@pytest.mark.parametrize("lesson", LESSON_DIRS, ids=lambda p: p.name)
def test_notebook_is_valid_and_error_free(lesson):
    nb = nbformat.read(lesson / "notebook.ipynb", as_version=4)
    nbformat.validate(nb)
    for cell in nb.cells:
        if cell.cell_type == "code":
            assert all(out.get("output_type") != "error" for out in cell.get("outputs", []))


@pytest.mark.parametrize("lesson", LESSON_DIRS, ids=lambda p: p.name)
def test_lesson_diagrams_exist(lesson):
    text = (lesson / "lesson.md").read_text(encoding="utf-8")
    for line in text.splitlines():
        if line.startswith("![") and "](" in line:
            target = line.split("](", 1)[1].rstrip(")")
            assert (lesson / target).is_file(), f"missing diagram {target}"
