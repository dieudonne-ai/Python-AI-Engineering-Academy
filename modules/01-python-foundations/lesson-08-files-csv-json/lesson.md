# Lesson 08 — Files, Paths, CSV and JSON

> Module 01 · Python Foundations · Estimated time: 5 hours

## Learning objectives

By the end of this lesson you will be able to:

1. Build, inspect and create file-system paths with **`pathlib`**, in a way that works
   on Windows, macOS and Linux.
2. Read and write **text files** safely with `with open(...)`, the right **mode**
   and an explicit **`encoding="utf-8"`**, and stream large files line by line.
3. Read and write **CSV** files with the `csv` module, including quoted fields that
   contain commas, quotes or newlines.
4. Read and write **JSON** and **JSON Lines** files, and know which Python types
   survive a round trip.
5. Write files **atomically**, so a crash never leaves a half-written configuration
   or model file behind.
6. Apply data-engineering habits used in every ML project: finding input files,
   converting formats, logging predictions, and **fingerprinting** datasets with
   SHA-256 for reproducibility.

---

## 1. Why files matter for AI engineering

Almost every AI system begins and ends with files. Training data arrives as CSV
exports from a mobile-money platform, JSON from a partner API, or text transcripts
from a farmer hotline. A trained model is saved as a file; so are its configuration,
its vocabulary (Lesson 06) and its evaluation report. In production, every
prediction is appended to a log file that later becomes the data for monitoring and
retraining.

Getting files right means getting four things right: **where** the file is (paths),
**how** its bytes become text (encodings), **what structure** the text has
(formats), and **what happens if something fails half-way** (safety). This lesson
covers all four with the standard library only; in Module 06 pandas will do much of
this for you, but it relies on exactly the same ideas — and fails in exactly the
same ways when you get them wrong.

---

## 2. Paths with `pathlib`

A path is an **object**, not just a string. `pathlib.Path` knows how to join parts,
split off names and suffixes, and talk to the operating system:

```python
from pathlib import Path

data_dir = Path("data")
report = data_dir / "reports" / "2024" / "maize_prices.final.csv"  # "/" joins parts

report.parent  # Path('data/reports/2024')
report.name  # 'maize_prices.final.csv'
report.stem  # 'maize_prices.final'
report.suffix  # '.csv'
report.with_suffix(".json")  # Path('data/reports/2024/maize_prices.final.json')

report.exists(), report.is_file(), report.is_dir()
report.parent.mkdir(parents=True, exist_ok=True)  # create missing folders
sorted(data_dir.glob("*.csv"))  # files directly inside data/
sorted(data_dir.rglob("*.csv"))  # ... and in every sub-folder
```

![The anatomy of a path](diagrams/path_anatomy.png)

Why not plain strings? `"data" + "/" + name` breaks on Windows (which uses `\`),
doubles slashes, and cannot tell you a file's suffix reliably. The `/` operator on
`Path` objects always does the right thing for the current operating system, and
`path.as_posix()` gives a forward-slash version for logs and reports.

**Relative paths** such as `Path("data/prices.csv")` are resolved against the
**current working directory** — the folder you ran Python *from*, not the folder
your script lives in. That is the most common reason a script "works on my machine"
and fails in a scheduled job. When a script must find files next to itself, build
the path from `Path(__file__).parent`.

---

## 3. Reading and writing text files

```python
with open("sms.txt", "w", encoding="utf-8") as file:  # create or truncate
    file.write("Bei ya mahindi leo ni 42\n")

with open("sms.txt", "a", encoding="utf-8") as file:  # append to the end
    file.write("ሰላም — ዋጋ 30 ብር\n")

with open("sms.txt", encoding="utf-8") as file:  # "r" (read) is the default
    for line in file:  # one line at a time: constant memory
        print(line.rstrip("\n"))
```

| Mode | Meaning | If the file exists | If it does not |
|------|---------|--------------------|----------------|
| `"r"` | read text (default) | read from the start | `FileNotFoundError` |
| `"w"` | write text | **erased** first | created |
| `"a"` | append text | write at the end | created |
| `"x"` | exclusive create | `FileExistsError` | created |
| `"rb"`, `"wb"` | read / write **bytes** | as above, no decoding | as above |

**Always pass `encoding="utf-8"`.** Without it, Python uses the operating system's
default, which on many Windows machines is still a legacy code page. A file written
on a Linux server with Amharic or Yoruba text and read on a Windows laptop without
an explicit encoding produces mojibake (`áˆ°áˆ‹...`) or a `UnicodeDecodeError`. Recall
from Lesson 04 that `"ሰላም"` is 3 characters but 9 bytes in UTF-8.

**Why `with`?** An open file holds an operating-system resource and buffered data
that has not yet reached the disk. The `with` statement guarantees `file.close()`
runs when the block ends — normally *or because of an exception*. It is the
`try`/`finally` from Lesson 07, packaged. Files opened without `with` and never
closed can lose their last writes and, in long-running services, exhaust the
operating system's file-handle limit.

For small files, `Path.read_text(encoding="utf-8")` and
`Path.write_text(text, encoding="utf-8")` are convenient one-liners. For large files
(log files, multi-gigabyte corpora), **iterate over the file object**: Python reads
one line at a time instead of loading everything into memory.

---

## 4. CSV: comma-separated values

CSV is the lingua franca of business data: every spreadsheet, database and
mobile-money back office can export it. It *looks* simple — until a field contains a
comma:

```text
market,crop,price_kes
Nakuru,"beans, red",110
Eldoret,"maize ""grade 1""",47
```

A field containing a comma, a quote or a newline is wrapped in double quotes, and a
quote inside it is doubled. `line.split(",")` turns `Nakuru,"beans, red",110` into
**four** pieces. The `csv` module implements the rules correctly:

```python
import csv

with open("prices.csv", encoding="utf-8", newline="") as file:
    for record in csv.DictReader(file):  # one dict per row, keys from the header
        print(record["market"], float(record["price_kes"]))

rows = [{"market": "Nakuru", "crop": "beans, red", "price_kes": 110}]
with open("out.csv", "w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=["market", "crop", "price_kes"])
    writer.writeheader()
    writer.writerows(rows)
```

Three rules to remember:

1. **Open CSV files with `newline=""`.** The `csv` module handles line endings
   itself (including newlines inside quoted fields). Without `newline=""`, files
   written on Windows get blank lines between rows.
2. **Every value is a string.** `"42"`, `""` and `"n/a"` all arrive as text.
   Converting to numbers is *your* job, and it is where Lesson 07's error handling
   comes in: decide what to do with missing and malformed values, and count them.
3. **The header is a contract.** Read columns by name (`DictReader`), not by
   position, so an upstream system that adds a column does not silently shift your
   data. Strip stray whitespace from headers: `" price "` is not `"price"`.

Excel adds its own surprises: it may save CSVs with a UTF-8 **byte-order mark**
(open those with `encoding="utf-8-sig"`), use semicolons in countries where the
comma is the decimal separator, and turn phone numbers like `0712345678` into
`712345678`. Validate what you read.

---

## 5. JSON: nested data

**JSON** (JavaScript Object Notation) represents nested data: objects (Python dicts),
arrays (lists), strings, numbers, `true`/`false` and `null`. It is the format of
web APIs, configuration files and model metadata.

```python
import json

config = {"model": "maize-forecaster", "threshold": 0.8, "notes": "ሰላም", "owner": None}
text = json.dumps(config, indent=2, ensure_ascii=False)  # Python -> JSON text
again = json.loads(text)  # JSON text -> Python

with open("config.json", "w", encoding="utf-8") as file:
    json.dump(config, file, indent=2, ensure_ascii=False)
with open("config.json", encoding="utf-8") as file:
    loaded = json.load(file)
```

| Python | JSON | Round trip |
|--------|------|-----------|
| `dict` with `str` keys | object | ✅ |
| `dict` with `int` keys | object (keys become strings) | ❌ `{1: "a"}` → `{"1": "a"}` |
| `list`, `tuple` | array | tuples come back as lists |
| `str`, `int`, `float` | string, number | ✅ |
| `True`, `False`, `None` | `true`, `false`, `null` | ✅ |
| `Decimal`, `datetime`, `set` | — | `TypeError`: convert first (`str`, `.isoformat()`, `sorted`) |

`ensure_ascii=False` writes `"ሰላም"` as-is instead of `"ሰላም"` —
smaller files that humans can read. An invalid file raises `json.JSONDecodeError`
(a `ValueError`) whose `lineno` and `colno` attributes point at the problem;
include them in your error message.

---

## 6. JSON Lines: one record per line

A JSON file holds **one** value, so adding a record means rewriting the whole file.
**JSON Lines** (`.jsonl`) stores **one JSON value per line**:

```text
{"tx": "QK1", "label": "ok", "score": 0.03}
{"tx": "QK2", "label": "fraud", "score": 0.97}
```

![The same records as CSV, JSON and JSON Lines](diagrams/file_formats.png)

JSON Lines combines the strengths of both formats: records can be nested like JSON,
but the file can be **appended** to and **streamed** line by line like CSV. A
corrupt line affects only itself. That is why it is the standard format for
prediction logs, event streams and LLM fine-tuning datasets (Module 28).

| Format | Best for | Weakness |
|--------|----------|----------|
| CSV | flat tables, spreadsheets, exports from business systems | no types, no nesting, quoting pitfalls |
| JSON | configs, API payloads, nested metadata | must be read and rewritten as a whole |
| JSON Lines | logs, streams, large datasets of records | slightly larger than CSV for flat data |

---

## 7. Writing files safely: atomic writes

`open(path, "w")` **erases the file immediately**, before anything new is written.
If the program crashes, the disk fills up or the power fails half-way (a daily
event in places with unreliable electricity), you are left with an empty or
truncated file — a corrupted configuration, a lost customer balance, a model that
will not load.

The fix is an **atomic write**: write the complete new content to a **temporary
file in the same directory**, flush it to disk, then **replace** the target in one
step with `os.replace`. The operating system guarantees that every reader sees
either the complete old file or the complete new one, never a mixture.

![Atomic write: temp file, then os.replace](diagrams/atomic_write.png)

```python
import json
import os
import tempfile
from pathlib import Path


def save_json(path: Path, data) -> None:
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"  # fail before touching disk
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as tmp:
        tmp.write(text)
        tmp.flush()
        os.fsync(tmp.fileno())  # force the bytes onto the disk
    os.replace(tmp.name, path)  # atomic swap
```

The temporary file must be in the **same directory** (the same file system), or
`os.replace` cannot do the swap atomically. Note also that the JSON text is produced
*before* any file is opened: if `data` contains something unserialisable, the
`TypeError` happens while the old file is still untouched.

---

## 8. Data-engineering habits

**Find inputs by pattern, in a stable order.** `sorted(root.rglob("*.csv"))`
collects every CSV in a folder tree. Sort the result — the file system does not
promise any order, and a training run should not depend on it. Skip hidden files
and folders (`.git`, editor lock files such as `.~lock.jan.csv#`).

**Convert formats deliberately.** A CSV-to-JSON-Lines converter is where types are
decided: which columns are numbers, what an empty cell means (`None`, not `0` — a
missing price is not a free product), and what happens to a row that cannot be
parsed (skip it and **report its line number**, as in Lesson 07).

**Fingerprint your data.** A **SHA-256 hash** of a file is a 64-character
fingerprint of its exact bytes: change one byte and the hash changes completely.
Record the hash of every training file alongside the model. Months later, when a
model behaves strangely, you can prove which data it was trained on. Read large
files in binary **chunks** (`open(path, "rb")`, `file.read(65536)`) so memory use
stays constant. Tools such as DVC (Module 34) are built on this idea.

**Never overwrite results by accident.** Save reports and checkpoints to a new name
(`report-1.csv`, `report-2.csv`) or a timestamped folder, unless overwriting is the
explicit intent.

---

## 9. Real-world use cases

- **Mobile-money reconciliation:** read the daily CSV statement export, convert
  amounts, quarantine malformed rows with their line numbers, and write a clean
  JSON Lines file for the fraud model.
- **Market information systems:** collect weekly price CSVs from many markets with
  `rglob`, merge them, and publish a JSON file consumed by an SMS bulletin service.
- **Model serving:** load the model's configuration and vocabulary from JSON at
  start-up; append every prediction (input id, output, score, model version) to a
  JSON Lines log for monitoring.
- **Field data collection:** survey apps used by agricultural extension officers
  export CSV and JSON with names in many scripts — explicit UTF-8 keeps them intact.
- **Reproducible research:** store the SHA-256 of each dataset version with every
  experiment, so results can be traced back to the exact data.
- **Offline-first apps:** a clinic tablet saves its state with atomic writes, so a
  power cut never corrupts the patient queue.

---

## 10. Common mistakes

| Mistake | Fix |
|---------|-----|
| `open(path)` without `encoding` | `open(path, encoding="utf-8")` |
| opening a CSV without `newline=""` | `open(path, newline="", encoding="utf-8")` |
| `line.split(",")` on CSV data | `csv.reader` / `csv.DictReader` |
| `"data/" + name` | `Path("data") / name` |
| relative paths that depend on where you run the script | `Path(__file__).parent / "data"` |
| forgetting that CSV values are strings | convert explicitly, handle `""` and bad values |
| `open(path, "w")` for important state | atomic write: temp file + `os.replace` |
| `json.dump` of `Decimal`, `datetime` or `set` | convert to `str`, `.isoformat()`, `sorted(...)` first |
| reading a 5 GB file with `.read()` | iterate line by line, or read binary chunks |
| relying on the order of `glob` results | `sorted(...)` |

---

## 11. Exercises

Implement the functions in [`exercises.py`](exercises.py) and test with:

```bash
ACADEMY_TARGET=exercises pytest tests/test_m01_l08_files_csv_json.py
```

1. `read_lines(path)` — non-blank lines of a UTF-8 file, without line endings.
2. `write_lines(path, lines)` — write lines, creating parent folders; return the
   count.
3. `read_csv_records(path)` — CSV rows as dicts with stripped keys and values.
4. `write_csv_records(path, records, fieldnames=None)` — dicts to CSV with a header
   row.
5. `load_json(path, default=None)` — load JSON; a default for a missing file and a
   clear `ValueError` for a broken one.
6. `save_json(path, data)` — pretty, UTF-8, **atomic** JSON writer.
7. `read_jsonl(path)` — JSON Lines reader that reports the bad line number.
8. `append_jsonl(path, record)` — append one record to a JSON Lines log.
9. `find_files(root, suffix)` — sorted relative paths of matching files, ignoring
   hidden ones.
10. `csv_to_jsonl(csv_path, jsonl_path, numeric=())` — convert CSV to JSON Lines with
    typed numeric columns; report skipped line numbers.
11. `file_sha256(path, chunk_size=65536)` — a file's SHA-256 fingerprint, read in
    chunks.
12. `next_available_path(path)` — the first non-existing `stem-N.suffix` name.

**Challenge (not tested):** write `sniff_delimiter(path)` that uses
`csv.Sniffer` to detect whether a file uses commas, semicolons or tabs, and fall
back to a comma when sniffing fails. Test it on a file saved by a spreadsheet
program configured for a French-speaking locale.

## 12. Summary

- `pathlib.Path` objects build portable paths with `/` and expose `name`, `stem`,
  `suffix`, `parent`, `exists()`, `mkdir()` and `glob()`.
- Open text files inside `with`, with an explicit mode and `encoding="utf-8"`;
  iterate over large files line by line.
- Use the `csv` module (with `newline=""`) for CSV; every value is a string until
  you convert it.
- Use `json` for nested data and JSON Lines for append-only records such as logs.
- Write important files atomically: temporary file in the same folder, then
  `os.replace`.
- Sort file listings, convert types deliberately, report bad rows, and fingerprint
  datasets with SHA-256.

## Further reading
- Python docs — *pathlib — Object-oriented filesystem paths*
- Python docs — *csv — CSV File Reading and Writing* and *json — JSON encoder and
  decoder*
- RFC 4180 — *Common Format and MIME Type for Comma-Separated Values (CSV) Files*
- jsonlines.org — *JSON Lines* specification
- Python docs — *os.replace* and *tempfile*
