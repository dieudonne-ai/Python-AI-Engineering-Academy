"""Lesson 06 — Dictionaries and sets: runnable examples.

Run with:
    python modules/01-python-foundations/lesson-06-dicts-and-sets/examples.py
"""

from __future__ import annotations

import json
import timeit


def section(title: str) -> None:
    """Print a visible section heading."""
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


def creating() -> None:
    section("1. Creating and reading dictionaries")
    customer = {"name": "Amina", "phone": "+254712345678", "balance": 1500}
    from_pairs = dict([("KES", 1.0), ("UGX", 28.6)])
    from_keywords = dict(country="Rwanda", currency="RWF")
    print(customer, from_pairs, from_keywords, sep="\n")
    print("customer['name']:", customer["name"])
    print("customer.get('email'):", customer.get("email"))
    print("customer.get('email', 'n/a'):", customer.get("email", "n/a"))
    try:
        customer["email"]
    except KeyError as error:
        print("KeyError:", error)
    print("'phone' in customer:", "phone" in customer, "| len:", len(customer))


def updating() -> None:
    section("2. Adding, updating and removing entries")
    stock = {"maize": 40, "beans": 12}
    stock["rice"] = 25  # add
    stock["maize"] -= 5  # update
    stock.update({"beans": 20, "millet": 7})  # several at once
    removed = stock.pop("millet")
    print(stock, "| popped millet:", removed)
    print("pop with default:", stock.pop("teff", 0))
    merged = stock | {"sorghum": 3}  # Python 3.9+: new merged dict
    print("merged with |:", merged)


def iterating() -> None:
    section("3. Iterating: keys, values, items (insertion order)")
    prices = {"Kisumu": 3200, "Eldoret": 2900, "Nakuru": 3350}
    for market in prices:
        print("key:", market)
    print("values:", list(prices.values()), "| total:", sum(prices.values()))
    for market, price in prices.items():
        print(f"{market:<8} KES {price:>6,}")
    cheapest = min(prices, key=prices.get)
    print("cheapest market:", cheapest)
    by_price = dict(sorted(prices.items(), key=lambda item: item[1]))
    print("sorted by price:", by_price)


def counting() -> None:
    section("4. Counting and grouping patterns")
    words = ["mvua", "itanyesha", "kesho", "mvua", "kubwa", "kesho", "asubuhi", "mvua"]
    counts: dict[str, int] = {}
    for word in words:
        counts[word] = counts.get(word, 0) + 1
    print("counts:", counts)

    transactions = [("Kisumu", 100), ("Nakuru", 50), ("Kisumu", 300)]
    by_market: dict[str, list[int]] = {}
    for market, amount in transactions:
        by_market.setdefault(market, []).append(amount)
    print("grouped:", by_market)
    print("totals:", {market: sum(amounts) for market, amounts in by_market.items()})


def hashing() -> None:
    section("5. Keys must be hashable")
    print("hash('mvua') is an int:", isinstance(hash("mvua"), int))
    coordinates = {(-1.29, 36.82): "Nairobi", (-1.95, 30.06): "Kigali"}
    print("tuple keys:", coordinates[(-1.95, 30.06)])
    try:
        bad = {["a", "list"]: 1}  # noqa: F841
    except TypeError as error:
        print("TypeError:", error)
    # 1, 1.0 and True are equal and hash alike, so they are ONE key: the first key
    # object is kept and the last value wins. Never mix them as keys on purpose.
    clash = {1: "int", 1.0: "float", True: "bool"}  # noqa: F601 - deliberate demo
    print("1 == 1.0 == True collapse to one key:", clash)


def sets_demo() -> None:
    section("6. Sets: uniqueness and set algebra")
    january = {"A01", "A02", "A03", "A04"}
    february = {"A02", "A04", "A05"}
    print("unique crops:", sorted(set(["maize", "beans", "maize", "rice"])))
    print("active both months (&):", sorted(january & february))
    print("active in either (|):  ", sorted(january | february))
    print("churned (Jan - Feb):   ", sorted(january - february))
    print("new in Feb (Feb - Jan):", sorted(february - january))
    print("in exactly one (^):    ", sorted(january ^ february))
    print("{'A02'} <= january:", {"A02"} <= january)
    empty = set()  # NOT {} — that is an empty dict
    print("type({}):", type({}).__name__, "| type(set()):", type(empty).__name__)
    tags = frozenset({"mobile", "rural"})  # immutable, hashable set
    print("frozenset as a dict key:", {tags: "segment 7"})


def lookup_speed() -> None:
    section("7. Why sets and dicts are fast: O(1) membership")
    n = 100_000
    as_list = list(range(n))
    as_set = set(as_list)
    target = n - 1  # worst case for the list: the last element
    list_time = timeit.timeit(lambda: target in as_list, number=200)
    set_time = timeit.timeit(lambda: target in as_set, number=200)
    print(f"200 lookups in a list of {n:,}: {list_time * 1000:8.2f} ms")
    print(f"200 lookups in a set  of {n:,}: {set_time * 1000:8.2f} ms")
    print(f"the set is roughly {list_time / set_time:,.0f}x faster here")


def vocabulary() -> None:
    section("8. A vocabulary: the dictionary inside every NLP model")
    corpus = ["mvua itanyesha kesho", "mvua kubwa kesho asubuhi", "jua kali leo"]
    tokens = [word for sms in corpus for word in sms.split()]
    counts: dict[str, int] = {}
    for token in tokens:
        counts[token] = counts.get(token, 0) + 1
    vocab = {"<pad>": 0, "<unk>": 1}
    for token, _ in sorted(counts.items(), key=lambda item: (-item[1], item[0])):
        vocab[token] = len(vocab)
    print("vocab:", vocab)
    new_sms = ["mvua", "usiku", "kesho"]  # "usiku" was never seen
    ids = [vocab.get(token, vocab["<unk>"]) for token in new_sms]
    print(f"encode {new_sms} -> {ids}")
    id_to_token = {i: t for t, i in vocab.items()}
    print("decode ->", [id_to_token[i] for i in ids])


def json_demo() -> None:
    section("9. Dictionaries are JSON objects")
    payload = '{"transaction": {"id": "QK7X2", "amount": 1500}, "status": "ok"}'
    data = json.loads(payload)
    print("amount:", data["transaction"]["amount"])
    print("safe nested read:", data.get("customer", {}).get("city", "unknown"))
    print("back to JSON:", json.dumps(data, sort_keys=True))


if __name__ == "__main__":
    creating()
    updating()
    iterating()
    counting()
    hashing()
    sets_demo()
    lookup_speed()
    vocabulary()
    json_demo()
