"""Tests for Module 01, Lesson 03 — functions, scope and docstrings."""

from __future__ import annotations

import doctest
import math

import pytest

LESSON = "01-python-foundations/lesson-03-functions"


@pytest.fixture
def m(lesson_loader):
    return lesson_loader(LESSON)


@pytest.mark.parametrize(
    ("amount", "kwargs", "fee"),
    [
        (10_000, {}, 100.0),
        (1_000, {}, 50.0),
        (10_000, {"rate": 0.02}, 200.0),
        (1_000_000, {"maximum": 2_500}, 2_500.0),
        (100, {"minimum": 10}, 10.0),
        (12_340, {"rate": 0.015}, 185.1),
    ],
)
def test_mobile_money_fee(m, amount, kwargs, fee):
    assert m.mobile_money_fee(amount, **kwargs) == pytest.approx(fee)


def test_mobile_money_fee_options_are_keyword_only(m):
    with pytest.raises(TypeError):
        m.mobile_money_fee(10_000, 0.02)


@pytest.mark.parametrize("amount", [0, -5])
def test_mobile_money_fee_rejects_non_positive(m, amount):
    with pytest.raises(ValueError):
        m.mobile_money_fee(amount)


def test_summary_stats(m):
    assert m.summary_stats([2, 4, 9]) == (2, 9, 5.0)
    assert m.summary_stats([7.5]) == (7.5, 7.5, 7.5)
    low, high, mean = m.summary_stats(x for x in [-1.0, 1.0, 3.0])  # any iterable
    assert (low, high, mean) == (-1.0, 3.0, 1.0)
    with pytest.raises(ValueError):
        m.summary_stats([])


def test_total(m):
    assert m.total() == 0
    assert m.total(5) == 5
    assert m.total(100, 250.5, 49.5) == pytest.approx(400.0)


def test_format_record(m):
    assert m.format_record("Amina", county="Kisumu", age=31) == "Amina | age=31 | county=Kisumu"
    assert m.format_record("Kofi") == "Kofi"
    assert m.format_record("Zuri", b=2, a=1, c=3) == "Zuri | a=1 | b=2 | c=3"


def test_append_reading_has_no_shared_default(m):
    first = m.append_reading(1.0)
    second = m.append_reading(2.0)
    assert first == [1.0]
    assert second == [2.0]
    existing = [0.5]
    assert m.append_reading(1.5, existing) is existing
    assert existing == [0.5, 1.5]


def test_make_converter(m):
    usd_to_kes = m.make_converter(129.5)
    usd_to_rwf = m.make_converter(1_380.25)
    assert usd_to_kes(10) == 1295.0
    assert usd_to_rwf(3) == pytest.approx(4140.75)
    assert usd_to_kes(0.333) == pytest.approx(43.12)
    with pytest.raises(ValueError):
        m.make_converter(0)


def test_make_counter_is_independent(m):
    a, b = m.make_counter(), m.make_counter()
    assert [a(), a(), a()] == [1, 2, 3]
    assert b() == 1
    assert a() == 4


def test_apply_pipeline(m):
    assert m.apply_pipeline("  Hello ", [str.strip, str.upper]) == "HELLO"
    assert m.apply_pipeline(3, []) == 3
    assert m.apply_pipeline(2, [lambda x: x + 1, lambda x: x * 10]) == 30


@pytest.mark.parametrize(
    ("name", "x", "y"),
    [
        ("relu", -2.0, 0.0),
        ("ReLU", 3.0, 3.0),
        ("sigmoid", 0.0, 0.5),
        ("tanh", 1.0, math.tanh(1.0)),
        (" identity ", -7.0, -7.0),
    ],
)
def test_get_activation(m, name, x, y):
    assert m.get_activation(name)(x) == pytest.approx(y)


def test_get_activation_unknown(m):
    with pytest.raises(KeyError, match="relu"):
        m.get_activation("swish")


def test_compose(m):
    assert m.compose(str.upper, str.strip)("  ok ") == "OK"
    assert m.compose()(42) == 42

    def add_one(x):
        return x + 1

    def double(x):
        return x * 2

    assert m.compose(add_one, double)(5) == 11  # add_one(double(5))
    assert m.compose(double, add_one)(5) == 12  # double(add_one(5))


def test_normalise_is_pure(m):
    values = [10.0, 20.0, 30.0]
    assert m.normalise(values) == [0.0, 0.5, 1.0]
    assert values == [10.0, 20.0, 30.0]  # input untouched
    assert m.normalise([4, 4, 4]) == [0.0, 0.0, 0.0]
    assert m.normalise([]) == []
    assert m.normalise([5, -5]) == [1.0, 0.0]


@pytest.mark.parametrize(
    ("principal", "rate", "months", "payment"),
    [
        (120_000, 0.0, 12, 10_000.0),
        (100_000, 0.12, 12, 8_884.88),
        (500_000, 0.18, 24, 24_962.06),
        (1_000, 0.06, 1, 1_005.0),
    ],
)
def test_loan_monthly_payment(m, principal, rate, months, payment):
    assert m.loan_monthly_payment(principal, rate, months) == pytest.approx(payment)


@pytest.mark.parametrize(
    ("principal", "rate", "months"), [(0, 0.1, 12), (100, 0.1, 0), (100, -0.1, 12)]
)
def test_loan_monthly_payment_validation(m, principal, rate, months):
    with pytest.raises(ValueError):
        m.loan_monthly_payment(principal, rate, months)


def test_docstring_examples_pass(m):
    """The ``>>>`` examples in the docstrings are part of the contract."""
    result = doctest.testmod(m, verbose=False)
    assert result.attempted > 0
    assert result.failed == 0
