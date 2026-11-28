# Lesson 04 — Strings and Text Processing

> Module 01 · Python Foundations · Estimated time: 5 hours

## Learning objectives

By the end of this lesson you will be able to:

1. Create strings with every literal form — single, double, triple-quoted, raw — and
   use escape sequences correctly.
2. Explain why strings are **immutable sequences**, and index, slice and iterate them.
3. Use the essential string methods: case conversion, `strip`, `split`/`join`,
   `find`/`replace`, `startswith`, `partition` and the `is…` predicates.
4. Format output precisely with **f-strings** and the format-specification mini-language.
5. Explain **Unicode**: characters, code points, encodings (UTF-8) and normalisation
   (NFC/NFD) — and why they matter for African-language text.
6. Build a small, testable **text-cleaning pipeline** for noisy SMS data.
7. Produce word and character **n-gram** tokens — the first step towards the
   tokenizers used by large language models.

---

## 1. Why text matters for AI engineering

Most of the world's data is text: SMS messages, support tickets, WhatsApp chats,
farmer hotlines, medical notes, news, legislation. Before any NLP model or LLM can
use text, an engineer has to **read it correctly** (encoding), **clean it**
(whitespace, case, punctuation, accents), and **split it into units** (tokens).
Mistakes at this stage silently poison everything downstream: a model trained on
`"Nairobi"`, `"nairobi "` and `"NAIROBI"` sees three different words.

African-language text adds real engineering challenges: diacritics in Yoruba
(`Ọ̀ṣun`), special letters in Wolof and Dinka (`ŋ`), Ge'ez script for Amharic and
Tigrinya, code-switching ("Sheng", "Pidgin"), and SMS cost limits that depend on the
characters used. This lesson gives you the tools to handle all of them.

---

## 2. String literals

```python
single = "Habari"
double = "Kwame's farm"  # use the other quote type to avoid escaping
triple = """Line one
Line two"""  # spans lines; also used for docstrings
path = r"C:\data\new_sms.csv"  # raw string: backslashes are literal (regex, paths)
```

| Escape | Meaning |
|--------|---------|
| `\n` | newline |
| `\t` | tab |
| `\\` | a literal backslash |
| `\'`, `\"` | quote characters |
| `\u20A6` | Unicode character by code point (here `₦`) |

Adjacent literals are joined automatically, which is handy for long messages:
`("Your balance is " "low.")` → `"Your balance is low."`.

---

## 3. Strings are immutable sequences

A string is an ordered sequence of characters. You can index and slice it, but you
**cannot change it in place** — every "modification" creates a new string.

![String indexing](diagrams/string_indexing.png)

```python
city = "NAIROBI"
city[0]  # 'N'
city[-1]  # 'I'       negative indices count from the end
city[2:5]  # 'IRO'     start included, stop excluded
city[:3]  # 'NAI'
city[::-1]  # 'IBORIAN' step -1 reverses
len(city)  # 7
"ROB" in city  # True    substring test

city[0] = "n"  # TypeError: 'str' object does not support item assignment
city = "n" + city[1:]  # build a new string instead
```

Slicing never raises `IndexError`: `city[5:100]` is simply `'BI'`.

---

## 4. Essential string methods

Methods **return new strings**; the original is unchanged.

| Task | Method | Example → result |
|------|--------|------------------|
| Change case | `lower()`, `upper()`, `title()`, `casefold()` | `"KISUMU".title()` → `'Kisumu'` |
| Trim | `strip()`, `lstrip()`, `rstrip()` | `"  hi \n".strip()` → `'hi'` |
| Split | `split(sep=None, maxsplit=-1)` | `"a b  c".split()` → `['a', 'b', 'c']` |
| Join | `sep.join(iterable)` | `", ".join(["Accra", "Lagos"])` |
| Search | `find()` (-1 if absent), `index()` (raises), `count()` | `"banana".count("a")` → `3` |
| Replace | `replace(old, new, count=-1)` | `"1,250".replace(",", "")` → `'1250'` |
| Prefix/suffix | `startswith()`, `endswith()`, `removeprefix()` | `"+254712".startswith("+254")` |
| Split once | `partition(sep)` → `(before, sep, after)` | `"KES 500".partition(" ")` |
| Test content | `isdigit()`, `isalpha()`, `isalnum()`, `isspace()` | `"0712".isdigit()` → `True` |
| Pad | `zfill()`, `ljust()`, `rjust()`, `center()` | `"7".zfill(3)` → `'007'` |

Two details that trip people up:

- `split()` with **no argument** splits on any run of whitespace and drops empty
  strings; `split(" ")` splits on every single space and keeps empty strings.
- `casefold()` is a more aggressive `lower()` for caseless matching across
  languages (`"Straße".casefold() == "strasse"`). Use it when comparing user input.

### Build strings with `join`, not `+=` in a loop

```python
parts = []
for reading in readings:
    parts.append(f"{reading:.1f}")
line = ",".join(parts)  # one allocation at the end
```

Because strings are immutable, `s += x` in a loop can copy the whole string every
time. `join` is clearer and scales linearly.

---

## 5. f-strings and the format mini-language

```python
name, amount, rate = "Amina", 1250.5, 0.0375
f"{name} paid KES {amount:,.2f}"  # 'Amina paid KES 1,250.50'
f"Interest: {rate:.1%}"  # 'Interest: 3.8%'
f"{'Item':<10}|{'Qty':>5}|"  # left / right alignment in a fixed width
f"{7:03d}"  # '007' zero-padded
f"{amount=}"  # 'amount=1250.5' — quick debugging (3.8+)
```

The general form is `{value:[fill][align][width][,][.precision][type]}`:

| Spec | Meaning | Example |
|------|---------|---------|
| `<` `>` `^` | left, right, centre align | `f"{'x':^5}"` → `'  x  '` |
| `10` | minimum width | `f"{42:10}"` |
| `,` / `_` | thousands separator | `f"{1234567:,}"` → `'1,234,567'` |
| `.2f` | fixed-point, 2 decimals | `f"{3.14159:.2f}"` → `'3.14'` |
| `.1%` | percentage | `f"{0.256:.1%}"` → `'25.6%'` |
| `e` | scientific | `f"{0.000123:.2e}"` → `'1.23e-04'` |

You will use exactly these specs to print training logs:
`f"epoch {epoch:3d} | loss {loss:.4f} | acc {acc:.2%}"`.

---

## 6. Unicode: characters, code points and bytes

Computers store **bytes**, not characters. Unicode assigns every character a number
called a **code point** (`ord("₦") == 0x20A6`), and an **encoding** such as UTF-8
turns code points into bytes.

![Unicode encoding](diagrams/unicode_encoding.png)

```python
text = "₦500"
len(text)  # 4 characters
data = text.encode("utf-8")  # b'\xe2\x82\xa6500'
len(data)  # 6 bytes — ₦ needs 3 bytes in UTF-8
data.decode("utf-8")  # back to '₦500'
```

Rules for staying sane:

1. **Decode at the edges, work in `str`, encode at the edges.** Read files with
   `open(path, encoding="utf-8")`; never rely on the platform default.
2. A `UnicodeDecodeError` means the bytes are not in the encoding you assumed
   (old CSV exports are often `cp1252` or `latin-1`).
3. "Mojibake" like `Ã©` instead of `é` means UTF-8 bytes were decoded as `latin-1`.

### Normalisation: one letter, two representations
`"é"` can be stored as **one** code point (`U+00E9`, *composed*, NFC) or as **two**
(`e` + combining acute accent `U+0301`, *decomposed*, NFD). They look identical but
compare unequal:

```python
import unicodedata

a = "\u00e9"  # é (composed)
b = "e\u0301"  # é (decomposed)
a == b  # False!
unicodedata.normalize("NFC", a) == unicodedata.normalize("NFC", b)  # True
```

Yoruba is a good example: `Ọ̀` is a base letter plus a dot below plus a grave tone mark.
Always **normalise to NFC** before comparing, counting or storing text.

Removing accents (useful for search, *not* for display) is a decompose-and-filter step:

```python
def strip_accents(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


strip_accents("Ọ̀ṣun Òṣogbo")  # 'Osun Osogbo'
```

⚠️ Stripping accents destroys meaning in tonal languages (Yoruba `ọkọ` can mean
*husband*, *hoe* or *vehicle* depending on tone marks). Keep the original text and
only use the stripped form for fuzzy matching.

### SMS limits depend on characters
A single SMS holds 160 characters from the basic GSM-7 alphabet, but only **70**
when any character needs Unicode (UCS-2) encoding — so one `₦` or `ŋ` can double the
cost of a bulk SMS campaign. Multipart messages lose a few characters per part for
headers (153 and 67 respectively). You will implement this calculation in the
exercises.

---

## 7. A text-cleaning pipeline

![Text cleaning pipeline](diagrams/text_cleaning_pipeline.png)

Each step is a small pure function (Lesson 03), so each can be tested on its own and
the pipeline can be reconfigured per language or channel:

```python
def normalise_whitespace(text: str) -> str:
    return " ".join(text.split())  # trims and collapses runs of whitespace


def remove_punctuation(text: str) -> str:
    return "".join(
        ch if ch.isalnum() or ch.isspace() or unicodedata.combining(ch) else " " for ch in text
    )


def clean(text: str) -> str:
    text = unicodedata.normalize("NFC", text)
    text = text.casefold()
    text = remove_punctuation(text)
    return normalise_whitespace(text)


clean("  Habari!! Mvua ITANYESHA kesho   ")  # 'habari mvua itanyesha kesho'
```

Note that `str.isalnum()` is **Unicode-aware**: it keeps `ŋ`, `ɛ` and Ge'ez letters,
unlike a naive check against `"abcdefghijklmnopqrstuvwxyz"`. But a *combining* tone
mark (such as the grave accent in Yoruba `ọ̀`, which has no precomposed form) is
**not** alphanumeric — without the `unicodedata.combining(ch)` check the cleaner would
silently delete tone marks and change the meaning of words. Always test cleaners on
real text from every language you support.

---

## 8. From text to tokens

Machine-learning models consume numbers, so text is split into **tokens** and each
token is mapped to an integer id.

```python
words = "mvua itanyesha kesho".split()  # word tokens


def char_ngrams(word: str, n: int) -> list[str]:
    return [word[i : i + n] for i in range(len(word) - n + 1)]


char_ngrams("habari", 3)  # ['hab', 'aba', 'bar', 'ari']
```

- **Word tokens** are simple but explode in size for agglutinative languages like
  Swahili, Kinyarwanda and Zulu, where one word carries many morphemes
  (`hatukumwona` ≈ "we did not see him").
- **Character n-grams** are robust to spelling variation and are the classic feature
  for **language identification** — deciding whether an SMS is Swahili, English or Sheng.
- Modern LLMs use **subword** tokenizers (BPE, WordPiece, SentencePiece) — a middle
  ground you will build in Module 25. Under-represented languages often need *more*
  tokens per sentence, which makes LLM calls slower and more expensive for them.

---

## 9. Real-world use cases

- **Fintech:** parse transaction-confirmation SMS into structured records; normalise
  phone numbers to E.164 (`+254712345678`) before matching customers.
- **Data protection:** mask phone numbers and IDs in logs (`+254*****678`) — required
  by data protection laws such as Kenya's DPA 2019 and Nigeria's NDPA 2023.
- **Agritech hotlines:** clean and tokenise farmer questions before routing them to
  an FAQ matcher or an LLM.
- **Bulk SMS:** estimate segments and cost before sending a campaign.
- **Search:** accent-insensitive matching so `"Osogbo"` finds `"Òṣogbo"`.

---

## 10. Common mistakes

| Mistake | Fix |
|---------|-----|
| `text.strip` (forgetting the parentheses) | call it: `text.strip()` |
| Expecting `text.upper()` to change `text` | reassign: `text = text.upper()` |
| `split(" ")` on messy input | `split()` with no argument |
| Comparing `"é"` forms directly | `unicodedata.normalize("NFC", …)` first |
| `open(path)` without `encoding=` | `open(path, encoding="utf-8")` |
| `+=` to build long strings in a loop | collect parts, then `"".join(parts)` |
| Stripping accents from text you display | keep the original; strip only for matching |

---

## 11. Exercises

Implement the functions in [`exercises.py`](exercises.py) and test with:

```bash
ACADEMY_TARGET=exercises pytest tests/test_m01_l04_strings.py
```

1. `normalise_whitespace(text)` — trim and collapse whitespace.
2. `remove_punctuation(text)` — replace non-alphanumeric, non-space characters with spaces.
3. `strip_accents(text)` — decompose and drop combining marks.
4. `clean_text(text)` — NFC → casefold → remove punctuation → normalise whitespace.
5. `tokenize(text, stopwords=None)` — clean, split, and drop stopwords.
6. `top_words(text, n, stopwords=None)` — the `n` most frequent tokens with counts.
7. `char_ngrams(text, n)` — character n-grams of a string.
8. `is_palindrome(text)` — ignoring case, accents, spaces and punctuation.
9. `normalise_phone(number, country_code="254", subscriber_digits=9)` — convert to E.164.
10. `mask_phone(number, visible_start=4, visible_end=3)` — privacy masking.
11. `parse_payment_sms(sms)` — extract code, amount, recipient and date with string methods.
12. `sms_segments(text)` — number of SMS parts (GSM-7 vs Unicode limits).
13. `format_receipt(items)` — an aligned text receipt using f-string format specs.

## 12. Summary

- Strings are immutable sequences of Unicode characters; slicing and methods always
  return new strings.
- `split()`/`join()`, `strip()`, `replace()`, `partition()` and `casefold()` cover
  most everyday cleaning; f-string format specs cover most output.
- Text is bytes plus an encoding: decode with UTF-8 at the edges, normalise to NFC,
  and know that one character may need several bytes.
- A cleaning pipeline built from small pure functions is easy to test and adapt
  to each language.
- Tokens — words, character n-grams and later subwords — are how text becomes
  numbers for machine learning.

## Further reading
- Python docs — *Text Sequence Type — str* and *Format Specification Mini-Language*
- Python docs — *Unicode HOWTO*
- Masakhane — community research on NLP for African languages (masakhane.io)
