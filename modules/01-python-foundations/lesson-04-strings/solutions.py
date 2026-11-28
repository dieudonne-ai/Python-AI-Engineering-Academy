"""Lesson 04 — reference solutions.

Try the exercises in ``exercises.py`` before reading these.
"""

from __future__ import annotations

import unicodedata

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
    return " ".join(text.split())


def remove_punctuation(text: str) -> str:
    """Replace every character that is not alphanumeric, whitespace or a combining
    mark (accent / tone mark) with a space.

    >>> remove_punctuation("Habari!! (Asante)")
    'Habari    Asante '
    """
    return "".join(
        ch if ch.isalnum() or ch.isspace() or unicodedata.combining(ch) else " " for ch in text
    )


def strip_accents(text: str) -> str:
    """Remove combining marks (accents, tone marks, dots below).

    >>> strip_accents("Òṣogbo café")
    'Osogbo cafe'
    """
    decomposed = unicodedata.normalize("NFD", text)
    kept = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return unicodedata.normalize("NFC", kept)


def clean_text(text: str) -> str:
    """NFC-normalise, casefold, remove punctuation and normalise whitespace.

    >>> clean_text("  Habari!! Mvua ITANYESHA kesho   ")
    'habari mvua itanyesha kesho'
    """
    text = unicodedata.normalize("NFC", text)
    text = text.casefold()
    text = remove_punctuation(text)
    return normalise_whitespace(text)


def tokenize(text: str, stopwords: set[str] | None = None) -> list[str]:
    """Clean ``text``, split into words, and drop any word in ``stopwords``.

    >>> tokenize("The rain, the WIND!", stopwords={"the"})
    ['rain', 'wind']
    """
    stop = stopwords or set()
    return [word for word in clean_text(text).split() if word not in stop]


def top_words(text: str, n: int, stopwords: set[str] | None = None) -> list[tuple[str, int]]:
    """Return the ``n`` most frequent tokens as ``(word, count)`` pairs.

    Sort by count (descending), breaking ties alphabetically.

    >>> top_words("maji maji mvua jua jua jua", 2)
    [('jua', 3), ('maji', 2)]
    """
    counts: dict[str, int] = {}
    for word in tokenize(text, stopwords):
        counts[word] = counts.get(word, 0) + 1
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return ranked[:n]


def char_ngrams(text: str, n: int) -> list[str]:
    """Return all contiguous character n-grams of ``text``.

    Raise ``ValueError`` if ``n < 1``. Strings shorter than ``n`` give ``[]``.

    >>> char_ngrams("habari", 3)
    ['hab', 'aba', 'bar', 'ari']
    """
    if n < 1:
        raise ValueError("n must be at least 1")
    return [text[i : i + n] for i in range(len(text) - n + 1)]


def is_palindrome(text: str) -> bool:
    """True if ``text`` reads the same backwards, ignoring case, accents and non-letters.

    >>> is_palindrome("Was it a car or a cat I saw?")
    True
    """
    letters = "".join(ch for ch in strip_accents(text).casefold() if ch.isalnum())
    return letters == letters[::-1]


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
    compact = "".join(ch for ch in number.strip() if ch not in " -.()")
    if compact.startswith("+"):
        compact = compact[1:]
    elif compact.startswith("00"):
        compact = compact[2:]
    if not compact.isdigit():
        raise ValueError(f"invalid phone number: {number!r}")
    if compact.startswith(country_code):
        subscriber = compact[len(country_code) :]
    elif compact.startswith("0"):
        subscriber = compact[1:]
    else:
        raise ValueError(f"unknown prefix in {number!r}")
    if len(subscriber) != subscriber_digits:
        raise ValueError(f"expected {subscriber_digits} subscriber digits in {number!r}")
    return f"+{country_code}{subscriber}"


def mask_phone(number: str, visible_start: int = 4, visible_end: int = 3) -> str:
    """Replace the middle of ``number`` with ``*``, keeping the given ends visible.

    If the number is too short to hide anything, return all ``*``.

    >>> mask_phone("+254712345678")
    '+254******678'
    """
    if len(number) <= visible_start + visible_end:
        return "*" * len(number)
    hidden = len(number) - visible_start - visible_end
    end = number[len(number) - visible_end :] if visible_end else ""
    return number[:visible_start] + "*" * hidden + end


def parse_payment_sms(sms: str) -> dict[str, object]:
    """Parse ``"<CODE> Confirmed. KES <amount> sent to <name> on <date>."``.

    Return ``{"code": str, "amount": float, "recipient": str, "date": str}``.
    Amounts may contain thousands separators. Raise ``ValueError`` if the
    message does not follow the format.

    >>> parse_payment_sms("TX9K2L Confirmed. KES 1,250.00 sent to Amina Odhiambo on 2024-03-05.")
    {'code': 'TX9K2L', 'amount': 1250.0, 'recipient': 'Amina Odhiambo', 'date': '2024-03-05'}
    """
    text = normalise_whitespace(sms)
    code, sep, rest = text.partition(" Confirmed. KES ")
    if not sep or not code or " " in code:
        raise ValueError("not a payment confirmation")
    amount_text, sep, rest = rest.partition(" sent to ")
    if not sep:
        raise ValueError("missing recipient")
    recipient, sep, date = rest.rpartition(" on ")
    if not sep or not recipient:
        raise ValueError("missing date")
    try:
        amount = float(amount_text.replace(",", ""))
    except ValueError as exc:
        raise ValueError(f"bad amount {amount_text!r}") from exc
    return {"code": code, "amount": amount, "recipient": recipient, "date": date.rstrip(".")}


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
    if not text:
        return 0
    if all(ch in GSM7_BASIC or ch in GSM7_EXTENDED for ch in text):
        units = sum(2 if ch in GSM7_EXTENDED else 1 for ch in text)
        single, multi = 160, 153
    else:
        units = len(text)
        single, multi = 70, 67
    if units <= single:
        return 1
    return -(-units // multi)  # ceiling division without importing math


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
    lines = []
    total = 0.0
    for name, qty, price in items:
        label = name if len(name) <= 16 else name[:15] + "…"
        lines.append(f"{label:<16}{qty:>4} x {price:>10,.2f}")
        total += qty * price
    lines.append("-" * 33)
    lines.append(f"{'TOTAL':<16}{currency:>8} {total:>8,.2f}")
    return "\n".join(lines)
