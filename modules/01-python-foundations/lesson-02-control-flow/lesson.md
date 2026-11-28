# Lesson 02 — Control Flow: Conditions and Loops

> Module 01 · Python Foundations · Estimated time: 4 hours

## Learning objectives

By the end of this lesson you will be able to:

1. Make decisions with `if`, `elif` and `else`, and write conditions that are easy to
   read and test.
2. Explain **truthiness** — which values Python treats as `False` — and use it safely.
3. Use the conditional expression `a if condition else b`.
4. Repeat work with `for` loops over sequences and `range()`, and with `while` loops
   driven by a condition.
5. Control loops with `break`, `continue` and the loop `else` clause.
6. Recognise the classic **loop patterns** — accumulator, counter, search, filter,
   min/max tracking, and "loop until convergence" — that reappear in every training loop.
7. Use `match` (structural pattern matching) for clear multi-way dispatch.

---

## 1. Why control flow matters for AI engineering

A model training script is a loop (`for epoch in range(n_epochs)`), inside a loop
(`for batch in loader`), with decisions (`if val_loss < best: save_checkpoint()`),
and an exit condition (`if patience_exceeded: break`). An LLM agent is a `while`
loop that keeps calling tools until a task is done. Data cleaning is a loop with
`continue` for bad rows. Master these few constructs and you can read almost any ML
codebase.

![Training loop](diagrams/training_loop_flow.png)

---

## 2. Making decisions: `if` / `elif` / `else`

```python
def loan_decision(credit_score: int, monthly_income: float) -> str:
    if credit_score >= 700 and monthly_income >= 50_000:
        return "approve"
    elif credit_score >= 600:
        return "review"
    else:
        return "decline"
```

- Python checks branches **top to bottom** and runs **only the first** that is true.
- Indentation (4 spaces) defines the block — there are no braces.
- Order matters: put the most specific condition first.

![If/elif/else flow](diagrams/if_elif_flow.png)

### Guard clauses (early return)
Deep nesting is hard to read. Prefer validating inputs first and returning early:

```python
def discount(total: float, is_member: bool) -> float:
    if total <= 0:
        return 0.0  # guard clause
    if not is_member:
        return 0.0
    return total * 0.05
```

### Conditional expression
`status = "adult" if age >= 18 else "minor"` — use it for short, simple choices only.

---

## 3. Truthiness

In a condition, Python calls `bool()` on the value. These are **falsy**:

| Falsy value | Type |
|-------------|------|
| `False` | `bool` |
| `None` | `NoneType` |
| `0`, `0.0` | numbers |
| `""` | empty string |
| `[]`, `()`, `{}`, `set()` | empty containers |

Everything else is **truthy** — including `"0"`, `"False"` and `[0]`.

```python
phone = ""
if not phone:
    print("Phone number is required")
```

⚠️ Pitfall: `if score:` is false when `score == 0`, which may be a valid value. When
zero is meaningful, test explicitly: `if score is not None:`.

---

## 4. `for` loops

A `for` loop iterates over any **iterable** — a list, string, `range`, file, dict…

```python
for city in ["Accra", "Lagos", "Nairobi"]:
    print(city.upper())

for i in range(3):  # 0, 1, 2
    print(i)

for i in range(10, 0, -3):  # 10, 7, 4, 1
    print(i)
```

`range(start, stop, step)` stops **before** `stop`. Two indispensable helpers:

```python
for index, city in enumerate(["Accra", "Lagos"], start=1):
    print(index, city)  # 1 Accra / 2 Lagos

for city, temp in zip(["Accra", "Lagos"], [31, 29]):
    print(f"{city}: {temp} °C")
```

Avoid `for i in range(len(items))` when you only need the items.

---

## 5. `while` loops

Use `while` when you **do not know in advance** how many iterations are needed:

```python
balance, months = 10_000.0, 0
while balance < 20_000:
    balance *= 1.01  # 1 % monthly growth
    months += 1
print(months)  # 70
```

Every `while` loop needs something inside it that eventually makes the condition
false, otherwise it runs forever. A safety cap (`max_iterations`) is good practice —
optimisers and agents always have one.

---

## 6. `break`, `continue` and loop `else`

- `break` exits the loop immediately.
- `continue` skips to the next iteration.
- A loop's `else` block runs **only if the loop finished without `break`** — perfect
  for "search, and report if not found".

```python
transactions = [120, -5, 300, 99_999, 40]
for amount in transactions:
    if amount < 0:
        continue  # skip invalid rows
    if amount > 50_000:
        print("Suspicious:", amount)
        break  # stop at first suspicious one
else:
    print("No suspicious transactions")
```

---

## 7. Classic loop patterns

| Pattern | Skeleton | Example use |
|---------|----------|-------------|
| Accumulator | `total = 0` → `total += x` | total sales, epoch loss |
| Counter | `count = 0` → `if cond: count += 1` | correct predictions |
| Filter | `kept = []` → `if cond: kept.append(x)` | cleaning rows |
| Search | `for x in xs: if match: return x` | first fraudulent transaction |
| Min / max tracker | `best = None` → `if best is None or x < best:` | best validation loss |
| Convergence | `while change > tol and i < max_iter:` | gradient descent, Newton's method |

![Loop patterns](diagrams/loop_patterns.png)

### Worked example — early stopping
Training stops when validation loss has not improved for `patience` epochs:

```python
def early_stopping_epoch(val_losses: list[float], patience: int) -> int:
    best = float("inf")
    epochs_without_improvement = 0
    for epoch, loss in enumerate(val_losses):
        if loss < best:
            best = loss
            epochs_without_improvement = 0
        else:
            epochs_without_improvement += 1
            if epochs_without_improvement >= patience:
                return epoch  # stop here
    return len(val_losses) - 1  # trained to the end
```

This exact logic ships in Keras, PyTorch Lightning and Hugging Face Trainer.

### Worked example — square root by Newton's method (convergence loop)

```python
def newton_sqrt(x: float, tol: float = 1e-10, max_iter: int = 100) -> float:
    guess = x if x > 1 else 1.0
    for _ in range(max_iter):
        better = 0.5 * (guess + x / guess)
        if abs(better - guess) < tol:
            return better
        guess = better
    return guess
```

The same structure — *update, check for convergence, cap the iterations* — is how
gradient descent trains every neural network you will build in Phase 4.

---

## 8. `match` — structural pattern matching (Python 3.10+)

```python
def handle_ussd(choice: str) -> str:
    match choice:
        case "1":
            return "Check balance"
        case "2":
            return "Send money"
        case "3" | "4":
            return "Buy airtime or bundles"
        case _:
            return "Invalid option"
```

`match` shines for menus, command parsers and message routing (e.g. a USSD menu or a
chatbot intent router). For simple numeric ranges, `if/elif` is still clearer.

---

## 9. Real-world use cases

- **Mobile-money fraud rules:** loop over transactions, flag amounts above a
  threshold or bursts of rapid transfers.
- **Tiered pricing:** electricity or water tariffs (e.g. lifeline tariffs for the
  first units consumed) computed band by band.
- **Agritech SMS advisories:** `if rainfall < 20 and stage == "flowering": advise irrigation`.
- **ML training:** epochs, batches, early stopping, learning-rate schedules.
- **Agents:** `while not done and steps < max_steps:` call the model, run a tool.

---

## 10. Common mistakes

| Mistake | Fix |
|---------|-----|
| `if x = 5:` | `==` for comparison |
| `if age > 18 or < 65` | `if 18 < age < 65` |
| Off-by-one with `range(1, n)` | `range(1, n + 1)` includes `n` |
| Infinite `while` loop | update the loop variable; add `max_iter` |
| Modifying a list while iterating over it | build a new list instead |
| `if score:` when `0` is valid | `if score is not None:` |

---

## 11. Exercises

Implement the functions in [`exercises.py`](exercises.py) and test with:

```bash
ACADEMY_TARGET=exercises pytest tests/test_m01_l02_control_flow.py
```

1. `fizzbuzz(n)` — the classic warm-up, returning a list of strings.
2. `grade(score)` — map a 0–100 score to `"A"`–`"F"`; reject out-of-range scores.
3. `electricity_bill(units)` — tiered tariff: first 50 units at 12.0, next 100 at
   20.0, everything above 150 at 30.0.
4. `count_suspicious(amounts, threshold)` — count amounts strictly above `threshold`.
5. `first_suspicious(amounts, threshold)` — return the index of the first, or `-1`.
6. `months_to_target(principal, monthly_rate, target, max_months=1200)` — savings
   growth with a `while` loop.
7. `early_stopping_epoch(val_losses, patience)` — as in the worked example.
8. `newton_sqrt(x)` — convergence loop; raise `ValueError` for negative `x`.
9. `ussd_menu(choice)` — implement with `match`.
10. `is_prime(n)` — loop up to √n.

## 12. Summary

- `if/elif/else` runs the first true branch; prefer guard clauses to deep nesting.
- Know the falsy values, and be careful when `0` is a valid value.
- `for` iterates over iterables; `while` repeats until a condition changes.
- `break`, `continue` and loop `else` express searches and filters cleanly.
- The accumulator, counter, filter, search, tracker and convergence patterns are the
  building blocks of training loops and agents.

## Further reading
- Python tutorial — *More Control Flow Tools* (docs.python.org)
- PEP 636 — Structural Pattern Matching: Tutorial
