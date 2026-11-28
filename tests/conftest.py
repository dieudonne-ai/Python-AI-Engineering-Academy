"""Shared pytest helpers.

Lesson code lives in directories whose names contain hyphens (for readability),
so it cannot be imported with a normal ``import`` statement. ``load_module``
imports a file by path instead.

Set the environment variable ``ACADEMY_TARGET=exercises`` to run the test-suite
against *your own* answers in ``exercises.py`` instead of the reference
``solutions.py``.
"""

from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path
from types import ModuleType

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
MODULES_DIR = REPO_ROOT / "modules"


def load_module(relative_path: str, name: str) -> ModuleType:
    """Import a Python file located at ``modules/<relative_path>``."""
    path = MODULES_DIR / relative_path
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:  # pragma: no cover - defensive
        raise ImportError(f"Cannot load {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def target_file() -> str:
    """Return ``solutions.py`` (default) or ``exercises.py``."""
    return "exercises.py" if os.environ.get("ACADEMY_TARGET") == "exercises" else "solutions.py"


@pytest.fixture
def lesson_loader():
    """Fixture returning a function that loads the chosen target of a lesson."""

    def _load(lesson_dir: str):
        name = lesson_dir.replace("/", "_").replace("-", "_") + "_" + target_file()[:-3]
        return load_module(f"{lesson_dir}/{target_file()}", name)

    return _load
