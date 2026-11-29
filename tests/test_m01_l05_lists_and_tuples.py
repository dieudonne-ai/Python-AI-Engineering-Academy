"""Tests for Module 01, Lesson 05 — lists and tuples."""

from __future__ import annotations

import doctest

import pytest

LESSON = "01-python-foundations/lesson-05-lists-and-tuples"


@pytest.fixture
def m(lesson_loader):
    return lesson_loader(LESSON)


# --------------------------------------------------------------------- series maths
@pytest.mark.parametrize(
    ("prices", "window", "expected"),
    [
        ([100, 102, 104, 103, 107], 3, [102.0, 103.0, 104.67]),
        ([1, 2, 3, 4], 1, [1.0, 2.0, 3.0, 4.0]),
        ([1, 2, 3, 4], 4, [2.5]),
        ([1, 2], 3, []),  # series shorter than the window
        ([], 2, []),
    ],
)
def test_moving_average(m, prices, window, expected):
    assert m.moving_average(prices, window) == expected


def test_moving_average_rejects_bad_window(m):
    with pytest.raises(ValueError):
        m.moving_average([1, 2, 3], 0)


def test_moving_average_does_not_mutate_input(m):
    prices = [5, 6, 7]
    m.moving_average(prices, 2)
    assert prices == [5, 6, 7]


def test_moving_average_accepts_tuples(m):
    assert m.moving_average((2, 4, 6), 2) == [3.0, 5.0]


def test_percent_changes(m):
    assert m.percent_changes([200, 210, 189]) == [5.0, -10.0]
    assert m.percent_changes([50]) == []
    assert m.percent_changes([]) == []
    assert m.percent_changes([3, 4]) == [33.33]
    with pytest.raises(ValueError):
        m.percent_changes([10, 0, 5])


def test_price_range_returns_a_tuple(m):
    result = m.price_range([3200, 2950, 3400, 3100])
    assert isinstance(result, tuple)
    assert result == (2950, 3400, 450)
    assert m.price_range([7]) == (7, 7, 0)
    with pytest.raises(ValueError):
        m.price_range([])


def test_min_max_scale(m):
    assert m.min_max_scale([10, 15, 20]) == [0.0, 0.5, 1.0]
    assert m.min_max_scale([4, 4, 4]) == [0.0, 0.0, 0.0]
    assert m.min_max_scale([]) == []
    assert m.min_max_scale([0, 1, 3]) == [0.0, 0.3333, 1.0]


def test_clip(m):
    assert m.clip([-5, 3, 12], 0, 10) == [0, 3, 10]
    assert m.clip([], 0, 1) == []
    assert m.clip([0.5], 0.5, 0.5) == [0.5]
    with pytest.raises(ValueError):
        m.clip([1], 5, 0)


# ---------------------------------------------------------------- reshaping lists
@pytest.mark.parametrize(
    ("k", "expected"),
    [
        (0, ["Mon", "Tue", "Wed", "Thu"]),
        (1, ["Thu", "Mon", "Tue", "Wed"]),
        (-1, ["Tue", "Wed", "Thu", "Mon"]),
        (4, ["Mon", "Tue", "Wed", "Thu"]),
        (6, ["Wed", "Thu", "Mon", "Tue"]),
    ],
)
def test_rotate(m, k, expected):
    days = ["Mon", "Tue", "Wed", "Thu"]
    assert m.rotate(days, k) == expected
    assert days == ["Mon", "Tue", "Wed", "Thu"]  # input untouched


def test_rotate_empty_and_returns_new_list(m):
    assert m.rotate([], 3) == []
    items = [1, 2]
    assert m.rotate(items, 0) is not items


def test_chunk(m):
    assert m.chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]
    assert m.chunk([1, 2, 3, 4], 2) == [[1, 2], [3, 4]]
    assert m.chunk([], 3) == []
    assert m.chunk((1, 2, 3), 5) == [[1, 2, 3]]
    with pytest.raises(ValueError):
        m.chunk([1], 0)


def test_chunk_batches_are_lists(m):
    assert all(isinstance(batch, list) for batch in m.chunk("abcde", 2))


@pytest.mark.parametrize(
    ("n", "fraction", "n_train", "n_test"),
    [(10, 0.2, 8, 2), (10, 0.0, 10, 0), (5, 0.5, 3, 2), (3, 0.25, 2, 1), (0, 0.3, 0, 0)],
)
def test_train_test_split_sizes(m, n, fraction, n_train, n_test):
    items = list(range(n))
    train, test = m.train_test_split(items, fraction)
    assert (len(train), len(test)) == (n_train, n_test)
    assert train + test == items  # order is preserved and nothing is lost


def test_train_test_split_rejects_bad_fraction(m):
    for fraction in (-0.1, 1.0, 1.5):
        with pytest.raises(ValueError):
            m.train_test_split([1, 2, 3], fraction)


def test_flatten(m):
    assert m.flatten([[1, 2], [], [3], [4, 5]]) == [1, 2, 3, 4, 5]
    assert m.flatten([]) == []
    assert m.flatten([[[1]], [2]]) == [[1], 2]  # only one level


def test_unique_in_order(m):
    assert m.unique_in_order(["maize", "beans", "maize", "rice", "beans"]) == [
        "maize",
        "beans",
        "rice",
    ]
    assert m.unique_in_order([]) == []
    assert m.unique_in_order([[1], [1], [2]]) == [[1], [2]]  # works for unhashable items


# ------------------------------------------------------------------- algorithms
@pytest.mark.parametrize(
    ("a", "b"),
    [
        ([1, 4, 9], [2, 3, 10, 11]),
        ([], [1, 2]),
        ([1, 2], []),
        ([], []),
        ([1, 1, 2], [1, 3]),
    ],
)
def test_merge_sorted(m, a, b):
    assert m.merge_sorted(a, b) == sorted(a + b)


def test_transpose(m):
    assert m.transpose([[1, 2, 3], [4, 5, 6]]) == [[1, 4], [2, 5], [3, 6]]
    assert m.transpose([[1]]) == [[1]]
    assert m.transpose([]) == []
    matrix = [[1, 2], [3, 4]]
    assert m.transpose(m.transpose(matrix)) == matrix
    with pytest.raises(ValueError):
        m.transpose([[1, 2], [3]])


PRICES = [
    ("Kisumu", "maize", 3200),
    ("Eldoret", "maize", 2900),
    ("Nakuru", "maize", 3350),
    ("Kitale", "maize", 3200),
]


def test_top_k(m):
    assert m.top_k(PRICES, 2, field=2) == [("Nakuru", "maize", 3350), ("Kisumu", "maize", 3200)]
    # ties keep original order: Kisumu came before Kitale
    assert [r[0] for r in m.top_k(PRICES, 3, field=2)] == ["Nakuru", "Kisumu", "Kitale"]
    assert m.top_k(PRICES, 0, field=2) == []
    assert len(m.top_k(PRICES, 10, field=2)) == 4
    with pytest.raises(ValueError):
        m.top_k(PRICES, -1, field=2)


def test_top_k_does_not_reorder_input(m):
    records = list(PRICES)
    m.top_k(records, 2, field=2)
    assert records == PRICES


def test_docstring_examples_pass(m):
    result = doctest.testmod(m, verbose=False)
    assert result.attempted > 0
    assert result.failed == 0
