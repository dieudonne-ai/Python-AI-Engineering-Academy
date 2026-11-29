"""Lesson 07 — reference solutions.

Try the exercises in ``exercises.py`` before reading these.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Iterable, Mapping, Sequence
from decimal import Decimal, InvalidOperation
from typing import Any

# --------------------------------------------------------------------------- exceptions
# Custom exceptions are ordinary classes. Inheriting from ``ValueError`` means code
# that already handles "bad value" errors keeps working, while new code can catch
# the more specific type.


class RecordError(ValueError):
    """A single input record (for example one CSV line) could not be parsed."""


class ValidationError(ValueError):
    """A record was parsed but breaks one or more business rules.

    ``errors`` holds *every* problem found, not just the first one, so a user can
    fix them all in one go.
    """

    def __init__(self, errors: Sequence[str]) -> None:
        self.errors = list(errors)
        super().__init__("; ".join(self.errors))


class ConfigError(Exception):
    """A required configuration value is missing or malformed."""


class _Missing:
    """Sentinel type: distinguishes "no default given" from a default of ``None``."""

    def __repr__(self) -> str:  # a stable repr keeps help() and signatures readable
        return "<MISSING>"


_MISSING = _Missing()
CURRENCIES = {"KES", "UGX", "TZS", "RWF", "NGN", "GHS", "ZAR", "ETB"}


# --------------------------------------------------------------------------- exercises
def safe_divide(numerator: float, denominator: float, default: Any = None) -> Any:
    """Return ``numerator / denominator``, or ``default`` when dividing by zero.

    Only ``ZeroDivisionError`` is handled: dividing a string must still fail loudly.

    >>> safe_divide(10, 4)
    2.5
    >>> safe_divide(10, 0, default=0.0)
    0.0
    """
    try:
        return numerator / denominator
    except ZeroDivisionError:
        return default


def to_int_or_none(value: Any) -> int | None:
    """Convert ``value`` with ``int()``; return ``None`` if that is impossible.

    Handles the two errors ``int()`` raises for bad input: ``ValueError`` (``"abc"``)
    and ``TypeError`` (``None``, a list, ...).

    >>> to_int_or_none(" 42 "), to_int_or_none("4.2"), to_int_or_none(None)
    (42, None, None)
    """
    try:
        return int(value)
    except (ValueError, TypeError):
        return None


def parse_amount(text: str) -> Decimal:
    """Parse a human-written money amount such as ``"KES 1,500.50"``.

    Steps: strip whitespace, remove an optional leading 3-letter currency code from
    ``CURRENCIES`` (any case), remove thousands separators (``,``) and convert to
    ``Decimal``. Raise ``ValueError`` with a message containing the original text if
    the result is not a valid number, and ``ValueError`` if it is negative.

    >>> parse_amount("KES 1,500.50")
    Decimal('1500.50')
    >>> parse_amount("ugx 20000")
    Decimal('20000')
    """
    cleaned = text.strip()
    if cleaned[:3].upper() in CURRENCIES:
        cleaned = cleaned[3:].strip()
    cleaned = cleaned.replace(",", "")
    try:
        amount = Decimal(cleaned)
    except InvalidOperation:
        # ``from None`` hides the low-level decimal error: our message says it all.
        raise ValueError(f"not a valid amount: {text!r}") from None
    if not amount.is_finite():  # Decimal accepts "NaN" and "Infinity"
        raise ValueError(f"not a valid amount: {text!r}")
    if amount < 0:
        raise ValueError(f"amount must not be negative: {text!r}")
    return amount


def parse_record(line: str) -> dict[str, Any]:
    """Parse one ``code,phone,amount`` line into a dictionary.

    Return ``{"code": str, "phone": str, "amount": Decimal}`` (fields stripped).
    Raise ``RecordError`` if the line does not have exactly 3 comma-separated fields,
    or if the amount is invalid. In the second case chain the original error with
    ``raise ... from error`` so the root cause stays visible in the traceback.

    >>> parse_record("QK7X2, +254712345678, 1500")["amount"]
    Decimal('1500')
    """
    fields = [field.strip() for field in line.split(",")]
    if len(fields) != 3:
        raise RecordError(f"expected 3 fields, got {len(fields)}: {line!r}")
    code, phone, raw_amount = fields
    try:
        amount = parse_amount(raw_amount)
    except ValueError as error:
        raise RecordError(f"bad amount in record {code!r}") from error
    return {"code": code, "phone": phone, "amount": amount}


def validate_transaction(record: Mapping[str, Any]) -> None:
    """Check business rules and raise ``ValidationError`` listing *all* violations.

    Rules, checked in this order (each adds one message):

    1. ``code`` must be a non-empty string -> ``"code is required"``
    2. ``phone`` must start with ``"+"`` -> ``"phone must be in E.164 format"``
    3. ``amount`` must be > 0 -> ``"amount must be positive"``
    4. ``amount`` must be <= 150000 -> ``"amount exceeds the 150000 limit"``

    A missing ``phone`` or ``amount`` key counts as breaking its rule(s); a missing
    amount only adds ``"amount must be positive"``. Return ``None`` if valid.

    >>> validate_transaction({"code": "QK1", "phone": "+2547", "amount": 10})
    >>> try:
    ...     validate_transaction({"code": "", "phone": "07", "amount": 10})
    ... except ValidationError as error:
    ...     error.errors
    ['code is required', 'phone must be in E.164 format']
    """
    errors: list[str] = []
    code = record.get("code")
    if not isinstance(code, str) or not code:
        errors.append("code is required")
    phone = record.get("phone")
    if not isinstance(phone, str) or not phone.startswith("+"):
        errors.append("phone must be in E.164 format")
    amount = record.get("amount")
    if amount is None or amount <= 0:
        errors.append("amount must be positive")
    elif amount > 150_000:
        errors.append("amount exceeds the 150000 limit")
    if errors:
        raise ValidationError(errors)


def parse_many(lines: Iterable[str]) -> tuple[list[dict[str, Any]], list[tuple[int, str]]]:
    """Parse and validate many lines without stopping at the first bad one.

    Return ``(records, errors)``: the valid records in order, and a list of
    ``(line_number, message)`` for every rejected line (line numbers start at 1).
    Blank lines are skipped silently. Catch only ``RecordError`` and
    ``ValidationError`` — anything else is a bug and must propagate.

    >>> records, errors = parse_many(["QK1,+2547,100", "oops", "", "QK3,0712,5"])
    >>> len(records), errors[0][0], errors[1]
    (1, 2, (4, 'phone must be in E.164 format'))
    """
    records: list[dict[str, Any]] = []
    errors: list[tuple[int, str]] = []
    for number, line in enumerate(lines, start=1):
        if not line.strip():
            continue
        try:
            record = parse_record(line)
            validate_transaction(record)
        except (RecordError, ValidationError) as error:
            errors.append((number, str(error)))
        else:  # runs only when the try block raised nothing
            records.append(record)
    return records, errors


def retry(
    func: Callable[[], Any],
    attempts: int = 3,
    exceptions: tuple[type[BaseException], ...] = (ConnectionError, TimeoutError),
    delay: float = 0.0,
    sleep: Callable[[float], Any] = time.sleep,
) -> Any:
    """Call ``func()`` until it succeeds, at most ``attempts`` times.

    Only the given ``exceptions`` trigger a retry; other errors propagate at once.
    Between attempts wait ``delay * 2**i`` seconds (exponential backoff, ``i`` =
    0, 1, ...) using ``sleep`` (injectable so tests run instantly). If every attempt
    fails, re-raise the last exception. Raise ``ValueError`` if ``attempts < 1``.

    >>> calls = []
    >>> def flaky():
    ...     calls.append(1)
    ...     if len(calls) < 3:
    ...         raise ConnectionError("network down")
    ...     return "ok"
    >>> retry(flaky), len(calls)
    ('ok', 3)
    """
    if attempts < 1:
        raise ValueError("attempts must be at least 1")
    for attempt in range(attempts):
        try:
            return func()
        except exceptions:
            if attempt == attempts - 1:
                raise  # a bare raise re-raises the current exception unchanged
            sleep(delay * 2**attempt)
    raise AssertionError("unreachable")  # pragma: no cover


def first_valid(values: Iterable[Any], parser: Callable[[Any], Any]) -> Any:
    """Return ``parser(value)`` for the first value that parses without error.

    Values for which ``parser`` raises ``ValueError`` or ``TypeError`` are skipped.
    Raise ``ValueError("no valid value")`` if none parses.

    >>> first_valid(["n/a", "", "37.5", "38"], float)
    37.5
    """
    for value in values:
        try:
            return parser(value)
        except (ValueError, TypeError):
            continue
    raise ValueError("no valid value")


def env_setting(
    env: Mapping[str, str], name: str, cast: Callable[[str], Any] = str, default: Any = _MISSING
) -> Any:
    """Read a setting from an environment-like mapping and convert it with ``cast``.

    - Missing ``name`` and no ``default`` -> raise ``ConfigError`` mentioning ``name``.
    - Missing ``name`` with a ``default`` -> return ``default`` unchanged (not cast).
    - ``cast`` raises ``ValueError`` -> raise ``ConfigError`` mentioning ``name``,
      chained ``from`` the original error.

    >>> env_setting({"WORKERS": "4"}, "WORKERS", int)
    4
    >>> env_setting({}, "TIMEOUT", float, default=2.5)
    2.5
    """
    if name not in env:
        if default is _MISSING:
            raise ConfigError(f"missing required setting {name}")
        return default
    raw = env[name]
    try:
        return cast(raw)
    except ValueError as error:
        raise ConfigError(f"invalid value for {name}: {raw!r}") from error


def classify_exception(error: BaseException) -> str:
    """Decide how a production system should react to ``error``.

    - ``"retry"`` for transient failures: ``ConnectionError``, ``TimeoutError``
    - ``"reject"`` for bad input: ``ValueError``, ``KeyError``, ``TypeError``
      (subclasses included, e.g. ``RecordError``)
    - ``"crash"`` for everything else (probably a bug — fail loudly)

    >>> classify_exception(TimeoutError()), classify_exception(RecordError("x"))
    ('retry', 'reject')
    """
    if isinstance(error, (ConnectionError, TimeoutError)):
        return "retry"
    if isinstance(error, (ValueError, KeyError, TypeError)):
        return "reject"
    return "crash"


def checked_mean(values: Sequence[float]) -> float:
    """Return the mean of ``values``, enforcing preconditions with exceptions.

    - empty -> ``ValueError("cannot average an empty sequence")``
    - any item that is not an ``int``/``float`` (``bool`` excluded) -> ``TypeError``
      naming the offending item's position

    >>> round(checked_mean([36.6, 37.0, 38.2]), 2)
    37.27
    """
    if not values:
        raise ValueError("cannot average an empty sequence")
    for index, value in enumerate(values):
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise TypeError(f"item {index} is {type(value).__name__}, expected a number")
    return sum(values) / len(values)


def exception_chain(error: BaseException) -> list[str]:
    """List the type names along an exception's chain, outermost first.

    Follow ``__cause__`` (set by ``raise ... from``) or, if that is ``None`` and
    ``__suppress_context__`` is false, ``__context__`` (set implicitly when an error
    is raised inside an ``except`` block).

    >>> try:
    ...     parse_record("QK1,+2547,lots")
    ... except RecordError as e:
    ...     exception_chain(e)
    ['RecordError', 'ValueError']
    """
    names: list[str] = []
    current: BaseException | None = error
    while current is not None:
        names.append(type(current).__name__)
        if current.__cause__ is not None:
            current = current.__cause__
        elif not current.__suppress_context__:
            current = current.__context__
        else:
            current = None
    return names
