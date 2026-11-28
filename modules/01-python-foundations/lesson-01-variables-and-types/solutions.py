"""Lesson 01 — reference solutions.

Try the exercises in ``exercises.py`` before reading these.
"""

from __future__ import annotations

import math
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

TWO_PLACES = Decimal("0.01")
HECTARES_PER_ACRE = 0.404686

FEE_RATE = Decimal("0.015")
MIN_FEE = Decimal("10")
MAX_FEE = Decimal("250")


def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert a temperature from Celsius to Fahrenheit."""
    return celsius * 9 / 5 + 32


def split_minutes(total_minutes: int) -> tuple[int, int]:
    """Split a duration in minutes into ``(hours, minutes)``."""
    if total_minutes < 0:
        raise ValueError("total_minutes must be non-negative")
    return total_minutes // 60, total_minutes % 60


def bmi(weight_kg: float, height_m: float) -> float:
    """Body-mass index rounded to one decimal place."""
    if weight_kg <= 0 or height_m <= 0:
        raise ValueError("weight and height must be positive")
    return round(weight_kg / height_m**2, 1)


def bmi_category(value: float) -> str:
    """Classify a BMI value using WHO adult thresholds."""
    if value < 18.5:
        return "underweight"
    if value < 25:
        return "normal"
    if value < 30:
        return "overweight"
    return "obese"


def transfer_fee(amount: Decimal) -> Decimal:
    """1.5 % fee clamped to [10, 250], rounded half-up to 2 decimal places."""
    if amount <= 0:
        raise ValueError("amount must be positive")
    fee = max(MIN_FEE, min(amount * FEE_RATE, MAX_FEE))
    return fee.quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def convert_currency(amount: Decimal, rate: Decimal) -> Decimal:
    """Convert ``amount`` with exchange ``rate``; round half-up to 2 places."""
    return (amount * rate).quantize(TWO_PLACES, rounding=ROUND_HALF_UP)


def parse_amount(text: str) -> Decimal:
    """Parse strings such as ``"1,250.50 KES"`` into ``Decimal("1250.50")``."""
    cleaned = text.strip()
    # Drop a trailing alphabetic currency code such as "KES" or "NGN".
    parts = cleaned.split()
    if len(parts) == 2 and parts[1].isalpha():
        cleaned = parts[0]
    cleaned = cleaned.replace(",", "")
    try:
        return Decimal(cleaned)
    except InvalidOperation as error:
        raise ValueError(f"cannot parse amount from {text!r}") from error


def is_close(a: float, b: float) -> bool:
    """Compare floats with a relative tolerance of 1e-9."""
    return math.isclose(a, b, rel_tol=1e-9)


def yield_tonnes_per_hectare(kilograms: float, acres: float) -> float:
    """Convert a harvest in kg from ``acres`` of land into tonnes per hectare."""
    if acres <= 0:
        raise ValueError("acres must be positive")
    tonnes = kilograms / 1000
    hectares = acres * HECTARES_PER_ACRE
    return round(tonnes / hectares, 3)
