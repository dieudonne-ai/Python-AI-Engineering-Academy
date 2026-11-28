# Lesson 01 — Variables, Data Types and Operators

> Module 01 · Python Foundations · Estimated time: 3–4 hours

## Learning objectives

By the end of this lesson you will be able to:

1. Explain what a **variable** is in Python (a *name bound to an object*) and why that
   matters for mutability and aliasing.
2. Use the core built-in types: `int`, `float`, `str`, `bool` and `None`.
3. Inspect values with `type()`, `id()` and `isinstance()`.
4. Apply arithmetic, comparison, logical and assignment operators, and predict
   operator precedence.
5. Convert between types safely (`int("42")`, `float("3.5")`, `str(10)`) and know
   when conversion fails.
6. Explain **floating-point error** and use `decimal.Decimal` for money.
7. Write small, correct calculations for real problems such as mobile-money fees,
   currency conversion and body-mass index.

---

## 1. Why this lesson matters for AI engineering

Every AI system is, at its core, a program that moves **data** through
**operations**. A training loop updates a `float` learning rate, a tokenizer turns a
`str` into a list of `int` token IDs, a feature pipeline converts `"1,250 KES"` into
`1250.0`, and a fraud model returns a `bool`. If you do not understand how Python
represents and combines values, bugs in later modules — silent integer division,
`0.1 + 0.2 != 0.3`, an accidentally shared list — will cost you hours.

---

## 2. Variables: names bound to objects

In many languages a variable is a "box" that holds a value. In Python it is more
accurate to think of a variable as a **label (name) attached to an object**.

```python
balance = 1500  # create an int object 1500, bind the name 'balance' to it
savings = balance  # bind a second name to the SAME object
balance = balance + 200  # create a NEW object 1700 and move the 'balance' label
print(savings)  # 1500 — 'savings' still points at the old object
```

![Names and objects](diagrams/names_and_objects.png)

Key facts:

- **Every object has an identity, a type and a value.** `id(x)` gives the identity,
  `type(x)` the type.
- **Assignment never copies data**; it binds a name to an object.
- Objects like `int`, `float`, `str`, `bool`, `tuple` are **immutable** — operations
  produce new objects. Objects like `list` and `dict` are **mutable** — they can be
  changed in place, so two names pointing at one list both "see" the change. (We study
  this in depth in Lesson 05.)

### Naming rules and conventions

| Rule / convention | Example |
|-------------------|---------|
| Letters, digits, underscores; cannot start with a digit | `price_2024` ✅, `2024_price` ❌ |
| Case-sensitive | `Price` and `price` are different |
| Not a keyword (`if`, `for`, `class`, …) | `class = 3` ❌ |
| PEP 8: `snake_case` for variables and functions | `exchange_rate` |
| PEP 8: `UPPER_CASE` for constants | `VAT_RATE = 0.16` |
| Descriptive over short | `farm_area_hectares` beats `a` |

---

## 3. The core built-in types

| Type | Example literals | Typical use in AI work |
|------|------------------|------------------------|
| `int` | `0`, `-7`, `1_000_000` | counts, indices, token IDs, epochs |
| `float` | `3.14`, `1e-3`, `-0.5` | weights, losses, probabilities, learning rates |
| `str` | `"Habari"`, `'Nairobi'`, `"""multi-line"""` | text data, prompts, labels |
| `bool` | `True`, `False` | flags, predictions, masks |
| `NoneType` | `None` | "no value yet", missing data, optional arguments |

### 3.1 Integers
Python integers have **arbitrary precision**: `2 ** 200` works exactly. Underscores
make large numbers readable: `population = 55_100_000`.

### 3.2 Floats
Floats are 64-bit IEEE-754 binary numbers. They are fast and good enough for ML, but
they **cannot represent most decimal fractions exactly**:

```python
>>> 0.1 + 0.2
0.30000000000000004
>>> 0.1 + 0.2 == 0.3
False
>>> import math
>>> math.isclose(0.1 + 0.2, 0.3)
True
```

Rule of thumb: **compare floats with `math.isclose`, never with `==`**.

![Floating point](diagrams/float_precision.png)

### 3.3 Money: use `Decimal` (or integer cents)
Financial systems — mobile money, banking, invoicing — must not lose cents to binary
rounding. Two professional options:

1. Store **integer minor units** (cents, kobo, centimes): `amount_cents = 150_050`.
2. Use `decimal.Decimal` built **from strings**:

```python
from decimal import Decimal, ROUND_HALF_UP

fee = Decimal("1250.00") * Decimal("0.015")  # Decimal('18.75000')
fee.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)  # Decimal('18.75')
```

Never write `Decimal(0.1)` — that captures the float error. Write `Decimal("0.1")`.

### 3.4 Strings
Strings are immutable sequences of Unicode characters, so Swahili, Amharic (`ሰላም`)
and emoji work out of the box. f-strings are the modern way to format output:

```python
city, temp = "Kigali", 24.567
print(f"{city}: {temp:.1f} °C")  # Kigali: 24.6 °C
print(f"{1234567.891:,.2f}")  # 1,234,567.89
```

### 3.5 Booleans and `None`
`bool` is a subclass of `int` (`True == 1`, `False == 0`), which is why
`sum([True, False, True])` returns `2` — handy for counting correct predictions.
`None` is a single object meaning "nothing"; test it with `is None`, not `== None`.

---

## 4. Operators

### 4.1 Arithmetic
| Operator | Meaning | Example | Result |
|----------|---------|---------|--------|
| `+ - *` | add, subtract, multiply | `7 * 3` | `21` |
| `/` | true division (always `float`) | `7 / 2` | `3.5` |
| `//` | floor division | `7 // 2` | `3` |
| `%` | remainder (modulo) | `7 % 2` | `1` |
| `**` | power | `2 ** 10` | `1024` |

`//` and `%` are linked: `a == (a // b) * b + (a % b)`. Note that floor division
rounds **towards minus infinity**: `-7 // 2 == -4`.

### 4.2 Comparison
`==  !=  <  <=  >  >=` return `bool`. Python allows chaining:
`18.5 <= bmi < 25` reads like mathematics.

### 4.3 Logical
`and`, `or`, `not`. They **short-circuit**: in `a and b`, `b` is evaluated only if `a`
is truthy. They return one of their operands, not necessarily a `bool`:
`name = user_input or "Anonymous"`.

### 4.4 Assignment shortcuts
`x += 1`, `x -= 2`, `x *= 3`, `x /= 4`, `x //= 5`, `x %= 6`, `x **= 2`.

### 4.5 Identity and membership
`is` / `is not` compare identity (same object); `in` / `not in` test membership:
`"M" in "Mombasa"` → `True`.

### 4.6 Precedence (highest to lowest, simplified)
1. `**`
2. unary `-x`, `+x`
3. `*  /  //  %`
4. `+  -`
5. comparisons `<  <=  ==  !=  in  is …`
6. `not`
7. `and`
8. `or`

![Operator precedence](diagrams/operator_precedence.png)

`-2 ** 2` is `-4` (power binds tighter than unary minus). When in doubt, **add
parentheses** — readability beats cleverness.

---

## 5. Type conversion

| Call | Result | Notes |
|------|--------|-------|
| `int("42")` | `42` | string must contain an integer |
| `int(3.99)` | `3` | truncates toward zero, does not round |
| `round(3.5)`, `round(2.5)` | `4`, `2` | "banker's rounding" to the nearest even |
| `float("3.5")` | `3.5` | |
| `str(10)` | `"10"` | |
| `bool("")`, `bool("0")` | `False`, `True` | only *empty* strings are falsy |
| `int("12 KES")` | `ValueError` | clean the text first |

Real data is messy. Converting `"1,250.50 KES"` requires cleaning:
`float("1,250.50 KES".replace("KES", "").replace(",", "").strip())`.

---

## 6. Worked example — mobile-money transfer fee

A provider charges **1.5 %** of the amount, with a **minimum fee of 10** and a
**maximum fee of 250** (all in the same currency). How much does a customer pay to
send 1 250.00?

```python
from decimal import Decimal, ROUND_HALF_UP

RATE = Decimal("0.015")
MIN_FEE = Decimal("10")
MAX_FEE = Decimal("250")

amount = Decimal("1250.00")
fee = amount * RATE  # 18.75
fee = max(MIN_FEE, min(fee, MAX_FEE))  # clamp into [10, 250]
fee = fee.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
total = amount + fee  # 1268.75
```

This "clamp" idiom `max(low, min(x, high))` appears constantly in ML too — e.g.
clipping gradients or probabilities.

---

## 7. Real-world use cases

- **Fintech / mobile money:** fee calculation, currency conversion (KES → UGX → TZS),
  interest on micro-loans — all require exact decimal arithmetic.
- **Agriculture:** converting yields between kg/acre and tonnes/hectare for a crop
  advisory SMS service.
- **Health:** computing BMI and flagging categories in a community-health-worker app.
- **ML engineering:** learning rates (`1e-3`), probabilities in `[0, 1]`, integer
  token IDs, boolean masks.

---

## 8. Common mistakes

| Mistake | Fix |
|---------|-----|
| `if total == 0.3:` with floats | `math.isclose(total, 0.3)` |
| `Decimal(0.1)` | `Decimal("0.1")` |
| `input()` returns `str`; `age + 1` fails | `age = int(input())` |
| `x == None` | `x is None` |
| Shadowing built-ins: `list = [1, 2]`, `sum = 0` | choose another name: `items`, `total` |
| Expecting `7 / 2 == 3` | use `7 // 2` for integer division |

---

## 9. Exercises

Implement the functions in [`exercises.py`](exercises.py). Each has a docstring
describing the expected behaviour. Test your work with:

```bash
ACADEMY_TARGET=exercises pytest tests/test_m01_l01_variables_and_types.py
```

1. `celsius_to_fahrenheit(c)` — `F = C × 9/5 + 32`.
2. `split_minutes(total_minutes)` — return `(hours, minutes)` using `//` and `%`.
3. `bmi(weight_kg, height_m)` — rounded to 1 decimal; raise `ValueError` for
   non-positive inputs.
4. `bmi_category(value)` — `"underweight"`, `"normal"`, `"overweight"`, `"obese"`
   using WHO thresholds 18.5 / 25 / 30.
5. `transfer_fee(amount)` — the worked example above, returning a `Decimal`.
6. `convert_currency(amount, rate)` — `Decimal` result rounded to 2 places.
7. `parse_amount(text)` — turn `"1,250.50 KES"` into `Decimal("1250.50")`.
8. `is_close(a, b)` — float comparison with a relative tolerance of `1e-9`.
9. `yield_tonnes_per_hectare(kg, acres)` — 1 acre = 0.404686 ha; round to 3 places.

Reference answers: [`solutions.py`](solutions.py). Try first!

## 10. Summary

- A variable is a **name bound to an object**; assignment does not copy.
- Know your five core types and their quirks (`/` vs `//`, float error, `bool` is an
  `int`, `None` is tested with `is`).
- Use `Decimal` from strings (or integer cents) for money.
- When in doubt about precedence, use parentheses.

## Further reading
- Python tutorial — *An Informal Introduction to Python* (docs.python.org)
- *What Every Computer Scientist Should Know About Floating-Point Arithmetic* — D. Goldberg
- PEP 8 — Style Guide for Python Code
