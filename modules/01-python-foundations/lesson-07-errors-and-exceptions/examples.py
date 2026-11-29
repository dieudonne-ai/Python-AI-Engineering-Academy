"""Lesson 07 — Errors and exceptions: runnable examples.

Run with:
    python modules/01-python-foundations/lesson-07-errors-and-exceptions/examples.py
"""

from __future__ import annotations

import logging
import traceback
import warnings
from decimal import Decimal, InvalidOperation

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger("examples")


def section(title: str) -> None:
    """Print a visible section heading."""
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


def reading_tracebacks() -> None:
    section("1. Reading a traceback (bottom line first)")

    def average(values):
        return sum(values) / len(values)

    def daily_report(prices):
        return f"average price: {average(prices):.2f}"

    try:
        daily_report([])
    except ZeroDivisionError:
        # format_exc() returns the traceback text that Python would have printed.
        text = traceback.format_exc()
        print(text.strip())
        print("\nRead it bottom-up: the LAST line names the error, the line above it")
        print("shows where it happened, and the frames above show how we got there.")


def common_exceptions() -> None:
    section("2. A tour of common built-in exceptions")
    attempts = {
        "int('12a')": lambda: int("12a"),
        "'5' + 5": lambda: "5" + 5,
        "[1, 2][5]": lambda: [1, 2][5],
        "{'a': 1}['b']": lambda: {"a": 1}["b"],
        "None.upper()": lambda: None.upper(),
        "10 / 0": lambda: 10 / 0,
        "open('missing.csv')": lambda: open("missing.csv"),  # noqa: SIM115
    }
    for code, attempt in attempts.items():
        try:
            attempt()
        except Exception as error:  # broad on purpose: we only display it
            print(f"{code:<22} -> {type(error).__name__}: {error}")


def try_except_else_finally() -> None:
    section("3. try / except / else / finally")

    def convert(raw: str) -> None:
        print(f"\nconvert({raw!r})")
        try:
            amount = Decimal(raw)
        except InvalidOperation:
            print("  except : not a number")
        else:
            print(f"  else   : parsed {amount}, runs only if try raised nothing")
        finally:
            print("  finally: always runs (close files, release locks, log timing)")

    convert("1500.50")
    convert("fifteen hundred")


def lbyl_vs_eafp() -> None:
    section("4. LBYL versus EAFP")
    prices = {"maize": 42, "beans": 110}
    # Look Before You Leap: check first.
    if "rice" in prices:
        print("LBYL rice:", prices["rice"])
    else:
        print("LBYL rice: no price")
    # Easier to Ask Forgiveness than Permission: try, and handle the failure.
    try:
        print("EAFP rice:", prices["rice"])
    except KeyError:
        print("EAFP rice: no price")
    # EAFP shines when the check and the action could disagree (files, networks):
    # a file can be deleted between `exists()` and `open()`.


def raising() -> None:
    section("5. Raising exceptions with useful messages")

    def withdraw(balance: Decimal, amount: Decimal) -> Decimal:
        if amount <= 0:
            raise ValueError(f"withdrawal must be positive, got {amount}")
        if amount > balance:
            raise ValueError(f"insufficient funds: balance {balance}, requested {amount}")
        return balance - amount

    for amount in ["500", "-20", "5000"]:
        try:
            print("new balance:", withdraw(Decimal("1200"), Decimal(amount)))
        except ValueError as error:
            print("refused:", error)


class RecordError(ValueError):
    """A record could not be parsed (custom exception, still a ValueError)."""


def custom_and_chained() -> None:
    section("6. Custom exceptions and chaining with `raise ... from`")

    def parse_line(line: str) -> dict:
        code, raw_amount = line.split(",")
        try:
            amount = Decimal(raw_amount)
        except InvalidOperation as error:
            raise RecordError(f"bad amount in record {code!r}") from error
        return {"code": code, "amount": amount}

    try:
        parse_line("QK7X2,lots")
    except RecordError as error:
        print("caught  :", repr(error))
        print("cause   :", repr(error.__cause__))
        print("is a ValueError too?", isinstance(error, ValueError))


def quarantine() -> None:
    section("7. Process a batch: quarantine bad rows instead of crashing")
    lines = ["QK1,1500", "QK2,abc", "QK3,250", "broken-line", "QK5,-3"]
    good, bad = [], []
    for number, line in enumerate(lines, start=1):
        try:
            code, raw = line.split(",")
            amount = Decimal(raw)
            if amount <= 0:
                raise ValueError("amount must be positive")
        except (ValueError, InvalidOperation) as error:
            bad.append((number, line, type(error).__name__))
        else:
            good.append((code, amount))
    print("accepted   :", good)
    print("quarantined:")
    for number, line, reason in bad:
        print(f"  line {number}: {line!r:<16} {reason}")
    print(f"error rate: {len(bad) / len(lines):.0%} -> alert if above a threshold")


def retry_demo() -> None:
    section("8. Retrying transient failures with backoff")
    state = {"calls": 0}

    def send_sms() -> str:
        state["calls"] += 1
        if state["calls"] < 3:
            raise ConnectionError("SMS gateway timeout")
        return "delivered"

    for attempt in range(1, 5):
        try:
            print(f"attempt {attempt}:", send_sms())
            break
        except ConnectionError as error:
            wait = 0.1 * 2 ** (attempt - 1)
            print(f"attempt {attempt}: {error}; would wait {wait:.1f}s")


def assertions_and_warnings() -> None:
    section("9. assert, warnings and logging")
    probabilities = [0.2, 0.5, 0.3]
    # assert documents an internal invariant. It is removed by `python -O`, so never
    # use it to validate user input.
    assert abs(sum(probabilities) - 1) < 1e-9, "probabilities must sum to 1"
    print("assert passed: probabilities sum to 1")
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        warnings.warn("feature 'age' has 12% missing values", UserWarning, stacklevel=1)
    print("warning:", caught[0].message)
    try:
        {}["model_path"]
    except KeyError:
        # log.exception logs at ERROR level and appends the traceback.
        log.exception("could not load configuration")


def suppressing() -> None:
    section("10. Handling exceptions as values: contextlib.suppress")
    from contextlib import suppress

    cache = {"maize": 42}
    with suppress(KeyError):
        del cache["rice"]  # nothing to delete: fine, carry on
    print("cache after suppressed KeyError:", cache)


if __name__ == "__main__":
    reading_tracebacks()
    common_exceptions()
    try_except_else_finally()
    lbyl_vs_eafp()
    raising()
    custom_and_chained()
    quarantine()
    retry_demo()
    assertions_and_warnings()
    suppressing()
