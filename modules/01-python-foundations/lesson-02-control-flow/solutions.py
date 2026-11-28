"""Lesson 02 — reference solutions.

Try the exercises in ``exercises.py`` before reading these.
"""

from __future__ import annotations

# Tiered electricity tariff: (units in band, price per unit). ``None`` = unlimited.
TARIFF_BANDS: list[tuple[float | None, float]] = [(50, 12.0), (100, 20.0), (None, 30.0)]


def fizzbuzz(n: int) -> list[str]:
    """Return FizzBuzz strings for 1..n."""
    result = []
    for i in range(1, n + 1):
        if i % 15 == 0:
            result.append("FizzBuzz")
        elif i % 3 == 0:
            result.append("Fizz")
        elif i % 5 == 0:
            result.append("Buzz")
        else:
            result.append(str(i))
    return result


def grade(score: float) -> str:
    """Map a score in [0, 100] to a letter grade."""
    if not 0 <= score <= 100:
        raise ValueError("score must be between 0 and 100")
    if score >= 80:
        return "A"
    if score >= 70:
        return "B"
    if score >= 60:
        return "C"
    if score >= 50:
        return "D"
    return "F"


def electricity_bill(units: float) -> float:
    """Compute a bill using ``TARIFF_BANDS``; rounded to 2 decimals."""
    if units < 0:
        raise ValueError("units must be non-negative")
    remaining = units
    total = 0.0
    for band_size, price in TARIFF_BANDS:
        if remaining <= 0:
            break
        used = remaining if band_size is None else min(remaining, band_size)
        total += used * price
        remaining -= used
    return round(total, 2)


def count_suspicious(amounts: list[float], threshold: float) -> int:
    """Count amounts strictly greater than ``threshold``."""
    count = 0
    for amount in amounts:
        if amount > threshold:
            count += 1
    return count


def first_suspicious(amounts: list[float], threshold: float) -> int:
    """Index of the first amount above ``threshold``, or -1 if none."""
    for index, amount in enumerate(amounts):
        if amount > threshold:
            return index
    return -1


def months_to_target(
    principal: float, monthly_rate: float, target: float, max_months: int = 1200
) -> int:
    """Months of compound growth needed to reach ``target``.

    Raise ``ValueError`` if the target is unreachable within ``max_months``.
    """
    if principal <= 0:
        raise ValueError("principal must be positive")
    balance = principal
    months = 0
    while balance < target:
        if months >= max_months:
            raise ValueError("target not reachable within max_months")
        balance *= 1 + monthly_rate
        months += 1
    return months


def early_stopping_epoch(val_losses: list[float], patience: int) -> int:
    """Epoch index at which training stops under early stopping."""
    if not val_losses:
        raise ValueError("val_losses must not be empty")
    if patience < 1:
        raise ValueError("patience must be >= 1")
    best = float("inf")
    epochs_without_improvement = 0
    for epoch, loss in enumerate(val_losses):
        if loss < best:
            best = loss
            epochs_without_improvement = 0
        else:
            epochs_without_improvement += 1
            if epochs_without_improvement >= patience:
                return epoch
    return len(val_losses) - 1


def newton_sqrt(x: float, tol: float = 1e-10, max_iter: int = 100) -> float:
    """Square root by Newton's method."""
    if x < 0:
        raise ValueError("x must be non-negative")
    if x == 0:
        return 0.0
    guess = x if x > 1 else 1.0
    for _ in range(max_iter):
        better = 0.5 * (guess + x / guess)
        if abs(better - guess) < tol:
            return better
        guess = better
    return guess


def ussd_menu(choice: str) -> str:
    """Route a USSD menu choice using ``match``."""
    match choice.strip():
        case "1":
            return "Check balance"
        case "2":
            return "Send money"
        case "3" | "4":
            return "Buy airtime or bundles"
        case "0":
            return "Exit"
        case _:
            return "Invalid option"


def is_prime(n: int) -> bool:
    """Return True if ``n`` is a prime number."""
    if n < 2:
        return False
    if n < 4:
        return True
    if n % 2 == 0:
        return False
    divisor = 3
    while divisor * divisor <= n:
        if n % divisor == 0:
            return False
        divisor += 2
    return True
