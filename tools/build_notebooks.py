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

ASSERT_HELPER = (
    "from decimal import Decimal\n\n\ndef assert_(condition):\n"
    '    """Small helper so checks can be written as lambdas."""\n'
    "    if not condition:\n        raise AssertionError"
)

NOTEBOOKS: dict[Path, list[tuple[str, str]]] = {
    M01 / "lesson-01-variables-and-types" / "notebook.ipynb": L01_CELLS,
    M01 / "lesson-02-control-flow" / "notebook.ipynb": L02_CELLS,
    M01 / "lesson-03-functions" / "notebook.ipynb": L03_CELLS,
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
