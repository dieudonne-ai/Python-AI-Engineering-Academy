"""Lesson 01 — exercises.

Replace each ``raise NotImplementedError`` with your implementation, then run:

    ACADEMY_TARGET=exercises pytest tests/test_m01_l01_variables_and_types.py

Hints are in ``lesson.md``. Reference answers are in ``solutions.py``.
"""

from __future__ import annotations

from decimal import Decimal

HECTARES_PER_ACRE = 0.404686


def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert Celsius to Fahrenheit using F = C * 9/5 + 32.

    >>> celsius_to_fahrenheit(100)
    212.0
    """
    raise NotImplementedError


def split_minutes(total_minutes: int) -> tuple[int, int]:
    """Return ``(hours, minutes)``. Raise ``ValueError`` if negative.

    >>> split_minutes(135)
    (2, 15)
    """
    raise NotImplementedError


def bmi(weight_kg: float, height_m: float) -> float:
    """Return weight / height**2 rounded to 1 decimal place.

    Raise ``ValueError`` if either argument is not positive.

    >>> bmi(70, 1.75)
    22.9
    """
    raise NotImplementedError


def bmi_category(value: float) -> str:
    """Return "underweight" (<18.5), "normal" (<25), "overweight" (<30) or "obese"."""
    raise NotImplementedError


def transfer_fee(amount: Decimal) -> Decimal:
    """Return a 1.5 % fee, at least 10 and at most 250, rounded half-up to 0.01.

    Raise ``ValueError`` if ``amount`` is not positive.

    >>> transfer_fee(Decimal("1250.00"))
    Decimal('18.75')
    """
    raise NotImplementedError


def convert_currency(amount: Decimal, rate: Decimal) -> Decimal:
    """Return ``amount * rate`` rounded half-up to 2 decimal places."""
    raise NotImplementedError


def parse_amount(text: str) -> Decimal:
    """Turn "1,250.50 KES" (or "300", " 2,000 NGN ") into a Decimal.

    Raise ``ValueError`` when the text does not contain a valid number.
    """
    raise NotImplementedError


def is_close(a: float, b: float) -> bool:
    """Return True when ``a`` and ``b`` are equal within a relative tolerance of 1e-9."""
    raise NotImplementedError


def yield_tonnes_per_hectare(kilograms: float, acres: float) -> float:
    """Convert kg harvested on ``acres`` into tonnes/hectare, rounded to 3 places.

    Raise ``ValueError`` if ``acres`` is not positive.
    """
    raise NotImplementedError
