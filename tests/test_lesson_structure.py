"""Structural checks for lesson Markdown and the course indexes.

Every lesson follows the same teaching template (see ``ROADMAP.md``). These tests
keep that template honest as the curriculum grows:

- the required sections are present and the numbered sections are sequential;
- the lesson lists at least three learning objectives;
- the test file the lesson tells learners to run exists and targets this lesson;
- every stub in ``exercises.py`` is described in the lesson's Exercises section;
- every diagram in ``diagrams/`` is used by the lesson (no orphans), and every
  relative link resolves;
- the module README links every lesson and the PDF index lists every handout.
"""

from __future__ import annotations

import ast
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LESSONS = sorted(p.parent for p in (ROOT / "modules").glob("*/lesson-*/lesson.md"))
REQUIRED_SECTIONS = [
    "Learning objectives",
    "Real-world use cases",
    "Common mistakes",
    "Exercises",
    "Summary",
    "Further reading",
]
LINK = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)\)")
CODE_BLOCK = re.compile(r"```.*?```", re.DOTALL)


def _text(lesson: Path) -> str:
    return (lesson / "lesson.md").read_text(encoding="utf-8")


def _headings(text: str) -> list[str]:
    prose = CODE_BLOCK.sub("", text)  # "## " inside a code block is not a heading
    return [line[3:].strip() for line in prose.splitlines() if line.startswith("## ")]


def _section(text: str, title_suffix: str) -> str:
    """Return the body of the first ``## ...<title_suffix>`` section."""
    match = re.search(
        rf"^## (?:\d+\. )?{re.escape(title_suffix)}\s*$(.*?)(?=^## |\Z)",
        text,
        re.MULTILINE | re.DOTALL,
    )
    assert match, f"section {title_suffix!r} not found"
    return match.group(1)


@pytest.mark.parametrize("lesson", LESSONS, ids=lambda p: p.name)
def test_required_sections_present(lesson):
    titles = [re.sub(r"^\d+\.\s*", "", h) for h in _headings(_text(lesson))]
    missing = [s for s in REQUIRED_SECTIONS if s not in titles]
    assert not missing, f"missing sections: {missing}"


@pytest.mark.parametrize("lesson", LESSONS, ids=lambda p: p.name)
def test_numbered_sections_are_sequential(lesson):
    numbers = [int(h.split(".")[0]) for h in _headings(_text(lesson)) if h[0].isdigit()]
    assert numbers == list(range(1, len(numbers) + 1))


@pytest.mark.parametrize("lesson", LESSONS, ids=lambda p: p.name)
def test_has_learning_objectives(lesson):
    body = _section(_text(lesson), "Learning objectives")
    objectives = re.findall(r"^\d+\. ", body, re.MULTILINE)
    assert len(objectives) >= 3


@pytest.mark.parametrize("lesson", LESSONS, ids=lambda p: p.name)
def test_referenced_test_file_targets_this_lesson(lesson):
    referenced = set(re.findall(r"tests/(test_\w+\.py)", _text(lesson)))
    assert len(referenced) == 1, f"expected one test file, found {referenced}"
    test_file = ROOT / "tests" / referenced.pop()
    assert test_file.is_file(), f"{test_file.name} does not exist"
    relative = lesson.relative_to(ROOT / "modules").as_posix()
    assert f'LESSON = "{relative}"' in test_file.read_text(encoding="utf-8")


@pytest.mark.parametrize("lesson", LESSONS, ids=lambda p: p.name)
def test_every_exercise_is_described(lesson):
    tree = ast.parse((lesson / "exercises.py").read_text(encoding="utf-8"))
    # Only stubs are exercises; fully implemented helpers (e.g. ``relu``) are provided.
    functions = [
        node.name
        for node in tree.body
        if isinstance(node, ast.FunctionDef)
        and not node.name.startswith("_")
        and "NotImplementedError" in ast.unparse(node)
    ]
    assert functions, "exercises.py contains no stubs"
    body = _section(_text(lesson), "Exercises")
    undocumented = [name for name in functions if f"`{name}(" not in body]
    assert not undocumented, f"not described in the Exercises section: {undocumented}"


@pytest.mark.parametrize("lesson", LESSONS, ids=lambda p: p.name)
def test_relative_links_resolve(lesson):
    for target in LINK.findall(CODE_BLOCK.sub("", _text(lesson))):
        if "://" in target or target.startswith("#"):
            continue
        assert (lesson / target).exists(), f"broken link: {target}"


@pytest.mark.parametrize("lesson", LESSONS, ids=lambda p: p.name)
def test_no_orphan_diagrams(lesson):
    text = _text(lesson)
    for image in sorted((lesson / "diagrams").glob("*.png")):
        assert f"diagrams/{image.name}" in text, f"{image.name} is never shown in the lesson"


@pytest.mark.parametrize("lesson", LESSONS, ids=lambda p: p.name)
def test_module_readme_links_lesson(lesson):
    readme = (lesson.parent / "README.md").read_text(encoding="utf-8")
    assert f"]({lesson.name}/lesson.md)" in readme


@pytest.mark.parametrize("lesson", LESSONS, ids=lambda p: p.name)
def test_pdf_index_lists_handout(lesson):
    index = (ROOT / "docs" / "pdf" / "README.md").read_text(encoding="utf-8")
    assert f"({lesson.parent.name}--{lesson.name}.pdf)" in index
