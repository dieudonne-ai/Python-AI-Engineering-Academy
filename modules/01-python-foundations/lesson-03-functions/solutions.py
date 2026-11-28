"""Lesson 03 — reference solutions.

Try the exercises in ``exercises.py`` before reading these.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable


def mobile_money_fee(
    amount: float, *, rate: float = 0.01, minimum: float = 50.0, maximum: float | None = None
) -> float:
    """Percentage fee with a floor and an optional cap.

    >>> mobile_money_fee(10_000)
    100.0
    >>> mobile_money_fee(1_000_000, maximum=2_500)
    2500.0
    """
    if amount <= 0:
        raise ValueError("amount must be positive")
    fee = max(amount * rate, minimum)
    if maximum is not None:
        fee = min(fee, maximum)
    return round(float(fee), 2)


def summary_stats(values: Iterable[float]) -> tuple[float, float, float]:
    """Return ``(minimum, maximum, mean)`` in a single pass.

    >>> summary_stats([2, 4, 9])
    (2, 9, 5.0)
    """
    count = 0
    running_total = 0.0
    low = high = None
    for value in values:  # works for any iterable, even a generator
        count += 1
        running_total += value
        if low is None or value < low:
            low = value
        if high is None or value > high:
            high = value
    if count == 0:
        raise ValueError("summary_stats() needs at least one value")
    return low, high, running_total / count


def total(*amounts: float) -> float:
    """Sum any number of positional arguments.

    >>> total(100, 250.5, 49.5)
    400.0
    """
    return sum(amounts)


def format_record(name: str, **fields: object) -> str:
    """Format ``name`` followed by sorted ``key=value`` pairs.

    >>> format_record("Amina", county="Kisumu", age=31)
    'Amina | age=31 | county=Kisumu'
    >>> format_record("Kofi")
    'Kofi'
    """
    parts = [name] + [f"{key}={fields[key]}" for key in sorted(fields)]
    return " | ".join(parts)


def append_reading(value: float, readings: list[float] | None = None) -> list[float]:
    """Append to ``readings``; create a fresh list when none is supplied."""
    if readings is None:
        readings = []  # a new list on every call — no shared state
    readings.append(value)
    return readings


def make_converter(rate: float) -> Callable[[float], float]:
    """Closure factory: the returned function remembers ``rate``.

    >>> make_converter(129.5)(10)
    1295.0
    """
    if rate <= 0:
        raise ValueError("rate must be positive")

    def convert(amount: float) -> float:
        return round(amount * rate, 2)

    return convert


def make_counter() -> Callable[[], int]:
    """Return an independent counter function."""
    count = 0

    def counter() -> int:
        nonlocal count  # rebind the enclosing variable instead of creating a local
        count += 1
        return count

    return counter


def apply_pipeline(value: object, steps: Iterable[Callable[[object], object]]) -> object:
    """Run ``value`` through ``steps`` left to right.

    >>> apply_pipeline("  Hello ", [str.strip, str.upper])
    'HELLO'
    """
    for step in steps:
        value = step(value)
    return value


def relu(x: float) -> float:
    """Rectified linear unit: max(0, x)."""
    return max(0.0, x)


def sigmoid(x: float) -> float:
    """Logistic sigmoid: 1 / (1 + e^-x)."""
    return 1.0 / (1.0 + math.exp(-x))


def identity(x: float) -> float:
    """Return ``x`` unchanged."""
    return x


ACTIVATIONS: dict[str, Callable[[float], float]] = {
    "relu": relu,
    "sigmoid": sigmoid,
    "tanh": math.tanh,
    "identity": identity,
}


def get_activation(name: str) -> Callable[[float], float]:
    """Look up an activation function in the registry (case-insensitive)."""
    key = name.strip().lower()
    if key not in ACTIVATIONS:
        options = ", ".join(sorted(ACTIVATIONS))
        raise KeyError(f"unknown activation {name!r}; choose one of: {options}")
    return ACTIVATIONS[key]


def compose(*funcs: Callable[[object], object]) -> Callable[[object], object]:
    """Mathematical composition: the right-most function is applied first.

    >>> compose(str.upper, str.strip)("  ok ")
    'OK'
    """

    def composed(value: object) -> object:
        for func in reversed(funcs):
            value = func(value)
        return value

    return composed


def normalise(values: list[float]) -> list[float]:
    """Pure min-max scaling to [0, 1].

    >>> normalise([10, 20, 30])
    [0.0, 0.5, 1.0]
    """
    if not values:
        return []
    low, high = min(values), max(values)
    spread = high - low
    if spread == 0:
        return [0.0 for _ in values]
    return [(v - low) / spread for v in values]


def loan_monthly_payment(principal: float, annual_rate: float, months: int) -> float:
    """Amortised loan payment.

    >>> loan_monthly_payment(120_000, 0.0, 12)
    10000.0
    """
    if principal <= 0:
        raise ValueError("principal must be positive")
    if months < 1:
        raise ValueError("months must be at least 1")
    if annual_rate < 0:
        raise ValueError("annual_rate must be non-negative")
    if annual_rate == 0:
        return round(principal / months, 2)
    r = annual_rate / 12
    payment = principal * r / (1 - (1 + r) ** -months)
    return round(payment, 2)
