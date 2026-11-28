"""Lesson 03 — exercises.

Replace each ``raise NotImplementedError`` with your implementation, then run:

    ACADEMY_TARGET=exercises pytest tests/test_m01_l03_functions.py
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable


def mobile_money_fee(
    amount: float, *, rate: float = 0.01, minimum: float = 50.0, maximum: float | None = None
) -> float:
    """Return ``amount * rate`` but never below ``minimum`` nor above ``maximum``.

    ``rate``, ``minimum`` and ``maximum`` are keyword-only. ``maximum=None`` means no cap.
    Raise ``ValueError`` if ``amount`` is not positive. Round to 2 decimals.

    >>> mobile_money_fee(10_000)
    100.0
    >>> mobile_money_fee(1_000_000, maximum=2_500)
    2500.0
    """
    raise NotImplementedError


def summary_stats(values: Iterable[float]) -> tuple[float, float, float]:
    """Return ``(minimum, maximum, mean)``. Raise ``ValueError`` for empty input.

    >>> summary_stats([2, 4, 9])
    (2, 9, 5.0)
    """
    raise NotImplementedError


def total(*amounts: float) -> float:
    """Return the sum of any number of positional arguments (0 for none).

    >>> total(100, 250.5, 49.5)
    400.0
    """
    raise NotImplementedError


def format_record(name: str, **fields: object) -> str:
    """Format a record as ``"name | key=value | ..."`` with keys sorted alphabetically.

    >>> format_record("Amina", county="Kisumu", age=31)
    'Amina | age=31 | county=Kisumu'
    >>> format_record("Kofi")
    'Kofi'
    """
    raise NotImplementedError


def append_reading(value: float, readings: list[float] | None = None) -> list[float]:
    """Append ``value`` to ``readings`` and return the list.

    When ``readings`` is not given, a **new** list must be created on every call
    (avoid the mutable default argument trap).
    """
    raise NotImplementedError


def make_converter(rate: float) -> Callable[[float], float]:
    """Return a function that multiplies an amount by ``rate`` and rounds to 2 dp.

    Raise ``ValueError`` immediately if ``rate`` is not positive.

    >>> make_converter(129.5)(10)
    1295.0
    """
    raise NotImplementedError


def make_counter() -> Callable[[], int]:
    """Return a function that returns 1, 2, 3, ... on successive calls.

    Each counter returned by ``make_counter`` must be independent. Use ``nonlocal``.
    """
    raise NotImplementedError


def apply_pipeline(value: object, steps: Iterable[Callable[[object], object]]) -> object:
    """Pass ``value`` through each function in ``steps`` in order and return the result.

    >>> apply_pipeline("  Hello ", [str.strip, str.upper])
    'HELLO'
    """
    raise NotImplementedError


def relu(x: float) -> float:
    """Rectified linear unit: max(0, x)."""
    return max(0.0, x)


def sigmoid(x: float) -> float:
    """Logistic sigmoid: 1 / (1 + e^-x)."""
    return 1.0 / (1.0 + math.exp(-x))


def identity(x: float) -> float:
    """Return ``x`` unchanged."""
    return x


def get_activation(name: str) -> Callable[[float], float]:
    """Return the activation function registered under ``name`` (case-insensitive).

    Supported: ``"relu"``, ``"sigmoid"``, ``"tanh"`` (use ``math.tanh``), ``"identity"``.
    Raise ``KeyError`` with a helpful message for unknown names.
    """
    raise NotImplementedError


def compose(*funcs: Callable[[object], object]) -> Callable[[object], object]:
    """Return a function computing ``f(g(h(x)))`` for ``compose(f, g, h)``.

    With no functions, return the identity function.

    >>> compose(str.upper, str.strip)("  ok ")
    'OK'
    """
    raise NotImplementedError


def normalise(values: list[float]) -> list[float]:
    """Min-max scale ``values`` to [0, 1] **without modifying the input**.

    If all values are equal, return a list of zeros. Empty input returns ``[]``.

    >>> normalise([10, 20, 30])
    [0.0, 0.5, 1.0]
    """
    raise NotImplementedError


def loan_monthly_payment(principal: float, annual_rate: float, months: int) -> float:
    """Return the fixed monthly payment of an amortised loan, rounded to 2 dp.

    Formula with monthly rate ``r = annual_rate / 12``:
        payment = principal * r / (1 - (1 + r) ** -months)
    When ``annual_rate == 0`` the payment is simply ``principal / months``.
    Raise ``ValueError`` if principal <= 0, months < 1 or annual_rate < 0.

    >>> loan_monthly_payment(120_000, 0.0, 12)
    10000.0
    """
    raise NotImplementedError
