"""Lesson 04 — exercises.

Replace each ``raise NotImplementedError`` with your implementation, then run:

    ACADEMY_TARGET=exercises pytest tests/test_m01_l04_strings.py

Hint: ``unicodedata.normalize`` and ``unicodedata.combining`` are all you need from
the standard library; everything else uses ``str`` methods.
"""

from __future__ import annotations

import unicodedata  # noqa: F401 - you will need it

# Characters of the basic GSM 03.38 alphabet (7-bit SMS encoding). The extension
# table (``^{}[]~|€\\``) costs two units each and is handled separately.
GSM7_BASIC = set(
    "@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉ !\"#¤%&'()*+,-./0123456789:;<=>?"
    "¡ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà"
)
GSM7_EXTENDED = set("^{}\\[~]|€\f")


def normalise_whitespace(text: str) -> str:
    """Trim the ends and collapse internal runs of whitespace to one space.

    >>> normalise_whitespace("  Mvua \\t ITANYESHA\\n kesho ")
    'Mvua ITANYESHA kesho'
    """
    raise NotImplementedError


def remove_punctuation(text: str) -> str:
    """Replace every character that is not alphanumeric, whitespace or a combining
    mark (accent / tone mark) with a space.

    >>> remove_punctuation("Habari!! (Asante)")
    'Habari    Asante '
    """
    raise NotImplementedError


def strip_accents(text: str) -> str:
    """Remove combining marks (accents, tone marks, dots below).

    >>> strip_accents("Òṣogbo café")
    'Osogbo cafe'
    """
    raise NotImplementedError


def clean_text(text: str) -> str:
    """NFC-normalise, casefold, remove punctuation and normalise whitespace.

    >>> clean_text("  Habari!! Mvua ITANYESHA kesho   ")
    'habari mvua itanyesha kesho'
    """
    raise NotImplementedError


def tokenize(text: str, stopwords: set[str] | None = None) -> list[str]:
    """Clean ``text``, split into words, and drop any word in ``stopwords``.

    >>> tokenize("The rain, the WIND!", stopwords={"the"})
    ['rain', 'wind']
    """
    raise NotImplementedError


def top_words(text: str, n: int, stopwords: set[str] | None = None) -> list[tuple[str, int]]:
    """Return the ``n`` most frequent tokens as ``(word, count)`` pairs.

    Sort by count (descending), breaking ties alphabetically.

    >>> top_words("maji maji mvua jua jua jua", 2)
    [('jua', 3), ('maji', 2)]
    """
    raise NotImplementedError


def char_ngrams(text: str, n: int) -> list[str]:
    """Return all contiguous character n-grams of ``text``.

    Raise ``ValueError`` if ``n < 1``. Strings shorter than ``n`` give ``[]``.

    >>> char_ngrams("habari", 3)
    ['hab', 'aba', 'bar', 'ari']
    """
    raise NotImplementedError


def is_palindrome(text: str) -> bool:
    """True if ``text`` reads the same backwards, ignoring case, accents and non-letters.

    >>> is_palindrome("Was it a car or a cat I saw?")
    True
    """
    raise NotImplementedError


def normalise_phone(number: str, country_code: str = "254", subscriber_digits: int = 9) -> str:
    """Convert a mobile number to E.164 format (``+<country code><subscriber>``).

    Accepts spaces, dashes, dots and parentheses, and any of these prefixes:
    ``0`` (national trunk prefix), ``<country_code>``, ``+<country_code>`` or
    ``00<country_code>``. The subscriber part must have exactly
    ``subscriber_digits`` digits (9 in Kenya, 10 in Nigeria).
    Raise ``ValueError`` for anything else.

    >>> normalise_phone("0712 345 678")
    '+254712345678'
    >>> normalise_phone("+234 803-123-4567", country_code="234", subscriber_digits=10)
    '+2348031234567'
    """
    raise NotImplementedError


def mask_phone(number: str, visible_start: int = 4, visible_end: int = 3) -> str:
    """Replace the middle of ``number`` with ``*``, keeping the given ends visible.

    If the number is too short to hide anything, return all ``*``.

    >>> mask_phone("+254712345678")
    '+254******678'
    """
    raise NotImplementedError


def parse_payment_sms(sms: str) -> dict[str, object]:
    """Parse ``"<CODE> Confirmed. KES <amount> sent to <name> on <date>."``.

    Return ``{"code": str, "amount": float, "recipient": str, "date": str}``.
    Amounts may contain thousands separators. Raise ``ValueError`` if the
    message does not follow the format.

    >>> parse_payment_sms("TX9K2L Confirmed. KES 1,250.00 sent to Amina Odhiambo on 2024-03-05.")
    {'code': 'TX9K2L', 'amount': 1250.0, 'recipient': 'Amina Odhiambo', 'date': '2024-03-05'}
    """
    raise NotImplementedError


def sms_segments(text: str) -> int:
    """Return how many SMS parts ``text`` needs.

    - GSM-7 text (every character in the GSM alphabet; extension characters such as
      ``€`` or ``[`` count as 2 units): 160 units fit in one SMS, 153 per part otherwise.
    - Any other character forces UCS-2: 70 characters in one SMS, 67 per part otherwise.
    - Empty text needs 0 parts.

    >>> sms_segments("Habari")
    1
    >>> sms_segments("₦" * 71)
    2
    """
    raise NotImplementedError


def format_receipt(items: list[tuple[str, int, float]], currency: str = "KES") -> str:
    """Return a fixed-width receipt.

    Each line is ``f"{name:<16}{qty:>4} x {price:>10,.2f}"`` followed by a separator line
    of 33 ``-`` characters and ``f"{'TOTAL':<16}{currency:>8} {total:>8,.2f}"``.
    Names longer than 16 characters are truncated to 15 characters plus ``"…"``.

    >>> print(format_receipt([("Maize flour 2kg", 2, 180.0)]))
    Maize flour 2kg    2 x     180.00
    ---------------------------------
    TOTAL                KES   360.00
    """
    raise NotImplementedError
