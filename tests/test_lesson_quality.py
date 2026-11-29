"""Cross-lesson quality checks.

These tests guard the *teaching materials* themselves rather than any single
lesson's logic:

- every ``examples.py`` runs from start to finish as a script;
- ``exercises.py`` offers exactly the same public functions, with exactly the same
  signatures, as ``solutions.py`` (so the tests a learner runs match the stubs);
- every public solution function has a docstring;
- every exercise file still contains at least one unimplemented stub, so a
  solution is never shipped to learners by accident;
- the docstring examples a learner reads in ``exercises.py`` (their specification)
  agree with the reference solutions, so the two files cannot drift apart.
"""

from __future__ import annotations

import doctest
import inspect
import os
import subprocess
import sys
from pathlib import Path
from types import ModuleType

import pytest
from conftest import load_module

MODULES = Path(__file__).resolve().parents[1] / "modules"
LESSON_DIRS = sorted(p for p in MODULES.glob("*/lesson-*") if (p / "solutions.py").is_file())


def _public_functions(module: ModuleType) -> dict[str, inspect.Signature]:
    """Map name -> signature for functions defined in ``module`` itself."""
    return {
        name: inspect.signature(obj)
        for name, obj in vars(module).items()
        if inspect.isfunction(obj)
        and not name.startswith("_")
        and obj.__module__ == module.__name__
    }


def _load(lesson: Path, filename: str) -> ModuleType:
    relative = lesson.relative_to(MODULES).as_posix()
    name = f"quality_{relative.replace('/', '_').replace('-', '_')}_{filename[:-3]}"
    return load_module(f"{relative}/{filename}", name)


@pytest.mark.parametrize("lesson", LESSON_DIRS, ids=lambda p: p.name)
def test_examples_script_runs(lesson):
    result = subprocess.run(
        [sys.executable, str(lesson / "examples.py")],
        capture_output=True,
        text=True,
        timeout=60,
        cwd=lesson,
        env={**os.environ, "PYTHONIOENCODING": "utf-8"},
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip(), "examples.py should print something instructive"


@pytest.mark.parametrize("lesson", LESSON_DIRS, ids=lambda p: p.name)
def test_exercise_signatures_match_solutions(lesson):
    exercises = _public_functions(_load(lesson, "exercises.py"))
    solutions = _public_functions(_load(lesson, "solutions.py"))
    assert exercises.keys() == solutions.keys()
    for name, signature in solutions.items():
        assert str(exercises[name]) == str(signature), f"{name}: signatures differ"


@pytest.mark.parametrize("lesson", LESSON_DIRS, ids=lambda p: p.name)
def test_solution_functions_have_docstrings(lesson):
    module = _load(lesson, "solutions.py")
    missing = [
        name for name in _public_functions(module) if not inspect.getdoc(getattr(module, name))
    ]
    assert not missing, f"functions without docstrings: {missing}"


@pytest.mark.parametrize("lesson", LESSON_DIRS, ids=lambda p: p.name)
def test_exercises_contain_stubs(lesson):
    source = (lesson / "exercises.py").read_text(encoding="utf-8")
    assert "raise NotImplementedError" in source


@pytest.mark.parametrize("lesson", LESSON_DIRS, ids=lambda p: p.name)
def test_exercise_examples_hold_for_solutions(lesson, monkeypatch):
    """Run every ``>>>`` example from the exercise stubs against the solutions."""
    monkeypatch.chdir(lesson)  # examples may refer to files relative to the lesson
    exercises = _load(lesson, "exercises.py")
    solutions = _load(lesson, "solutions.py")
    parser = doctest.DocTestParser()
    runner = doctest.DocTestRunner(optionflags=doctest.ELLIPSIS)
    report: list[str] = []
    for name in _public_functions(exercises):
        docstring = inspect.getdoc(getattr(exercises, name)) or ""
        if ">>>" not in docstring:
            continue
        # A fresh copy of the solutions' namespace for each function, as doctest does.
        test = parser.get_doctest(docstring, dict(vars(solutions)), name, str(lesson), 0)
        runner.run(test, out=report.append)
    result = runner.summarize(verbose=False)
    assert result.failed == 0, "exercise examples disagree with solutions.py:\n" + "".join(report)
