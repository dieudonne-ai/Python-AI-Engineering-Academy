# Lesson 05 — Lists and Tuples

> Module 01 · Python Foundations · Estimated time: 5 hours

## Learning objectives

By the end of this lesson you will be able to:

1. Create, index, slice and modify **lists**, and explain the difference between
   methods that **mutate in place** and functions that **return new objects**.
2. Explain **aliasing**: why two names can refer to one list, and when to use a
   shallow copy (`list.copy()`) or a deep copy (`copy.deepcopy`).
3. Use **tuples** as immutable, fixed-size records, and unpack them confidently
   (including starred unpacking and swapping).
4. Sort records with `sorted()`, `list.sort()` and **key functions**, and rely on
   sort **stability** for multi-level ordering.
5. Reason about the **cost** of common list operations (Big-O) and choose the right
   operation for large data.
6. Implement the sequence algorithms behind everyday ML work: sliding windows,
   min-max scaling, mini-batching, chronological train/test splits and merging.

---

## 1. Why sequences matter for AI engineering

Almost every dataset starts life as a **sequence**: daily maize prices in a market,
hourly electricity demand on a mini-grid, a farmer's SMS split into words, the pixel
rows of a leaf photo. Before NumPy and pandas (Modules 05–06), you need to understand
the plain Python containers they are built to replace — and you will keep using
lists and tuples for configuration, batches, records and results for your whole
career.

Python has two core general-purpose sequence types:

| | `list` | `tuple` |
|---|---|---|
| Syntax | `[3200, 2950, 3400]` | `("Kisumu", "maize", 3200)` |
| Mutable? | yes — grow, shrink, replace items | no — fixed once created |
| Typical role | a *collection* of similar items of any length | a *record* of a fixed number of fields |
| Hashable (usable as a dict key)? | no | yes, if its items are hashable |

A useful rule of thumb: **lists are columns, tuples are rows**. A list holds many
prices; a tuple holds one observation (market, crop, price).

---

## 2. Creating lists and tuples

```python
prices = [3200, 2950, 3400, 3100]  # maize, KES per 90 kg bag
empty = []  # an empty list
digits = list(range(5))  # [0, 1, 2, 3, 4]
letters = list("ŋaa")  # ['ŋ', 'a', 'a'] — one element per character
mixed = [1, "two", 3.0, None]  # allowed, but usually a design smell

point = (-1.2921, 36.8219)  # Nairobi: (latitude, longitude)
single = (42,)  # the COMMA makes a tuple; (42) is just the int 42
packed = 1, 2, 3  # parentheses are optional: this is a tuple too
```

Lists may hold any objects, including other lists — a list of lists is the simplest
way to represent a table or a matrix.

---

## 3. Indexing and slicing (the same rules as strings)

Lists and tuples share the indexing and slicing rules you learned for strings in
Lesson 04: indices start at `0`, negative indices count from the end, and a slice
`seq[start:stop:step]` includes `start` and excludes `stop`.

```python
week = [102, 104, 103, 107, 110, 108, 111]
week[0], week[-1]  # (102, 111)
week[:3]  # [102, 104, 103] — the first three days
week[-3:]  # [110, 108, 111] — the last three days
week[::2]  # [102, 103, 110, 111] — every other day
week[::-1]  # reversed copy
```

Because lists are **mutable**, you can also assign to an index or a slice:

```python
week[0] = 101  # replace one item
week[1:3] = [0, 0]  # replace a slice (it may even change the length)
del week[1:3]  # delete a slice
```

A slice always returns a **new** list, so `week[:]` is a quick way to copy a list.

![Sliding window over a price series](diagrams/sliding_window.png)

The diagram above shows the single most useful slicing pattern in time-series work:
a **sliding window**. `prices[i : i + w]` is the window that starts at day `i`.
Averaging each window gives a *simple moving average* (SMA), which smooths noisy
market prices so that traders and models can see the trend.

---

## 4. List methods: mutation versus new objects

| Operation | Effect | Returns |
|-----------|--------|---------|
| `xs.append(x)` | add `x` at the end | `None` |
| `xs.extend(ys)` | add every item of `ys` | `None` |
| `xs.insert(i, x)` | insert before index `i` | `None` |
| `xs.pop()` / `xs.pop(i)` | remove and return the last / i-th item | the item |
| `xs.remove(x)` | remove the first `x` (`ValueError` if absent) | `None` |
| `xs.sort()` / `xs.reverse()` | reorder in place | `None` |
| `xs.index(x)` / `xs.count(x)` | search | `int` |
| `sorted(xs)` / `reversed(xs)` | — (original untouched) | new list / iterator |
| `xs + ys`, `xs * 3` | — | new list |

The most common beginner bug in this lesson is `basket = basket.sort()`: `sort()`
changes the list **and returns `None`**, so `basket` becomes `None`. Python follows a
consistent convention — *methods that mutate return `None`* — precisely so that you
notice which operations change data in place.

Note the difference between `append` and `extend`:

```python
basket = ["maize"]
basket.append(["beans", "rice"])  # ['maize', ['beans', 'rice']] — one nested item
basket = ["maize"]
basket.extend(["beans", "rice"])  # ['maize', 'beans', 'rice'] — two new items
```

---

## 5. Aliasing and copying

Recall from Lesson 01 that assignment **binds a name to an object**; it never copies.
With immutable objects (ints, strings, tuples) this is invisible. With lists it is
not:

```python
a = [1, 2, 3]
b = a  # b and a are two names for ONE list
b.append(4)
a  # [1, 2, 3, 4]  — a "changed" too
a is b  # True
```

![Aliasing, shallow and deep copies](diagrams/list_aliasing.png)

- A **shallow copy** (`a.copy()`, `a[:]`, `list(a)`) creates a new outer list whose
  slots point at the **same** inner objects.
- A **deep copy** (`copy.deepcopy(a)`) recursively copies the inner objects too.

For a flat list of numbers or strings a shallow copy is enough. For a list of lists
(a matrix, a batch of records) you need a deep copy if you intend to change the
inner lists.

The classic trap is building a grid with `*`:

```python
grid = [[0] * 3] * 2  # two references to ONE inner list!
grid[0][0] = 1
grid  # [[1, 0, 0], [1, 0, 0]]  — both rows changed
grid = [[0] * 3 for _ in range(2)]  # correct: a new inner list per row
```

**Engineering rule:** functions should not mutate their arguments unless that is
their documented purpose. Every exercise in this lesson returns a new list, and the
tests check that your inputs are left untouched. Unexpected mutation is one of the
hardest bugs to find in data pipelines, because the damage appears far away from the
line that caused it.

---

## 6. Tuples: records, unpacking and immutability

A tuple is the natural type for a **record** whose fields have fixed meanings:

```python
record = ("Kisumu", "maize", 3200)
market, crop, price = record  # unpacking: one name per field
first, *rest = [5, 4, 3, 2]  # first = 5, rest = [4, 3, 2]
*history, today = [101, 99, 104]  # today = 104
x, y = y, x  # swap without a temporary variable
low, high, spread = price_range(prices)  # functions return several values as a tuple
```

Why have an immutable list at all?

1. **Safety** — a record passed around a program cannot be changed by accident.
2. **Hashability** — tuples can be dictionary keys and set members (Lesson 06), e.g.
   `{(-1.29, 36.82): "Nairobi"}`. Lists cannot.
3. **Intent** — a tuple tells the reader "this has exactly these fields".

Immutability is shallow: `([1, 2], 3)` cannot have its slots reassigned, but the list
inside it can still be appended to. Later (Module 02) you will meet
`collections.namedtuple` and `dataclasses`, which give record fields names.

---

## 7. Sorting with key functions

`sorted(iterable, key=..., reverse=...)` returns a new sorted list; `list.sort()` sorts
in place. The `key` function is called once per item and items are ordered by its
result:

```python
prices = [("Kisumu", 3200), ("Eldoret", 2900), ("Nakuru", 3350), ("Kitale", 3200)]
sorted(prices, key=lambda r: r[1])  # cheapest first
sorted(prices, key=lambda r: (-r[1], r[0]))  # dearest first, ties by name
min(prices, key=lambda r: r[1])  # ('Eldoret', 2900)
sorted(["teff", "Maize", "beans"], key=str.lower)  # case-insensitive
```

Python's sort (Timsort) is **stable**: items that compare equal keep their original
relative order. Stability lets you sort by several criteria in passes, and it means
that `top_k(records, k, field)` returns tied records in a predictable order — which
matters when results must be reproducible, for example in a leaderboard or an audit.

Tuples themselves compare **lexicographically** (first field, then second, …), which
is why the key `(-price, name)` works.

---

## 8. A first look at list comprehensions

A list comprehension builds a new list from an iterable in one readable expression:

```python
kes = [3200, 2950, 3400]
usd = [round(p / 129.5, 2) for p in kes]  # transform every item
expensive = [p for p in kes if p > 3000]  # filter
windows = [kes[i : i + 2] for i in range(len(kes) - 1)]  # slices
```

Combine them with `enumerate()` (index + item) and `zip()` (parallel iteration):

```python
for day, price in enumerate(kes, start=1):
    ...
for market, price in zip(["Kisumu", "Nakuru"], [3200, 3350], strict=True):
    ...
```

Module 02 covers comprehensions in depth (nested, dict/set comprehensions,
generator expressions).

---

## 9. Performance: what does each operation cost?

Lists are **dynamic arrays**: a contiguous block of references with some spare
capacity at the end.

| Operation | Average cost | Why |
|-----------|--------------|-----|
| `xs[i]`, `xs[i] = v`, `len(xs)` | O(1) | direct address arithmetic |
| `xs.append(v)`, `xs.pop()` | O(1) amortised | spare capacity at the end |
| `xs.insert(0, v)`, `xs.pop(0)` | O(n) | every element shifts by one |
| `v in xs`, `xs.index(v)`, `xs.remove(v)` | O(n) | linear scan |
| `xs[a:b]` | O(b − a) | copies the slice |
| `sorted(xs)` | O(n log n) | Timsort |

Run `examples.py`: 10,000 `insert(0, …)` calls take dozens of times longer than
10,000 `append` calls. For queues use `collections.deque`; for fast membership tests
use a `set` (Lesson 06); for numeric arrays use NumPy (Module 05).

The `moving_average` solution shows a general optimisation trick: instead of summing
each window from scratch (O(n·w)), keep a **running sum** and, at each step, add the
item entering the window and subtract the one leaving it (O(n)).

---

## 10. From sequences to machine-learning data

![Mini-batches and a chronological train/test split](diagrams/batches_and_split.png)

Three list patterns appear in every training pipeline:

- **Feature scaling.** Many models train better when inputs share a range.
  *Min-max scaling* maps each value to `(v - min) / (max - min)` in `[0, 1]`. A
  constant column has no spread; dividing by zero must be handled explicitly.
- **Mini-batching.** Neural networks are trained on small batches (e.g. 32 examples)
  rather than one example or the whole dataset. `chunk(items, size)` is exactly the
  slicing loop that data loaders run internally.
- **Chronological train/test split.** For time-ordered data (prices, sales, sensor
  readings) the test set must be the **most recent** slice. Randomly shuffling before
  splitting lets the model "see the future" and produces optimistic, useless
  evaluation results — a mistake known as *data leakage*.

`round()` uses *banker's rounding* (`round(2.5) == 2`), so `train_test_split` of 5
items with `test_fraction=0.5` gives a test set of 2, not 3. Always test your split
sizes on small, odd-sized inputs.

---

## 11. Real-world use cases

- **Agricultural market information systems** (e.g. price SMS services for farmers):
  store daily prices per market as lists, compute moving averages and percentage
  changes, and alert farmers when a price moves sharply.
- **Mobile-money analytics:** keep a customer's recent transaction amounts in a list
  and clip extreme values before feeding them to a fraud model.
- **Energy mini-grids:** split hourly demand into a training period and the most
  recent week for forecasting evaluation.
- **Logistics:** merge two already-sorted delivery schedules into one timetable in
  linear time.
- **Leaderboards and reports:** the top-k markets by price, with ties resolved in a
  stable, reproducible order.

---

## 12. Common mistakes

| Mistake | Fix |
|---------|-----|
| `xs = xs.sort()` (now `xs` is `None`) | `xs.sort()` or `xs = sorted(xs)` |
| `b = a` and expecting a copy | `b = a.copy()` (or `copy.deepcopy(a)` for nested data) |
| `[[0] * n] * m` for a grid | `[[0] * n for _ in range(m)]` |
| `append` a list when you meant to add its items | `extend` |
| `(42)` for a one-element tuple | `(42,)` |
| Removing items from a list while looping over it | loop over a copy, or build a new list |
| Using `def f(xs=[])` as a default | `def f(xs=None)` (see Lesson 03) |
| Shuffling time series before a train/test split | split chronologically |
| `v in big_list` inside a loop over another big list | convert to a `set` first (Lesson 06) |

---

## 13. Exercises

Implement the functions in [`exercises.py`](exercises.py) and test with:

```bash
ACADEMY_TARGET=exercises pytest tests/test_m01_l05_lists_and_tuples.py
```

1. `moving_average(prices, window)` — simple moving average (try the running-sum
   trick).
2. `percent_changes(prices)` — day-over-day change in percent; reject a zero price.
3. `price_range(prices)` — return `(lowest, highest, spread)` as a tuple.
4. `min_max_scale(values)` — rescale to `[0, 1]`; constant input maps to zeros.
5. `clip(values, low, high)` — limit values to an interval.
6. `rotate(items, k)` — rotate right by `k` (negative rotates left; `k` may exceed
   the length).
7. `chunk(items, size)` — split into mini-batches.
8. `train_test_split(items, test_fraction)` — chronological split, no shuffling.
9. `flatten(nested)` — flatten one level.
10. `unique_in_order(items)` — remove duplicates, keep first occurrences.
11. `merge_sorted(a, b)` — merge two sorted sequences in linear time (two pointers).
12. `transpose(matrix)` — swap rows and columns; reject ragged input.
13. `top_k(records, k, field)` — the `k` largest records by one field, stable on ties.

**Challenge (not tested):** rewrite `unique_in_order` so it runs in O(n) for hashable
items. You will need an idea from Lesson 06.

## 14. Summary

- Lists are mutable, ordered collections; tuples are immutable, fixed-size records.
- Mutating methods return `None`; `sorted()`, slices and `+` return new lists.
- Assignment creates aliases, not copies; use shallow or deep copies deliberately,
  and do not mutate function arguments.
- Unpacking, key functions and stable sorting make record processing concise and
  predictable.
- Know your costs: append is cheap, insert at the front and membership tests are
  linear.
- Sliding windows, scaling, batching and chronological splits are list algorithms
  you will meet again in NumPy, pandas and PyTorch.

## Further reading
- Python docs — *Sequence Types — list, tuple, range* and the *Sorting HOW TO*
- Python docs — *copy — Shallow and deep copy operations*
- Python wiki — *TimeComplexity* (cost of operations on built-in types)
