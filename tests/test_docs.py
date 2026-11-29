"""Every lesson must ship a PDF handout, and the Markdown converter must behave."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LESSONS = sorted((ROOT / "modules").glob("*/lesson-*/lesson.md"))


def _load_build_pdfs():
    spec = importlib.util.spec_from_file_location("build_pdfs", ROOT / "tools" / "build_pdfs.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("lesson_md", LESSONS, ids=lambda p: p.parent.name)
def test_pdf_handout_exists(lesson_md):
    pdf = ROOT / "docs" / "pdf" / f"{lesson_md.parent.parent.name}--{lesson_md.parent.name}.pdf"
    assert pdf.is_file(), f"run `python tools/build_pdfs.py` to create {pdf.name}"
    assert pdf.read_bytes().startswith(b"%PDF")


def test_inline_markdown_conversion():
    build_pdfs = _load_build_pdfs()
    out = build_pdfs.inline("**compare with `a == b`** and *think* <carefully>")
    assert out.startswith("<b>compare with <font")
    assert "a == b" in out
    assert "<i>think</i>" in out
    assert "&lt;carefully&gt;" in out


def test_table_row_split_respects_code_pipes():
    build_pdfs = _load_build_pdfs()
    assert build_pdfs.split_row("| `a | b` | c |") == ["`a | b`", "c"]


def test_table_row_split_unescapes_pipes():
    build_pdfs = _load_build_pdfs()
    assert build_pdfs.split_row(r"| `a \| b` | union |") == ["`a | b`", "union"]
    assert build_pdfs.split_row(r"| x \| y | z |") == ["x | y", "z"]
