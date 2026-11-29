"""Tests for Module 01, Lesson 07 — errors and exceptions."""

from __future__ import annotations

import doctest
from decimal import Decimal

import pytest

LESSON = "01-python-foundations/lesson-07-errors-and-exceptions"


@pytest.fixture
def m(lesson_loader):
    return lesson_loader(LESSON)


# ------------------------------------------------------------- the exception classes
def test_custom_exceptions_fit_the_hierarchy(m):
    assert issubclass(m.RecordError, ValueError)
    assert issubclass(m.ValidationError, ValueError)
    assert issubclass(m.ConfigError, Exception)
    assert not issubclass(m.ConfigError, ValueError)
    error = m.ValidationError(["a", "b"])
    assert error.errors == ["a", "b"]
    assert str(error) == "a; b"


# ------------------------------------------------------------------- basic handling
def test_safe_divide(m):
    assert m.safe_divide(10, 4) == 2.5
    assert m.safe_divide(10, 0) is None
    assert m.safe_divide(10, 0, default=0.0) == 0.0
    assert m.safe_divide(0, 5) == 0


def test_safe_divide_only_handles_zero_division(m):
    with pytest.raises(TypeError):
        m.safe_divide("10", 2)


@pytest.mark.parametrize(
    ("value", "expected"),
    [("42", 42), (" -7 ", -7), (3.9, 3), (True, 1), ("4.2", None), ("", None), (None, None)],
)
def test_to_int_or_none(m, value, expected):
    assert m.to_int_or_none(value) == expected


def test_to_int_or_none_rejects_containers(m):
    assert m.to_int_or_none([1]) is None
    assert m.to_int_or_none({"a": 1}) is None


# ---------------------------------------------------------------------- parse_amount
@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("1500", Decimal("1500")),
        ("KES 1,500.50", Decimal("1500.50")),
        ("  ugx 20,000 ", Decimal("20000")),
        ("RWF1000", Decimal("1000")),
        ("0.5", Decimal("0.5")),
        ("0", Decimal("0")),
    ],
)
def test_parse_amount_valid(m, text, expected):
    result = m.parse_amount(text)
    assert result == expected
    assert isinstance(result, Decimal)


@pytest.mark.parametrize("text", ["", "abc", "KES", "1.2.3", "USD 10", "NaN", "Infinity"])
def test_parse_amount_invalid_mentions_input(m, text):
    with pytest.raises(ValueError) as info:
        m.parse_amount(text)
    assert repr(text) in str(info.value)


def test_parse_amount_negative(m):
    with pytest.raises(ValueError, match="negative"):
        m.parse_amount("KES -50")


def test_parse_amount_hides_low_level_decimal_error(m):
    with pytest.raises(ValueError) as info:
        m.parse_amount("abc")
    # The decimal module's InvalidOperation is not a useful message for users.
    assert info.value.__suppress_context__ or info.value.__context__ is None


# ---------------------------------------------------------------------- parse_record
def test_parse_record(m):
    assert m.parse_record("QK7X2, +254712345678, KES 1500") == {
        "code": "QK7X2",
        "phone": "+254712345678",
        "amount": Decimal("1500"),
    }


@pytest.mark.parametrize("line", ["QK1,+2547", "QK1,+2547,10,extra", ""])
def test_parse_record_wrong_field_count(m, line):
    with pytest.raises(m.RecordError, match="expected 3 fields"):
        m.parse_record(line)


def test_parse_record_chains_amount_error(m):
    with pytest.raises(m.RecordError) as info:
        m.parse_record("QK9,+2547,lots")
    assert "QK9" in str(info.value)
    assert isinstance(info.value.__cause__, ValueError)
    assert "lots" in str(info.value.__cause__)


def test_record_error_is_still_a_value_error(m):
    with pytest.raises(ValueError):
        m.parse_record("broken")


# -------------------------------------------------------------- validate_transaction
def test_validate_transaction_accepts_valid(m):
    assert m.validate_transaction({"code": "QK1", "phone": "+2547", "amount": 10}) is None
    assert m.validate_transaction({"code": "QK1", "phone": "+2547", "amount": 150_000}) is None


@pytest.mark.parametrize(
    ("record", "expected"),
    [
        (
            {"code": "", "phone": "07", "amount": 10},
            ["code is required", "phone must be in E.164 format"],
        ),
        ({"code": "QK1", "phone": "+2547", "amount": 0}, ["amount must be positive"]),
        ({"code": "QK1", "phone": "+2547", "amount": 150_001}, ["amount exceeds the 150000 limit"]),
        (
            {},
            ["code is required", "phone must be in E.164 format", "amount must be positive"],
        ),
        (
            {"code": 7, "phone": None, "amount": Decimal("5")},
            ["code is required", "phone must be in E.164 format"],
        ),
    ],
)
def test_validate_transaction_collects_every_error(m, record, expected):
    with pytest.raises(m.ValidationError) as info:
        m.validate_transaction(record)
    assert info.value.errors == expected


# ------------------------------------------------------------------------ parse_many
def test_parse_many_quarantines_bad_lines(m):
    lines = [
        "QK1,+254712345678,100",
        "garbage",
        "",
        "QK3,0712345678,50",
        "QK4,+256700000000,UGX 20,000",  # the comma inside the amount adds a 4th field
        "QK5,+250780000000,RWF 2500",
        "QK6,+234800000000,-5",
    ]
    records, errors = m.parse_many(lines)
    assert [r["code"] for r in records] == ["QK1", "QK5"]
    assert [number for number, _ in errors] == [2, 4, 5, 7]
    assert errors[1] == (4, "phone must be in E.164 format")
    assert "expected 3 fields" in errors[2][1]
    assert "QK6" in errors[3][1]


def test_parse_many_empty_and_generator_input(m):
    assert m.parse_many([]) == ([], [])
    records, errors = m.parse_many(line for line in ["QK1,+2547,1"])
    assert len(records) == 1 and errors == []


def test_parse_many_lets_bugs_propagate(m):
    with pytest.raises(AttributeError):
        m.parse_many([None])  # not a string: a programming error, not bad data


# ----------------------------------------------------------------------------- retry
class Flaky:
    """A callable that fails ``failures`` times with ``error`` and then succeeds."""

    def __init__(self, failures, error=ConnectionError):
        self.failures = failures
        self.error = error
        self.calls = 0

    def __call__(self):
        self.calls += 1
        if self.calls <= self.failures:
            raise self.error(f"failure {self.calls}")
        return "ok"


def test_retry_succeeds_after_transient_failures(m):
    func, waits = Flaky(2), []
    assert m.retry(func, attempts=3, delay=0.5, sleep=waits.append) == "ok"
    assert func.calls == 3
    assert waits == [0.5, 1.0]  # exponential backoff


def test_retry_reraises_last_error(m):
    func, waits = Flaky(5, TimeoutError), []
    with pytest.raises(TimeoutError, match="failure 3"):
        m.retry(func, attempts=3, delay=1, sleep=waits.append)
    assert func.calls == 3
    assert waits == [1, 2]  # no pointless wait after the final attempt


def test_retry_does_not_retry_other_errors(m):
    func = Flaky(1, ValueError)
    with pytest.raises(ValueError):
        m.retry(func, attempts=5, sleep=lambda _: None)
    assert func.calls == 1


def test_retry_custom_exceptions_and_validation(m):
    func = Flaky(1, KeyError)
    assert m.retry(func, exceptions=(KeyError,), sleep=lambda _: None) == "ok"
    with pytest.raises(ValueError):
        m.retry(Flaky(0), attempts=0)


def test_retry_succeeds_first_time_without_sleeping(m):
    waits = []
    assert m.retry(Flaky(0), sleep=waits.append) == "ok"
    assert waits == []


# ----------------------------------------------------------------------- first_valid
def test_first_valid(m):
    assert m.first_valid(["n/a", "", "37.5", "38"], float) == 37.5
    assert m.first_valid([None, "7"], int) == 7  # int(None) raises TypeError
    with pytest.raises(ValueError, match="no valid value"):
        m.first_valid(["x", "y"], float)
    with pytest.raises(ValueError):
        m.first_valid([], float)


def test_first_valid_is_lazy(m):
    seen = []

    def parser(value):
        seen.append(value)
        return int(value)

    assert m.first_valid(["a", "1", "2"], parser) == 1
    assert seen == ["a", "1"]


# ----------------------------------------------------------------------- env_setting
def test_env_setting(m):
    env = {"WORKERS": "4", "MODEL": "fraud-v3", "THRESHOLD": "0.85"}
    assert m.env_setting(env, "WORKERS", int) == 4
    assert m.env_setting(env, "MODEL") == "fraud-v3"
    assert m.env_setting(env, "THRESHOLD", float) == 0.85
    assert m.env_setting(env, "TIMEOUT", float, default=2.5) == 2.5
    assert m.env_setting(env, "REGION", default=None) is None


def test_env_setting_missing(m):
    with pytest.raises(m.ConfigError, match="DATABASE_URL"):
        m.env_setting({}, "DATABASE_URL")


def test_env_setting_invalid_is_chained(m):
    with pytest.raises(m.ConfigError, match="WORKERS") as info:
        m.env_setting({"WORKERS": "four"}, "WORKERS", int)
    assert isinstance(info.value.__cause__, ValueError)


# ---------------------------------------------------------------- classify_exception
@pytest.mark.parametrize(
    ("error", "expected"),
    [
        (ConnectionError(), "retry"),
        (ConnectionResetError(), "retry"),
        (TimeoutError(), "retry"),
        (ValueError(), "reject"),
        (KeyError("x"), "reject"),
        (TypeError(), "reject"),
        (ZeroDivisionError(), "crash"),
        (AttributeError(), "crash"),
        (FileNotFoundError(), "crash"),
    ],
)
def test_classify_exception(m, error, expected):
    assert m.classify_exception(error) == expected


def test_classify_exception_handles_subclasses(m):
    assert m.classify_exception(m.RecordError("x")) == "reject"
    assert m.classify_exception(m.ValidationError(["x"])) == "reject"
    assert m.classify_exception(m.ConfigError("x")) == "crash"


# ----------------------------------------------------------------------- checked_mean
def test_checked_mean(m):
    assert m.checked_mean([1, 2, 3]) == 2
    assert m.checked_mean((2.5,)) == 2.5


def test_checked_mean_preconditions(m):
    with pytest.raises(ValueError, match="empty"):
        m.checked_mean([])
    with pytest.raises(TypeError, match="item 1"):
        m.checked_mean([1, "2", 3])
    with pytest.raises(TypeError, match="item 0"):
        m.checked_mean([True, 1])


# -------------------------------------------------------------------- exception_chain
def test_exception_chain_explicit_cause(m):
    try:
        m.parse_record("QK1,+2547,lots")
    except m.RecordError as error:
        assert m.exception_chain(error) == ["RecordError", "ValueError"]


def test_exception_chain_implicit_context(m):
    try:
        try:
            {}["missing"]
        except KeyError:
            raise RuntimeError("while handling") from None
    except RuntimeError as error:
        assert m.exception_chain(error) == ["RuntimeError"]
    try:
        try:
            _ = 1 / 0
        except ZeroDivisionError:
            raise LookupError("during handling")  # noqa: B904 - implicit context on purpose
    except LookupError as error:
        assert m.exception_chain(error) == ["LookupError", "ZeroDivisionError"]


def test_exception_chain_single(m):
    assert m.exception_chain(KeyError("x")) == ["KeyError"]


def test_docstring_examples_pass(m):
    result = doctest.testmod(m, verbose=False)
    assert result.attempted > 0
    assert result.failed == 0
