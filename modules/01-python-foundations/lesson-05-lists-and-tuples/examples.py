"""Lesson 05 — Lists and tuples: runnable examples.

Run with:
    python modules/01-python-foundations/lesson-05-lists-and-tuples/examples.py
"""

from __future__ import annotations

import copy
import timeit


def section(title: str) -> None:
    """Print a visible section heading."""
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


def creating() -> None:
    section("1. Creating lists and tuples")
    prices = [3200, 2950, 3400, 3100]  # maize, KES per 90 kg bag, four markets
    empty: list[int] = []
    from_range = list(range(5))
    from_text = list("ŋaa")  # one element per character
    point = (-1.2921, 36.8219)  # Nairobi (lat, lon): a fixed-size record
    single = (42,)  # the comma makes the tuple, not the parentheses
    not_a_tuple = 42
    print(prices, empty, from_range, from_text)
    print(point, single, type(single).__name__, type(not_a_tuple).__name__)


def indexing_and_slicing() -> None:
    section("2. Indexing, slicing and slice assignment")
    week = [102, 104, 103, 107, 110, 108, 111]
    print("first, last:", week[0], week[-1])
    print("first three:", week[:3], "| last three:", week[-3:], "| every other:", week[::2])
    print("reversed copy:", week[::-1])
    week[1:3] = [0, 0]  # lists are mutable: slices can be replaced
    print("after slice assignment:", week)
    del week[1:3]
    print("after del week[1:3]:", week)


def methods() -> None:
    section("3. List methods: mutate in place, return None")
    basket = ["maize", "beans"]
    basket.append("rice")
    basket.extend(["sorghum", "millet"])
    basket.insert(0, "cassava")
    print(basket)
    print("pop() ->", basket.pop(), "| remove('beans')")
    basket.remove("beans")
    print(basket, "| index('rice') =", basket.index("rice"), "| count:", basket.count("maize"))
    result = basket.sort()
    print("basket.sort() returns", result, "-> basket is now", basket)
    print("sorted() returns a new list:", sorted(["teff", "Maize", "beans"], key=str.lower))


def aliasing() -> None:
    section("4. Aliasing, shallow copies and deep copies")
    a = [1, 2, 3]
    b = a  # same list, two names
    b.append(4)
    print("a after b.append(4):", a, "| a is b:", a is b)

    grid = [[0, 0], [0, 0]]
    shallow = grid.copy()  # or grid[:] or list(grid)
    deep = copy.deepcopy(grid)
    grid[0][0] = 99
    print("original:", grid, "| shallow:", shallow, "| deep:", deep)

    wrong = [[0] * 3] * 2  # two references to ONE inner list
    wrong[0][0] = 1
    right = [[0] * 3 for _ in range(2)]
    right[0][0] = 1
    print("[[0]*3]*2 after edit:", wrong, "| comprehension:", right)


def tuples() -> None:
    section("5. Tuples: immutable records and unpacking")
    record = ("Kisumu", "maize", 3200)
    market, crop, price = record
    print(f"{market} sells {crop} at KES {price}")
    first, *rest = [5, 4, 3, 2]
    print("first:", first, "rest:", rest)
    x, y = 1, 2
    x, y = y, x  # swap via tuple packing/unpacking
    print("swapped:", x, y)
    try:
        record[2] = 3300  # type: ignore[index]
    except TypeError as error:
        print("TypeError:", error)
    locations = {(-1.29, 36.82): "Nairobi"}  # tuples are hashable: usable as dict keys
    print("tuple as dict key:", locations)


def sorting() -> None:
    section("6. Sorting records with key functions")
    prices = [("Kisumu", 3200), ("Eldoret", 2900), ("Nakuru", 3350), ("Kitale", 3200)]
    print("by price:", sorted(prices, key=lambda r: r[1]))
    print("by price desc, then name:", sorted(prices, key=lambda r: (-r[1], r[0])))
    print("cheapest market:", min(prices, key=lambda r: r[1])[0])


def comprehensions() -> None:
    section("7. A first look at list comprehensions")
    kes = [3200, 2950, 3400]
    usd = [round(p / 129.5, 2) for p in kes]
    expensive = [p for p in kes if p > 3000]
    print("USD:", usd, "| above 3000 KES:", expensive)
    print("pairs with enumerate:", list(enumerate(["Mon", "Tue"], start=1)))
    print("zip two lists:", list(zip(["Kisumu", "Nakuru"], [3200, 3350], strict=True)))


def moving_average_demo() -> None:
    section("8. A sliding window over a price series")
    prices = [100, 102, 104, 103, 107, 111, 109]
    window = 3
    averages = [
        round(sum(prices[i : i + window]) / window, 2) for i in range(len(prices) - window + 1)
    ]
    print("prices:   ", prices)
    print("3-day SMA:", averages)


def performance() -> None:
    section("9. Cost of operations: append vs insert(0)")
    n = 10_000
    append_time = timeit.timeit("xs.append(1)", setup="xs = []", number=n)
    insert_time = timeit.timeit("xs.insert(0, 1)", setup="xs = []", number=n)
    print(f"{n} appends:      {append_time * 1000:6.2f} ms  (amortised O(1))")
    print(f"{n} insert(0, x): {insert_time * 1000:6.2f} ms  (O(n): shifts every element)")
    print("membership in a list is O(n); Lesson 06 shows O(1) lookups with sets.")


if __name__ == "__main__":
    creating()
    indexing_and_slicing()
    methods()
    aliasing()
    tuples()
    sorting()
    comprehensions()
    moving_average_demo()
    performance()
