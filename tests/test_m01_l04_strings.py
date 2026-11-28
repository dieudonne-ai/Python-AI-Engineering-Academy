"""Tests for Module 01, Lesson 04 — strings and text processing."""

from __future__ import annotations

import doctest
import unicodedata

import pytest

LESSON = "01-python-foundations/lesson-04-strings"


@pytest.fixture
def m(lesson_loader):
    return lesson_loader(LESSON)


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("  Mvua \t ITANYESHA\n kesho ", "Mvua ITANYESHA kesho"),
        ("", ""),
        ("   ", ""),
        ("one", "one"),
        ("a b", "a b"),  # non-breaking space is whitespace too
    ],
)
def test_normalise_whitespace(m, raw, expected):
    assert m.normalise_whitespace(raw) == expected


def test_remove_punctuation(m):
    assert m.remove_punctuation("Habari!! (Asante)") == "Habari    Asante "
    assert m.remove_punctuation("KES 1,250.00") == "KES 1 250 00"
    assert m.remove_punctuation("ŋɔ̀ ɛ") == "ŋɔ̀ ɛ"  # African letters and tone marks are kept
    assert m.remove_punctuation("") == ""


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Òṣogbo café", "Osogbo cafe"),
        ("Ọ̀ṣun", "Osun"),
        ("naïve résumé", "naive resume"),
        ("ŋ ɛ", "ŋ ɛ"),  # base letters without decomposition are unchanged
        ("Nairobi", "Nairobi"),
    ],
)
def test_strip_accents(m, raw, expected):
    assert m.strip_accents(raw) == expected


def test_clean_text(m):
    assert m.clean_text("  Habari!! Mvua ITANYESHA kesho   ") == "habari mvua itanyesha kesho"
    assert m.clean_text("STRASSE Straße") == "strasse strasse"
    # composed and decomposed forms clean to the same string
    composed = unicodedata.normalize("NFC", "Àárọ̀")
    decomposed = unicodedata.normalize("NFD", "Àárọ̀")
    assert m.clean_text(composed) == m.clean_text(decomposed)
    assert m.clean_text("Ẹ kú àárọ̀!") == unicodedata.normalize("NFC", "ẹ kú àárọ̀")


def test_tokenize(m):
    assert m.tokenize("The rain, the WIND!", stopwords={"the"}) == ["rain", "wind"]
    assert m.tokenize("Mvua itanyesha kesho.") == ["mvua", "itanyesha", "kesho"]
    assert m.tokenize("  ...  ") == []


def test_top_words(m):
    assert m.top_words("maji maji mvua jua jua jua", 2) == [("jua", 3), ("maji", 2)]
    # ties are broken alphabetically
    assert m.top_words("b a c a b c", 3) == [("a", 2), ("b", 2), ("c", 2)]
    assert m.top_words("na na maji", 5, stopwords={"na"}) == [("maji", 1)]
    assert m.top_words("", 3) == []


def test_char_ngrams(m):
    assert m.char_ngrams("habari", 3) == ["hab", "aba", "bar", "ari"]
    assert m.char_ngrams("ab", 1) == ["a", "b"]
    assert m.char_ngrams("ab", 3) == []
    with pytest.raises(ValueError):
        m.char_ngrams("abc", 0)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Was it a car or a cat I saw?", True),
        ("Ọ̀ka, akọ!", True),
        ("racecar", True),
        ("", True),
        ("Nairobi", False),
    ],
)
def test_is_palindrome(m, text, expected):
    assert m.is_palindrome(text) is expected


@pytest.mark.parametrize(
    ("raw", "kwargs", "expected"),
    [
        ("0712 345 678", {}, "+254712345678"),
        ("0712-345-678", {}, "+254712345678"),
        ("254712345678", {}, "+254712345678"),
        ("+254 712 345 678", {}, "+254712345678"),
        ("00254712345678", {}, "+254712345678"),
        ("(0788) 123.456", {"country_code": "250"}, "+250788123456"),
        ("+234 803-123-4567", {"country_code": "234", "subscriber_digits": 10}, "+2348031234567"),
        ("08031234567", {"country_code": "234", "subscriber_digits": 10}, "+2348031234567"),
    ],
)
def test_normalise_phone(m, raw, kwargs, expected):
    assert m.normalise_phone(raw, **kwargs) == expected


@pytest.mark.parametrize("raw", ["0712 345 67", "0712abc678", "712345678", "+1 202 555 0101", ""])
def test_normalise_phone_rejects_invalid(m, raw):
    with pytest.raises(ValueError):
        m.normalise_phone(raw)


def test_mask_phone(m):
    assert m.mask_phone("+254712345678") == "+254******678"
    assert m.mask_phone("+254712345678", visible_start=0, visible_end=2) == "***********78"
    assert m.mask_phone("+254712345678", visible_start=4, visible_end=0) == "+254*********"
    assert m.mask_phone("12345") == "*****"


def test_parse_payment_sms(m):
    sms = "TX9K2L Confirmed. KES 1,250.00 sent to Amina Odhiambo on 2024-03-05."
    assert m.parse_payment_sms(sms) == {
        "code": "TX9K2L",
        "amount": 1250.0,
        "recipient": "Amina Odhiambo",
        "date": "2024-03-05",
    }
    messy = "  QW12ER   Confirmed.  KES 75 sent to Jean  Bosco on Tom on 2024-12-01 "
    parsed = m.parse_payment_sms(messy)
    assert parsed["amount"] == 75.0
    assert parsed["recipient"] == "Jean Bosco on Tom"  # the *last* " on " separates the date
    assert parsed["date"] == "2024-12-01"


@pytest.mark.parametrize(
    "sms",
    [
        "Hello there",
        "TX9K2L Confirmed. KES 1,250.00 to Amina on 2024-03-05.",
        "TX9K2L Confirmed. KES abc sent to Amina on 2024-03-05.",
        "TX9K2L Confirmed. KES 10 sent to Amina",
        "Confirmed. KES 10 sent to Amina on 2024-03-05.",
    ],
)
def test_parse_payment_sms_rejects_bad_format(m, sms):
    with pytest.raises(ValueError):
        m.parse_payment_sms(sms)


@pytest.mark.parametrize(
    ("text", "parts"),
    [
        ("", 0),
        ("Habari", 1),
        ("a" * 160, 1),
        ("a" * 161, 2),
        ("a" * 306, 2),
        ("a" * 307, 3),
        ("€" * 80, 1),  # extension characters count double: 160 units
        ("€" * 81, 2),
        ("₦" * 70, 1),  # one non-GSM character switches to UCS-2
        ("₦" * 71, 2),
        ("Bei ni ₦500 " + "x" * 60, 2),
        ("é" * 160, 1),  # é is in the GSM alphabet
    ],
)
def test_sms_segments(m, text, parts):
    assert m.sms_segments(text) == parts


def test_format_receipt(m):
    receipt = m.format_receipt(
        [("Maize flour 2kg", 2, 180.0), ("Cooking oil 1L (sunflower)", 1, 1_250.5)]
    )
    assert receipt.splitlines() == [
        "Maize flour 2kg    2 x     180.00",
        "Cooking oil 1L …   1 x   1,250.50",
        "-" * 33,
        "TOTAL                KES 1,610.50",
    ]
    empty = m.format_receipt([], currency="RWF")
    assert empty.splitlines()[-1] == "TOTAL                RWF     0.00"
    assert all(len(line) == 33 for line in receipt.splitlines())


def test_docstring_examples_pass(m):
    result = doctest.testmod(m, verbose=False)
    assert result.attempted > 0
    assert result.failed == 0
