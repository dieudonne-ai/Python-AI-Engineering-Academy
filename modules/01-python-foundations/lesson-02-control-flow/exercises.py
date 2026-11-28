"""Lesson 02 — exercises.

Replace each ``raise NotImplementedError`` with your implementation, then run:

    ACADEMY_TARGET=exercises pytest tests/test_m01_l02_control_flow.py
"""

from __future__ import annotations

# Tiered electricity tariff: (units in band, price per unit). ``None`` = unlimited.
TARIFF_BANDS: list[tuple[float | None, float]] = [(50, 12.0), (100, 20.0), (None, 30.0)]


def fizzbuzz(n: int) -> list[str]:
    """Return a list for 1..n: "Fizz" for multiples of 3, "Buzz" for 5, "FizzBuzz" for both.

    >>> fizzbuzz(5)
    ['1', '2', 'Fizz', '4', 'Buzz']
    """
    raise NotImplementedError


def grade(score: float) -> str:
    """A >= 80, B >= 70, C >= 60, D >= 50, otherwise F.

    Raise ``ValueError`` if ``score`` is outside [0, 100].
    """
    raise NotImplementedError


def electricity_bill(units: float) -> float:
    """Bill using TARIFF_BANDS (first 50 @ 12, next 100 @ 20, rest @ 30), rounded to 2 dp.

    Raise ``ValueError`` for negative units.

    >>> electricity_bill(60)
    800.0
    """
    raise NotImplementedError


def count_suspicious(amounts: list[float], threshold: float) -> int:
    """Count amounts strictly greater than ``threshold``."""
    raise NotImplementedError


def first_suspicious(amounts: list[float], threshold: float) -> int:
    """Return the index of the first amount above ``threshold``, or -1."""
    raise NotImplementedError


def months_to_target(
    principal: float, monthly_rate: float, target: float, max_months: int = 1200
) -> int:
    """Use a ``while`` loop to count months of compound growth until balance >= target.

    Raise ``ValueError`` if principal <= 0 or the target is not reached in max_months.
    """
    raise NotImplementedError


def early_stopping_epoch(val_losses: list[float], patience: int) -> int:
    """Return the epoch index at which early stopping halts training.

    Stop when the loss has not improved on the best value for ``patience`` epochs.
    If that never happens, return the last epoch index. Raise ``ValueError`` for an
    empty list or patience < 1.
    """
    raise NotImplementedError


def newton_sqrt(x: float, tol: float = 1e-10, max_iter: int = 100) -> float:
    """Approximate sqrt(x) with Newton's method: guess = 0.5 * (guess + x / guess).

    Raise ``ValueError`` for negative ``x``.
    """
    raise NotImplementedError


def ussd_menu(choice: str) -> str:
    """Using ``match``: "1" -> "Check balance", "2" -> "Send money",
    "3" or "4" -> "Buy airtime or bundles", "0" -> "Exit", else "Invalid option".
    Ignore surrounding whitespace.
    """
    raise NotImplementedError


def is_prime(n: int) -> bool:
    """Return True if ``n`` is prime (test divisors up to sqrt(n))."""
    raise NotImplementedError
