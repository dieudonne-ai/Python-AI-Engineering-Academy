"""Lesson 06 — reference solutions.

Try the exercises in ``exercises.py`` before reading these.
"""

from __future__ import annotations

from collections.abc import Hashable, Iterable, Mapping, Sequence
from typing import Any

PAD = "<pad>"
UNK = "<unk>"


def word_counts(tokens: Iterable[str]) -> dict[str, int]:
    """Count how often each token occurs (without ``collections.Counter``).

    >>> word_counts(["mvua", "jua", "mvua"])
    {'mvua': 2, 'jua': 1}
    """
    counts: dict[str, int] = {}
    for token in tokens:
        counts[token] = counts.get(token, 0) + 1
    return counts


def build_vocabulary(
    tokens: Iterable[str], min_count: int = 1, specials: Sequence[str] = (PAD, UNK)
) -> dict[str, int]:
    """Map each token to an integer id, the way NLP models expect.

    Special tokens come first (ids ``0, 1, ...``) in the given order. Then every token
    seen at least ``min_count`` times, most frequent first, ties broken
    alphabetically. A token that is also a special is not added twice.

    >>> build_vocabulary(["mvua", "jua", "mvua", "kesho"])
    {'<pad>': 0, '<unk>': 1, 'mvua': 2, 'jua': 3, 'kesho': 4}
    """
    vocab: dict[str, int] = {}
    for special in specials:
        vocab.setdefault(special, len(vocab))
    counts = word_counts(tokens)
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    for token, count in ranked:
        if count >= min_count and token not in vocab:
            vocab[token] = len(vocab)
    return vocab


def encode(tokens: Iterable[str], vocab: Mapping[str, int], unk: str = UNK) -> list[int]:
    """Convert tokens to ids; unknown tokens map to the id of ``unk``.

    Raise ``KeyError`` if ``unk`` itself is missing from the vocabulary.

    >>> encode(["mvua", "leo"], {"<pad>": 0, "<unk>": 1, "mvua": 2})
    [2, 1]
    """
    unk_id = vocab[unk]  # fail fast with KeyError if the vocabulary has no <unk>
    return [vocab.get(token, unk_id) for token in tokens]


def decode(ids: Iterable[int], vocab: Mapping[str, int]) -> list[str]:
    """Convert ids back to tokens by inverting ``vocab``.

    Raise ``KeyError`` for an id that is not in the vocabulary.

    >>> decode([2, 1], {"<pad>": 0, "<unk>": 1, "mvua": 2})
    ['mvua', '<unk>']
    """
    id_to_token = {index: token for token, index in vocab.items()}
    return [id_to_token[index] for index in ids]


def bag_of_words(tokens: Iterable[str], vocab: Mapping[str, int], unk: str = UNK) -> list[int]:
    """Return a count vector of length ``len(vocab)``; position ``i`` counts token id ``i``.

    Unknown tokens are counted at the id of ``unk``. ``vocab`` ids must be
    ``0 .. len(vocab) - 1``.

    >>> bag_of_words(["mvua", "mvua", "leo"], {"<pad>": 0, "<unk>": 1, "mvua": 2})
    [0, 1, 2]
    """
    vector = [0] * len(vocab)
    for index in encode(tokens, vocab, unk):
        vector[index] += 1
    return vector


def group_by(records: Iterable[Mapping[str, Any]], key: str) -> dict[Any, list[Mapping[str, Any]]]:
    """Group records (dicts) by the value of ``key``, keeping their original order.

    >>> rows = [{"market": "Kisumu", "price": 3200}, {"market": "Nakuru", "price": 3350},
    ...         {"market": "Kisumu", "price": 3150}]
    >>> {market: len(rows) for market, rows in group_by(rows, "market").items()}
    {'Kisumu': 2, 'Nakuru': 1}
    """
    groups: dict[Any, list[Mapping[str, Any]]] = {}
    for record in records:
        groups.setdefault(record[key], []).append(record)
    return groups


def aggregate_sales(transactions: Iterable[tuple[str, float]]) -> dict[str, dict[str, float]]:
    """Summarise ``(market, amount)`` pairs into count, total and average per market.

    Totals and averages are rounded to 2 decimals.

    >>> summary = aggregate_sales([("Kisumu", 100), ("Nakuru", 50), ("Kisumu", 300)])
    >>> summary["Kisumu"]
    {'count': 2, 'total': 400, 'average': 200.0}
    >>> list(summary)
    ['Kisumu', 'Nakuru']
    """
    summary: dict[str, dict[str, float]] = {}
    for market, amount in transactions:
        stats = summary.setdefault(market, {"count": 0, "total": 0})
        stats["count"] += 1
        stats["total"] += amount
    for stats in summary.values():
        stats["total"] = round(stats["total"], 2)
        stats["average"] = round(stats["total"] / stats["count"], 2)
    return summary


def merge_counts(*counts: Mapping[str, int]) -> dict[str, int]:
    """Add several count dictionaries together (e.g. one per SMS batch).

    >>> merge_counts({"mvua": 2, "jua": 1}, {"mvua": 1, "upepo": 4})
    {'mvua': 3, 'jua': 1, 'upepo': 4}
    """
    merged: dict[str, int] = {}
    for count in counts:
        for token, n in count.items():
            merged[token] = merged.get(token, 0) + n
    return merged


def invert(mapping: Mapping[Hashable, Hashable]) -> dict[Hashable, list[Hashable]]:
    """Invert a mapping; values become keys of lists of the original keys (sorted).

    >>> invert({"Kisumu": "Kenya", "Kigali": "Rwanda", "Nakuru": "Kenya"})
    {'Kenya': ['Kisumu', 'Nakuru'], 'Rwanda': ['Kigali']}
    """
    inverted: dict[Hashable, list[Hashable]] = {}
    for key, value in mapping.items():
        inverted.setdefault(value, []).append(key)
    return {value: sorted(keys) for value, keys in inverted.items()}


def deep_get(data: Mapping[str, Any], path: str, default: Any = None) -> Any:
    """Read a nested value with a dotted path such as ``"customer.address.city"``.

    Return ``default`` if any step is missing or is not a mapping.

    >>> payload = {"customer": {"address": {"city": "Kigali"}}}
    >>> deep_get(payload, "customer.address.city")
    'Kigali'
    >>> deep_get(payload, "customer.phone", "unknown")
    'unknown'
    """
    current: Any = data
    for part in path.split("."):
        if not isinstance(current, Mapping) or part not in current:
            return default
        current = current[part]
    return current


def missing_fields(record: Mapping[str, Any], required: Iterable[str]) -> list[str]:
    """Return the required fields that are absent or ``None``, sorted alphabetically.

    >>> missing_fields({"phone": "+250788123456", "amount": None}, ["phone", "amount", "id"])
    ['amount', 'id']
    """
    present = {name for name, value in record.items() if value is not None}
    return sorted(set(required) - present)


def jaccard_similarity(a: Iterable[Hashable], b: Iterable[Hashable]) -> float:
    """Return ``|A ∩ B| / |A ∪ B|`` rounded to 4 decimals (1.0 if both are empty).

    >>> jaccard_similarity("mvua kesho asubuhi".split(), "mvua leo asubuhi".split())
    0.5
    """
    set_a, set_b = set(a), set(b)
    union = set_a | set_b
    if not union:
        return 1.0
    return round(len(set_a & set_b) / len(union), 4)


def active_in_all(*periods: Iterable[Hashable]) -> list[Hashable]:
    """Return the IDs present in *every* period, sorted (customers retained all year).

    With no periods, return an empty list.

    >>> active_in_all(["A", "B", "C"], ["B", "C", "D"], ["C", "B"])
    ['B', 'C']
    """
    if not periods:
        return []
    common = set(periods[0])
    for period in periods[1:]:
        common &= set(period)
    return sorted(common)


def first_duplicate(items: Iterable[Hashable]) -> Hashable | None:
    """Return the first item that has already been seen, or ``None`` — in O(n).

    Useful for spotting a re-used transaction code.

    >>> first_duplicate(["QK1", "QK2", "QK3", "QK2", "QK1"])
    'QK2'
    """
    seen: set[Hashable] = set()
    for item in items:
        if item in seen:
            return item
        seen.add(item)
    return None
