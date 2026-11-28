"""Tests for Module 01, Lesson 01 — variables, data types and operators."""

from __future__ import annotations

from decimal import Decimal

import pytest

LESSON = "01-python-foundations/lesson-01-variables-and-types"


@pytest.fixture
def m(lesson_loader):
    return lesson_loader(LESSON)


@pytest.mark.parametrize(("c", "f"), [(0, 32), (100, 212), (-40, -40), (37, 98.6)])
def test_celsius_to_fahrenheit(m, c, f):
    assert m.celsius_to_fahrenheit(c) == pytest.approx(f)


@pytest.mark.parametrize(("total", "expected"), [(0, (0, 0)), (59, (0, 59)), (135, (2, 15))])
def test_split_minutes(m, total, expected):
    assert m.split_minutes(total) == expected


def test_split_minutes_rejects_negative(m):
    with pytest.raises(ValueError):
        m.split_minutes(-1)


def test_bmi(m):
    assert m.bmi(70, 1.75) == 22.9
    assert m.bmi(50, 1.60) == 19.5


@pytest.mark.parametrize(("weight", "height"), [(0, 1.7), (70, 0), (-5, 1.7)])
def test_bmi_rejects_invalid(m, weight, height):
    with pytest.raises(ValueError):
        m.bmi(weight, height)


@pytest.mark.parametrize(
    ("value", "category"),
    [
        (17.0, "underweight"),
        (18.5, "normal"),
        (24.9, "normal"),
        (25.0, "overweight"),
        (29.9, "overweight"),
        (30.0, "obese"),
    ],
)
def test_bmi_category(m, value, category):
    assert m.bmi_category(value) == category


@pytest.mark.parametrize(
    ("amount", "fee"),
    [
        ("100", "10.00"),  # 1.50 -> minimum fee
        ("1250.00", "18.75"),
        ("1000.30", "15.00"),  # 15.0045 -> rounds to 15.00
        ("1000.34", "15.01"),  # 15.0051 -> rounds to 15.01
        ("50000", "250.00"),  # 750 -> maximum fee
    ],
)
def test_transfer_fee(m, amount, fee):
    result = m.transfer_fee(Decimal(amount))
    assert isinstance(result, Decimal)
    assert result == Decimal(fee)
    assert result.as_tuple().exponent == -2


def test_transfer_fee_rejects_non_positive(m):
    with pytest.raises(ValueError):
        m.transfer_fee(Decimal("0"))


def test_convert_currency(m):
    # e.g. 1000 KES -> UGX at 28.735
    assert m.convert_currency(Decimal("1000"), Decimal("28.735")) == Decimal("28735.00")
    assert m.convert_currency(Decimal("10.005"), Decimal("1")) == Decimal("10.01")


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("1,250.50 KES", "1250.50"),
        ("300", "300"),
        (" 2,000 NGN ", "2000"),
        ("0.75", "0.75"),
    ],
)
def test_parse_amount(m, text, expected):
    assert m.parse_amount(text) == Decimal(expected)


@pytest.mark.parametrize("text", ["abc", "12 KES extra", ""])
def test_parse_amount_rejects_garbage(m, text):
    with pytest.raises(ValueError):
        m.parse_amount(text)


def test_is_close(m):
    assert m.is_close(0.1 + 0.2, 0.3)
    assert not m.is_close(0.1, 0.1001)


def test_yield_tonnes_per_hectare(m):
    # 2,000 kg from 2 acres = 2 t / 0.809372 ha
    assert m.yield_tonnes_per_hectare(2000, 2) == 2.471
    with pytest.raises(ValueError):
        m.yield_tonnes_per_hectare(100, 0)
