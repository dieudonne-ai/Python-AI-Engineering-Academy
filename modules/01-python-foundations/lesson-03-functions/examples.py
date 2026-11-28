"""Lesson 03 — Functions, scope and docstrings: runnable examples.

Run with:
    python modules/01-python-foundations/lesson-03-functions/examples.py
"""

from __future__ import annotations

import math
import random


def section(title: str) -> None:
    """Print a visible section heading."""
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


# --------------------------------------------------------------------------- 1
def mobile_money_fee(amount: float, rate: float = 0.01, minimum: float = 50.0) -> float:
    """Return a percentage fee with a minimum floor."""
    return max(amount * rate, minimum)


def min_max_mean(values: list[float]) -> tuple[float, float, float]:
    """Return several values packed in a tuple."""
    return min(values), max(values), sum(values) / len(values)


def basics() -> None:
    section("1. Defining, calling, returning")
    print("fee(10_000)            =", mobile_money_fee(10_000))
    print("fee(1_000)             =", mobile_money_fee(1_000), "(minimum applies)")
    print("fee(10_000, rate=0.02) =", mobile_money_fee(10_000, rate=0.02))
    low, high, mean = min_max_mean([31.0, 29.5, 33.2])
    print(f"Temperatures: low={low}, high={high}, mean={mean:.2f}")

    def no_return():
        pass

    print("A function without return gives:", no_return())


# --------------------------------------------------------------------------- 2
def describe(name: str, /, *readings: float, unit: str = "mm", **metadata: str) -> str:
    """Use every parameter kind at once (positional-only, *args, keyword-only, **kwargs)."""
    avg = sum(readings) / len(readings) if readings else 0.0
    extra = ", ".join(f"{k}={v}" for k, v in sorted(metadata.items()))
    return f"{name}: {len(readings)} readings, mean {avg:.1f} {unit} [{extra}]"


def parameters() -> None:
    section("2. Parameter kinds and unpacking")
    print(describe("Kisumu station", 12.0, 30.5, 8.0, region="Nyanza", source="satellite"))
    rainfall = (5.0, 7.5)
    options = {"unit": "inches"}
    print(describe("Station B", *rainfall, **options))


# --------------------------------------------------------------------------- 3
def buggy_append(value, readings=[]):  # noqa: B006 - deliberately buggy for teaching
    readings.append(value)
    return readings


def safe_append(value, readings=None):
    if readings is None:
        readings = []
    readings.append(value)
    return readings


def mutable_default() -> None:
    section("3. The mutable default argument trap")
    print("buggy:", buggy_append(1), buggy_append(2), "<- same list reused!")
    print("safe: ", safe_append(1), safe_append(2))


# --------------------------------------------------------------------------- 4
RATE = 0.01  # global


def scope_demo() -> None:
    section("4. Scope (LEGB)")
    rate = 0.02  # enclosing for `inner`

    def inner() -> float:
        return rate  # resolved in the Enclosing scope

    print("global RATE =", RATE, "| inner() sees", inner(), "| len is built-in:", len)


# --------------------------------------------------------------------------- 5
def relu(x: float) -> float:
    return max(0.0, x)


def sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))


ACTIVATIONS = {"relu": relu, "sigmoid": sigmoid, "tanh": math.tanh}


def first_class() -> None:
    section("5. Functions are objects: registries, higher-order functions, lambda")
    for name, func in ACTIVATIONS.items():
        print(f"{name:>8}:", [round(func(x), 3) for x in (-2.0, 0.0, 2.0)])
    farmers = [("Amina", 3.2), ("Kofi", 5.1), ("Wanjiru", 4.4)]
    ranked = sorted(farmers, key=lambda farmer: farmer[1], reverse=True)
    print("Farmers ranked by harvest (t):", ranked)


# --------------------------------------------------------------------------- 6
def make_converter(rate: float):
    def convert(amount: float) -> float:
        return round(amount * rate, 2)

    return convert


def make_threshold_classifier(threshold: float):
    def classify(probability: float) -> int:
        return int(probability >= threshold)

    return classify


def closures() -> None:
    section("6. Closures and function factories")
    usd_to_kes = make_converter(129.5)
    usd_to_ngn = make_converter(1_540.0)
    print("10 USD ->", usd_to_kes(10), "KES |", usd_to_ngn(10), "NGN")
    probabilities = [0.15, 0.35, 0.55, 0.92]
    strict, lenient = make_threshold_classifier(0.9), make_threshold_classifier(0.3)
    print("probabilities:", probabilities)
    print("strict  (0.9):", [strict(p) for p in probabilities], "- e.g. fraud alerts")
    print("lenient (0.3):", [lenient(p) for p in probabilities], "- e.g. malaria screening")


# --------------------------------------------------------------------------- 7
def noisy_measurements(n: int, seed: int) -> list[float]:
    """Randomness is passed in (as a seed), so the function is reproducible."""
    rng = random.Random(seed)
    return [round(rng.gauss(25.0, 2.0), 2) for _ in range(n)]


def purity() -> None:
    section("7. Pure functions and reproducible randomness")
    print("seed=42:", noisy_measurements(3, seed=42))
    print("seed=42:", noisy_measurements(3, seed=42), "<- identical")
    print("seed=7: ", noisy_measurements(3, seed=7))


# --------------------------------------------------------------------------- 8
def compound_interest(principal: float, annual_rate: float, years: int) -> float:
    """Return the value of an investment with annual compounding.

    Args:
        principal: Initial amount, must be positive.
        annual_rate: Rate as a fraction, e.g. 0.12 for 12 %.
        years: Number of whole years.

    Returns:
        The final balance, rounded to 2 decimal places.

    Example:
        >>> compound_interest(1000, 0.1, 2)
        1210.0
    """
    if principal <= 0:
        raise ValueError("principal must be positive")
    return round(principal * (1 + annual_rate) ** years, 2)


def docstrings() -> None:
    section("8. Docstrings and doctest")
    print(compound_interest.__doc__.splitlines()[0])
    import doctest

    failures, attempts = doctest.testmod(verbose=False)
    print(f"doctest: {attempts} example(s) run, {failures} failure(s)")


def factorial(n: int) -> int:
    return 1 if n <= 1 else n * factorial(n - 1)


def recursion() -> None:
    section("9. Recursion")
    print("factorial(10) =", factorial(10))


if __name__ == "__main__":
    basics()
    parameters()
    mutable_default()
    scope_demo()
    first_class()
    closures()
    purity()
    docstrings()
    recursion()
