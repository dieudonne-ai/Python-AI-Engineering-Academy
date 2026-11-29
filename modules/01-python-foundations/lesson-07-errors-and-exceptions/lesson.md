# Lesson 07 — Errors and Exceptions

> Module 01 · Python Foundations · Estimated time: 5 hours

## Learning objectives

By the end of this lesson you will be able to:

1. **Read a traceback** from the bottom up and locate the line that caused an error.
2. Recognise the most common built-in exceptions (`ValueError`, `TypeError`,
   `KeyError`, `IndexError`, `AttributeError`, `ZeroDivisionError`,
   `FileNotFoundError`) and explain where they sit in the **exception hierarchy**.
3. Use `try` / `except` / `else` / `finally` correctly, and catch the **narrowest**
   exception you can actually handle.
4. **Raise** exceptions with informative messages, define **custom exceptions**,
   and **chain** them with `raise ... from` so the root cause is never lost.
5. Choose between **LBYL** ("look before you leap") and **EAFP** ("easier to ask
   forgiveness than permission"), and between exceptions, `assert`, warnings and
   logging.
6. Apply the production patterns every data and AI system needs: **quarantining**
   bad records, **collecting all validation errors**, **retrying** transient
   failures with exponential backoff, and **failing fast** on bad configuration.

---

## 1. Why errors are an engineering topic

Real data is messy. An SMS-based market price service receives `"KES 1,500"`,
`"1500/="`, `"elfu moja"` and an empty message in the same minute. A mobile-money
reconciliation job reads a file in which one line in ten thousand is truncated. A
model-serving API calls a feature store over a flaky mobile network.

A program that crashes on the first bad input is useless in these conditions; a
program that *silently ignores* errors is worse, because it produces wrong numbers
that nobody notices. The engineering goal is in between:

- **Expected** problems (bad user input, a missing optional field, a network
  timeout) are **handled** deliberately — rejected with a clear message, retried, or
  set aside for review.
- **Unexpected** problems (bugs) **fail loudly**, with enough context to fix them.

Python's tool for both is the **exception**.

---

## 2. Reading a traceback

When an exception is not handled, Python prints a **traceback** and stops:

```text
Traceback (most recent call last):
  File "report.py", line 9, in <module>
    daily_report([])
  File "report.py", line 6, in daily_report
    return f"average price: {average(prices):.2f}"
  File "report.py", line 3, in average
    return sum(values) / len(values)
ZeroDivisionError: division by zero
```

Read it **from the bottom up**:

1. The **last line** names the exception type and message: `ZeroDivisionError:
   division by zero`.
2. The frame just above shows **where** it happened: line 3, inside `average`.
3. The frames above that show **how you got there** (the call stack):
   `<module>` called `daily_report`, which called `average`.

The fix is rarely at the bottom frame. Here `average` is correct for non-empty
lists; the real question is *who passed an empty list, and what should a daily
report say when there are no prices?* Tracebacks tell you where to start looking,
not what to change.

---

## 3. The exception hierarchy

Exceptions are classes, and they form a tree. Catching a class also catches all of
its subclasses.

![The built-in exception hierarchy](diagrams/exception_hierarchy.png)

| Exception | Typical cause | Example |
|-----------|---------------|---------|
| `ValueError` | right type, wrong value | `int("12a")` |
| `TypeError` | wrong type for the operation | `"5" + 5` |
| `KeyError` | missing dictionary key | `{"a": 1}["b"]` |
| `IndexError` | sequence index out of range | `[1, 2][5]` |
| `AttributeError` | object has no such attribute | `None.upper()` |
| `ZeroDivisionError` | division or modulo by zero | `10 / 0` |
| `FileNotFoundError` | path does not exist | `open("missing.csv")` |
| `ConnectionError`, `TimeoutError` | network trouble | an API call over a bad link |

Some relationships worth memorising:

- `KeyError` and `IndexError` are both `LookupError`s.
- `FileNotFoundError`, `PermissionError`, `ConnectionError` and `TimeoutError` are
  all `OSError`s — failures of the world outside your program.
- `decimal.InvalidOperation` is an `ArithmeticError`, **not** a `ValueError`. Always
  check the documentation for what a function actually raises.
- `KeyboardInterrupt` (Ctrl+C) and `SystemExit` inherit from `BaseException`, not
  `Exception`. That is why `except Exception:` does not stop a user from interrupting
  your program — and why a bare `except:` (which catches *everything*) is a bug.

---

## 4. `try`, `except`, `else`, `finally`

```python
from decimal import Decimal, InvalidOperation


def convert(raw: str) -> Decimal | None:
    try:
        amount = Decimal(raw)  # only the code that can fail goes here
    except InvalidOperation:
        print(f"not a number: {raw!r}")  # handle the failure you expected
        return None
    else:
        print("parsed", amount)  # runs only if the try block raised nothing
        return amount
    finally:
        print("done")  # runs no matter what: success, failure or return
```

![How try / except / else / finally run](diagrams/try_flow.png)

Rules of thumb:

- **Keep the `try` block small.** Put only the line(s) that can raise the exception
  you are handling inside it. Code that should run after success goes in `else`, so
  that an unexpected error there is not swallowed by your `except`.
- **Catch the narrowest exception** you can handle. `except ValueError:` says "I know
  what a bad value means here". `except Exception:` says "I have no idea what went
  wrong", which is acceptable only at the very top of a program, where you log the
  error and exit or move on.
- **Several types, one handler:** `except (ValueError, TypeError):`.
- **Bind the exception** to inspect it: `except KeyError as error: print(error)`.
- **`finally`** is for clean-up that must always happen: closing a file or a
  database connection, releasing a lock, recording how long a request took. In
  Lesson 08 you will see that `with open(...)` is a `try`/`finally` in disguise.

---

## 5. LBYL versus EAFP

There are two styles of dealing with possible failure:

```python
prices = {"maize": 42, "beans": 110}

# LBYL — Look Before You Leap: check first, then act.
if "rice" in prices:
    price = prices["rice"]
else:
    price = None

# EAFP — Easier to Ask Forgiveness than Permission: act, handle the failure.
try:
    price = prices["rice"]
except KeyError:
    price = None
```

Both are fine for a dictionary (and `prices.get("rice")` is better than either).
EAFP wins when **the check and the action can disagree**: a file can be deleted
between `path.exists()` and `open(path)`; a network service can go down between a
health check and the real request. In those cases only EAFP is correct, because
the failure has to be handled *at the moment it happens*. EAFP is also usually
clearer when there are many things to check: try to parse the record, and handle
the one exception that tells you it was malformed.

---

## 6. Raising exceptions

Raise an exception when your function **cannot do what its name promises**:

```python
from decimal import Decimal


def withdraw(balance: Decimal, amount: Decimal) -> Decimal:
    if amount <= 0:
        raise ValueError(f"withdrawal must be positive, got {amount}")
    if amount > balance:
        raise ValueError(f"insufficient funds: balance {balance}, requested {amount}")
    return balance - amount
```

A good error message answers three questions: **what** was wrong, **which value**
caused it (use `!r` to show the exact text, including spaces and quotes), and, if
possible, **what was expected**. `"invalid input"` answers none of them; `"not a
valid amount: 'KES 1.500,00'"` answers the first two and makes the fix obvious.

Do **not** return a special value such as `-1` or `None` to signal an error that
the caller must not ignore. It is too easy to forget to check, and the bad value
travels on into your averages and your model. Exceptions cannot be ignored by
accident.

Inside an `except` block, a bare `raise` re-raises the current exception unchanged
— useful when you want to log something and then let the error continue upward.

---

## 7. Custom exceptions and chaining

A custom exception is a class that inherits from an existing exception:

```python
class RecordError(ValueError):
    """A single input record could not be parsed."""


class ValidationError(ValueError):
    """A parsed record breaks one or more business rules."""

    def __init__(self, errors: list[str]) -> None:
        self.errors = list(errors)  # keep the structured details...
        super().__init__("; ".join(self.errors))  # ...and a readable message
```

Custom exceptions let callers handle **your** failures precisely
(`except RecordError:`), without accidentally catching unrelated `ValueError`s
from somewhere else. Inheriting from `ValueError` keeps old code that catches
`ValueError` working. Libraries you will use later do exactly this:
`json.JSONDecodeError` is a `ValueError`; `requests` and `httpx` define a tree of
network errors.

When you translate a low-level error into a higher-level one, **chain** them:

```python
try:
    amount = parse_amount(raw_amount)
except ValueError as error:
    raise RecordError(f"bad amount in record {code!r}") from error
```

The traceback then shows both errors, joined by *"The above exception was the
direct cause of the following exception"*. The original is kept in
`error.__cause__`. If you raise inside an `except` block **without** `from`, Python
still records the original in `__context__` and prints *"During handling of the
above exception, another exception occurred"* — which usually reads like a bug in
your error handling. Use `raise ... from None` when the low-level detail adds
nothing for the reader (for example, `decimal`'s cryptic `ConversionSyntax`).

---

## 8. Patterns for data pipelines

![Quarantine bad records instead of crashing](diagrams/error_quarantine.png)

**Quarantine, don't crash.** When you process a file of 100 000 transactions, one
malformed line should not stop the other 99 999. Parse each record inside its own
`try`, keep the good ones, and collect the bad ones with their line numbers and the
reason. Then **monitor the error rate**: 0.1 % rejected is normal; 30 % rejected
means the upstream format changed and somebody must be alerted.

```python
records, errors = [], []
for number, line in enumerate(lines, start=1):
    try:
        record = parse_record(line)
        validate_transaction(record)
    except (RecordError, ValidationError) as error:
        errors.append((number, str(error)))
    else:
        records.append(record)
```

Notice what is *not* caught: an `AttributeError` or `KeyError` raised by a bug in
`parse_record` still crashes the program. That is intentional — a bug should be
fixed, not quarantined with the data.

**Collect all validation errors.** A form or API payload that is rejected one
problem at a time is frustrating ("fix the phone number", resubmit, "now fix the
amount"...). Check every rule, gather the messages, and raise one
`ValidationError` with the full list.

**Retry transient failures — only those.** Network calls to an SMS gateway, a
mobile-money API or a model endpoint fail intermittently, especially over mobile
connections. Retrying a `ConnectionError` or `TimeoutError` a few times, waiting
longer each time (**exponential backoff**: 0.5 s, 1 s, 2 s, ...), turns many
failures into successes without overloading the service. Never retry a
`ValueError`: bad input will be just as bad the second time. And make sure the
operation is safe to repeat (**idempotent**) — retrying "send 1 000 KES" must not
send it twice.

**Fail fast on configuration.** Read settings (model path, API keys, thresholds)
when the program **starts**, and raise a clear `ConfigError` if any is missing or
malformed. Crashing at start-up with "missing required setting DATABASE_URL" is far
better than crashing at 3 a.m. on the first request that needs it.

---

## 9. `assert`, warnings and logging

Exceptions are not the only signalling tool:

| Tool | Use it for | Example |
|------|-----------|---------|
| `raise` | a caller passed something you cannot handle | `raise ValueError("amount must be positive")` |
| `assert` | an internal invariant that "cannot" be false | `assert abs(sum(probs) - 1) < 1e-9` |
| `warnings.warn` | a problem that does not stop the work | "12 % of `age` values are missing" |
| `logging` | a record of what happened, for operators | `log.exception("could not load model")` |

`assert` statements are **removed** when Python runs with `-O`, so never use them to
validate user input or data. They document assumptions inside your own code, and
in tests (as `pytest` does).

`logging.exception(...)` inside an `except` block records the message **and** the
full traceback. In production, *log, then decide*: re-raise, return an error
response, or quarantine — but never `except: pass`, which hides problems forever.

Python 3.11 added **exception groups** (`ExceptionGroup` and `except*`) for raising
several unrelated errors at once, mainly from concurrent code. You will meet them in
the asynchronous-programming material; the `ValidationError(errors)` pattern above
is the simple version of the same idea.

---

## 10. Real-world use cases

- **Mobile-money reconciliation:** parse thousands of statement lines, quarantine
  malformed ones with their line numbers, and alert finance when the error rate
  jumps.
- **SMS and USSD services:** turn free-text amounts such as `"KES 1,500"` into
  `Decimal`s and reply with a helpful message instead of crashing on `"elfu moja"`.
- **Partner APIs:** validate incoming JSON payloads and return *all* problems in one
  response, so integrators can fix them in one iteration.
- **Model serving:** retry the feature store or an LLM provider on timeouts with
  exponential backoff; return a safe fallback prediction if all retries fail.
- **Deployment:** validate environment variables at start-up so a misconfigured
  container fails its health check instead of serving bad predictions.
- **Health data pipelines:** reject impossible readings (a temperature of 3 °C or
  95 °C) with a `ValidationError` before they skew an outbreak-detection model.

---

## 11. Common mistakes

| Mistake | Fix |
|---------|-----|
| bare `except:` or `except Exception: pass` | catch the specific exception; log anything you cannot handle |
| a huge `try` block around a whole function | wrap only the line that can fail; use `else` for the rest |
| `raise ValueError("error")` | say what was wrong, which value, and what was expected |
| raising inside `except` without `from` | `raise NewError(...) from error` (or `from None`) |
| returning `-1` or `None` to signal failure | raise an exception the caller cannot ignore |
| using `assert` to validate input | `if not ok: raise ValueError(...)` |
| retrying every exception | retry only transient errors such as `ConnectionError`, `TimeoutError` |
| catching an error just to print it and continue with bad data | handle it properly, or let it propagate |
| assuming a function raises `ValueError` | check its docs — `Decimal("x")` raises `InvalidOperation` |

---

## 12. Exercises

Implement the functions in [`exercises.py`](exercises.py) and test with:

```bash
ACADEMY_TARGET=exercises pytest tests/test_m01_l07_errors_and_exceptions.py
```

1. `safe_divide(numerator, denominator, default=None)` — handle only division by
   zero.
2. `to_int_or_none(value)` — convert with `int()`, handling both `ValueError` and
   `TypeError`.
3. `parse_amount(text)` — `"KES 1,500.50"` → `Decimal("1500.50")`, with clear
   `ValueError`s for bad or negative amounts.
4. `parse_record(line)` — split `code,phone,amount` into a dict; raise
   `RecordError`, chained to the original error.
5. `validate_transaction(record)` — check four business rules and raise one
   `ValidationError` listing every violation.
6. `parse_many(lines)` — quarantine bad lines as `(line_number, message)` while
   letting real bugs propagate.
7. `retry(func, attempts=3, exceptions=(...), delay=0.0, sleep=time.sleep)` — retry
   transient failures with exponential backoff.
8. `first_valid(values, parser)` — the first value that parses successfully.
9. `env_setting(env, name, cast=str, default=...)` — fail-fast configuration
   reading with `ConfigError`.
10. `classify_exception(error)` — map an exception to `"retry"`, `"reject"` or
    `"crash"` using the hierarchy.
11. `checked_mean(values)` — enforce preconditions with `ValueError` and
    `TypeError`.
12. `exception_chain(error)` — follow `__cause__` / `__context__` to list a chain.

**Challenge (not tested):** add an optional `max_delay` argument to `retry` that caps
the backoff, and a small random **jitter** (for example ±10 %) so that a thousand
phones reconnecting after a network outage do not all retry at the same instant.

## 13. Summary

- A traceback is read bottom-up: error type and message, then where, then how.
- Exceptions are classes in a hierarchy; catching a class catches its subclasses.
- Keep `try` blocks small, catch the narrowest exception, use `else` for the
  success path and `finally` for clean-up.
- Raise exceptions with specific, actionable messages; define custom exceptions for
  your domain and chain them with `raise ... from`.
- In pipelines, quarantine bad records, collect all validation errors, retry only
  transient failures, and fail fast on bad configuration.
- `assert` is for internal invariants, warnings for non-fatal problems, logging for
  operators — and `except: pass` is never the answer.

## Further reading
- Python tutorial — *Errors and Exceptions*
- Python docs — *Built-in Exceptions* (the full hierarchy)
- Python docs — *logging HOWTO*
- PEP 3134 — *Exception Chaining and Embedded Tracebacks*
- Google SRE Book — chapter 22, *Addressing Cascading Failures* (retries and backoff)
