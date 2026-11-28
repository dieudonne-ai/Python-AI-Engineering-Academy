# Lesson 03 — Functions, Scope and Docstrings

> Module 01 · Python Foundations · Estimated time: 4–5 hours

## Learning objectives

By the end of this lesson you will be able to:

1. Define functions with `def`, call them, and return one or several values.
2. Use positional, keyword, default, `*args`, `**kwargs`, keyword-only and
   positional-only parameters — and know when each is appropriate.
3. Avoid the **mutable default argument** trap.
4. Explain Python's **LEGB** scope rule and use `global` / `nonlocal` only when justified.
5. Treat functions as **first-class objects**: pass them as arguments, return them,
   store them in dictionaries, and write small `lambda` expressions.
6. Build **closures** — functions that remember values from where they were created.
7. Write clear **docstrings** and **type hints**, and test functions with `doctest`
   and `pytest`.
8. Design **pure functions** and explain why they make ML pipelines reproducible.

---

## 1. Why functions matter for AI engineering

Every ML library is a large collection of functions: `train_test_split()`,
`model.fit()`, `loss_fn(pred, target)`, `tokenizer.encode(text)`. A function packages
an idea behind a **name** and a **contract** (inputs → output), so you can:

- **reuse** the idea without copying code (copy-paste bugs are the most common
  bugs in data science notebooks);
- **test** it in isolation;
- **compose** small pieces into pipelines: `clean → tokenize → embed → predict`.

When you call an LLM API with "tools", you describe *functions* — name, parameters,
docstring — and the model decides when to call them. Writing good functions is
literally how you teach an AI agent what it can do.

---

## 2. Defining and calling functions

```python
def mobile_money_fee(amount: float, rate: float = 0.01, minimum: float = 50.0) -> float:
    """Return the transaction fee: a percentage of ``amount`` with a floor."""
    fee = amount * rate
    return max(fee, minimum)


mobile_money_fee(10_000)  # 100.0  — positional argument, defaults used
mobile_money_fee(1_000)  # 50.0   — the minimum applies
mobile_money_fee(10_000, rate=0.02)  # 200.0  — keyword argument
```

Anatomy:

| Part | Example | Meaning |
|------|---------|---------|
| Name | `mobile_money_fee` | `snake_case`, a verb or noun phrase describing the result |
| Parameters | `amount, rate=0.01` | names that receive the **arguments** at call time |
| Type hints | `amount: float`, `-> float` | documentation + tooling; *not* enforced at run time |
| Docstring | `"""Return …"""` | first statement; shown by `help()` and IDEs |
| `return` | `return max(fee, minimum)` | ends the call and hands back a value |

A function without `return` (or with a bare `return`) returns **`None`**.

### Returning several values
Python returns a single object — but that object can be a **tuple**, which you can
unpack:

```python
def min_max_mean(values: list[float]) -> tuple[float, float, float]:
    return min(values), max(values), sum(values) / len(values)


low, high, mean = min_max_mean([31.0, 29.5, 33.2])
```

---

## 3. Parameters in depth

![Parameter kinds](diagrams/parameter_kinds.png)

```python
def f(a, b, /, c, d=4, *args, e, f=6, **kwargs): ...


#     ─┬──    ─┬─────  ──┬──  ─┬────── ───┬────
#  positional  normal  extra  keyword-  extra
#    only              positional only  keyword
```

| Kind | Syntax | Typical use |
|------|--------|-------------|
| Positional-or-keyword | `def f(x)` | the default — most parameters |
| Default value | `def f(x=1)` | optional settings (`learning_rate=1e-3`) |
| Variadic positional | `def f(*args)` | any number of inputs: `total(1, 2, 3)` |
| Keyword-only | `def f(*, verbose=False)` | flags that must be named for readability |
| Variadic keyword | `def f(**kwargs)` | forwarding options to another function |
| Positional-only | `def f(x, /)` | when the name is meaningless (`len(obj)`) |

**Keyword-only arguments are a safety feature.** Compare:

```python
split(data, 0.2, True, 42)  # what do these mean?
split(data, test_size=0.2, shuffle=True, random_state=42)  # self-documenting
```

scikit-learn makes most of its options keyword-only for exactly this reason.

### Unpacking at the call site
`*` and `**` also work in the other direction:

```python
point = (3, 4)
distance(*point)  # same as distance(3, 4)
config = {"rate": 0.02, "minimum": 100}
mobile_money_fee(5_000, **config)  # same as rate=0.02, minimum=100
```

### ⚠️ The mutable default argument trap
Default values are evaluated **once, when the function is defined** — not on every call:

```python
def add_reading(value, readings=[]):  # BUG
    readings.append(value)
    return readings


add_reading(1)  # [1]
add_reading(2)  # [1, 2]  ← the same list is reused!
```

The fix is the `None` sentinel:

```python
def add_reading(value, readings=None):
    if readings is None:
        readings = []
    readings.append(value)
    return readings
```

Ruff's rule `B006` flags this bug automatically — one of many reasons we lint.

---

## 4. Scope: where names live (LEGB)

When Python meets a name, it searches four scopes **in order** and stops at the
first match:

![LEGB scope](diagrams/legb_scope.png)

1. **L**ocal — names assigned inside the current function.
2. **E**nclosing — locals of any outer function (for nested functions).
3. **G**lobal — names at the top level of the module.
4. **B**uilt-in — `len`, `print`, `sum`, …

```python
rate = 0.01  # global


def outer():
    rate = 0.02  # enclosing (for inner)

    def inner():
        return rate  # found in Enclosing → 0.02

    return inner()
```

**Assignment creates a local name.** This surprises everyone once:

```python
count = 0


def increment():
    count += 1  # UnboundLocalError: count is local here, but not yet assigned
```

`global count` or `nonlocal count` change this, but **prefer passing values in and
returning results out** — functions that silently modify globals are hard to test
and are a classic source of irreproducible notebook results.

⚠️ Never name a variable after a built-in (`list = [...]`, `sum = 0`) — you shadow the
built-in for the rest of that scope.

---

## 5. Functions are objects

A function is a value like any other. You can store it, pass it and return it:

```python
def relu(x: float) -> float:
    return max(0.0, x)


def sigmoid(x: float) -> float:
    return 1 / (1 + math.exp(-x))


ACTIVATIONS = {"relu": relu, "sigmoid": sigmoid}  # a registry / dispatch table
act = ACTIVATIONS["relu"]
act(-2.0)  # 0.0
```

This "registry" pattern is how PyTorch, Keras and Hugging Face map strings in a
config file (`activation: relu`) to real code.

### Higher-order functions
A function that takes or returns another function:

```python
def apply_all(func, values):
    return [func(v) for v in values]


apply_all(relu, [-1.0, 0.5, 2.0])  # [0.0, 0.5, 2.0]
sorted(["Lagos", "Accra", "Kigali"], key=len)  # key= takes a function
```

### `lambda`
A small, anonymous, single-expression function — handy for `key=` arguments:

```python
farmers = [("Amina", 3.2), ("Kofi", 5.1), ("Wanjiru", 4.4)]  # (name, tonnes)
sorted(farmers, key=lambda farmer: farmer[1], reverse=True)
```

If a lambda needs a name or more than one expression, write a `def` instead.

---

## 6. Closures and function factories

An inner function can **remember** variables from the enclosing scope, even after the
outer function has returned. That combination is a **closure**:

```python
def make_converter(rate: float):
    """Return a function converting an amount using a fixed exchange rate."""

    def convert(amount: float) -> float:
        return round(amount * rate, 2)

    return convert


usd_to_kes = make_converter(129.5)
usd_to_ngn = make_converter(1_540.0)
usd_to_kes(10)  # 1295.0
```

![Closure](diagrams/closure_factory.png)

Closures appear everywhere in ML code: learning-rate schedules, custom metrics with
a threshold baked in, and decorators (Module 02).

```python
def make_threshold_classifier(threshold: float):
    def classify(probability: float) -> int:
        return int(probability >= threshold)

    return classify


strict = make_threshold_classifier(0.9)  # fewer false positives (e.g. fraud alerts)
lenient = make_threshold_classifier(0.3)  # fewer false negatives (e.g. disease screening)
```

---

## 7. Pure functions and side effects

A **pure function** (1) returns the same output for the same inputs and (2) changes
nothing outside itself — no printing, no file writing, no modifying its arguments.

```python
# Impure: modifies the caller's list
def normalise_in_place(values):
    total = sum(values)
    for i in range(len(values)):
        values[i] /= total


# Pure: returns a new list, leaves the input alone
def normalise(values: list[float]) -> list[float]:
    total = sum(values)
    return [v / total for v in values]
```

Pure functions are trivially testable and safe to run in parallel, and they make
data pipelines **reproducible** — re-running a notebook cell gives the same answer.
Keep side effects (I/O, logging, randomness) at the edges of your program.

Randomness deserves a special note: pass a `seed` (or a random generator) *in* as a
parameter rather than relying on hidden global state. That's why ML functions take a
`random_state=` argument.

---

## 8. Docstrings and type hints

We use the **Google style** docstring throughout the academy:

```python
def compound_interest(principal: float, annual_rate: float, years: int) -> float:
    """Return the value of an investment with annual compounding.

    Args:
        principal: Initial amount, must be positive.
        annual_rate: Rate as a fraction, e.g. 0.12 for 12 %.
        years: Number of whole years.

    Returns:
        The final balance, rounded to 2 decimal places.

    Raises:
        ValueError: If ``principal`` is not positive.

    Example:
        >>> compound_interest(1000, 0.1, 2)
        1210.0
    """
```

- The first line is a one-sentence summary in the imperative mood ("Return…").
- `help(compound_interest)` prints it; your IDE shows it on hover.
- The `>>>` example is **executable**: `python -m doctest file.py -v` runs it.
- Type hints (`float`, `list[str]`, `dict[str, int]`, `int | None`) are checked by
  tools such as `mypy` and `pyright`, not by Python itself.

---

## 9. Recursion (briefly)

A function may call itself. Every recursive function needs a **base case**:

```python
def factorial(n: int) -> int:
    if n <= 1:  # base case
        return 1
    return n * factorial(n - 1)
```

Python limits recursion depth (≈1000 frames), so for long sequences prefer a loop.
Recursion is natural for tree-shaped data: nested JSON from an API, folder trees,
decision trees (Module 14).

---

## 10. Real-world use cases

- **Fintech:** `mobile_money_fee()`, `loan_repayment()` and `convert_currency()` as
  small, tested functions reused across a mobile-money app's services.
- **Agritech:** a registry of crop-specific advisory functions selected by crop name.
- **Health:** a closure-based classifier with a low threshold for malaria screening
  (missing a case is worse than a false alarm).
- **ML pipelines:** `preprocess → featurise → predict` as pure, composable functions.
- **LLM agents:** functions with type hints and docstrings exposed as "tools".

---

## 11. Common mistakes

| Mistake | Fix |
|---------|-----|
| Forgetting `return` (function returns `None`) | return the value; test it |
| `def f(items=[])` | `items=None`, then create the list inside |
| Calling instead of passing: `sorted(xs, key=len())` | pass the function: `key=len` |
| Modifying a global inside a function | pass it in, return the new value |
| Shadowing built-ins: `list = …`, `max = …` | choose descriptive names |
| Giant functions that do five things | one function, one job; compose them |

---

## 12. Exercises

Implement the functions in [`exercises.py`](exercises.py) and test with:

```bash
ACADEMY_TARGET=exercises pytest tests/test_m01_l03_functions.py
```

1. `mobile_money_fee(amount, *, rate=0.01, minimum=50.0, maximum=None)` — keyword-only
   options, optional fee cap.
2. `summary_stats(values)` — return `(minimum, maximum, mean)`; reject empty input.
3. `total(*amounts)` — sum any number of arguments.
4. `format_record(name, **fields)` — `"Amina | age=31 | county=Kisumu"`, fields sorted.
5. `append_reading(value, readings=None)` — avoid the mutable default trap.
6. `make_converter(rate)` — closure returning a converter.
7. `make_counter()` — closure using `nonlocal` that counts its own calls.
8. `apply_pipeline(value, steps)` — run a value through a list of functions.
9. `get_activation(name)` — registry lookup of `relu`, `sigmoid`, `tanh`, `identity`.
10. `compose(*funcs)` — return a function applying `funcs` right-to-left.
11. `normalise(values)` — pure min-max scaling to [0, 1].
12. `loan_monthly_payment(principal, annual_rate, months)` — amortised payment formula.

## 13. Summary

- A function bundles a name, parameters, a docstring and a return value into a
  reusable, testable unit.
- Use defaults for optional settings, keyword-only parameters for clarity, `*args` /
  `**kwargs` for flexible signatures — and never a mutable default.
- Names resolve via LEGB; assignment inside a function creates a local name.
- Functions are objects: registries, higher-order functions, lambdas and closures
  follow naturally.
- Pure functions + docstrings + type hints = code that you, your teammates and AI
  tools can understand and trust.

## Further reading
- Python tutorial — *Defining Functions* (docs.python.org/3/tutorial/controlflow.html)
- PEP 257 — Docstring Conventions; PEP 484 — Type Hints; PEP 570 — Positional-only parameters
- Google Python Style Guide — *Comments and Docstrings*
