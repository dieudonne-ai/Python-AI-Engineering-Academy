"""Build (and execute) the Jupyter notebook for each lesson.

Notebooks are generated from the cell specifications below so that their content
stays in sync with the lessons and is easy to review as plain Python in diffs.
Each notebook is executed top-to-bottom with ``nbclient``; a failing cell fails the
build, which guarantees every committed notebook actually runs.

Usage:
    python tools/build_notebooks.py              # build + execute all notebooks
    python tools/build_notebooks.py --no-execute # write notebooks without outputs
    python tools/build_notebooks.py --check      # execute only, do not write
    python tools/build_notebooks.py --only lesson-03  # a single lesson
"""

from __future__ import annotations

import argparse
from pathlib import Path

import nbformat
from nbclient import NotebookClient

ROOT = Path(__file__).resolve().parents[1]
M01 = ROOT / "modules" / "01-python-foundations"

# Self-check cell shared by every notebook: runs the learner's exercises against a
# few quick assertions without crashing on unimplemented stubs.
SELF_CHECK_TEMPLATE = """\
import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location("exercises", Path("exercises.py"))
exercises = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exercises)

checks = {checks}

for name, check in checks.items():
    try:
        check(exercises)
        print(f"PASS  {{name}}")
    except NotImplementedError:
        print(f"TODO  {{name}} (not implemented yet)")
    except AssertionError:
        print(f"FAIL  {{name}}")
"""

L01_CELLS: list[tuple[str, str]] = [
    (
        "md",
        "# Lesson 01 — Variables, Data Types and Operators\n\n"
        "Interactive companion to `lesson.md`. Run each cell with **Shift+Enter**, then "
        "change the values and run again. Predict the output *before* you run a cell.",
    ),
    ("md", "## 1. Names are bound to objects"),
    (
        "code",
        "balance = 1500\nsavings = balance\nprint(balance is savings, id(balance) == id(savings))\n"
        "balance = balance + 200\nprint(balance, savings, balance is savings)",
    ),
    (
        "code",
        "# Mutable objects: two names, one list\nprices = [100, 200]\nalias = prices\n"
        "alias.append(300)\nprices",
    ),
    ("md", "## 2. Core types\n\nUse `type()` and `isinstance()` to inspect values."),
    (
        "code",
        "for value in [42, 3.14, 'Habari', True, None, 2**100]:\n"
        "    print(repr(value), '->', type(value).__name__)\n"
        "print(isinstance(True, int))  # bool is a subclass of int",
    ),
    ("md", "## 3. Floating point vs `Decimal`"),
    (
        "code",
        "import math\nfrom decimal import Decimal\n\n"
        "print(0.1 + 0.2, 0.1 + 0.2 == 0.3, math.isclose(0.1 + 0.2, 0.3))\n"
        "print(Decimal('0.1') + Decimal('0.2'))\nprint(Decimal(0.1))  # captures the float error",
    ),
    ("md", "## 4. Operators and precedence\n\n**Predict first**, then run."),
    (
        "code",
        "print(17 / 5, 17 // 5, 17 % 5, 2 ** 10)\nprint(-7 // 2)\nprint(-2 ** 2)\n"
        "bmi = 23.1\nprint(18.5 <= bmi < 25)\nprint('' or 'Anonymous')",
    ),
    ("md", "## 5. Cleaning and converting real-world values"),
    (
        "code",
        "raw = '1,250.50 KES'\ncleaned = raw.replace('KES', '').replace(',', '').strip()\n"
        "amount = Decimal(cleaned)\namount, type(amount)",
    ),
    ("md", "## 6. Worked example — mobile-money transfer fee"),
    (
        "code",
        "from decimal import ROUND_HALF_UP\n\nRATE, MIN_FEE, MAX_FEE = Decimal('0.015'), "
        "Decimal('10'), Decimal('250')\n\n"
        "for amount in [Decimal('300'), Decimal('1250.00'), Decimal('50000')]:\n"
        "    fee = max(MIN_FEE, min(amount * RATE, MAX_FEE))\n"
        "    fee = fee.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)\n"
        "    print(f'{amount:>9} -> fee {fee:>7} total {amount + fee:>9}')",
    ),
    (
        "md",
        "## 7. Check your exercises\n\nImplement the functions in `exercises.py`, save the "
        "file, then re-run the cell below (restart the kernel if you changed the file).",
    ),
    (
        "code",
        SELF_CHECK_TEMPLATE.format(
            checks="{\n"
            '    "celsius_to_fahrenheit": lambda m: assert_(m.celsius_to_fahrenheit(100) == 212),\n'
            '    "split_minutes": lambda m: assert_(m.split_minutes(135) == (2, 15)),\n'
            '    "bmi": lambda m: assert_(m.bmi(70, 1.75) == 22.9),\n'
            '    "transfer_fee": lambda m: assert_(\n'
            '        m.transfer_fee(Decimal("1250.00")) == Decimal("18.75")\n'
            "    ),\n"
            '    "parse_amount": lambda m: assert_(\n'
            '        m.parse_amount("1,250.50 KES") == Decimal("1250.50")\n'
            "    ),\n"
            "}"
        ),
    ),
]

L02_CELLS: list[tuple[str, str]] = [
    (
        "md",
        "# Lesson 02 — Control Flow: Conditions and Loops\n\n"
        "Interactive companion to `lesson.md`. Predict, run, modify, repeat.",
    ),
    ("md", "## 1. `if` / `elif` / `else`"),
    (
        "code",
        "def loan_decision(score, income):\n"
        "    if score >= 700 and income >= 50_000:\n        return 'approve'\n"
        "    elif score >= 600:\n        return 'review'\n    else:\n        return 'decline'\n\n"
        "for applicant in [(720, 80_000), (720, 20_000), (610, 90_000), (450, 10_000)]:\n"
        "    print(applicant, '->', loan_decision(*applicant))",
    ),
    ("md", "## 2. Truthiness — which of these are falsy?"),
    (
        "code",
        "for value in [0, 0.0, '', '0', [], [0], None, 'False', {}]:\n"
        "    print(f'{value!r:>7} -> {bool(value)}')",
    ),
    ("md", "## 3. `for`, `range`, `enumerate`, `zip`"),
    (
        "code",
        "print(list(range(10, 0, -3)))\ncities = ['Accra', 'Lagos', 'Nairobi']\n"
        "temps = [31, 29, 22]\n"
        "for i, (city, t) in enumerate(zip(cities, temps), start=1):\n"
        "    print(i, city, t)",
    ),
    ("md", "## 4. `while` — how long until savings double at 1 % a month?"),
    (
        "code",
        "balance, months = 10_000.0, 0\nwhile balance < 20_000:\n    balance *= 1.01\n"
        "    months += 1\nmonths, round(balance, 2)",
    ),
    ("md", "## 5. `break`, `continue` and loop `else`"),
    (
        "code",
        "for amount in [120, -5, 300, 40]:\n    if amount < 0:\n        continue\n"
        "    if amount > 50_000:\n        print('suspicious', amount)\n        break\n"
        "else:\n    print('no suspicious transactions')",
    ),
    (
        "md",
        "## 6. Early stopping\n\nChange `patience` and the losses and observe when "
        "training would stop.",
    ),
    (
        "code",
        "val_losses = [0.92, 0.71, 0.65, 0.66, 0.60, 0.63, 0.64, 0.66]\npatience = 3\n\n"
        "best, waited = float('inf'), 0\nfor epoch, loss in enumerate(val_losses):\n"
        "    if loss < best:\n        best, waited = loss, 0\n    else:\n        waited += 1\n"
        "        if waited >= patience:\n            print('stop at epoch', epoch)\n"
        "            break\nelse:\n    print('trained all epochs')\nprint('best loss', best)",
    ),
    ("md", "## 7. A first taste of gradient descent"),
    (
        "code",
        "x, lr = 0.0, 0.1\nfor step in range(1, 1000):\n    grad = 2 * (x - 3)  # d/dx (x-3)^2\n"
        "    new_x = x - lr * grad\n    if abs(new_x - x) < 1e-6:\n        break\n    x = new_x\n"
        "print(f'converged to x = {new_x:.5f} after {step} steps')",
    ),
    ("md", "## 8. Check your exercises"),
    (
        "code",
        SELF_CHECK_TEMPLATE.format(
            checks="{\n"
            '    "fizzbuzz": lambda m: assert_(m.fizzbuzz(5)[-1] == "Buzz"),\n'
            '    "grade": lambda m: assert_(m.grade(72) == "B"),\n'
            '    "electricity_bill": lambda m: assert_(m.electricity_bill(60) == 800.0),\n'
            '    "early_stopping_epoch": lambda m: assert_(\n'
            "        m.early_stopping_epoch([1.0, 0.9, 0.95, 0.97], 2) == 3\n"
            "    ),\n"
            '    "is_prime": lambda m: assert_(m.is_prime(97) and not m.is_prime(91)),\n'
            "}"
        ),
    ),
]

L03_CELLS: list[tuple[str, str]] = [
    (
        "md",
        "# Lesson 03 — Functions, Scope and Docstrings\n\n"
        "Interactive companion to `lesson.md`. Predict the output of each cell *before* "
        "running it.",
    ),
    ("md", "## 1. Defaults and keyword arguments"),
    (
        "code",
        "def mobile_money_fee(amount, rate=0.01, minimum=50.0):\n"
        '    """Return a percentage fee with a minimum floor."""\n'
        "    return max(amount * rate, minimum)\n\n"
        "print(mobile_money_fee(10_000))\nprint(mobile_money_fee(1_000))\n"
        "print(mobile_money_fee(10_000, rate=0.02))\nhelp(mobile_money_fee)",
    ),
    ("md", "## 2. `*args`, `**kwargs` and keyword-only parameters"),
    (
        "code",
        "def describe(name, /, *readings, unit='mm', **metadata):\n"
        "    avg = sum(readings) / len(readings) if readings else 0.0\n"
        "    return f'{name}: mean {avg:.1f} {unit}, metadata={metadata}'\n\n"
        "print(describe('Kisumu', 12.0, 30.5, 8.0, region='Nyanza'))\n"
        "print(describe('Gulu', *[4.0, 6.0], **{'unit': 'inches'}))",
    ),
    ("md", "## 3. The mutable default trap — run this cell twice"),
    (
        "code",
        "def buggy_append(value, readings=[]):\n    readings.append(value)\n"
        "    return readings\n\nprint(buggy_append(1))\nprint(buggy_append(2))  # surprise!\n"
        "print(buggy_append.__defaults__)  # the shared list lives here",
    ),
    ("md", "## 4. Scope: why does this fail?"),
    (
        "code",
        "count = 0\n\ndef increment():\n    count += 1\n\ntry:\n    increment()\n"
        "except UnboundLocalError as error:\n    print('UnboundLocalError:', error)",
    ),
    ("md", "## 5. Functions as values: an activation registry"),
    (
        "code",
        "import math\n\nACTIVATIONS = {\n    'relu': lambda x: max(0.0, x),\n"
        "    'sigmoid': lambda x: 1 / (1 + math.exp(-x)),\n    'tanh': math.tanh,\n}\n"
        "for name, f in ACTIVATIONS.items():\n"
        "    print(f'{name:>8}', [round(f(x), 3) for x in (-2, -0.5, 0, 0.5, 2)])",
    ),
    ("md", "## 6. Closures: threshold classifiers\n\nTry other thresholds."),
    (
        "code",
        "def make_threshold_classifier(threshold):\n    def classify(p):\n"
        "        return int(p >= threshold)\n    return classify\n\n"
        "probabilities = [0.15, 0.35, 0.55, 0.92]\n"
        "for t in (0.3, 0.5, 0.9):\n    clf = make_threshold_classifier(t)\n"
        "    print(t, [clf(p) for p in probabilities])",
    ),
    ("md", "## 7. Composition: a tiny preprocessing pipeline"),
    (
        "code",
        "steps = [str.strip, str.lower, lambda s: s.replace('!', '')]\n"
        "text = '  Mvua ITANYESHA kesho!! '\nfor step in steps:\n    text = step(text)\n"
        "print(repr(text))",
    ),
    ("md", "## 8. Docstring examples are tests"),
    (
        "code",
        "import doctest\n\ndef compound_interest(principal, annual_rate, years):\n"
        '    """Return the balance with annual compounding.\n\n'
        "    >>> compound_interest(1000, 0.1, 2)\n    1210.0\n"
        '    """\n'
        "    return round(principal * (1 + annual_rate) ** years, 2)\n\n"
        "doctest.run_docstring_examples(compound_interest, globals(), verbose=True)",
    ),
    ("md", "## 9. Check your exercises"),
    (
        "code",
        SELF_CHECK_TEMPLATE.format(
            checks="{\n"
            '    "mobile_money_fee": lambda m: assert_(m.mobile_money_fee(10_000) == 100.0),\n'
            '    "summary_stats": lambda m: assert_(m.summary_stats([2, 4, 9]) == (2, 9, 5.0)),\n'
            '    "append_reading": lambda m: assert_(\n'
            "        m.append_reading(1) == [1] and m.append_reading(2) == [2]\n"
            "    ),\n"
            '    "make_converter": lambda m: assert_(m.make_converter(129.5)(10) == 1295.0),\n'
            '    "compose": lambda m: assert_(m.compose(str.upper, str.strip)(" ok ") == "OK"),\n'
            '    "normalise": lambda m: assert_(m.normalise([10, 20, 30]) == [0.0, 0.5, 1.0]),\n'
            "}"
        ),
    ),
]

L04_CELLS: list[tuple[str, str]] = [
    (
        "md",
        "# Lesson 04 — Strings and Text Processing\n\n"
        "Interactive companion to `lesson.md`. Edit the sample texts with messages in "
        "languages you know.",
    ),
    ("md", "## 1. Indexing and slicing"),
    (
        "code",
        "city = 'NAIROBI'\nprint(city[0], city[-1], city[2:5], city[::-1])\n"
        "for i, ch in enumerate(city):\n    print(i, i - len(city), ch)",
    ),
    ("md", "## 2. `split()` vs `split(' ')`"),
    (
        "code",
        "messy = '  maize   beans  sorghum '\nprint(messy.split())\nprint(messy.split(' '))",
    ),
    ("md", "## 3. Format specs — a training log"),
    (
        "code",
        "history = [(1, 0.693147, 0.50), (5, 0.301, 0.871), (10, 0.12345, 0.9481)]\n"
        "for epoch, loss, acc in history:\n"
        "    print(f'epoch {epoch:3d} | loss {loss:.4f} | acc {acc:.2%}')\n"
        "print(f'{1234567.891:,.2f}', f'{0.000123:.2e}', f'{7:03d}', f\"{'x':^7}|\")",
    ),
    ("md", "## 4. Characters, code points and bytes"),
    (
        "code",
        "for ch in ['A', 'é', 'ŋ', '₦', 'ɛ', 'ሰ']:\n    data = ch.encode('utf-8')\n"
        "    print(f'{ch!r:>5} U+{ord(ch):04X} {len(data)} byte(s) {data.hex(\" \")}')\n"
        "print('mojibake:', 'é'.encode('utf-8').decode('latin-1'))",
    ),
    ("md", "## 5. Normalisation: two ways to write é"),
    (
        "code",
        "import unicodedata\n\ncomposed, decomposed = '\\u00e9', 'e\\u0301'\n"
        "print(composed, decomposed, composed == decomposed, len(composed), len(decomposed))\n"
        "nfc = lambda s: unicodedata.normalize('NFC', s)\nprint(nfc(composed) == nfc(decomposed))\n"
        "for ch in unicodedata.normalize('NFD', 'Ọ̀'):\n"
        "    print(f'U+{ord(ch):04X}', unicodedata.name(ch))",
    ),
    ("md", "## 6. A cleaning pipeline that respects tone marks"),
    (
        "code",
        "def clean(text):\n    text = unicodedata.normalize('NFC', text).casefold()\n"
        "    text = ''.join(\n"
        "        ch if ch.isalnum() or ch.isspace() or unicodedata.combining(ch) else ' '\n"
        "        for ch in text\n    )\n    return ' '.join(text.split())\n\n"
        "for sms in ['  Habari!! Mvua ITANYESHA kesho   ', 'Ẹ kú àárọ̀! Ọjà wà ní Òṣogbo.']:\n"
        "    print(repr(clean(sms)))",
    ),
    ("md", "## 7. SMS cost: GSM-7 vs Unicode"),
    (
        "code",
        "for text in ['Mvua kesho', 'Bei ni ₦500', 'a' * 161]:\n"
        "    gsm = all(ord(ch) < 128 for ch in text)  # rough check; see exercises\n"
        "    limit = 160 if gsm else 70\n"
        '    print(f\'{len(text):4d} chars, {"GSM-7" if gsm else "UCS-2"}, \'\n'
        "          f'single-SMS limit {limit}')",
    ),
    ("md", "## 8. Character trigrams for language identification"),
    (
        "code",
        "def trigrams(text):\n    text = f' {clean(text)} '\n"
        "    return {text[i:i + 3] for i in range(len(text) - 2)}\n\n"
        "swahili = trigrams('habari ya asubuhi mvua itanyesha kesho')\n"
        "english = trigrams('good morning it will rain tomorrow')\n"
        "query = trigrams('mvua ya kesho')\n"
        "print('overlap with Swahili:', len(query & swahili))\n"
        "print('overlap with English:', len(query & english))",
    ),
    ("md", "## 9. Check your exercises"),
    (
        "code",
        SELF_CHECK_TEMPLATE.format(
            checks="{\n"
            '    "clean_text": lambda m: assert_(m.clean_text("  Hi!! THERE ") == "hi there"),\n'
            '    "strip_accents": lambda m: assert_(m.strip_accents("Òṣogbo") == "Osogbo"),\n'
            '    "char_ngrams": lambda m: assert_(m.char_ngrams("habari", 3)[0] == "hab"),\n'
            '    "normalise_phone": lambda m: assert_(\n'
            '        m.normalise_phone("0712 345 678") == "+254712345678"\n'
            "    ),\n"
            '    "sms_segments": lambda m: assert_(m.sms_segments("₦" * 71) == 2),\n'
            "}"
        ),
    ),
]

L05_CELLS: list[tuple[str, str]] = [
    (
        "md",
        "# Lesson 05 — Lists and Tuples\n\n"
        "Interactive companion to `lesson.md`. Predict each output before running the cell, "
        "then change the data (try your own market's prices!) and run it again.",
    ),
    ("md", "## 1. Lists are mutable, tuples are not"),
    (
        "code",
        "prices = [3200, 2950, 3400, 3100]  # maize, KES per bag\n"
        "record = ('Kisumu', 'maize', 3200)\n"
        "prices[0] = 3250\nprint(prices)\n"
        "try:\n    record[2] = 3250\nexcept TypeError as error:\n    print('TypeError:', error)",
    ),
    ("md", "## 2. Slicing a price series"),
    (
        "code",
        "week = [102, 104, 103, 107, 110, 108, 111]\n"
        "print(week[:3], week[-3:], week[::2], week[::-1])\n"
        "windows = [week[i : i + 3] for i in range(len(week) - 2)]\n"
        "print(windows)",
    ),
    ("md", "## 3. Mutating methods return `None`"),
    (
        "code",
        "basket = ['rice', 'maize', 'beans']\n"
        "result = basket.sort()\n"
        "print('sort() returned', result, '-> basket =', basket)\n"
        "print('sorted() returns a new list:', sorted(['teff', 'Maize', 'beans'], key=str.lower))",
    ),
    ("md", "## 4. Aliasing and copies\n\nPredict all three lines before running."),
    (
        "code",
        "import copy\n\n"
        "grid = [[1, 2], [3, 4]]\n"
        "alias, shallow, deep = grid, grid.copy(), copy.deepcopy(grid)\n"
        "grid[0].append(9)\n"
        "print('alias  ', alias)\nprint('shallow', shallow)\nprint('deep   ', deep)",
    ),
    (
        "code",
        "wrong = [[0] * 3] * 2\nwrong[0][0] = 1\n"
        "right = [[0] * 3 for _ in range(2)]\nright[0][0] = 1\n"
        "print(wrong, right)",
    ),
    ("md", "## 5. Unpacking and sorting records"),
    (
        "code",
        "markets = [('Kisumu', 3200), ('Eldoret', 2900), ('Nakuru', 3350), ('Kitale', 3200)]\n"
        "for name, price in sorted(markets, key=lambda r: (-r[1], r[0])):\n"
        "    print(f'{name:<8} {price:>6,}')\n"
        "first, *rest = markets\nprint('first:', first, '| others:', len(rest))",
    ),
    ("md", "## 6. Moving average: naive versus running sum"),
    (
        "code",
        "import timeit\n\n\n"
        "def sma_naive(xs, w):\n"
        "    return [sum(xs[i : i + w]) / w for i in range(len(xs) - w + 1)]\n\n\n"
        "def sma_running(xs, w):\n"
        "    total = sum(xs[:w])\n    out = [total / w]\n"
        "    for i in range(w, len(xs)):\n"
        "        total += xs[i] - xs[i - w]\n        out.append(total / w)\n    return out\n\n\n"
        "series = list(range(5_000))\n"
        "assert sma_naive(series, 50) == sma_running(series, 50)\n"
        "for fn in (sma_naive, sma_running):\n"
        "    seconds = timeit.timeit(lambda: fn(series, 50), number=5)\n"
        "    print(f'{fn.__name__:<12} {seconds * 1000:7.1f} ms')",
    ),
    ("md", "## 7. Mini-batches and a chronological split"),
    (
        "code",
        "days = [f'd{i}' for i in range(1, 11)]\n"
        "batches = [days[i : i + 3] for i in range(0, len(days), 3)]\n"
        "print('batches:', batches)\n"
        "n_test = round(len(days) * 0.2)\n"
        "train, test = days[:-n_test], days[-n_test:]\n"
        "print('train:', train)\nprint('test: ', test)",
    ),
    ("md", "## 8. Check your exercises"),
    (
        "code",
        SELF_CHECK_TEMPLATE.format(
            checks="{\n"
            '    "moving_average": lambda m: assert_(\n'
            "        m.moving_average([100, 102, 104, 103], 2) == [101.0, 103.0, 103.5]\n"
            "    ),\n"
            '    "price_range": lambda m: assert_(m.price_range([5, 9, 2]) == (2, 9, 7)),\n'
            '    "chunk": lambda m: assert_(m.chunk([1, 2, 3], 2) == [[1, 2], [3]]),\n'
            '    "rotate": lambda m: assert_(m.rotate([1, 2, 3], 1) == [3, 1, 2]),\n'
            '    "merge_sorted": lambda m: assert_(m.merge_sorted([1], [0, 2]) == [0, 1, 2]),\n'
            "}"
        ),
    ),
]

L06_CELLS: list[tuple[str, str]] = [
    (
        "md",
        "# Lesson 06 — Dictionaries and Sets\n\n"
        "Interactive companion to `lesson.md`. Predict each output first, then experiment: "
        "add your own SMS messages, markets and customer IDs.",
    ),
    ("md", "## 1. `d[key]` versus `d.get(key, default)`"),
    (
        "code",
        "customer = {'name': 'Amina', 'phone': '+254712345678', 'balance': 1500}\n"
        "print(customer['name'], customer.get('email'), customer.get('email', 'n/a'))\n"
        "try:\n    customer['email']\nexcept KeyError as error:\n    print('KeyError:', error)",
    ),
    ("md", "## 2. Counting and grouping"),
    (
        "code",
        "words = 'mvua itanyesha kesho mvua kubwa kesho asubuhi mvua'.split()\n"
        "counts = {}\nfor word in words:\n    counts[word] = counts.get(word, 0) + 1\n"
        "print(counts)\n\n"
        "transactions = [('Kisumu', 100), ('Nakuru', 50), ('Kisumu', 300)]\n"
        "by_market = {}\nfor market, amount in transactions:\n"
        "    by_market.setdefault(market, []).append(amount)\n"
        "print(by_market)",
    ),
    ("md", "## 3. Hashable keys\n\nWhich of these lines fail, and why?"),
    (
        "code",
        "for key in [('Kisumu', 'maize'), 'mvua', 42, frozenset({'a'}), ['a', 'list'], {'a': 1}]:\n"
        "    try:\n        {key: True}\n        print(f'{key!r:<24} hashable')\n"
        "    except TypeError:\n        print(f'{key!r:<24} NOT hashable')",
    ),
    ("md", "## 4. Set algebra on customer activity"),
    (
        "code",
        "january = {'A01', 'A02', 'A03', 'A04'}\nfebruary = {'A02', 'A04', 'A05'}\n"
        "print('retained:', sorted(january & february))\n"
        "print('churned: ', sorted(january - february))\n"
        "print('new:     ', sorted(february - january))\n"
        "retention = len(january & february) / len(january)\n"
        "print(f'retention rate: {retention:.0%}')",
    ),
    (
        "md",
        "## 5. Leakage check: do train and test share customers?\n\n"
        "`isdisjoint` answers in one call.",
    ),
    (
        "code",
        "train_ids = {'A01', 'A02', 'A03'}\ntest_ids = {'A03', 'A09'}\n"
        "print('disjoint:', train_ids.isdisjoint(test_ids))\n"
        "print('leaked IDs:', sorted(train_ids & test_ids))",
    ),
    ("md", "## 6. List versus set membership"),
    (
        "code",
        "import timeit\n\n"
        "ids = list(range(100_000))\nid_set = set(ids)\n"
        "for name, collection in [('list', ids), ('set', id_set)]:\n"
        "    seconds = timeit.timeit(lambda: 99_999 in collection, number=200)\n"
        "    print(f'{name:<4} {seconds * 1000:9.3f} ms')",
    ),
    ("md", "## 7. A vocabulary, encoding and bag-of-words"),
    (
        "code",
        "corpus = ['mvua kesho', 'mvua kubwa kesho', 'jua kali']\n"
        "counts = {}\nfor sms in corpus:\n    for token in sms.split():\n"
        "        counts[token] = counts.get(token, 0) + 1\n"
        "vocab = {'<pad>': 0, '<unk>': 1}\n"
        "for token, _ in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])):\n"
        "    vocab[token] = len(vocab)\n"
        "ids = [vocab.get(t, vocab['<unk>']) for t in 'mvua leo'.split()]\n"
        "bow = [0] * len(vocab)\nfor i in ids:\n    bow[i] += 1\n"
        "print(vocab)\nprint('ids:', ids, '| bag of words:', bow)",
    ),
    ("md", "## 8. Check your exercises"),
    (
        "code",
        SELF_CHECK_TEMPLATE.format(
            checks="{\n"
            '    "word_counts": lambda m: assert_(m.word_counts("aba") == {"a": 2, "b": 1}),\n'
            '    "encode": lambda m: assert_(m.encode("x?", {"<unk>": 0, "x": 1}) == [1, 0]),\n'
            '    "jaccard": lambda m: assert_(m.jaccard_similarity("ab", "bc") == 0.3333),\n'
            '    "deep_get": lambda m: assert_(m.deep_get({"a": {"b": 1}}, "a.b") == 1),\n'
            '    "first_duplicate": lambda m: assert_(m.first_duplicate([1, 2, 1]) == 1),\n'
            "}"
        ),
    ),
]

L07_CELLS: list[tuple[str, str]] = [
    (
        "md",
        "# Lesson 07 — Errors and Exceptions\n\n"
        "Interactive companion to `lesson.md`. Predict what each cell prints, run it with "
        "**Shift+Enter**, then break things on purpose and read the error.",
    ),
    ("md", "## 1. Reading a traceback\n\nRead the printed traceback from the bottom up."),
    (
        "code",
        "import traceback\n\n\ndef average(values):\n    return sum(values) / len(values)\n\n\n"
        "try:\n    average([])\nexcept ZeroDivisionError:\n"
        "    print(traceback.format_exc(limit=-1))",
    ),
    ("md", "## 2. Common exceptions and the hierarchy"),
    (
        "code",
        "attempts = {\n    \"int('12a')\": lambda: int('12a'),\n"
        "    \"'5' + 5\": lambda: '5' + 5,\n    \"[1, 2][5]\": lambda: [1, 2][5],\n"
        "    \"{'a': 1}['b']\": lambda: {'a': 1}['b'],\n    '10 / 0': lambda: 10 / 0,\n}\n"
        "for code, attempt in attempts.items():\n    try:\n        attempt()\n"
        "    except Exception as error:\n"
        "        parents = [c.__name__ for c in type(error).__mro__[1:-2]]\n"
        "        print(f'{code:<15} {type(error).__name__:<18} parents: {parents}')",
    ),
    (
        "code",
        "from decimal import InvalidOperation\n\n"
        "print('KeyError is a LookupError:', issubclass(KeyError, LookupError))\n"
        "print('TimeoutError is an OSError:', issubclass(TimeoutError, OSError))\n"
        "print('InvalidOperation is a ValueError:', issubclass(InvalidOperation, ValueError))\n"
        "print('KeyboardInterrupt is an Exception:', issubclass(KeyboardInterrupt, Exception))",
    ),
    ("md", "## 3. `try` / `except` / `else` / `finally`"),
    (
        "code",
        "from decimal import Decimal\n\n\ndef convert(raw):\n    try:\n"
        "        amount = Decimal(raw)\n    except InvalidOperation:\n"
        "        print(f'{raw!r}: not a number')\n    else:\n"
        "        print(f'{raw!r}: parsed {amount}')\n    finally:\n"
        "        print('   (finally ran)')\n\n\n"
        "for raw in ['1500.50', 'elfu moja']:\n    convert(raw)",
    ),
    ("md", "## 4. Custom exceptions and chaining"),
    (
        "code",
        "class RecordError(ValueError):\n    pass  # a record could not be parsed\n\n\n"
        "def parse_line(line):\n    code, raw = line.split(',')\n    try:\n"
        "        return code, Decimal(raw)\n    except InvalidOperation as error:\n"
        "        raise RecordError(f'bad amount in record {code!r}') from error\n\n\n"
        "try:\n    parse_line('QK7X2,lots')\nexcept ValueError as error:  # still a ValueError!\n"
        "    print(repr(error))\n    print('cause:', repr(error.__cause__))",
    ),
    ("md", "## 5. Quarantine bad rows and monitor the error rate"),
    (
        "code",
        "lines = ['QK1,1500', 'QK2,abc', 'QK3,250', 'broken', 'QK5,-3']\n"
        "good, bad = [], []\nfor number, line in enumerate(lines, start=1):\n    try:\n"
        "        code, raw = line.split(',')\n        amount = Decimal(raw)\n"
        "        if amount <= 0:\n            raise ValueError('amount must be positive')\n"
        "    except (ValueError, InvalidOperation) as error:\n"
        "        bad.append((number, type(error).__name__, str(error)[:40]))\n    else:\n"
        "        good.append((code, amount))\n"
        "print('good:', good)\nfor row in bad:\n    print('bad :', row)\n"
        "print(f'error rate: {len(bad) / len(lines):.0%}')",
    ),
    ("md", "## 6. Retry with exponential backoff\n\nOnly transient errors are retried."),
    (
        "code",
        "calls = 0\n\n\ndef call_gateway():\n    global calls\n    calls += 1\n"
        "    if calls < 3:\n        raise TimeoutError(f'timeout on call {calls}')\n"
        "    return 'delivered'\n\n\n"
        "for attempt in range(4):\n    try:\n        print(call_gateway())\n        break\n"
        "    except (ConnectionError, TimeoutError) as error:\n"
        "        print(f'{error}; waiting {0.5 * 2**attempt:.1f}s (simulated)')",
    ),
    ("md", "## 7. Check your exercises"),
    (
        "code",
        SELF_CHECK_TEMPLATE.format(
            checks="{\n"
            '    "safe_divide": lambda m: assert_(m.safe_divide(1, 0, default=0) == 0),\n'
            '    "to_int_or_none": lambda m: assert_(m.to_int_or_none("x") is None),\n'
            '    "parse_amount": lambda m: assert_(m.parse_amount("KES 1,500") == Decimal(1500)),\n'
            '    "classify": lambda m: assert_(m.classify_exception(TimeoutError()) == "retry"),\n'
            '    "first_valid": lambda m: assert_(m.first_valid(["x", "2"], int) == 2),\n'
            "}"
        ),
    ),
]

L08_CELLS: list[tuple[str, str]] = [
    (
        "md",
        "# Lesson 08 — Files, Paths, CSV and JSON\n\n"
        "Interactive companion to `lesson.md`. Every cell works inside a temporary folder, "
        "so you can experiment freely without cluttering the project.",
    ),
    (
        "code",
        "import csv\nimport json\nimport tempfile\nfrom pathlib import Path\n\n"
        "workdir = Path(tempfile.mkdtemp())\nprint('working in a temporary folder:', workdir.name)",
    ),
    ("md", "## 1. Paths are objects"),
    (
        "code",
        "report = workdir / 'reports' / '2024' / 'maize_prices.final.csv'\n"
        "print('name  :', report.name)\nprint('stem  :', report.stem)\n"
        "print('suffix:', report.suffix, report.suffixes)\n"
        "print('parent:', report.parent.relative_to(workdir).as_posix())\n"
        "print('json  :', report.with_suffix('.json').name)\n"
        "report.parent.mkdir(parents=True, exist_ok=True)\n"
        "print('created:', report.parent.is_dir())",
    ),
    ("md", "## 2. Text files: modes and UTF-8"),
    (
        "code",
        "sms = workdir / 'sms.txt'\n"
        "with open(sms, 'w', encoding='utf-8') as f:\n"
        "    f.write('Bei ya mahindi leo ni 42\\n')\n    f.write('ሰላም — ዋጋ 30 ብር\\n')\n"
        "with open(sms, 'a', encoding='utf-8') as f:\n    f.write('mwisho\\n')\n"
        "with open(sms, encoding='utf-8') as f:\n    for number, line in enumerate(f, start=1):\n"
        "        print(number, line.rstrip())\n"
        "print(sms.stat().st_size, 'bytes on disk')",
    ),
    (
        "code",
        "# What happens when the wrong encoding is used to READ a UTF-8 file?\n"
        "print(sms.read_bytes().decode('latin-1').splitlines()[1])",
    ),
    ("md", "## 3. CSV: never split on commas yourself"),
    (
        "code",
        "prices = workdir / 'prices.csv'\n"
        "rows = [\n    {'market': 'Kisumu', 'crop': 'maize', 'price': 42},\n"
        "    {'market': 'Nakuru', 'crop': 'beans, red', 'price': 110},\n]\n"
        "with open(prices, 'w', encoding='utf-8', newline='') as f:\n"
        "    writer = csv.DictWriter(f, fieldnames=['market', 'crop', 'price'])\n"
        "    writer.writeheader()\n    writer.writerows(rows)\n"
        "text = prices.read_text(encoding='utf-8')\nprint(text)\n"
        "print('naive split:', text.splitlines()[2].split(','))\n"
        "with open(prices, encoding='utf-8', newline='') as f:\n"
        "    print('DictReader :', list(csv.DictReader(f))[1])",
    ),
    ("md", "## 4. JSON round trips — what survives?"),
    (
        "code",
        "data = {'labels': ('ok', 'fraud'), 1: 'one', 'note': 'ሰላም', 'owner': None}\n"
        "text = json.dumps(data, ensure_ascii=False)\nprint(text)\n"
        "back = json.loads(text)\nprint(back)\nprint('equal after round trip?', back == data)",
    ),
    (
        "code",
        "try:\n    json.loads('{\"threshold\": 0.8,}')\n"
        "except json.JSONDecodeError as error:\n"
        "    print(f'{error.msg} (line {error.lineno}, column {error.colno})')",
    ),
    ("md", "## 5. JSON Lines: an append-only prediction log"),
    (
        "code",
        "log = workdir / 'predictions.jsonl'\n"
        "for tx, label, score in [('QK1', 'ok', 0.03), ('QK2', 'fraud', 0.97)]:\n"
        "    with open(log, 'a', encoding='utf-8') as f:\n"
        "        f.write(json.dumps({'tx': tx, 'label': label, 'score': score}) + '\\n')\n"
        "print(log.read_text(encoding='utf-8'))\n"
        "with open(log, encoding='utf-8') as f:\n"
        "    print([json.loads(line)['tx'] for line in f if json.loads(line)['score'] > 0.5])",
    ),
    ("md", "## 6. Fingerprints: one changed byte, a completely different hash"),
    (
        "code",
        "import hashlib\n\n"
        "for content in [b'market,price\\nKisumu,42\\n', b'market,price\\nKisumu,43\\n']:\n"
        "    print(hashlib.sha256(content).hexdigest()[:32])",
    ),
    ("md", "## 7. Check your exercises"),
    (
        "code",
        SELF_CHECK_TEMPLATE.format(
            checks="{\n"
            '    "write/read lines": lambda m: assert_(\n'
            '        m.write_lines(workdir / "t.txt", ["a", "", "b"]) == 3\n'
            '        and m.read_lines(workdir / "t.txt") == ["a", "b"]\n'
            "    ),\n"
            '    "load_json": lambda m: assert_(m.load_json(workdir / "no.json", {}) == {}),\n'
            '    "find_files": lambda m: assert_(m.find_files(workdir, "csv") == ["prices.csv"]),\n'
            "}"
        ),
    ),
]

ASSERT_HELPER = (
    "from decimal import Decimal\n\n\ndef assert_(condition):\n"
    '    """Small helper so checks can be written as lambdas."""\n'
    "    if not condition:\n        raise AssertionError"
)

NOTEBOOKS: dict[Path, list[tuple[str, str]]] = {
    M01 / "lesson-01-variables-and-types" / "notebook.ipynb": L01_CELLS,
    M01 / "lesson-02-control-flow" / "notebook.ipynb": L02_CELLS,
    M01 / "lesson-03-functions" / "notebook.ipynb": L03_CELLS,
    M01 / "lesson-04-strings" / "notebook.ipynb": L04_CELLS,
    M01 / "lesson-05-lists-and-tuples" / "notebook.ipynb": L05_CELLS,
    M01 / "lesson-06-dicts-and-sets" / "notebook.ipynb": L06_CELLS,
    M01 / "lesson-07-errors-and-exceptions" / "notebook.ipynb": L07_CELLS,
    M01 / "lesson-08-files-csv-json" / "notebook.ipynb": L08_CELLS,
}


def make_notebook(cells: list[tuple[str, str]]) -> nbformat.NotebookNode:
    nb = nbformat.v4.new_notebook()
    nb.metadata["kernelspec"] = {
        "name": "python3",
        "display_name": "Python 3",
        "language": "python",
    }
    nb.metadata["language_info"] = {"name": "python"}
    for kind, source in cells:
        if kind == "md":
            nb.cells.append(nbformat.v4.new_markdown_cell(source))
        else:
            # Insert the assertion helper right before each self-check cell.
            if "exercises.py" in source:
                nb.cells.append(nbformat.v4.new_code_cell(ASSERT_HELPER))
            nb.cells.append(nbformat.v4.new_code_cell(source))
    return nb


def execute(nb: nbformat.NotebookNode, workdir: Path) -> None:
    NotebookClient(
        nb, timeout=120, kernel_name="python3", resources={"metadata": {"path": workdir}}
    ).execute()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-execute", action="store_true", help="skip execution")
    parser.add_argument("--check", action="store_true", help="execute without writing files")
    parser.add_argument(
        "--only",
        metavar="TEXT",
        help="only process notebooks whose path contains TEXT (e.g. lesson-03)",
    )
    args = parser.parse_args()

    for path, cells in NOTEBOOKS.items():
        if args.only and args.only not in str(path):
            continue
        nb = make_notebook(cells)
        if not args.no_execute:
            execute(nb, path.parent)
        if args.check:
            print(f"ok    {path.relative_to(ROOT)}")
            continue
        nbformat.validate(nb)
        nbformat.write(nb, path)
        print(f"wrote {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
