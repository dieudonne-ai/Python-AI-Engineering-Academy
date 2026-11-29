"""Lesson 08 — Files, paths, CSV and JSON: runnable examples.

Run with:
    python modules/01-python-foundations/lesson-08-files-csv-json/examples.py

Everything is written inside a temporary directory that is deleted at the end, so
running the examples never leaves files in your project.
"""

from __future__ import annotations

import csv
import hashlib
import json
import os
import tempfile
from pathlib import Path


def section(title: str) -> None:
    """Print a visible section heading."""
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


def paths(workdir: Path) -> None:
    section("1. pathlib: paths are objects, not strings")
    report = workdir / "reports" / "2024" / "maize_prices.final.csv"
    print("full path :", report.relative_to(workdir))
    print("parent    :", report.parent.relative_to(workdir))
    print("name      :", report.name)
    print("stem      :", report.stem)
    print("suffix    :", report.suffix, "| suffixes:", report.suffixes)
    print("with_suffix('.json'):", report.with_suffix(".json").name)
    print("exists?   :", report.exists())
    report.parent.mkdir(parents=True, exist_ok=True)  # create missing folders
    print("after mkdir, parent exists?", report.parent.is_dir())
    print("cwd       :", Path.cwd().name, "(relative paths start here)")


def text_files(workdir: Path) -> None:
    section("2. Reading and writing text — always say encoding='utf-8'")
    sms_file = workdir / "sms.txt"
    messages = ["Bei ya mahindi leo ni 42", "ሰላም — ዋጋ 30 ብር", "Ẹ ku àárọ̀, Ìbàdàn"]
    with open(sms_file, "w", encoding="utf-8") as file:  # "w" truncates or creates
        for message in messages:
            file.write(message + "\n")
    with open(sms_file, "a", encoding="utf-8") as file:  # "a" appends
        file.write("mwisho\n")
    with open(sms_file, encoding="utf-8") as file:  # "r" is the default mode
        for number, line in enumerate(file, start=1):  # streams one line at a time
            print(f"{number}: {line.rstrip()}")
    print("size on disk:", sms_file.stat().st_size, "bytes for", len(messages) + 1, "lines")
    print("characters vs bytes:", len(messages[1]), "chars ->", len(messages[1].encode()), "bytes")
    # Shortcuts for small files:
    print("read_text().count('\\n') =", sms_file.read_text(encoding="utf-8").count("\n"))


def with_statement(workdir: Path) -> None:
    section("3. Why `with`: the file is closed even if an error happens")
    path = workdir / "partial.txt"
    try:
        with open(path, "w", encoding="utf-8") as file:
            file.write("first line\n")
            raise RuntimeError("crash in the middle of writing")
    except RuntimeError as error:
        print("caught:", error)
    print("file closed?", file.closed, "| content kept:", repr(path.read_text(encoding="utf-8")))


def csv_files(workdir: Path) -> None:
    section("4. CSV: let the csv module handle commas and quotes")
    rows = [
        {"market": "Kisumu", "crop": "maize", "price_kes": 42},
        {"market": "Nakuru", "crop": "beans, red", "price_kes": 110},
        {"market": "Eldoret", "crop": 'maize "grade 1"', "price_kes": 47},
    ]
    path = workdir / "prices.csv"
    with open(path, "w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["market", "crop", "price_kes"])
        writer.writeheader()
        writer.writerows(rows)
    print(path.read_text(encoding="utf-8"))
    print("naive split of line 3:", path.read_text(encoding="utf-8").splitlines()[2].split(","))
    with open(path, encoding="utf-8", newline="") as file:
        records = list(csv.DictReader(file))
    print("csv.DictReader row 2 :", records[1])
    print("type of price        :", type(records[0]["price_kes"]).__name__, "(always str!)")
    average = sum(float(r["price_kes"]) for r in records) / len(records)
    print(f"average price        : {average:.2f} KES")


def json_files(workdir: Path) -> None:
    section("5. JSON: nested data, configs and API payloads")
    config = {
        "model": "maize-price-forecaster",
        "version": 3,
        "features": ["rainfall_mm", "last_week_price", "market"],
        "threshold": 0.8,
        "markets": {"KE": ["Kisumu", "Nakuru"], "UG": ["Kampala"]},
        "notes": "ሰላም",
        "retrain": False,
        "owner": None,
    }
    path = workdir / "config.json"
    path.write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(path.read_text(encoding="utf-8"))
    loaded = json.loads(path.read_text(encoding="utf-8"))
    print("round trip equal?", loaded == config)
    print("ensure_ascii=True would write:", json.dumps("ሰላም"))
    print("tuples become lists:", json.loads(json.dumps({"point": (1, 2)})))
    print("int keys become str:", json.loads(json.dumps({1: "one"})))
    try:
        json.loads('{"threshold": 0.8,}')
    except json.JSONDecodeError as error:
        print(f"invalid JSON -> {error.msg} at line {error.lineno}, column {error.colno}")


def jsonl_files(workdir: Path) -> None:
    section("6. JSON Lines: one record per line, perfect for logs")
    log = workdir / "predictions.jsonl"
    predictions = [
        {"tx": "QK1", "label": "ok", "score": 0.03},
        {"tx": "QK2", "label": "fraud", "score": 0.97},
        {"tx": "QK3", "label": "ok", "score": 0.11},
    ]
    for prediction in predictions:
        with open(log, "a", encoding="utf-8") as file:
            file.write(json.dumps(prediction) + "\n")
    print(log.read_text(encoding="utf-8"), end="")
    with open(log, encoding="utf-8") as file:
        flagged = [json.loads(line)["tx"] for line in file if '"fraud"' in line]
    print("flagged transactions:", flagged)


def atomic_write(workdir: Path) -> None:
    section("7. Atomic writes: never leave a half-written file")
    target = workdir / "state.json"
    target.write_text('{"balance": 1500}\n', encoding="utf-8")
    with tempfile.NamedTemporaryFile(
        "w", encoding="utf-8", dir=workdir, prefix=".state.", delete=False
    ) as tmp:
        tmp.write(json.dumps({"balance": 1350}) + "\n")
        print("temporary file:", Path(tmp.name).name)
    os.replace(tmp.name, target)  # one atomic step: readers see old or new, never half
    print("after os.replace:", target.read_text(encoding="utf-8").strip())


def find_and_fingerprint(workdir: Path) -> None:
    section("8. Finding files and fingerprinting data")
    for month in ["jan", "feb", "mar"]:
        (workdir / "raw" / "2024").mkdir(parents=True, exist_ok=True)
        (workdir / "raw" / "2024" / f"{month}.csv").write_text(f"month\n{month}\n", "utf-8")
    files = sorted(workdir.rglob("*.csv"))
    for path in files:
        digest = hashlib.sha256(path.read_bytes()).hexdigest()[:12]
        print(f"{path.relative_to(workdir).as_posix():<20} sha256 {digest}")
    print("Same bytes -> same hash. Record hashes with every trained model.")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        paths(workdir)
        text_files(workdir)
        with_statement(workdir)
        csv_files(workdir)
        json_files(workdir)
        jsonl_files(workdir)
        atomic_write(workdir)
        find_and_fingerprint(workdir)
    print("\nTemporary directory removed:", not workdir.exists())
