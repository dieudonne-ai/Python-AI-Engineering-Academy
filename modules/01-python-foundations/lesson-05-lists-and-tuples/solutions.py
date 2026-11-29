"""Lesson 05 — reference solutions.

Try the exercises in ``exercises.py`` before reading these.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any


def moving_average(prices: Sequence[float], window: int) -> list[float]:
    """Return the simple moving average of ``prices`` over ``window`` points.

    The result has ``len(prices) - window + 1`` values (empty if the series is
    shorter than the window). ``window`` must be at least 1.

    >>> moving_average([100, 102, 104, 103, 107], 3)
    [102.0, 103.0, 104.67]
    """
    if window < 1:
        raise ValueError("window must be >= 1")
    if len(prices) < window:
        return []
    # A running sum avoids re-adding the whole window at every step: O(n), not O(n*w).
    total = sum(prices[:window])
    averages = [total / window]
    for i in range(window, len(prices)):
        total += prices[i] - prices[i - window]
        averages.append(total / window)
    return [round(value, 2) for value in averages]


def percent_changes(prices: Sequence[float]) -> list[float]:
    """Return day-over-day percentage changes, rounded to 2 decimals.

    Raise ``ValueError`` if a previous price is zero (the change is undefined).

    >>> percent_changes([200, 210, 189])
    [5.0, -10.0]
    """
    changes = []
    # prices[1:] is one shorter than prices, so zip stops at the last pair on purpose.
    for previous, current in zip(prices, prices[1:], strict=False):
        if previous == 0:
            raise ValueError("cannot compute a percentage change from a price of 0")
        changes.append(round((current - previous) / previous * 100, 2))
    return changes


def price_range(prices: Sequence[float]) -> tuple[float, float, float]:
    """Return ``(lowest, highest, spread)`` for a non-empty price series.

    >>> low, high, spread = price_range([3200, 2950, 3400, 3100])
    >>> (low, high, spread)
    (2950, 3400, 450)
    """
    if not prices:
        raise ValueError("price_range() needs at least one price")
    low, high = min(prices), max(prices)
    return low, high, high - low


def min_max_scale(values: Sequence[float]) -> list[float]:
    """Rescale ``values`` linearly to the range [0, 1], rounded to 4 decimals.

    A constant series (no spread) maps to all zeros instead of dividing by zero.

    >>> min_max_scale([10, 15, 20])
    [0.0, 0.5, 1.0]
    """
    if not values:
        return []
    low, high = min(values), max(values)
    spread = high - low
    if spread == 0:
        return [0.0] * len(values)
    return [round((v - low) / spread, 4) for v in values]


def clip(values: Sequence[float], low: float, high: float) -> list[float]:
    """Limit every value to the closed interval ``[low, high]``.

    >>> clip([-5, 3, 12], 0, 10)
    [0, 3, 10]
    """
    if low > high:
        raise ValueError("low must not exceed high")
    return [min(max(v, low), high) for v in values]


def rotate(items: Sequence[Any], k: int) -> list[Any]:
    """Rotate ``items`` to the right by ``k`` positions (negative ``k`` rotates left).

    >>> rotate(["Mon", "Tue", "Wed", "Thu"], 1)
    ['Thu', 'Mon', 'Tue', 'Wed']
    """
    if not items:
        return []
    k %= len(items)  # handles k > len(items) and negative k
    return list(items[-k:]) + list(items[:-k]) if k else list(items)


def chunk(items: Sequence[Any], size: int) -> list[list[Any]]:
    """Split ``items`` into consecutive batches of ``size`` (the last may be shorter).

    >>> chunk([1, 2, 3, 4, 5], 2)
    [[1, 2], [3, 4], [5]]
    """
    if size < 1:
        raise ValueError("size must be >= 1")
    return [list(items[i : i + size]) for i in range(0, len(items), size)]


def train_test_split(items: Sequence[Any], test_fraction: float) -> tuple[list[Any], list[Any]]:
    """Split ``items`` into ``(train, test)`` *without shuffling*.

    The last ``round(len(items) * test_fraction)`` items form the test set, which is
    the correct way to split time-ordered data (never train on the future).
    ``test_fraction`` must satisfy ``0 <= test_fraction < 1``.

    >>> train_test_split([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 0.2)
    ([1, 2, 3, 4, 5, 6, 7, 8], [9, 10])
    """
    if not 0 <= test_fraction < 1:
        raise ValueError("test_fraction must be in [0, 1)")
    n_test = round(len(items) * test_fraction)
    split = len(items) - n_test
    return list(items[:split]), list(items[split:])


def flatten(nested: Sequence[Sequence[Any]]) -> list[Any]:
    """Flatten one level of nesting.

    >>> flatten([[1, 2], [], [3], [4, 5]])
    [1, 2, 3, 4, 5]
    """
    flat: list[Any] = []
    for inner in nested:
        flat.extend(inner)
    return flat


def unique_in_order(items: Sequence[Any]) -> list[Any]:
    """Remove duplicates while keeping the first occurrence of each item.

    >>> unique_in_order(["maize", "beans", "maize", "rice", "beans"])
    ['maize', 'beans', 'rice']
    """
    seen: list[Any] = []
    for item in items:
        if item not in seen:  # O(n) per check; Lesson 06 makes this O(1) with a set
            seen.append(item)
    return seen


def merge_sorted(a: Sequence[float], b: Sequence[float]) -> list[float]:
    """Merge two already-sorted sequences into one sorted list in O(len(a) + len(b)).

    >>> merge_sorted([1, 4, 9], [2, 3, 10, 11])
    [1, 2, 3, 4, 9, 10, 11]
    """
    merged: list[float] = []
    i = j = 0
    while i < len(a) and j < len(b):
        if a[i] <= b[j]:  # <= keeps the merge stable
            merged.append(a[i])
            i += 1
        else:
            merged.append(b[j])
            j += 1
    merged.extend(a[i:])
    merged.extend(b[j:])
    return merged


def transpose(matrix: Sequence[Sequence[Any]]) -> list[list[Any]]:
    """Swap rows and columns of a rectangular list-of-lists.

    Raise ``ValueError`` if the rows have different lengths.

    >>> transpose([[1, 2, 3], [4, 5, 6]])
    [[1, 4], [2, 5], [3, 6]]
    """
    if not matrix:
        return []
    width = len(matrix[0])
    if any(len(row) != width for row in matrix):
        raise ValueError("all rows must have the same length")
    return [[row[c] for row in matrix] for c in range(width)]


def top_k(records: Sequence[tuple[Any, ...]], k: int, field: int) -> list[tuple[Any, ...]]:
    """Return the ``k`` records with the largest value at position ``field``.

    Ties keep their original order (Python's sort is stable).

    >>> prices = [("Kisumu", "maize", 3200), ("Eldoret", "maize", 2900),
    ...           ("Nakuru", "maize", 3350)]
    >>> top_k(prices, 2, field=2)
    [('Nakuru', 'maize', 3350), ('Kisumu', 'maize', 3200)]
    """
    if k < 0:
        raise ValueError("k must be >= 0")
    return sorted(records, key=lambda record: record[field], reverse=True)[:k]
