"""Lesson 04 — Strings and text processing: runnable examples.

Run with:
    python modules/01-python-foundations/lesson-04-strings/examples.py
"""

from __future__ import annotations

import unicodedata


def section(title: str) -> None:
    """Print a visible section heading."""
    print(f"\n{'=' * 60}\n{title}\n{'=' * 60}")


def literals() -> None:
    section("1. Literals and escapes")
    print(
        "single",
        "double with 'quotes'",
        """triple
spans lines""",
    )
    print(r"raw string keeps backslashes: C:\data\new_sms.csv")
    print("Unicode escape for the naira sign: \u20a6")
    message = "Your balance is low."  # adjacent literals are joined
    print(message)


def indexing() -> None:
    section("2. Indexing, slicing and immutability")
    city = "NAIROBI"
    print(city[0], city[-1], city[2:5], city[:3], city[4:], city[::-1])
    print("'ROB' in city:", "ROB" in city, "| len:", len(city))
    try:
        city[0] = "n"  # type: ignore[index]
    except TypeError as error:
        print("TypeError:", error)
    print("Build a new string instead:", "n" + city[1:])


def methods() -> None:
    section("3. Essential methods")
    raw = "  kisumu,  NAIROBI ,mombasa  "
    print(repr(raw.strip()))
    towns = [t.strip().title() for t in raw.split(",")]
    print(towns, "->", " | ".join(towns))
    sample = "a b  c"
    print(f"{sample!r}.split()    ->", sample.split())
    print(f"{sample!r}.split(' ') ->", sample.split(" "))
    print("'KES 500'.partition(' ') ->", "KES 500".partition(" "))
    print("'1,250'.replace(',', '') ->", "1,250".replace(",", ""))
    print("'0712'.isdigit() ->", "0712".isdigit(), "| '7'.zfill(3) ->", "7".zfill(3))
    print("'Straße'.lower() ->", "Straße".lower(), "| casefold() ->", "Straße".casefold())


def formatting() -> None:
    section("4. f-strings and format specs")
    name, amount, rate = "Amina", 1250.5, 0.0375
    print(f"{name} paid KES {amount:,.2f} at {rate:.1%} interest")
    print(f"{amount=}")
    print(f"|{'Item':<12}|{'Qty':>5}|{'Price':>10}|")
    for item, qty, price in [("Maize", 2, 180.0), ("Beans", 1, 1250.5)]:
        print(f"|{item:<12}|{qty:>5}|{price:>10,.2f}|")
    for epoch, loss, acc in [(1, 0.69314, 0.5), (10, 0.12345, 0.9481)]:
        print(f"epoch {epoch:3d} | loss {loss:.4f} | acc {acc:.2%}")


def unicode_demo() -> None:
    section("5. Unicode: code points, bytes and normalisation")
    for ch in ["A", "é", "ŋ", "₦", "ɛ", "ሰ"]:
        data = ch.encode("utf-8")
        print(f"{ch!r:>5} U+{ord(ch):04X}  {len(data)} byte(s): {data.hex(' ')}")
    composed, decomposed = "\u00e9", "e\u0301"
    print("composed == decomposed:", composed == decomposed)
    nfc = unicodedata.normalize
    print("after NFC:", nfc("NFC", composed) == nfc("NFC", decomposed))
    print("mojibake example:", "é".encode("utf-8").decode("latin-1"))  # noqa: UP012


def strip_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def clean(text: str) -> str:
    text = unicodedata.normalize("NFC", text).casefold()
    text = "".join(
        ch if ch.isalnum() or ch.isspace() or unicodedata.combining(ch) else " " for ch in text
    )
    return " ".join(text.split())


def pipeline() -> None:
    section("6. A text-cleaning pipeline")
    messages = [
        "  Habari!! Mvua ITANYESHA kesho   ",
        "Ẹ kú àárọ̀! Ọjà wà ní Òṣogbo.",
        "Bei ya mahindi ni KES 3,200 kwa gunia.",
    ]
    for message in messages:
        cleaned = clean(message)
        print(f"{message!r}")
        print(f"  -> {cleaned!r}")
        print(f"  -> search key: {strip_accents(cleaned)!r}")


def tokens() -> None:
    section("7. Tokens and character n-grams")
    words = clean("Mvua itanyesha kesho asubuhi.").split()
    print("word tokens:", words)
    for word in ["habari", "hello"]:
        trigrams = [word[i : i + 3] for i in range(len(word) - 2)]
        print(f"{word!r} trigrams:", trigrams)
    vocabulary = {word: index for index, word in enumerate(sorted(set(words)))}
    print("vocabulary:", vocabulary)
    print("encoded ids:", [vocabulary[w] for w in words])


def joining() -> None:
    section("8. Build strings with join")
    readings = [21.456, 22.1, 19.875, 23.0]
    print(",".join(f"{r:.1f}" for r in readings))


if __name__ == "__main__":
    literals()
    indexing()
    methods()
    formatting()
    unicode_demo()
    pipeline()
    tokens()
    joining()
