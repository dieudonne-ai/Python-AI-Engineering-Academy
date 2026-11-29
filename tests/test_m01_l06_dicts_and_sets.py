"""Tests for Module 01, Lesson 06 — dictionaries and sets."""

from __future__ import annotations

import doctest

import pytest

LESSON = "01-python-foundations/lesson-06-dicts-and-sets"

SMS = ["mvua", "itanyesha", "kesho", "mvua", "kubwa", "kesho", "asubuhi", "mvua"]


@pytest.fixture
def m(lesson_loader):
    return lesson_loader(LESSON)


# ------------------------------------------------------------------ counting
def test_word_counts(m):
    assert m.word_counts(SMS) == {
        "mvua": 3,
        "itanyesha": 1,
        "kesho": 2,
        "kubwa": 1,
        "asubuhi": 1,
    }
    assert m.word_counts([]) == {}


def test_word_counts_preserves_first_seen_order(m):
    assert list(m.word_counts(["b", "a", "b", "c"])) == ["b", "a", "c"]


def test_word_counts_accepts_any_iterable(m):
    assert m.word_counts(iter(["x", "x"])) == {"x": 2}
    assert m.word_counts("aab") == {"a": 2, "b": 1}  # a string iterates over characters


def test_merge_counts(m):
    assert m.merge_counts({"mvua": 2, "jua": 1}, {"mvua": 1, "upepo": 4}) == {
        "mvua": 3,
        "jua": 1,
        "upepo": 4,
    }
    assert m.merge_counts() == {}
    first = {"a": 1}
    m.merge_counts(first, {"a": 5})
    assert first == {"a": 1}  # inputs are not modified


# ---------------------------------------------------------------- vocabulary
def test_build_vocabulary_orders_specials_then_frequency(m):
    vocab = m.build_vocabulary(SMS)
    assert list(vocab) == ["<pad>", "<unk>", "mvua", "kesho", "asubuhi", "itanyesha", "kubwa"]
    assert list(vocab.values()) == list(range(len(vocab)))


def test_build_vocabulary_min_count_and_specials(m):
    vocab = m.build_vocabulary(SMS, min_count=2)
    assert vocab == {"<pad>": 0, "<unk>": 1, "mvua": 2, "kesho": 3}
    assert m.build_vocabulary([], specials=()) == {}
    assert m.build_vocabulary(["a", "<unk>"], specials=("<unk>",)) == {"<unk>": 0, "a": 1}
    assert m.build_vocabulary(["x"], specials=("<s>", "</s>", "<unk>")) == {
        "<s>": 0,
        "</s>": 1,
        "<unk>": 2,
        "x": 3,
    }


def test_encode_and_decode_round_trip(m):
    vocab = m.build_vocabulary(SMS)
    ids = m.encode(["mvua", "kesho", "leo"], vocab)
    assert ids == [2, 3, 1]  # "leo" is unknown
    assert m.decode(ids, vocab) == ["mvua", "kesho", "<unk>"]
    assert m.encode([], vocab) == []


def test_encode_requires_unknown_token(m):
    with pytest.raises(KeyError):
        m.encode(["mvua"], {"mvua": 0})
    assert m.encode(["?"], {"[UNK]": 0, "a": 1}, unk="[UNK]") == [0]


def test_decode_rejects_unknown_id(m):
    with pytest.raises(KeyError):
        m.decode([99], {"<unk>": 0})


def test_bag_of_words(m):
    vocab = {"<pad>": 0, "<unk>": 1, "mvua": 2, "kesho": 3}
    assert m.bag_of_words(["mvua", "mvua", "leo"], vocab) == [0, 1, 2, 0]
    assert m.bag_of_words([], vocab) == [0, 0, 0, 0]
    vector = m.bag_of_words(SMS, m.build_vocabulary(SMS))
    assert sum(vector) == len(SMS)


# ---------------------------------------------------------- grouping records
ROWS = [
    {"market": "Kisumu", "crop": "maize", "price": 3200},
    {"market": "Nakuru", "crop": "maize", "price": 3350},
    {"market": "Kisumu", "crop": "beans", "price": 9100},
]


def test_group_by(m):
    groups = m.group_by(ROWS, "market")
    assert list(groups) == ["Kisumu", "Nakuru"]
    assert [r["crop"] for r in groups["Kisumu"]] == ["maize", "beans"]
    assert m.group_by([], "market") == {}
    with pytest.raises(KeyError):
        m.group_by([{"price": 1}], "market")


def test_aggregate_sales(m):
    summary = m.aggregate_sales([("Kisumu", 100), ("Nakuru", 50.5), ("Kisumu", 300)])
    assert summary == {
        "Kisumu": {"count": 2, "total": 400, "average": 200.0},
        "Nakuru": {"count": 1, "total": 50.5, "average": 50.5},
    }
    assert m.aggregate_sales([]) == {}
    assert m.aggregate_sales([("A", 0.1), ("A", 0.2)])["A"]["total"] == 0.3


def test_invert(m):
    assert m.invert({"Kisumu": "Kenya", "Kigali": "Rwanda", "Nakuru": "Kenya"}) == {
        "Kenya": ["Kisumu", "Nakuru"],
        "Rwanda": ["Kigali"],
    }
    assert m.invert({}) == {}


# ------------------------------------------------------- nested data / schema
PAYLOAD = {
    "transaction": {"id": "QK7X2", "amount": 1500},
    "customer": {"address": {"city": "Kigali"}, "tags": ["new"]},
}


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("transaction.id", "QK7X2"),
        ("customer.address.city", "Kigali"),
        ("customer.address", {"city": "Kigali"}),
        ("customer.phone", None),
        ("customer.tags.0", None),  # lists are not traversed
        ("transaction.amount.value", None),  # cannot descend into an int
        ("nothing", None),
    ],
)
def test_deep_get(m, path, expected):
    assert m.deep_get(PAYLOAD, path) == expected


def test_deep_get_default(m):
    assert m.deep_get(PAYLOAD, "customer.phone", "unknown") == "unknown"
    assert m.deep_get({"a": None}, "a", "x") is None  # present-but-None is a real value


def test_missing_fields(m):
    record = {"phone": "+250788123456", "amount": None, "extra": 1}
    assert m.missing_fields(record, ["phone", "amount", "id"]) == ["amount", "id"]
    assert m.missing_fields(record, []) == []
    assert m.missing_fields({}, ("b", "a", "b")) == ["a", "b"]  # no duplicates


# ---------------------------------------------------------------- set algebra
@pytest.mark.parametrize(
    ("a", "b", "expected"),
    [
        (["mvua", "kesho", "asubuhi"], ["mvua", "leo", "asubuhi"], 0.5),
        (["a"], ["a"], 1.0),
        (["a"], ["b"], 0.0),
        ([], [], 1.0),
        (["a", "a", "b"], ["a"], 0.5),  # duplicates do not matter
        ("abc", "abd", 0.5),
        ([1, 2, 3], [2, 3, 4], 0.5),
        (["x", "y", "z"], ["x"], 0.3333),
    ],
)
def test_jaccard_similarity(m, a, b, expected):
    assert m.jaccard_similarity(a, b) == expected


def test_active_in_all(m):
    assert m.active_in_all(["A", "B", "C"], ["B", "C", "D"], ["C", "B"]) == ["B", "C"]
    assert m.active_in_all(["A", "A"]) == ["A"]
    assert m.active_in_all() == []
    assert m.active_in_all(["A"], []) == []


def test_first_duplicate(m):
    assert m.first_duplicate(["QK1", "QK2", "QK3", "QK2", "QK1"]) == "QK2"
    assert m.first_duplicate(["a", "b"]) is None
    assert m.first_duplicate([]) is None
    # 0 == False and hash(0) == hash(False): sets treat them as the same element
    assert m.first_duplicate([0, False]) is False


def test_first_duplicate_is_fast(m):
    items = list(range(200_000)) + [199_999]
    assert m.first_duplicate(items) == 199_999  # an O(n^2) list scan would take minutes


def test_docstring_examples_pass(m):
    result = doctest.testmod(m, verbose=False)
    assert result.attempted > 0
    assert result.failed == 0
