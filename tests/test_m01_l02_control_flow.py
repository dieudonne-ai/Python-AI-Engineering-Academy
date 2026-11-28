"""Tests for Module 01, Lesson 02 — control flow."""

from __future__ import annotations

import math

import pytest

LESSON = "01-python-foundations/lesson-02-control-flow"


@pytest.fixture
def m(lesson_loader):
    return lesson_loader(LESSON)


def test_fizzbuzz(m):
    result = m.fizzbuzz(15)
    assert result[:5] == ["1", "2", "Fizz", "4", "Buzz"]
    assert result[14] == "FizzBuzz"
    assert len(result) == 15
    assert m.fizzbuzz(0) == []


@pytest.mark.parametrize(
    ("score", "letter"),
    [(100, "A"), (80, "A"), (79.9, "B"), (70, "B"), (65, "C"), (50, "D"), (49, "F"), (0, "F")],
)
def test_grade(m, score, letter):
    assert m.grade(score) == letter


@pytest.mark.parametrize("score", [-1, 100.5])
def test_grade_rejects_out_of_range(m, score):
    with pytest.raises(ValueError):
        m.grade(score)


@pytest.mark.parametrize(
    ("units", "bill"),
    [
        (0, 0.0),
        (30, 360.0),
        (50, 600.0),
        (60, 800.0),
        (150, 2600.0),
        (200, 4100.0),
        (12.5, 150.0),
    ],
)
def test_electricity_bill(m, units, bill):
    assert m.electricity_bill(units) == pytest.approx(bill)


def test_electricity_bill_rejects_negative(m):
    with pytest.raises(ValueError):
        m.electricity_bill(-1)


def test_count_and_first_suspicious(m):
    amounts = [120, 5_000, 60_000, 49_999, 75_000]
    assert m.count_suspicious(amounts, 50_000) == 2
    assert m.first_suspicious(amounts, 50_000) == 2
    assert m.count_suspicious([], 10) == 0
    assert m.first_suspicious([1, 2, 3], 10) == -1
    # strictly greater than
    assert m.count_suspicious([50_000], 50_000) == 0


def test_months_to_target(m):
    assert m.months_to_target(10_000, 0.01, 20_000) == 70
    assert m.months_to_target(100, 0.05, 100) == 0
    with pytest.raises(ValueError):
        m.months_to_target(100, 0.0, 200)
    with pytest.raises(ValueError):
        m.months_to_target(0, 0.1, 200)


@pytest.mark.parametrize(
    ("losses", "patience", "epoch"),
    [
        ([1.0, 0.8, 0.7, 0.71, 0.72, 0.73, 0.5], 3, 5),
        ([1.0, 0.9, 0.8, 0.7], 2, 3),
        ([1.0, 1.1, 0.9, 1.0, 1.0], 2, 4),
        ([0.5, 0.6], 1, 1),
    ],
)
def test_early_stopping_epoch(m, losses, patience, epoch):
    assert m.early_stopping_epoch(losses, patience) == epoch


def test_early_stopping_validation(m):
    with pytest.raises(ValueError):
        m.early_stopping_epoch([], 3)
    with pytest.raises(ValueError):
        m.early_stopping_epoch([1.0], 0)


@pytest.mark.parametrize("x", [0, 1e-6, 0.25, 2, 144, 1e12])
def test_newton_sqrt(m, x):
    assert m.newton_sqrt(x) == pytest.approx(math.sqrt(x), rel=1e-9, abs=1e-12)


def test_newton_sqrt_rejects_negative(m):
    with pytest.raises(ValueError):
        m.newton_sqrt(-4)


@pytest.mark.parametrize(
    ("choice", "reply"),
    [
        ("1", "Check balance"),
        (" 2 ", "Send money"),
        ("3", "Buy airtime or bundles"),
        ("4", "Buy airtime or bundles"),
        ("0", "Exit"),
        ("9", "Invalid option"),
        ("", "Invalid option"),
    ],
)
def test_ussd_menu(m, choice, reply):
    assert m.ussd_menu(choice) == reply


def test_is_prime(m):
    primes = [n for n in range(50) if m.is_prime(n)]
    assert primes == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
    assert m.is_prime(7919)
    assert not m.is_prime(7917)
    assert not m.is_prime(-7)
