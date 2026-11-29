"""Lesson 05 — exercises.

Replace each ``raise NotImplementedError`` with your implementation, then run:

    ACADEMY_TARGET=exercises pytest tests/test_m01_l05_lists_and_tuples.py

Rules of the game: use only built-ins, slicing and list methods — no imports
beyond the type hints below. Return *new* lists; never modify the arguments.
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
    raise NotImplementedError


def percent_changes(prices: Sequence[float]) -> list[float]:
    """Return day-over-day percentage changes, rounded to 2 decimals.

    Raise ``ValueError`` if a previous price is zero (the change is undefined).

    >>> percent_changes([200, 210, 189])
    [5.0, -10.0]
    """
    raise NotImplementedError


def price_range(prices: Sequence[float]) -> tuple[float, float, float]:
    """Return ``(lowest, highest, spread)`` for a non-empty price series.

    >>> low, high, spread = price_range([3200, 2950, 3400, 3100])
    >>> (low, high, spread)
    (2950, 3400, 450)
    """
    raise NotImplementedError


def min_max_scale(values: Sequence[float]) -> list[float]:
    """Rescale ``values`` linearly to the range [0, 1], rounded to 4 decimals.

    A constant series (no spread) maps to all zeros instead of dividing by zero.

    >>> min_max_scale([10, 15, 20])
    [0.0, 0.5, 1.0]
    """
    raise NotImplementedError


def clip(values: Sequence[float], low: float, high: float) -> list[float]:
    """Limit every value to the closed interval ``[low, high]``.

    >>> clip([-5, 3, 12], 0, 10)
    [0, 3, 10]
    """
    raise NotImplementedError


def rotate(items: Sequence[Any], k: int) -> list[Any]:
    """Rotate ``items`` to the right by ``k`` positions (negative ``k`` rotates left).

    >>> rotate(["Mon", "Tue", "Wed", "Thu"], 1)
    ['Thu', 'Mon', 'Tue', 'Wed']
    """
    raise NotImplementedError


def chunk(items: Sequence[Any], size: int) -> list[list[Any]]:
    """Split ``items`` into consecutive batches of ``size`` (the last may be shorter).

    >>> chunk([1, 2, 3, 4, 5], 2)
    [[1, 2], [3, 4], [5]]
    """
    raise NotImplementedError


def train_test_split(items: Sequence[Any], test_fraction: float) -> tuple[list[Any], list[Any]]:
    """Split ``items`` into ``(train, test)`` *without shuffling*.

    The last ``round(len(items) * test_fraction)`` items form the test set, which is
    the correct way to split time-ordered data (never train on the future).
    ``test_fraction`` must satisfy ``0 <= test_fraction < 1``.

    >>> train_test_split([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 0.2)
    ([1, 2, 3, 4, 5, 6, 7, 8], [9, 10])
    """
    raise NotImplementedError


def flatten(nested: Sequence[Sequence[Any]]) -> list[Any]:
    """Flatten one level of nesting.

    >>> flatten([[1, 2], [], [3], [4, 5]])
    [1, 2, 3, 4, 5]
    """
    raise NotImplementedError


def unique_in_order(items: Sequence[Any]) -> list[Any]:
    """Remove duplicates while keeping the first occurrence of each item.

    >>> unique_in_order(["maize", "beans", "maize", "rice", "beans"])
    ['maize', 'beans', 'rice']
    """
    raise NotImplementedError


def merge_sorted(a: Sequence[float], b: Sequence[float]) -> list[float]:
    """Merge two already-sorted sequences into one sorted list in O(len(a) + len(b)).

    >>> merge_sorted([1, 4, 9], [2, 3, 10, 11])
    [1, 2, 3, 4, 9, 10, 11]
    """
    raise NotImplementedError


def transpose(matrix: Sequence[Sequence[Any]]) -> list[list[Any]]:
    """Swap rows and columns of a rectangular list-of-lists.

    Raise ``ValueError`` if the rows have different lengths.

    >>> transpose([[1, 2, 3], [4, 5, 6]])
    [[1, 4], [2, 5], [3, 6]]
    """
    raise NotImplementedError


def top_k(records: Sequence[tuple[Any, ...]], k: int, field: int) -> list[tuple[Any, ...]]:
    """Return the ``k`` records with the largest value at position ``field``.

    Ties keep their original order (Python's sort is stable).

    >>> prices = [("Kisumu", "maize", 3200), ("Eldoret", "maize", 2900),
    ...           ("Nakuru", "maize", 3350)]
    >>> top_k(prices, 2, field=2)
    [('Nakuru', 'maize', 3350), ('Kisumu', 'maize', 3200)]
    """
    raise NotImplementedError
