"""Lesson 08 — exercises.

Replace each ``raise NotImplementedError`` with your implementation, then run:

    ACADEMY_TARGET=exercises pytest tests/test_m01_l08_files_csv_json.py

Rules of the game: use the standard library only (``pathlib``, ``csv``, ``json``,
``hashlib``, ``os``, ``tempfile``) — no pandas yet. Always pass
``encoding="utf-8"`` when opening text files, and ``newline=""`` for CSV files.
The tests use pytest's ``tmp_path`` fixture, so nothing is written to your project.
"""

from __future__ import annotations

# The modules you will need (unused until you implement the stubs).
import csv  # noqa: F401
import hashlib  # noqa: F401
import json  # noqa: F401
import os  # noqa: F401
import tempfile  # noqa: F401
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

PathLike = str | Path  # a type alias: "anything that names a file"


def read_lines(path: PathLike) -> list[str]:
    """Return the lines of a UTF-8 text file without line endings, skipping blanks.

    Whitespace-only lines count as blank. Other lines keep their inner spacing but
    lose trailing whitespace (including ``\\r`` from Windows files).

    >>> import tempfile, pathlib
    >>> tmp = pathlib.Path(tempfile.mkdtemp()) / "sms.txt"
    >>> _ = tmp.write_text("mvua kesho\\n\\n  jua kali \\n", encoding="utf-8")
    >>> read_lines(tmp)
    ['mvua kesho', '  jua kali']
    """
    raise NotImplementedError


def write_lines(path: PathLike, lines: Iterable[str]) -> int:
    """Write each line followed by ``"\\n"`` to a UTF-8 file and return the count.

    Create missing parent directories. Overwrite an existing file.

    >>> import tempfile, pathlib
    >>> target = pathlib.Path(tempfile.mkdtemp()) / "out" / "a.txt"
    >>> write_lines(target, ["one", "two"]), target.read_text(encoding="utf-8")
    (2, 'one\\ntwo\\n')
    """
    raise NotImplementedError


def read_csv_records(path: PathLike) -> list[dict[str, str]]:
    """Read a CSV file with a header row into a list of dictionaries.

    Strip surrounding whitespace from every header and value. Rows whose values are
    all empty are skipped. Missing trailing cells become ``""``. Values stay strings:
    converting types is the caller's decision.

    >>> import tempfile, pathlib
    >>> f = pathlib.Path(tempfile.mkdtemp()) / "prices.csv"
    >>> _ = f.write_text("market, crop ,price\\nKisumu, maize, 42\\n", encoding="utf-8")
    >>> read_csv_records(f)
    [{'market': 'Kisumu', 'crop': 'maize', 'price': '42'}]
    """
    raise NotImplementedError


def write_csv_records(
    path: PathLike, records: Sequence[Mapping[str, Any]], fieldnames: Sequence[str] | None = None
) -> int:
    """Write dictionaries to a CSV file with a header row; return the number of rows.

    ``fieldnames`` defaults to the keys of the first record. Keys missing from a
    record are written as empty cells; extra keys raise ``ValueError`` (the
    ``csv.DictWriter`` default). With no records and no ``fieldnames``, raise
    ``ValueError``. Create missing parent directories.

    >>> import tempfile, pathlib
    >>> f = pathlib.Path(tempfile.mkdtemp()) / "out.csv"
    >>> write_csv_records(f, [{"crop": "maize", "note": "dry, cool"}])
    1
    >>> f.read_text(encoding="utf-8").splitlines()
    ['crop,note', 'maize,"dry, cool"']
    """
    raise NotImplementedError


def load_json(path: PathLike, default: Any = None) -> Any:
    """Load a JSON file; return ``default`` if the file does not exist.

    If the file exists but is not valid JSON, raise ``ValueError`` whose message
    contains the file name and the line number of the problem, chained from the
    original ``json.JSONDecodeError``.

    >>> load_json("/no/such/settings.json", default={})
    {}
    """
    raise NotImplementedError


def save_json(path: PathLike, data: Any) -> Path:
    """Save ``data`` as pretty JSON (2-space indent, UTF-8, keys in original order).

    Write **atomically**: write to a temporary file in the same directory, then
    replace the target with ``os.replace``. A crash half-way never leaves a
    truncated file behind. Non-ASCII text is written as-is (``ensure_ascii=False``).
    The file ends with a newline. Return the target as a ``Path``.

    >>> import tempfile, pathlib
    >>> target = pathlib.Path(tempfile.mkdtemp()) / "model.json"
    >>> save_json(target, {"lang": "sw", "label": "hali ya hewa"}).name
    'model.json'
    >>> load_json(target)["label"]
    'hali ya hewa'
    """
    raise NotImplementedError


def read_jsonl(path: PathLike) -> list[Any]:
    """Read a JSON Lines file: one JSON value per line. Blank lines are skipped.

    Raise ``ValueError`` mentioning the 1-based line number of the first invalid
    line, chained from the ``json.JSONDecodeError``.

    >>> import tempfile, pathlib
    >>> f = pathlib.Path(tempfile.mkdtemp()) / "events.jsonl"
    >>> _ = f.write_text('{"id": 1}\\n\\n{"id": 2}\\n', encoding="utf-8")
    >>> read_jsonl(f)
    [{'id': 1}, {'id': 2}]
    """
    raise NotImplementedError


def append_jsonl(path: PathLike, record: Any) -> None:
    """Append one record as a single compact JSON line (``ensure_ascii=False``).

    Create the file (and parent directories) if needed. This is how prediction logs
    and event streams are written: appending never rewrites earlier lines.

    >>> import tempfile, pathlib
    >>> f = pathlib.Path(tempfile.mkdtemp()) / "log.jsonl"
    >>> append_jsonl(f, {"pred": "fraud"}); append_jsonl(f, {"pred": "ok"})
    >>> f.read_text(encoding="utf-8")
    '{"pred": "fraud"}\\n{"pred": "ok"}\\n'
    """
    raise NotImplementedError


def find_files(root: PathLike, suffix: str) -> list[str]:
    """Find files under ``root`` (recursively) whose suffix matches, case-insensitively.

    ``suffix`` may be given with or without the dot (``".csv"`` or ``"csv"``).
    Return paths **relative to root** as POSIX strings (forward slashes), sorted.
    Hidden files and directories (name starting with ``.``) are ignored.

    >>> import tempfile, pathlib
    >>> root = pathlib.Path(tempfile.mkdtemp())
    >>> for name in ["b.CSV", "data/a.csv", "notes.txt", ".cache/x.csv"]:
    ...     (root / name).parent.mkdir(parents=True, exist_ok=True)
    ...     _ = (root / name).write_text("", encoding="utf-8")
    >>> find_files(root, "csv")
    ['b.CSV', 'data/a.csv']
    """
    raise NotImplementedError


def csv_to_jsonl(
    csv_path: PathLike, jsonl_path: PathLike, numeric: Iterable[str] = ()
) -> tuple[int, list[int]]:
    """Convert a CSV file to JSON Lines, casting the ``numeric`` columns to ``float``.

    Empty numeric cells become ``None`` (JSON ``null``). A row whose numeric cell
    cannot be parsed is **skipped**, and its CSV line number (header = line 1, so
    the first data row is line 2) is reported. Return ``(rows_written,
    skipped_line_numbers)``. The output file is overwritten. Raise ``KeyError`` if a
    ``numeric`` column is not in the CSV header.

    >>> import tempfile, pathlib
    >>> d = pathlib.Path(tempfile.mkdtemp())
    >>> _ = (d / "p.csv").write_text("crop,price\\nmaize,42\\nbeans,n/a\\nrice,\\n",
    ...                              encoding="utf-8")
    >>> csv_to_jsonl(d / "p.csv", d / "p.jsonl", numeric=["price"])
    (2, [3])
    >>> read_jsonl(d / "p.jsonl")
    [{'crop': 'maize', 'price': 42.0}, {'crop': 'rice', 'price': None}]
    """
    raise NotImplementedError


def file_sha256(path: PathLike, chunk_size: int = 65536) -> str:
    """Return the SHA-256 hex digest of a file, reading it in binary chunks.

    Reading in chunks keeps memory use constant, even for multi-gigabyte datasets
    or model weights. The digest identifies an exact version of a file.

    >>> import tempfile, pathlib
    >>> f = pathlib.Path(tempfile.mkdtemp()) / "data.bin"
    >>> _ = f.write_bytes(b"abc")
    >>> file_sha256(f)[:16]
    'ba7816bf8f01cfea'
    """
    raise NotImplementedError


def next_available_path(path: PathLike) -> Path:
    """Return ``path`` if it does not exist, otherwise the first free ``stem-N.suffix``.

    ``N`` starts at 1. Used to save reports or model checkpoints without
    overwriting earlier ones.

    >>> import tempfile, pathlib
    >>> d = pathlib.Path(tempfile.mkdtemp())
    >>> _ = (d / "report.csv").write_text("", encoding="utf-8")
    >>> next_available_path(d / "report.csv").name
    'report-1.csv'
    """
    raise NotImplementedError
