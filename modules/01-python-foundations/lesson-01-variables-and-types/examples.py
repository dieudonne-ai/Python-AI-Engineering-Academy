"""Lesson 01 — Variables, data types and operators: runnable examples.

Run with:
    python modules/01-python-foundations/lesson-01-variables-and-types/examples.py

Each section prints a heading so you can match the output to the lesson text.
Change values and re-run to build intuition.
"""

from __future__ import annotations

import math
from decimal import ROUND_HALF_UP, Decimal


def section(title: str) -> None:
    """Print a visible section heading."""
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


def names_and_objects() -> None:
    section("1. Names are bound to objects")
    balance = 1500
    savings = balance  # both names refer to the same int object
    print(f"balance is savings? {balance is savings}")
    balance = balance + 200  # a NEW object is created; 'balance' moves to it
    print(f"after update: balance={balance}, savings={savings}")
    print(f"balance is savings? {balance is savings}")

    # Mutable objects behave differently: both names see in-place changes.
    prices = [100, 200]
    alias = prices
    alias.append(300)
    print(f"prices={prices} (changed through 'alias')")


def core_types() -> None:
    section("2. Core built-in types")
    values = [42, 3.14, "Habari", True, None, 1_000_000, 2**100]
    for value in values:
        print(f"{value!r:>35} -> {type(value).__name__}")

    # bool is a subclass of int: useful for counting correct predictions.
    predictions_correct = [True, False, True, True]
    print(f"accuracy = {sum(predictions_correct)}/{len(predictions_correct)}")


def float_precision() -> None:
    section("3. Floating-point precision")
    total = 0.1 + 0.2
    print(f"0.1 + 0.2 = {total!r}")
    print(f"0.1 + 0.2 == 0.3 -> {total == 0.3}")
    print(f"math.isclose(0.1 + 0.2, 0.3) -> {math.isclose(total, 0.3)}")

    # Decimal built from strings is exact.
    exact = Decimal("0.1") + Decimal("0.2")
    print(f"Decimal('0.1') + Decimal('0.2') = {exact}")
    # Building a Decimal from a float captures the float's binary error.
    print(f"Decimal(0.1) = {Decimal(0.1)}")


def operators() -> None:
    section("4. Operators")
    a, b = 17, 5
    print(f"{a} / {b}  = {a / b}")
    print(f"{a} // {b} = {a // b}")
    print(f"{a} % {b}  = {a % b}")
    print(f"{a} ** 2 = {a**2}")
    print(f"identity holds: {a == (a // b) * b + a % b}")
    print(f"-7 // 2 = {-7 // 2}  (floors toward minus infinity)")
    print(f"-2 ** 2 = {-(2**2)}  (power binds tighter than unary minus)")

    bmi = 23.1
    print(f"18.5 <= {bmi} < 25 -> {18.5 <= bmi < 25}  (chained comparison)")

    user_input = ""
    name = user_input or "Anonymous"  # 'or' returns the first truthy operand
    print(f"name = {name!r}")


def conversions() -> None:
    section("5. Type conversion")
    print(f"int('42') = {int('42')}")
    print(f"int(3.99) = {int(3.99)}  (truncates)")
    print(f"round(2.5) = {round(2.5)}, round(3.5) = {round(3.5)}  (banker's rounding)")
    print(f"bool('') = {bool('')}, bool('0') = {bool('0')}")

    raw = "1,250.50 KES"
    cleaned = raw.replace("KES", "").replace(",", "").strip()
    print(f"{raw!r} -> {Decimal(cleaned)!r}")

    try:
        int("12 KES")
    except ValueError as error:
        print(f"int('12 KES') raised ValueError: {error}")


def mobile_money_fee() -> None:
    section("6. Worked example: mobile-money transfer fee")
    rate = Decimal("0.015")
    min_fee, max_fee = Decimal("10"), Decimal("250")
    for amount in (Decimal("300"), Decimal("1250.00"), Decimal("50000")):
        fee = max(min_fee, min(amount * rate, max_fee))  # clamp into [min, max]
        fee = fee.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        print(f"send {amount:>9} -> fee {fee:>7}, total {amount + fee:>9}")


def formatting() -> None:
    section("7. f-string formatting")
    city, temp = "Kigali", 24.567
    print(f"{city}: {temp:.1f} °C")
    print(f"{1234567.891:,.2f}")
    print(f"{0.8734:.1%} accuracy")
    print(f"{'Amharic greeting':<20}| ሰላም")


def main() -> None:
    names_and_objects()
    core_types()
    float_precision()
    operators()
    conversions()
    mobile_money_fee()
    formatting()


if __name__ == "__main__":
    main()
