"""Lesson 08 — reference solutions.

Try the exercises in ``exercises.py`` before reading these.

Every function accepts a ``str`` or a ``pathlib.Path`` and always reads and writes
text as UTF-8, so Swahili, Amharic or Yoruba text survives on any operating system.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import tempfile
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
    with open(path, encoding="utf-8") as file:
        return [line.rstrip() for line in file if line.strip()]


def write_lines(path: PathLike, lines: Iterable[str]) -> int:
    """Write each line followed by ``"\\n"`` to a UTF-8 file and return the count.

    Create missing parent directories. Overwrite an existing file.

    >>> import tempfile, pathlib
    >>> target = pathlib.Path(tempfile.mkdtemp()) / "out" / "a.txt"
    >>> write_lines(target, ["one", "two"]), target.read_text(encoding="utf-8")
    (2, 'one\\ntwo\\n')
    """
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with path.open("w", encoding="utf-8", newline="\n") as file:
        for line in lines:
            file.write(f"{line}\n")
            count += 1
    return count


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
    with open(path, encoding="utf-8", newline="") as file:
        reader = csv.reader(file)
        header = next(reader, None)
        if header is None:
            return []
        keys = [name.strip() for name in header]
        records = []
        for row in reader:
            values = [value.strip() for value in row]
            if not any(values):
                continue
            values += [""] * (len(keys) - len(values))
            records.append(dict(zip(keys, values, strict=False)))
        return records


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
    if fieldnames is None:
        if not records:
            raise ValueError("cannot infer fieldnames from an empty list of records")
        fieldnames = list(records[0])
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # newline="" lets the csv module control line endings itself.
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(records)
    return len(records)


def load_json(path: PathLike, default: Any = None) -> Any:
    """Load a JSON file; return ``default`` if the file does not exist.

    If the file exists but is not valid JSON, raise ``ValueError`` whose message
    contains the file name and the line number of the problem, chained from the
    original ``json.JSONDecodeError``.

    >>> load_json("/no/such/settings.json", default={})
    {}
    """
    try:
        with open(path, encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return default
    except json.JSONDecodeError as error:
        name = Path(path).name
        raise ValueError(f"{name}: invalid JSON at line {error.lineno}: {error.msg}") from error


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
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    # delete=False: we rename the file ourselves once it is complete.
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", dir=path.parent, prefix=f".{path.name}.", delete=False
    ) as tmp:
        tmp.write(text)
        tmp.flush()
        os.fsync(tmp.fileno())  # make sure the bytes reached the disk
    try:
        os.replace(tmp.name, path)  # atomic on POSIX and Windows
    except OSError:
        os.unlink(tmp.name)
        raise
    return path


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
    records = []
    with open(path, encoding="utf-8") as file:
        for number, line in enumerate(file, start=1):
            if not line.strip():
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as error:
                raise ValueError(f"invalid JSON on line {number}: {error.msg}") from error
    return records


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
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as file:
        file.write(json.dumps(record, ensure_ascii=False) + "\n")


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
    root = Path(root)
    wanted = suffix.lower() if suffix.startswith(".") else f".{suffix.lower()}"
    found = []
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        if any(part.startswith(".") for part in relative.parts):
            continue
        if path.is_file() and path.suffix.lower() == wanted:
            found.append(relative.as_posix())
    return sorted(found)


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
    numeric = list(numeric)
    written, skipped = 0, []
    jsonl_path = Path(jsonl_path)
    jsonl_path.parent.mkdir(parents=True, exist_ok=True)
    with (
        open(csv_path, encoding="utf-8", newline="") as source,
        jsonl_path.open("w", encoding="utf-8", newline="\n") as target,
    ):
        reader = csv.DictReader(source)
        missing = [column for column in numeric if column not in (reader.fieldnames or [])]
        if missing:
            raise KeyError(f"columns not in CSV header: {missing}")
        for record in reader:
            line_number = reader.line_num
            try:
                for column in numeric:
                    value = (record[column] or "").strip()  # None for short rows
                    record[column] = float(value) if value else None
            except ValueError:
                skipped.append(line_number)
                continue
            target.write(json.dumps(record, ensure_ascii=False) + "\n")
            written += 1
    return written, skipped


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
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        while chunk := file.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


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
    path = Path(path)
    if not path.exists():
        return path
    counter = 1
    while True:
        candidate = path.with_name(f"{path.stem}-{counter}{path.suffix}")
        if not candidate.exists():
            return candidate
        counter += 1
