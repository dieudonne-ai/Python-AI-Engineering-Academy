"""Tests for Module 01, Lesson 08 — files, paths, CSV and JSON."""

from __future__ import annotations

import doctest
import hashlib
import json
import os

import pytest

LESSON = "01-python-foundations/lesson-08-files-csv-json"

PRICES_CSV = (
    "market,crop,price_kes\n"
    "Kisumu,maize,42\n"
    'Nakuru,"beans, red",110\n'
    "Eldoret,maize,\n"
    "Kisumu,sorghum,n/a\n"
)


@pytest.fixture
def m(lesson_loader):
    return lesson_loader(LESSON)


# ----------------------------------------------------------------------- text files
def test_read_lines(m, tmp_path):
    path = tmp_path / "sms.txt"
    path.write_text("mvua kesho\n\n   \n  jua kali  \nmwisho", encoding="utf-8")
    assert m.read_lines(path) == ["mvua kesho", "  jua kali", "mwisho"]


def test_read_lines_accepts_str_and_windows_endings(m, tmp_path):
    path = tmp_path / "win.txt"
    path.write_bytes(b"line one\r\nline two\r\n")
    assert m.read_lines(str(path)) == ["line one", "line two"]


def test_read_lines_is_utf8(m, tmp_path):
    path = tmp_path / "multi.txt"
    path.write_bytes("ሰላም\nẸ ku àárọ̀\n".encode())
    assert m.read_lines(path) == ["ሰላም", "Ẹ ku àárọ̀"]


def test_read_lines_missing_file(m, tmp_path):
    with pytest.raises(FileNotFoundError):
        m.read_lines(tmp_path / "nope.txt")


def test_write_lines(m, tmp_path):
    target = tmp_path / "nested" / "dir" / "out.txt"
    assert m.write_lines(target, ["habari", "ሰላም"]) == 2
    assert target.read_bytes() == "habari\nሰላም\n".encode()
    assert m.write_lines(target, iter(["new"])) == 1  # overwrites, accepts iterators
    assert target.read_text(encoding="utf-8") == "new\n"
    assert m.write_lines(tmp_path / "empty.txt", []) == 0
    assert (tmp_path / "empty.txt").read_text(encoding="utf-8") == ""


def test_write_then_read_round_trip(m, tmp_path):
    lines = ["Kisumu 42", "Nakuru 45", "Eldoret 39"]
    m.write_lines(tmp_path / "p.txt", lines)
    assert m.read_lines(tmp_path / "p.txt") == lines


# ------------------------------------------------------------------------------ CSV
def test_read_csv_records(m, tmp_path):
    path = tmp_path / "prices.csv"
    path.write_text(PRICES_CSV, encoding="utf-8")
    records = m.read_csv_records(path)
    assert len(records) == 4
    assert records[0] == {"market": "Kisumu", "crop": "maize", "price_kes": "42"}
    assert records[1]["crop"] == "beans, red"  # quoted comma stays inside the field
    assert records[2]["price_kes"] == ""


def test_read_csv_records_strips_and_skips_blank_rows(m, tmp_path):
    path = tmp_path / "messy.csv"
    path.write_text(" id , name \n 1 , Amina \n,\n\n2,Baraka\n3\n", encoding="utf-8")
    assert m.read_csv_records(path) == [
        {"id": "1", "name": "Amina"},
        {"id": "2", "name": "Baraka"},
        {"id": "3", "name": ""},
    ]


def test_read_csv_records_empty_file(m, tmp_path):
    path = tmp_path / "empty.csv"
    path.write_text("", encoding="utf-8")
    assert m.read_csv_records(path) == []
    path.write_text("a,b\n", encoding="utf-8")
    assert m.read_csv_records(path) == []


def test_read_csv_records_multiline_quoted_field(m, tmp_path):
    path = tmp_path / "notes.csv"
    path.write_text('id,note\n1,"line one\nline two"\n', encoding="utf-8")
    assert m.read_csv_records(path) == [{"id": "1", "note": "line one\nline two"}]


def test_write_csv_records(m, tmp_path):
    target = tmp_path / "out" / "sales.csv"
    records = [
        {"market": "Kisumu", "crop": "beans, red", "kg": 12},
        {"market": "Nakuru", "crop": 'say "hi"', "kg": 3.5},
    ]
    assert m.write_csv_records(target, records) == 2
    assert target.read_text(encoding="utf-8") == (
        'market,crop,kg\nKisumu,"beans, red",12\nNakuru,"say ""hi""",3.5\n'
    )


def test_write_csv_records_fieldnames(m, tmp_path):
    target = tmp_path / "x.csv"
    m.write_csv_records(target, [{"b": 2}, {"a": 1, "b": 3}], fieldnames=["a", "b"])
    assert target.read_text(encoding="utf-8") == "a,b\n,2\n1,3\n"
    assert m.write_csv_records(tmp_path / "h.csv", [], fieldnames=["a"]) == 0
    assert (tmp_path / "h.csv").read_text(encoding="utf-8") == "a\n"


def test_write_csv_records_errors(m, tmp_path):
    with pytest.raises(ValueError):
        m.write_csv_records(tmp_path / "e.csv", [])
    with pytest.raises(ValueError):
        m.write_csv_records(tmp_path / "e.csv", [{"a": 1}, {"a": 2, "zzz": 3}])


def test_csv_round_trip(m, tmp_path):
    records = [{"name": "Ọlá", "city": "Ìbàdàn"}, {"name": "Wanjiru", "city": "Nyeri, KE"}]
    m.write_csv_records(tmp_path / "r.csv", records)
    assert m.read_csv_records(tmp_path / "r.csv") == records


# ----------------------------------------------------------------------------- JSON
def test_load_json(m, tmp_path):
    path = tmp_path / "config.json"
    path.write_text('{"threshold": 0.8, "labels": ["ok", "fraud"]}', encoding="utf-8")
    assert m.load_json(path) == {"threshold": 0.8, "labels": ["ok", "fraud"]}
    assert m.load_json(str(path))["threshold"] == 0.8


def test_load_json_missing_returns_default(m, tmp_path):
    assert m.load_json(tmp_path / "missing.json") is None
    assert m.load_json(tmp_path / "missing.json", default={"a": 1}) == {"a": 1}


def test_load_json_invalid_is_a_clear_value_error(m, tmp_path):
    path = tmp_path / "broken.json"
    path.write_text('{\n  "threshold": 0.8,\n}\n', encoding="utf-8")
    with pytest.raises(ValueError) as info:
        m.load_json(path)
    message = str(info.value)
    assert "broken.json" in message
    assert "line 3" in message
    assert isinstance(info.value.__cause__, json.JSONDecodeError)


def test_save_json(m, tmp_path):
    data = {"model": "sw-sentiment", "labels": ["chanya", "hasi"], "note": "ሰላም"}
    result = m.save_json(tmp_path / "out" / "meta.json", data)
    assert result == tmp_path / "out" / "meta.json"
    text = result.read_text(encoding="utf-8")
    assert text.endswith("}\n")
    assert '\n  "model": "sw-sentiment"' in text  # 2-space indent
    assert "ሰላም" in text  # not escaped to \\u1230...
    assert list(json.loads(text)) == ["model", "labels", "note"]  # original key order


def test_save_json_overwrites_and_leaves_no_temp_files(m, tmp_path):
    target = tmp_path / "state.json"
    m.save_json(str(target), {"v": 1})
    m.save_json(target, {"v": 2})
    assert json.loads(target.read_text(encoding="utf-8")) == {"v": 2}
    assert sorted(p.name for p in tmp_path.iterdir()) == ["state.json"]


def test_save_json_failure_keeps_old_file(m, tmp_path):
    target = tmp_path / "state.json"
    m.save_json(target, {"v": 1})
    with pytest.raises(TypeError):
        m.save_json(target, {"v": object()})  # not JSON-serialisable
    assert json.loads(target.read_text(encoding="utf-8")) == {"v": 1}
    assert sorted(p.name for p in tmp_path.iterdir()) == ["state.json"]


def test_save_json_uses_os_replace(m, tmp_path, monkeypatch):
    calls = []
    real_replace = os.replace

    def spy(src, dst):
        calls.append((os.path.dirname(src), os.fspath(dst)))
        real_replace(src, dst)

    monkeypatch.setattr(os, "replace", spy)
    m.save_json(tmp_path / "a.json", [1, 2])
    assert calls == [(str(tmp_path), str(tmp_path / "a.json"))]


# ---------------------------------------------------------------------- JSON Lines
def test_read_jsonl(m, tmp_path):
    path = tmp_path / "events.jsonl"
    path.write_text('{"id": 1}\n\n[1, 2]\n"text"\n  \n{"id": 2}', encoding="utf-8")
    assert m.read_jsonl(path) == [{"id": 1}, [1, 2], "text", {"id": 2}]


def test_read_jsonl_reports_line_number(m, tmp_path):
    path = tmp_path / "bad.jsonl"
    path.write_text('{"id": 1}\n\n{"id": 2,}\n', encoding="utf-8")
    with pytest.raises(ValueError, match="line 3") as info:
        m.read_jsonl(path)
    assert isinstance(info.value.__cause__, json.JSONDecodeError)


def test_append_jsonl(m, tmp_path):
    path = tmp_path / "logs" / "predictions.jsonl"
    m.append_jsonl(path, {"id": "QK1", "label": "fraud", "score": 0.97})
    m.append_jsonl(str(path), {"id": "QK2", "label": "halali"})
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines == [
        '{"id": "QK1", "label": "fraud", "score": 0.97}',
        '{"id": "QK2", "label": "halali"}',
    ]
    m.append_jsonl(path, {"msg": "ሰላም"})
    assert path.read_text(encoding="utf-8").endswith('{"msg": "ሰላም"}\n')
    assert len(m.read_jsonl(path)) == 3


# ---------------------------------------------------------------------- find_files
def test_find_files(m, tmp_path):
    for name in [
        "2024/jan.csv",
        "2024/feb.CSV",
        "2023/q4/dec.csv",
        "readme.md",
        "top.csv",
        ".git/objects.csv",
        "2024/.~lock.jan.csv",
        "archive.csv.gz",
    ]:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("", encoding="utf-8")
    (tmp_path / "folder.csv").mkdir()  # a directory, not a file
    expected = ["2023/q4/dec.csv", "2024/feb.CSV", "2024/jan.csv", "top.csv"]
    assert m.find_files(tmp_path, ".csv") == expected
    assert m.find_files(str(tmp_path), "CSV") == expected
    assert m.find_files(tmp_path, "md") == ["readme.md"]
    assert m.find_files(tmp_path, ".parquet") == []


# --------------------------------------------------------------------- csv_to_jsonl
def test_csv_to_jsonl(m, tmp_path):
    source = tmp_path / "prices.csv"
    source.write_text(PRICES_CSV, encoding="utf-8")
    target = tmp_path / "out" / "prices.jsonl"
    assert m.csv_to_jsonl(source, target, numeric=["price_kes"]) == (3, [5])
    assert [json.loads(line) for line in target.read_text(encoding="utf-8").splitlines()] == [
        {"market": "Kisumu", "crop": "maize", "price_kes": 42.0},
        {"market": "Nakuru", "crop": "beans, red", "price_kes": 110.0},
        {"market": "Eldoret", "crop": "maize", "price_kes": None},
    ]


def test_csv_to_jsonl_without_numeric_keeps_strings(m, tmp_path):
    source = tmp_path / "p.csv"
    source.write_text("a,b\n1,2\n", encoding="utf-8")
    assert m.csv_to_jsonl(str(source), str(tmp_path / "p.jsonl")) == (1, [])
    assert m.read_jsonl(tmp_path / "p.jsonl") == [{"a": "1", "b": "2"}]


def test_csv_to_jsonl_unknown_column(m, tmp_path):
    source = tmp_path / "p.csv"
    source.write_text("a,b\n1,2\n", encoding="utf-8")
    with pytest.raises(KeyError):
        m.csv_to_jsonl(source, tmp_path / "p.jsonl", numeric=["price"])


# --------------------------------------------------------------------- file_sha256
def test_file_sha256(m, tmp_path):
    path = tmp_path / "weights.bin"
    data = bytes(range(256)) * 1000
    path.write_bytes(data)
    expected = hashlib.sha256(data).hexdigest()
    assert m.file_sha256(path) == expected
    assert m.file_sha256(str(path), chunk_size=7) == expected  # chunking does not matter
    empty = tmp_path / "empty.bin"
    empty.write_bytes(b"")
    assert m.file_sha256(empty) == hashlib.sha256(b"").hexdigest()


def test_file_sha256_detects_changes(m, tmp_path):
    path = tmp_path / "data.csv"
    path.write_text("a,b\n1,2\n", encoding="utf-8")
    before = m.file_sha256(path)
    path.write_text("a,b\n1,3\n", encoding="utf-8")
    assert m.file_sha256(path) != before


# --------------------------------------------------------------- next_available_path
def test_next_available_path(m, tmp_path):
    target = tmp_path / "report.csv"
    assert m.next_available_path(target) == target
    target.write_text("", encoding="utf-8")
    assert m.next_available_path(target) == tmp_path / "report-1.csv"
    (tmp_path / "report-1.csv").write_text("", encoding="utf-8")
    (tmp_path / "report-2.csv").write_text("", encoding="utf-8")
    assert m.next_available_path(str(target)) == tmp_path / "report-3.csv"


def test_next_available_path_without_suffix(m, tmp_path):
    (tmp_path / "checkpoint").mkdir()
    assert m.next_available_path(tmp_path / "checkpoint") == tmp_path / "checkpoint-1"


def test_docstring_examples_pass(m):
    result = doctest.testmod(m, verbose=False)
    assert result.attempted > 0
    assert result.failed == 0
