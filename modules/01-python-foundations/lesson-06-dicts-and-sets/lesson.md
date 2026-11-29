# Lesson 06 — Dictionaries and Sets

> Module 01 · Python Foundations · Estimated time: 5 hours

## Learning objectives

By the end of this lesson you will be able to:

1. Create, read, update and delete **dictionary** entries, and choose between
   `d[key]`, `d.get(key, default)` and `d.setdefault(key, default)`.
2. Iterate over `keys()`, `values()` and `items()`, and rely on dictionaries
   preserving **insertion order**.
3. Explain **hashing**: why lookups in a dict or set take constant time on average,
   and why keys must be **hashable** (immutable).
4. Use the **counting**, **grouping**, **inverting** and **nested-lookup** patterns
   that appear in every data pipeline.
5. Use **sets** and set algebra (`&`, `|`, `-`, `^`, `<=`) for de-duplication,
   membership tests and comparisons between groups.
6. Build the core of an NLP preprocessing pipeline: word counts, a **vocabulary**,
   integer **encoding/decoding** and **bag-of-words** vectors.

---

## 1. Why mappings matter for AI engineering

Lists answer "what is at position 3?". Most real questions are instead "what belongs
to **this key**?":

- What is the balance of customer `+254712345678`?
- What is today's maize price **in Kisumu**?
- What integer id does the word **"mvua"** have in my model's vocabulary?
- Which customers were active in **both** January and February?

A **dictionary** (`dict`) maps keys to values; a **set** stores unique keys with no
values. Both are implemented as **hash tables**, which makes looking up a key take
roughly the same time whether the collection holds ten items or ten million. That
single property is why dictionaries sit at the heart of JSON APIs, configuration
files, feature stores, caches, tokenizers and pandas.

---

## 2. Creating and reading dictionaries

```python
customer = {"name": "Amina", "phone": "+254712345678", "balance": 1500}
rates = dict([("KES", 1.0), ("UGX", 28.6)])  # from (key, value) pairs
config = dict(country="Rwanda", currency="RWF")  # from keyword arguments
empty = {}  # an empty DICT (not a set!)

customer["name"]  # 'Amina'
customer["email"]  # KeyError: 'email'
customer.get("email")  # None — no exception
customer.get("email", "n/a")  # 'n/a' — your own default
"phone" in customer  # True — tests KEYS, not values
len(customer)  # 3
```

**Which lookup should you use?** Use `d[key]` when a missing key is a **bug** that
should fail loudly (for example, a required field in a validated record). Use
`d.get(key, default)` when absence is **normal** (an optional field, an unknown word).

---

## 3. Updating dictionaries

```python
stock = {"maize": 40, "beans": 12}
stock["rice"] = 25  # add a new key
stock["maize"] -= 5  # update an existing value
stock.update({"beans": 20, "millet": 7})  # add/overwrite several keys
stock.pop("millet")  # remove and return the value (KeyError if absent)
stock.pop("teff", 0)  # ... or return a default instead
del stock["rice"]  # remove (KeyError if absent)
merged = stock | {"sorghum": 3}  # Python 3.9+: a NEW merged dict
stock |= {"sorghum": 3}  # ... or merge in place
```

When two dictionaries share a key, the **right-hand** value wins in `update()`, `|`
and `{**a, **b}`.

---

## 4. Iteration and insertion order

Since Python 3.7, dictionaries **remember insertion order**. Iterating over a dict
yields its keys; use `.values()` and `.items()` for the rest:

```python
prices = {"Kisumu": 3200, "Eldoret": 2900, "Nakuru": 3350}
for market, price in prices.items():  # (key, value) pairs
    print(f"{market:<8} KES {price:>6,}")
list(prices)  # ['Kisumu', 'Eldoret', 'Nakuru'] — iterating yields keys
sum(prices.values())  # 9450

min(prices, key=prices.get)  # 'Eldoret' — the key with the smallest value
dict(sorted(prices.items(), key=lambda kv: kv[1]))  # a dict ordered by price
{m: p for m, p in prices.items() if p > 3000}  # a dict comprehension
```

Do not add or remove keys while iterating over a dictionary (`RuntimeError:
dictionary changed size during iteration`); iterate over `list(d)` or build a new
dict instead.

---

## 5. How hash tables work

![A dictionary is a hash table](diagrams/hash_table.png)

When you write `prices["Kisumu"] = 3200`, Python:

1. computes `hash("Kisumu")` — a large integer derived from the key's contents;
2. reduces it to a **bucket** index (conceptually `hash % number_of_buckets`);
3. stores the key and value in that bucket.

A lookup repeats steps 1–2 and jumps straight to the bucket, then compares the key
with `==` to confirm. Two different keys can land in the same bucket (a
**collision**); Python then probes another bucket. The table grows automatically to
keep collisions rare, so lookups, inserts and deletes cost **O(1) on average**.

This design imposes one rule: **a key's hash must never change**. So keys must be
*hashable* — in practice, immutable:

| Hashable (can be a key or set member) | Not hashable |
|---------------------------------------|--------------|
| `int`, `float`, `str`, `bool`, `None` | `list` |
| `tuple` of hashable items, e.g. `(-1.29, 36.82)` | `dict` |
| `frozenset` | `set` |

Equal objects must have equal hashes, so `1`, `1.0` and `True` are **the same key**:
`{1: "int", True: "bool"}` has a single entry. Keep key types consistent.

Security note: Python randomises string hashes per process (`PYTHONHASHSEED`), so
`hash("mvua")` differs between runs. Never store or compare hash values across
processes — that randomisation protects web services from crafted-collision
denial-of-service attacks.

---

## 6. Everyday dictionary patterns

**Counting** — how often does each word appear?

```python
counts = {}
for word in words:
    counts[word] = counts.get(word, 0) + 1
```

**Grouping** — collect records under a shared key. `setdefault` returns the existing
list or inserts a new empty one:

```python
by_market = {}
for market, amount in transactions:
    by_market.setdefault(market, []).append(amount)
```

**Inverting** — swap keys and values (values may repeat, so collect lists):
`{"Kisumu": "Kenya", "Nakuru": "Kenya"}` → `{"Kenya": ["Kisumu", "Nakuru"]}`.

**Nested data** — API responses are dictionaries of dictionaries. Chain `.get()`
calls with `{}` defaults, or write a helper such as `deep_get(data,
"customer.address.city")` so a missing level returns a default instead of crashing:

```python
data.get("customer", {}).get("address", {}).get("city", "unknown")
```

Module 02 introduces `collections.Counter` and `collections.defaultdict`, which
package the first two patterns. Writing them by hand first means you will know
exactly what those tools do.

---

## 7. Sets

A `set` is an unordered collection of **unique**, hashable items — a dictionary with
keys only.

```python
crops = {"maize", "beans", "rice"}
unique = set(["maize", "beans", "maize"])  # {'maize', 'beans'}
empty = set()  # {} would be an empty dict!
crops.add("teff")
crops.discard("cassava")  # no error if absent (remove() would raise KeyError)
"maize" in crops  # O(1) membership test
```

![Set algebra on customer activity](diagrams/set_operations.png)

Set algebra answers business questions directly:

| Expression | Meaning | Example question |
|------------|---------|------------------|
| `a & b` | intersection | Who was active in **both** months? |
| `a \| b` | union | Who was active in **either** month? |
| `a - b` | difference | Who **churned** (January but not February)? |
| `a ^ b` | symmetric difference | Who was active in **exactly one** month? |
| `a <= b` | subset | Are all required fields present? |
| `a.isdisjoint(b)` | no overlap | Do the training and test IDs overlap? |

The last row is an important ML check: if any customer ID appears in both your
training and test sets, your evaluation is contaminated (**data leakage**).

`frozenset` is the immutable, hashable version of a set — usable as a dictionary key.
Sets are unordered: never rely on their iteration order; `sorted(s)` when you need a
stable output (as every exercise in this lesson does).

---

## 8. Performance: list versus set and dict

| Operation | `list` | `set` / `dict` |
|-----------|--------|----------------|
| `x in collection` | O(n) | O(1) average |
| add an item | O(1) append | O(1) average |
| remove a given item | O(n) | O(1) average |
| keep order | yes | dict: insertion order; set: no |
| allow duplicates | yes | no |
| memory | smallest | larger (spare buckets) |

`examples.py` measures 200 lookups in a 100,000-item list against a set: the set is
thousands of times faster. If you test membership inside a loop, convert the
collection to a set first — this one change routinely turns hour-long scripts into
second-long ones. `first_duplicate` in the exercises is an O(n) algorithm only
because it remembers what it has seen in a set.

---

## 9. From words to numbers: vocabularies

![From raw text to model input](diagrams/vocabulary_pipeline.png)

Machine-learning models consume numbers, not words. Every NLP system — from a
spam filter to a large language model — begins with a **vocabulary**: a dictionary
that maps each token to an integer id.

1. **Count** tokens in the training corpus (`word_counts`).
2. **Build the vocabulary**: reserve ids for **special tokens** (`<pad>` = 0 for
   padding batches to equal length, `<unk>` = 1 for words never seen in training),
   then assign ids to tokens by descending frequency, dropping rare tokens below
   `min_count` to keep the model small.
3. **Encode** new text: `vocab.get(token, vocab["<unk>"])` — unknown words must not
   crash a production system.
4. **Decode** ids back to text with the inverted dictionary.
5. **Vectorise**: a **bag-of-words** vector counts how many times each vocabulary id
   occurs. It is the classic input to a text classifier (Module 13) and the
   ancestor of the embeddings you will use in Module 22.

Ties in frequency are broken alphabetically so the same corpus always produces the
same ids. **Reproducibility matters**: a model trained with one vocabulary is
useless with another.

Vocabulary size is an engineering trade-off for African languages. Swahili, Zulu and
Kinyarwanda are *agglutinative* — one word can carry subject, tense and object
(`nitakupenda`, "I will love you") — so word-level vocabularies explode and many
words are rare. That is the motivation for the **subword** tokenizers (BPE,
SentencePiece) you will study in Module 25. Their training loop is exactly the
counting-and-merging dictionary logic from this lesson.

---

## 10. Real-world use cases

- **Mobile money:** a dict from transaction code to record detects duplicate
  submissions in O(1); `first_duplicate` flags a re-used code.
- **Customer analytics:** sets of active customer IDs per month give retention
  (`&`), churn (`-`) and reach (`|`) in one line each.
- **Data validation:** `missing_fields` checks incoming JSON payloads (from USSD
  sessions or partner APIs) before they reach a model.
- **Market information systems:** group price reports by market, then aggregate
  count, total and average per market for a daily SMS bulletin.
- **NLP for local languages:** count words in farmer hotline transcripts, build a
  vocabulary and encode messages for a topic classifier.
- **Search and de-duplication:** Jaccard similarity between token sets finds
  near-duplicate support tickets or news articles.

---

## 11. Common mistakes

| Mistake | Fix |
|---------|-----|
| `{}` to create an empty set | `set()` |
| `d[key]` for an optional key → `KeyError` | `d.get(key, default)` |
| `if value in d` to search values | `in` tests keys; use `value in d.values()` (O(n)) |
| Using a list as a key | convert to a tuple |
| Changing a dict's size while looping over it | loop over `list(d)` or build a new dict |
| `counts[word] += 1` on a new word → `KeyError` | `counts.get(word, 0) + 1` |
| Relying on set iteration order in output or tests | `sorted(s)` |
| `v in big_list` inside a loop | `big_set = set(big_list)` once, before the loop |
| Rebuilding the vocabulary at inference time | save the training vocabulary and reuse it |

---

## 12. Exercises

Implement the functions in [`exercises.py`](exercises.py) and test with:

```bash
ACADEMY_TARGET=exercises pytest tests/test_m01_l06_dicts_and_sets.py
```

1. `word_counts(tokens)` — count tokens with a plain dict.
2. `build_vocabulary(tokens, min_count=1, specials=(PAD, UNK))` — token → id, specials
   first, then by frequency (ties alphabetical).
3. `encode(tokens, vocab, unk=UNK)` — tokens → ids with an unknown-token fallback.
4. `decode(ids, vocab)` — ids → tokens.
5. `bag_of_words(tokens, vocab, unk=UNK)` — a count vector of length `len(vocab)`.
6. `group_by(records, key)` — group dict records by one field.
7. `aggregate_sales(transactions)` — count, total and average per market.
8. `merge_counts(*counts)` — add count dictionaries together.
9. `invert(mapping)` — value → sorted list of keys.
10. `deep_get(data, path, default=None)` — safe nested lookup with a dotted path.
11. `missing_fields(record, required)` — required fields that are absent or `None`.
12. `jaccard_similarity(a, b)` — overlap of two token collections.
13. `active_in_all(*periods)` — IDs present in every period.
14. `first_duplicate(items)` — the first repeated item, in O(n).

**Challenge (not tested):** return to Lesson 05 and make `unique_in_order` O(n) for
hashable items using a set, while keeping the original order.

## 13. Summary

- A dict maps hashable keys to values; a set holds unique hashable items. Both are
  hash tables with O(1) average lookups.
- Use `d[key]` when absence is a bug and `d.get(key, default)` when it is normal.
- Dicts keep insertion order; sets have no order — sort before displaying.
- Counting, grouping, inverting and safe nested lookups are the building blocks of
  data pipelines.
- Set algebra expresses comparisons between groups — retention, churn, leakage
  checks — in a single operator.
- A vocabulary is just a dictionary, and it is the first layer of every NLP model.

## Further reading
- Python docs — *Mapping Types — dict* and *Set Types — set, frozenset*
- Python docs — *Glossary: hashable*
- Jurafsky & Martin, *Speech and Language Processing*, chapter 2 (words and tokens)
