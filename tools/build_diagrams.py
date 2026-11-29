"""Generate the explanatory PNG diagrams used by the lessons.

Diagrams are produced from code (not drawn by hand) so they are reproducible,
reviewable in pull requests and easy to restyle.

Usage:
    python tools/build_diagrams.py            # build every diagram
    python tools/build_diagrams.py --list     # list diagram names
"""

from __future__ import annotations

import argparse
from collections.abc import Callable
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless backend: no display needed

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
M01 = ROOT / "modules" / "01-python-foundations"
L01 = M01 / "lesson-01-variables-and-types" / "diagrams"
L02 = M01 / "lesson-02-control-flow" / "diagrams"
L03 = M01 / "lesson-03-functions" / "diagrams"
L04 = M01 / "lesson-04-strings" / "diagrams"
L05 = M01 / "lesson-05-lists-and-tuples" / "diagrams"
L06 = M01 / "lesson-06-dicts-and-sets" / "diagrams"
L07 = M01 / "lesson-07-errors-and-exceptions" / "diagrams"
L08 = M01 / "lesson-08-files-csv-json" / "diagrams"

# A small, colour-blind-friendly palette.
BLUE = "#3b6ea8"
ORANGE = "#e08a2c"
GREEN = "#3a9a5b"
RED = "#c0504d"
GREY = "#5b5b5b"
LIGHT = {"blue": "#dbe7f5", "orange": "#fbe6cf", "green": "#d9efdf", "red": "#f4d9d8"}


# --------------------------------------------------------------------------- helpers
def new_canvas(width: float, height: float):
    fig, ax = plt.subplots(figsize=(width, height), dpi=150)
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text, face, edge, fontsize=10, mono=False, style="round,pad=0.05"):
    """Draw a rounded box centred at (x, y) and return its anchor points."""
    patch = FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h, boxstyle=style, facecolor=face, edgecolor=edge, lw=1.6
    )
    ax.add_patch(patch)
    ax.text(
        x,
        y,
        text,
        ha="center",
        va="center",
        fontsize=fontsize,
        family="monospace" if mono else "sans-serif",
        color="#1a1a1a",
    )
    return {
        "top": (x, y + h / 2),
        "bottom": (x, y - h / 2),
        "left": (x - w / 2, y),
        "right": (x + w / 2, y),
    }


def arrow(ax, start, end, color=GREY, label=None, rad=0.0, label_offset=(0.0, 0.0)):
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=14,
            color=color,
            lw=1.5,
            connectionstyle=f"arc3,rad={rad}",
        )
    )
    if label:
        mx = (start[0] + end[0]) / 2 + label_offset[0]
        my = (start[1] + end[1]) / 2 + label_offset[1]
        ax.text(mx, my, label, fontsize=9, color=color, ha="center", va="center")


def save(fig, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"wrote {path.relative_to(ROOT)}")


# --------------------------------------------------------------------------- lesson 01
def names_and_objects() -> None:
    fig, ax = new_canvas(10, 4.2)
    ax.text(5, 3.95, "Names are labels bound to objects", ha="center", fontsize=13, weight="bold")
    # Step 1
    ax.text(
        2.5, 3.4, "balance = 1500\nsavings = balance", ha="center", fontsize=9, family="monospace"
    )
    n1 = box(ax, 1.4, 2.3, 1.5, 0.5, "balance", LIGHT["blue"], BLUE, mono=True)
    n2 = box(ax, 1.4, 1.3, 1.5, 0.5, "savings", LIGHT["blue"], BLUE, mono=True)
    o1 = box(ax, 3.8, 1.8, 1.6, 0.8, "int\n1500", LIGHT["orange"], ORANGE)
    arrow(ax, n1["right"], o1["left"], BLUE)
    arrow(ax, n2["right"], o1["left"], BLUE)
    # Divider
    ax.plot([5, 5], [0.4, 3.6], color="#cccccc", lw=1, ls="--")
    # Step 2
    ax.text(7.5, 3.4, "balance = balance + 200", ha="center", fontsize=9, family="monospace")
    n3 = box(ax, 6.2, 2.3, 1.5, 0.5, "balance", LIGHT["blue"], BLUE, mono=True)
    n4 = box(ax, 6.2, 1.3, 1.5, 0.5, "savings", LIGHT["blue"], BLUE, mono=True)
    o2 = box(ax, 8.8, 2.5, 1.6, 0.7, "int\n1700 (new)", LIGHT["green"], GREEN)
    o3 = box(ax, 8.8, 1.1, 1.6, 0.7, "int\n1500", LIGHT["orange"], ORANGE)
    arrow(ax, n3["right"], o2["left"], BLUE)
    arrow(ax, n4["right"], o3["left"], BLUE)
    ax.text(
        5,
        0.15,
        "Assignment never copies data: it (re)binds a name. Immutable ints create new objects.",
        ha="center",
        fontsize=9,
        color=GREY,
    )
    save(fig, L01 / "names_and_objects.png")


def float_precision() -> None:
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 3.8), dpi=150)
    # Left: accumulating 0.1 ten thousand times drifts away from the exact value.
    steps = list(range(1, 10_001))
    total, errors = 0.0, []
    for n in steps:
        total += 0.1
        errors.append(abs(total - n / 10))
    left.plot(steps, errors, color=RED, lw=1.2)
    left.set_title("Error when adding 0.1 repeatedly (float)", fontsize=10)
    left.set_xlabel("number of additions")
    left.set_ylabel("|float sum - exact|")
    left.grid(alpha=0.3)
    # Right: what 0.1 really is in binary floating point.
    right.axis("off")
    lines = [
        ("0.1 + 0.2", "0.30000000000000004", RED),
        ("0.1 + 0.2 == 0.3", "False", RED),
        ("math.isclose(0.1 + 0.2, 0.3)", "True", GREEN),
        ('Decimal("0.1") + Decimal("0.2")', "Decimal('0.3')", GREEN),
        ("Decimal(0.1)", "0.1000000000000000055511...", ORANGE),
    ]
    right.set_title("Comparing and representing decimals", fontsize=10)
    for i, (expr, result, colour) in enumerate(lines):
        y = 0.85 - i * 0.18
        right.text(0.0, y, expr, family="monospace", fontsize=9, transform=right.transAxes)
        right.text(
            1.0,
            y,
            result,
            family="monospace",
            fontsize=9,
            color=colour,
            ha="right",
            transform=right.transAxes,
        )
    fig.tight_layout()
    save(fig, L01 / "float_precision.png")


def operator_precedence() -> None:
    fig, ax = new_canvas(10, 4.8)
    ax.text(5, 4.55, "Operator precedence (top binds tightest)", ha="center", fontsize=13)
    levels = [
        ("**", "power", "2 ** 3 ** 2 == 512 (right-assoc.)"),
        ("-x  +x", "unary", "-2 ** 2 == -4"),
        ("*  /  //  %", "multiplicative", "7 + 6 / 3 == 9.0"),
        ("+  -", "additive", "(7 + 6) / 3 == 4.33..."),
        ("<  <=  ==  !=  in  is", "comparison", "1 < x <= 10 (chained)"),
        ("not", "logical NOT", "not a == b  ->  not (a == b)"),
        ("and", "logical AND", "short-circuits"),
        ("or", "logical OR", 'name or "Anonymous"'),
    ]
    for i, (ops, name, example) in enumerate(levels):
        y = 4.0 - i * 0.5
        colour = plt.cm.Blues(0.55 - i * 0.05)  # lighter = binds less tightly
        box(ax, 2.0, y, 3.0, 0.4, ops, colour, BLUE, mono=True, fontsize=9)
        ax.text(3.8, y, name, va="center", fontsize=9)
        ax.text(6.0, y, example, va="center", fontsize=9, family="monospace", color=GREY)
    save(fig, L01 / "operator_precedence.png")


# --------------------------------------------------------------------------- lesson 02
def if_elif_flow() -> None:
    fig, ax = new_canvas(10, 5.4)
    ax.text(5, 5.15, "if / elif / else: the first true branch wins", ha="center", fontsize=13)
    start = box(ax, 5, 4.5, 3.4, 0.5, "loan_decision(score, income)", LIGHT["blue"], BLUE)
    c1 = box(ax, 5, 3.5, 4.6, 0.6, "score >= 700 and income >= 50 000 ?", LIGHT["orange"], ORANGE)
    c2 = box(ax, 5, 2.2, 3.0, 0.6, "score >= 600 ?", LIGHT["orange"], ORANGE)
    a1 = box(ax, 8.7, 3.5, 1.8, 0.5, '"approve"', LIGHT["green"], GREEN, mono=True)
    a2 = box(ax, 8.7, 2.2, 1.8, 0.5, '"review"', LIGHT["green"], GREEN, mono=True)
    a3 = box(ax, 5, 0.9, 1.8, 0.5, '"decline"', LIGHT["red"], RED, mono=True)
    arrow(ax, start["bottom"], c1["top"])
    arrow(ax, c1["right"], a1["left"], GREEN, "True", label_offset=(0, 0.15))
    arrow(ax, c1["bottom"], c2["top"], RED, "False", label_offset=(0.35, 0))
    arrow(ax, c2["right"], a2["left"], GREEN, "True", label_offset=(0, 0.15))
    arrow(ax, c2["bottom"], a3["top"], RED, "False (else)", label_offset=(0.6, 0))
    ax.text(0.3, 0.3, "Conditions are checked top to bottom.", fontsize=9, color=GREY)
    save(fig, L02 / "if_elif_flow.png")


def training_loop_flow() -> None:
    fig, ax = new_canvas(10, 5.2)
    ax.text(5, 4.95, "Control flow inside a model training loop", ha="center", fontsize=13)
    e = box(ax, 2.0, 4.1, 3.2, 0.55, "for epoch in range(n_epochs):", LIGHT["blue"], BLUE)
    b = box(ax, 2.0, 3.0, 3.2, 0.55, "for batch in loader:", LIGHT["blue"], BLUE, mono=True)
    s = box(ax, 2.0, 1.9, 3.2, 0.55, "forward, loss, backward, step", "#eeeeee", GREY)
    v = box(ax, 6.4, 3.0, 3.0, 0.55, "val_loss = evaluate()", "#eeeeee", GREY, mono=True)
    c = box(ax, 6.4, 1.9, 3.0, 0.6, "val_loss < best ?", LIGHT["orange"], ORANGE)
    sv = box(ax, 8.9, 1.0, 1.9, 0.5, "save checkpoint", LIGHT["green"], GREEN)
    p = box(ax, 5.2, 0.8, 2.6, 0.6, "patience exceeded ?", LIGHT["orange"], ORANGE)
    stop = box(ax, 2.0, 0.6, 1.6, 0.5, "break", LIGHT["red"], RED, mono=True)
    arrow(ax, e["bottom"], b["top"])
    arrow(ax, b["bottom"], s["top"])
    arrow(ax, s["left"], b["left"], GREY, "next batch", rad=-0.8, label_offset=(-0.75, 0))
    arrow(ax, b["right"], v["left"], GREY, "batches done", label_offset=(0, 0.15))
    arrow(ax, v["bottom"], c["top"])
    arrow(ax, c["right"], sv["top"], GREEN, "yes", label_offset=(0.2, 0.1))
    arrow(ax, c["bottom"], p["top"], RED, "no", label_offset=(0.2, 0))
    arrow(ax, p["left"], stop["right"], RED, "yes", label_offset=(0, 0.15))
    # "next epoch" path routed around the right edge so it crosses no boxes.
    route = [p["bottom"], (5.2, 0.2), (9.95, 0.2), (9.95, 4.1)]
    ax.plot([pt[0] for pt in route], [pt[1] for pt in route], color=GREY, lw=1.5)
    arrow(ax, (9.95, 4.1), e["right"], GREY)
    ax.text(7.6, 0.33, "no: next epoch", fontsize=9, color=GREY, ha="center")
    arrow(ax, sv["left"], p["right"], GREEN)
    save(fig, L02 / "training_loop_flow.png")


def loop_patterns() -> None:
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.4), dpi=150)
    # Accumulator: running total of daily sales.
    sales = [120, 80, 150, 60, 200, 90, 170]
    running, total = [], 0
    for amount in sales:
        total += amount
        running.append(total)
    axes[0].bar(range(1, 8), sales, color=LIGHT["blue"], edgecolor=BLUE, label="daily sales")
    axes[0].plot(range(1, 8), running, color=ORANGE, marker="o", label="total += x")
    axes[0].set_title("Accumulator", fontsize=10)
    axes[0].set_xlabel("day")
    axes[0].legend(fontsize=8)
    # Min tracker: best validation loss so far.
    losses = [0.92, 0.71, 0.65, 0.66, 0.60, 0.63, 0.64, 0.66]
    best, best_so_far = float("inf"), []
    for loss in losses:
        best = min(best, loss)
        best_so_far.append(best)
    axes[1].plot(losses, color=GREY, marker="o", label="val loss")
    axes[1].step(range(len(losses)), best_so_far, where="post", color=GREEN, label="best so far")
    axes[1].set_title("Min tracker / early stopping", fontsize=10)
    axes[1].set_xlabel("epoch")
    axes[1].legend(fontsize=8)
    # Convergence: Newton's method for sqrt(2).
    guess, guesses = 2.0, [2.0]
    for _ in range(5):
        guess = 0.5 * (guess + 2 / guess)
        guesses.append(guess)
    errors = [abs(g - 2**0.5) + 1e-17 for g in guesses]
    axes[2].semilogy(errors, color=RED, marker="o")
    axes[2].set_title("Convergence loop (Newton sqrt 2)", fontsize=10)
    axes[2].set_xlabel("iteration")
    axes[2].set_ylabel("|error| (log scale)")
    for axis in axes:
        axis.grid(alpha=0.3)
    fig.tight_layout()
    save(fig, L02 / "loop_patterns.png")


# --------------------------------------------------------------------------- lesson 03
def parameter_kinds() -> None:
    fig, ax = new_canvas(12.5, 4.6)
    ax.text(
        6.25,
        4.35,
        "The five kinds of parameters, in the order they must appear",
        ha="center",
        fontsize=13,
    )
    ax.text(
        6.25,
        3.7,
        "def f(a, b, /, c, d=4, *args, e, f=6, **kwargs):",
        ha="center",
        fontsize=12,
        family="monospace",
    )
    kinds = [
        (1.25, "a, b, /", "positional-only", "f(1, 2, ...)\nnot f(a=1)", LIGHT["red"], RED),
        (
            3.75,
            "c, d=4",
            "positional or\nkeyword",
            "f(1, 2, 3)\nf(1, 2, c=3)",
            LIGHT["blue"],
            BLUE,
        ),
        (
            6.25,
            "*args",
            "extra positional\n-> tuple",
            "f(1, 2, 3, 4, 5, 6)\nargs=(5, 6)",
            LIGHT["orange"],
            ORANGE,
        ),
        (
            8.75,
            "e, f=6",
            "keyword-only\n(after * or *args)",
            "must write\ne=..., f=...",
            LIGHT["green"],
            GREEN,
        ),
        (
            11.25,
            "**kwargs",
            "extra keyword\n-> dict",
            "f(..., e=1, seed=7)\nkwargs={'seed': 7}",
            "#eeeeee",
            GREY,
        ),
    ]
    for x, code, label, example, face, edge in kinds:
        top = box(ax, x, 2.75, 2.3, 0.55, code, face, edge, mono=True)
        box(ax, x, 1.75, 2.3, 0.75, label, "white", edge, fontsize=8.5)
        ax.text(
            x, 0.75, example, ha="center", va="center", fontsize=7.5, family="monospace", color=GREY
        )
        arrow(ax, (x, 3.5), top["top"], edge)
    ax.text(
        6.25,
        0.12,
        "Keyword-only options make calls self-documenting: "
        "split(data, test_size=0.2, shuffle=True)",
        ha="center",
        fontsize=9,
        color=GREY,
    )
    save(fig, L03 / "parameter_kinds.png")


def legb_scope() -> None:
    fig, ax = new_canvas(10, 5.6)
    ax.text(
        5, 5.35, "Name lookup: Local -> Enclosing -> Global -> Built-in", ha="center", fontsize=13
    )
    layers = [
        (9.4, 4.9, "Built-in:  len, print, sum, max, range ...", "#eeeeee", GREY),
        (8.2, 4.0, "Global (module):  RATE = 0.01,  def outer(): ...", LIGHT["blue"], BLUE),
        (7.0, 3.1, "Enclosing (outer):  rate = 0.02", LIGHT["orange"], ORANGE),
        (5.8, 2.2, "Local (inner):  amount, fee", LIGHT["green"], GREEN),
    ]
    for width, top, label, face, edge in layers:
        height = top - 0.25
        x0 = 5 - width / 2
        ax.add_patch(
            FancyBboxPatch(
                (x0, 0.25),
                width,
                height,
                boxstyle="round,pad=0.05",
                facecolor=face,
                edgecolor=edge,
                lw=1.6,
            )
        )
        ax.text(x0 + 0.15, top - 0.3, label, fontsize=9.5, family="monospace", va="center")
    ax.text(
        5,
        1.1,
        "inner() uses `rate`  ->  not Local  ->  found in Enclosing = 0.02",
        ha="center",
        fontsize=9.5,
        weight="bold",
    )
    ax.text(
        5,
        0.55,
        "Assigning to a name inside a function makes it Local (unless global/nonlocal).",
        ha="center",
        fontsize=8.5,
        color=GREY,
    )
    save(fig, L03 / "legb_scope.png")


def closure_factory() -> None:
    fig, ax = new_canvas(10, 4.4)
    ax.text(
        5, 4.15, "A closure: the inner function remembers its environment", ha="center", fontsize=13
    )
    f = box(
        ax,
        2.0,
        2.6,
        3.6,
        1.0,
        "make_converter(rate)\n\ndef convert(amount): ...",
        LIGHT["blue"],
        BLUE,
        fontsize=9,
        mono=True,
    )
    k = box(
        ax,
        7.6,
        3.2,
        3.6,
        0.75,
        "usd_to_kes  (rate = 129.5)",
        LIGHT["green"],
        GREEN,
        fontsize=9,
        mono=True,
    )
    n = box(
        ax,
        7.6,
        1.9,
        3.6,
        0.75,
        "usd_to_ngn  (rate = 1540.0)",
        LIGHT["orange"],
        ORANGE,
        fontsize=9,
        mono=True,
    )
    arrow(ax, f["right"], k["left"], GREEN, "make_converter(129.5)", label_offset=(0, 0.45))
    arrow(ax, f["right"], n["left"], ORANGE, "make_converter(1540.0)", label_offset=(0, -0.45))
    ax.text(
        6.9,
        0.95,
        "usd_to_kes(10) -> 1295.0      usd_to_ngn(10) -> 15400.0",
        ha="center",
        fontsize=9.5,
        family="monospace",
    )
    ax.text(
        5,
        0.3,
        "Each returned function carries its own `rate`, long after make_converter has returned.",
        ha="center",
        fontsize=9,
        color=GREY,
    )
    save(fig, L03 / "closure_factory.png")


# --------------------------------------------------------------------------- lesson 04
def string_indexing() -> None:
    fig, ax = new_canvas(10, 4.0)
    word = "NAIROBI"
    ax.text(5, 3.75, 'Indexing and slicing:  city = "NAIROBI"', ha="center", fontsize=13)
    x0 = 1.5
    for i, ch in enumerate(word):
        x = x0 + i * 1.0
        face = LIGHT["green"] if 2 <= i < 5 else LIGHT["blue"]
        box(ax, x, 2.4, 0.9, 0.8, ch, face, BLUE, fontsize=14, mono=True, style="square,pad=0")
        ax.text(x, 3.1, str(i), ha="center", fontsize=10, color=BLUE, family="monospace")
        ax.text(
            x, 1.7, str(i - len(word)), ha="center", fontsize=10, color=ORANGE, family="monospace"
        )
    ax.text(0.5, 3.1, "index", fontsize=9, color=BLUE, va="center")
    ax.text(0.2, 1.7, "negative", fontsize=9, color=ORANGE, va="center")
    ax.text(
        5,
        1.0,
        'city[0] -> "N"    city[-1] -> "I"    city[2:5] -> "IRO" (stop excluded)',
        ha="center",
        fontsize=10,
        family="monospace",
    )
    ax.text(
        5,
        0.45,
        'city[::-1] -> "IBORIAN"    city[:3] -> "NAI"    city[4:] -> "OBI"',
        ha="center",
        fontsize=10,
        family="monospace",
        color=GREY,
    )
    save(fig, L04 / "string_indexing.png")


def text_cleaning_pipeline() -> None:
    fig, ax = new_canvas(11, 5.0)
    ax.text(5.5, 4.75, "A text-cleaning pipeline for SMS data", ha="center", fontsize=13)
    steps = [
        ("raw SMS", '"  Habari!! Mvua ITANYESHA kesho   "'),
        ("strip()", '"Habari!! Mvua ITANYESHA kesho"'),
        ("casefold()", '"habari!! mvua itanyesha kesho"'),
        ("remove punctuation", '"habari mvua itanyesha kesho"'),
        ("split()", "['habari', 'mvua', 'itanyesha', 'kesho']"),
    ]
    y = 4.1
    prev = None
    colours = [
        (LIGHT["red"], RED),
        (LIGHT["blue"], BLUE),
        (LIGHT["blue"], BLUE),
        (LIGHT["blue"], BLUE),
        (LIGHT["green"], GREEN),
    ]
    for (label, value), (face, edge) in zip(steps, colours, strict=True):
        b = box(ax, 1.6, y, 2.4, 0.55, label, face, edge, fontsize=9.5)
        ax.text(3.2, y, value, va="center", fontsize=9.5, family="monospace")
        if prev is not None:
            arrow(ax, prev["bottom"], b["top"])
        prev = b
        y -= 0.85
    ax.text(
        5.5,
        0.15,
        "Each step is a small pure function; compose them and test each one.",
        ha="center",
        fontsize=9,
        color=GREY,
    )
    save(fig, L04 / "text_cleaning_pipeline.png")


def unicode_encoding() -> None:
    fig, ax = new_canvas(10, 4.7)
    ax.text(5, 4.45, "Text -> code points -> bytes (UTF-8)", ha="center", fontsize=13)
    ax.text(1.3, 3.9, "character", ha="center", fontsize=10, weight="bold")
    ax.text(4.2, 3.9, "code point", ha="center", fontsize=10, weight="bold")
    ax.text(7.7, 3.9, "UTF-8 bytes", ha="center", fontsize=10, weight="bold")
    rows = [
        ("A", "Latin capital A"),
        ("é", "e acute (Yoruba, French)"),
        ("ŋ", "eng (Wolof, Dinka)"),
        ("₦", "naira sign"),
        ("ɛ", "open e (Twi, Ewe)"),
    ]
    y = 3.3
    for ch, desc in rows:
        data = ch.encode("utf-8")
        box(ax, 1.3, y, 0.8, 0.45, ch, LIGHT["blue"], BLUE, fontsize=12)
        ax.text(1.85, y, desc, fontsize=7.5, color=GREY, va="center")
        box(ax, 4.6, y, 1.5, 0.45, f"U+{ord(ch):04X}", LIGHT["orange"], ORANGE, mono=True)
        box(
            ax,
            7.7,
            y,
            2.6,
            0.45,
            " ".join(f"{b:02X}" for b in data),
            LIGHT["green"],
            GREEN,
            mono=True,
        )
        ax.text(9.25, y, f"{len(data)} B", fontsize=8.5, va="center", color=GREY)
        y -= 0.6
    ax.text(
        5,
        0.15,
        "len(text) counts characters; len(text.encode()) counts bytes "
        "(this matters for SMS limits).",
        ha="center",
        fontsize=9,
        color=GREY,
    )
    save(fig, L04 / "unicode_encoding.png")


# --------------------------------------------------------------------------- lesson 05
def sliding_window() -> None:
    fig, ax = new_canvas(10, 4.4)
    ax.text(5, 4.15, "A sliding window: prices[i : i + 3]", ha="center", fontsize=13)
    prices = [100, 102, 104, 103, 107, 111, 109]
    window = 3
    x0, cell = 1.15, 1.1
    for i, price in enumerate(prices):
        x = x0 + i * cell
        ax.text(x, 3.55, str(i), ha="center", fontsize=8.5, color=GREY, family="monospace")
        box(ax, x, 3.05, 0.95, 0.55, str(price), LIGHT["blue"], BLUE, mono=True)
    colours = [(LIGHT["orange"], ORANGE), (LIGHT["green"], GREEN), (LIGHT["red"], RED)]
    for row, i in enumerate([0, 1, 2]):
        face, edge = colours[row]
        y = 2.25 - row * 0.62
        left = x0 + i * cell - 0.5
        width = window * cell - 0.1
        ax.add_patch(
            FancyBboxPatch(
                (left, y - 0.2),
                width,
                0.4,
                boxstyle="round,pad=0.02",
                facecolor=face,
                edgecolor=edge,
                lw=1.4,
            )
        )
        values = prices[i : i + window]
        mean = round(sum(values) / window, 2)
        ax.text(
            left + width / 2,
            y,
            f"prices[{i}:{i + window}] = {values}",
            ha="center",
            va="center",
            fontsize=8.5,
            family="monospace",
        )
        ax.text(left + width + 0.2, y, f"mean = {mean}", va="center", fontsize=9, color=edge)
    ax.text(
        5,
        0.55,
        "... slide one step at a time until the window reaches the end.",
        ha="center",
        fontsize=9,
        color=GREY,
    )
    ax.text(
        5,
        0.15,
        "Running sum: add the value entering, subtract the value leaving -> O(n).",
        ha="center",
        fontsize=9,
        color=GREY,
    )
    save(fig, L05 / "sliding_window.png")


def list_aliasing() -> None:
    fig, ax = new_canvas(11, 4.6)
    ax.text(5.5, 4.35, "Alias vs shallow copy vs deep copy", ha="center", fontsize=13)
    panels = [
        (1.85, "b = a", "alias: same outer list"),
        (5.5, "b = a.copy()", "shallow: new outer, shared inner"),
        (9.15, "b = copy.deepcopy(a)", "deep: everything copied"),
    ]
    for cx, code, caption in panels:
        ax.text(cx, 3.85, code, ha="center", fontsize=10, family="monospace")
        ax.text(cx, 0.2, caption, ha="center", fontsize=9, color=GREY)
    for x in (3.7, 7.3):
        ax.plot([x, x], [0.5, 3.9], color="#cccccc", lw=1, ls="--")
    # Panel 1: alias
    a = box(ax, 0.9, 3.1, 0.8, 0.42, "a", LIGHT["blue"], BLUE, mono=True)
    b = box(ax, 0.9, 2.3, 0.8, 0.42, "b", LIGHT["blue"], BLUE, mono=True)
    outer = box(ax, 2.6, 2.7, 1.2, 0.6, "list\n[ • , • ]", LIGHT["orange"], ORANGE, fontsize=9)
    arrow(ax, a["right"], outer["left"], BLUE)
    arrow(ax, b["right"], outer["left"], BLUE)
    i1 = box(ax, 2.1, 1.3, 0.9, 0.45, "[1, 2]", LIGHT["green"], GREEN, mono=True, fontsize=8.5)
    i2 = box(ax, 3.1, 1.3, 0.9, 0.45, "[3, 4]", LIGHT["green"], GREEN, mono=True, fontsize=8.5)
    arrow(ax, outer["bottom"], i1["top"])
    arrow(ax, outer["bottom"], i2["top"])
    # Panel 2: shallow
    a = box(ax, 4.15, 3.1, 0.6, 0.42, "a", LIGHT["blue"], BLUE, mono=True)
    b = box(ax, 4.15, 1.9, 0.6, 0.42, "b", LIGHT["blue"], BLUE, mono=True)
    oa = box(ax, 5.15, 3.1, 0.95, 0.5, "[ • , • ]", LIGHT["orange"], ORANGE, fontsize=9)
    ob = box(ax, 5.15, 1.9, 0.95, 0.5, "[ • , • ]", LIGHT["orange"], ORANGE, fontsize=9)
    arrow(ax, a["right"], oa["left"], BLUE)
    arrow(ax, b["right"], ob["left"], BLUE)
    i1 = box(ax, 6.75, 3.1, 0.8, 0.42, "[1, 2]", LIGHT["green"], GREEN, mono=True, fontsize=8)
    i2 = box(ax, 6.75, 1.9, 0.8, 0.42, "[3, 4]", LIGHT["green"], GREEN, mono=True, fontsize=8)
    for outer in (oa, ob):
        arrow(ax, outer["right"], i1["left"], GREY)
        arrow(ax, outer["right"], i2["left"], GREY)
    ax.text(5.5, 0.6, "a[0].append(9) is visible through b", ha="center", fontsize=8.5, color=RED)
    # Panel 3: deep
    a = box(ax, 7.85, 3.1, 0.7, 0.42, "a", LIGHT["blue"], BLUE, mono=True)
    b = box(ax, 7.85, 1.75, 0.7, 0.42, "b", LIGHT["blue"], BLUE, mono=True)
    for y, name in ((3.1, a), (1.75, b)):
        outer = box(ax, 9.0, y, 1.0, 0.45, "[ • , • ]", LIGHT["orange"], ORANGE, fontsize=8.5)
        arrow(ax, name["right"], outer["left"], BLUE)
        ax.text(10.15, y + 0.17, "[1, 2]", fontsize=8, family="monospace", color=GREEN, va="center")
        ax.text(10.15, y - 0.17, "[3, 4]", fontsize=8, family="monospace", color=GREEN, va="center")
        arrow(ax, outer["right"], (10.1, y), GREY)
    ax.text(9.15, 0.6, "fully independent", ha="center", fontsize=8.5, color=GREEN)
    save(fig, L05 / "list_aliasing.png")


def batches_and_split() -> None:
    fig, ax = new_canvas(11, 4.2)
    ax.text(5.5, 3.95, "From one list to training data", ha="center", fontsize=13)
    n = 10
    x0, cell = 1.35, 0.95
    ax.text(0.1, 3.25, "items", fontsize=9, va="center", color=GREY)
    for i in range(n):
        box(
            ax,
            x0 + 0.4 + i * cell,
            3.25,
            0.8,
            0.45,
            f"d{i + 1}",
            LIGHT["blue"],
            BLUE,
            mono=True,
            fontsize=9,
        )
    # chunk(items, 3)
    ax.text(0.1, 2.25, "chunk\nsize=3", fontsize=8.5, va="center", color=GREY, family="monospace")
    starts = range(0, n, 3)
    for b, start in enumerate(starts):
        size = min(3, n - start)
        left = x0 + start * cell
        ax.add_patch(
            FancyBboxPatch(
                (left, 2.03),
                size * cell - 0.1,
                0.45,
                boxstyle="round,pad=0.02",
                facecolor=LIGHT["orange"],
                edgecolor=ORANGE,
                lw=1.4,
            )
        )
        ax.text(
            left + (size * cell - 0.1) / 2,
            2.25,
            f"batch {b + 1}",
            ha="center",
            va="center",
            fontsize=9,
        )
    # train_test_split(items, 0.2)
    ax.text(0.1, 1.2, "split\ntest=0.2", fontsize=8.5, va="center", color=GREY, family="monospace")
    ax.add_patch(
        FancyBboxPatch(
            (x0, 0.98),
            8 * cell - 0.1,
            0.45,
            boxstyle="round,pad=0.02",
            facecolor=LIGHT["green"],
            edgecolor=GREEN,
            lw=1.4,
        )
    )
    ax.text(
        x0 + (8 * cell - 0.1) / 2,
        1.2,
        "train: d1 ... d8 (the past)",
        ha="center",
        va="center",
        fontsize=9,
    )
    ax.add_patch(
        FancyBboxPatch(
            (x0 + 8 * cell, 0.98),
            2 * cell - 0.1,
            0.45,
            boxstyle="round,pad=0.02",
            facecolor=LIGHT["red"],
            edgecolor=RED,
            lw=1.4,
        )
    )
    ax.text(x0 + 9 * cell - 0.05, 1.2, "test: d9, d10", ha="center", va="center", fontsize=9)
    ax.text(
        5.5,
        0.35,
        "Time-ordered data: test on the most recent slice; never shuffle first.",
        ha="center",
        fontsize=9,
        color=GREY,
    )
    save(fig, L05 / "batches_and_split.png")


# --------------------------------------------------------------------------- lesson 06
def hash_table() -> None:
    fig, ax = new_canvas(11, 5.0)
    ax.text(5.5, 4.75, "A dict is a hash table: key -> hash -> bucket", ha="center", fontsize=13)
    n_buckets = 8
    # Illustrative, fixed bucket numbers (real hashes of str change between runs).
    entries = [("Kisumu", 3200, 5), ("Nakuru", 3350, 1), ("Eldoret", 2900, 6)]
    ax.text(1.3, 4.2, "key", ha="center", fontsize=10, weight="bold")
    ax.text(4.4, 4.2, "hash(key) % 8", ha="center", fontsize=10, weight="bold")
    ax.text(8.6, 4.2, "buckets", ha="center", fontsize=10, weight="bold")
    bucket_y = {i: 3.75 - i * 0.45 for i in range(n_buckets)}
    for i in range(n_buckets):
        y = bucket_y[i]
        ax.text(
            10.15, y, str(i), ha="center", va="center", fontsize=9, color=GREY, family="monospace"
        )
        box(ax, 8.6, y, 2.6, 0.36, "", "#f7f7f7", "#bbbbbb", fontsize=9)
    for row, (key, value, bucket) in enumerate(entries):
        y = 3.4 - row * 1.0
        k = box(ax, 1.3, y, 1.6, 0.5, f'"{key}"', LIGHT["blue"], BLUE, mono=True, fontsize=9.5)
        h = box(ax, 4.4, y, 1.6, 0.5, f"-> {bucket}", LIGHT["orange"], ORANGE, mono=True)
        arrow(ax, k["right"], h["left"], BLUE)
        target = box(
            ax,
            8.6,
            bucket_y[bucket],
            2.6,
            0.36,
            f'"{key}": {value}',
            LIGHT["green"],
            GREEN,
            mono=True,
            fontsize=9,
        )
        arrow(ax, h["right"], target["left"], GREY)
    ax.text(
        5.5,
        0.15,
        "Lookup = one hash + one jump: O(1) on average, however big the dict. "
        "Keys must be immutable so their hash never changes.",
        ha="center",
        fontsize=9,
        color=GREY,
    )
    save(fig, L06 / "hash_table.png")


def set_operations() -> None:
    fig, axes = plt.subplots(1, 4, figsize=(11, 2.9), dpi=150)
    jan_only, both, feb_only = "A01\nA03", "A02\nA04", "A05"
    panels = [
        ("jan & feb", "active both months", (False, True, False)),
        ("jan | feb", "active in either", (True, True, True)),
        ("jan - feb", "churned", (True, False, False)),
        ("jan ^ feb", "in exactly one", (True, False, True)),
    ]
    for ax, (expr, meaning, (left, mid, right)) in zip(axes, panels, strict=True):
        ax.set_xlim(0, 4)
        ax.set_ylim(0, 3.4)
        ax.set_aspect("equal")
        ax.axis("off")
        # Shade the selected regions: fill whole circles, then paint the lens on top.
        if left:
            ax.add_patch(Circle((1.5, 1.7), 1.05, facecolor=LIGHT["blue"], edgecolor="none"))
        if right:
            ax.add_patch(Circle((2.5, 1.7), 1.05, facecolor=LIGHT["blue"], edgecolor="none"))
        # The lens (intersection) is circle 2 clipped to circle 1.
        lens_colour = (LIGHT["blue"] if left else LIGHT["orange"]) if mid else "white"
        clip = Circle((1.5, 1.7), 1.05, transform=ax.transData)
        lens = Circle((2.5, 1.7), 1.05, facecolor=lens_colour, edgecolor="none")
        ax.add_patch(lens)
        lens.set_clip_path(clip)
        for cx in (1.5, 2.5):
            ax.add_patch(Circle((cx, 1.7), 1.05, facecolor="none", edgecolor=GREY, lw=1.3))
        ax.text(1.05, 1.7, jan_only, ha="center", va="center", fontsize=8, family="monospace")
        ax.text(2.0, 1.7, both, ha="center", va="center", fontsize=8, family="monospace")
        ax.text(2.95, 1.7, feb_only, ha="center", va="center", fontsize=8, family="monospace")
        ax.text(1.2, 2.95, "jan", ha="center", fontsize=8.5, color=GREY)
        ax.text(2.8, 2.95, "feb", ha="center", fontsize=8.5, color=GREY)
        ax.text(2.0, 0.3, expr, ha="center", fontsize=10, family="monospace")
        ax.text(2.0, -0.1, meaning, ha="center", fontsize=8.5, color=GREY)
    fig.suptitle("Set algebra on monthly active customers", fontsize=13)
    save(fig, L06 / "set_operations.png")


def vocabulary_pipeline() -> None:
    fig, ax = new_canvas(11, 4.8)
    ax.text(5.5, 4.55, "From raw text to model input", ha="center", fontsize=13)
    stages = [
        ("training SMS", '"mvua kesho"\n"mvua kubwa kesho"\n"jua kali"', LIGHT["red"], RED),
        ("word_counts", "mvua: 2\nkesho: 2\nkubwa: 1\njua: 1\nkali: 1", LIGHT["blue"], BLUE),
        (
            "build_vocabulary",
            "<pad>: 0   <unk>: 1\nkesho: 2   mvua: 3\njua: 4    kali: 5\nkubwa: 6",
            LIGHT["orange"],
            ORANGE,
        ),
    ]
    xs = [1.4, 4.2, 7.7]
    widths = [2.4, 2.0, 3.0]
    prev = None
    for (title, body, face, edge), x, w in zip(stages, xs, widths, strict=True):
        ax.text(x, 3.95, title, ha="center", fontsize=10, weight="bold")
        b = box(ax, x, 2.95, w, 1.55, body, face, edge, mono=True, fontsize=8.5)
        if prev is not None:
            arrow(ax, prev["right"], b["left"])
        prev = b
    ax.text(10.0, 2.95, "saved with\nthe model", ha="center", va="center", fontsize=8.5, color=GREY)
    # Inference row
    new = box(ax, 1.4, 1.05, 1.8, 0.55, '"mvua leo"', LIGHT["green"], GREEN, mono=True)
    ids = box(ax, 4.2, 1.05, 1.4, 0.55, "[3, 1]", LIGHT["green"], GREEN, mono=True)
    bow = box(
        ax,
        7.7,
        1.05,
        3.0,
        0.55,
        "[0, 1, 0, 1, 0, 0, 0]",
        LIGHT["green"],
        GREEN,
        mono=True,
        fontsize=9,
    )
    arrow(ax, new["right"], ids["left"], label="encode", label_offset=(0, 0.22))
    arrow(ax, ids["right"], bow["left"], label="bag_of_words", label_offset=(0, 0.22))
    arrow(ax, (7.7, 2.17), (7.7, 1.33), ORANGE)
    ax.text(
        5.5,
        0.2,
        'New text: "leo" was never seen in training, so it maps to <unk> = 1.',
        ha="center",
        fontsize=9,
        color=GREY,
    )
    save(fig, L06 / "vocabulary_pipeline.png")


# --------------------------------------------------------------------------- lesson 07
def exception_hierarchy() -> None:
    fig, ax = new_canvas(12.6, 5.6)
    ax.text(6.3, 5.35, "Part of the built-in exception hierarchy", ha="center", fontsize=13)
    ax.text(
        6.3,
        4.95,
        "except X: catches X and every class below it",
        ha="center",
        fontsize=9.5,
        color=GREY,
    )

    def node(x, y, label, face=LIGHT["blue"], edge=BLUE, w=None):
        width = w or 0.078 * len(label) + 0.45
        return box(ax, x, y, width, 0.42, label, face, edge, mono=True, fontsize=8.5)

    def link(parent, child):
        ax.plot(
            [parent["bottom"][0], child["top"][0]],
            [parent["bottom"][1], child["top"][1]],
            color="#9a9a9a",
            lw=1.2,
        )

    base = node(6.3, 4.4, "BaseException", LIGHT["red"], RED)
    interrupt = node(2.0, 3.5, "KeyboardInterrupt", LIGHT["red"], RED)
    sysexit = node(4.3, 3.5, "SystemExit", LIGHT["red"], RED)
    exc = node(8.0, 3.5, "Exception", LIGHT["orange"], ORANGE)
    for child in (interrupt, sysexit, exc):
        link(base, child)
    level2 = {
        "ValueError": 1.0,
        "TypeError": 2.95,
        "LookupError": 4.9,
        "ArithmeticError": 7.0,
        "AttributeError": 9.2,
        "OSError": 11.3,
    }
    nodes = {}
    for label, x in level2.items():
        nodes[label] = node(x, 2.45, label)
        link(exc, nodes[label])
    children = {
        "ValueError": [("JSONDecodeError", 0.8, 1.45), ("RecordError*", 2.3, 0.6)],
        "LookupError": [("KeyError", 4.3, 1.45), ("IndexError", 5.5, 0.6)],
        "ArithmeticError": [("ZeroDivisionError", 6.4, 1.45), ("InvalidOperation", 8.1, 0.6)],
        "OSError": [
            ("FileNotFoundError", 10.2, 1.45),
            ("ConnectionError", 11.3, 0.6),
            ("TimeoutError", 12.1, 1.45),
        ],
    }
    for parent, kids in children.items():
        for label, x, y in kids:
            face, edge = (LIGHT["green"], GREEN) if label.endswith("*") else (None, None)
            child = node(x, y, label, face or "#f7f7f7", edge or GREY)
            link(nodes[parent], child)
    ax.text(
        6.3,
        0.05,
        "Red: not caught by `except Exception` (do not swallow Ctrl+C).   "
        "* RecordError: our own subclass of ValueError.   "
        "InvalidOperation comes from the decimal module.",
        ha="center",
        fontsize=8.3,
        color=GREY,
    )
    save(fig, L07 / "exception_hierarchy.png")


def try_flow() -> None:
    fig, ax = new_canvas(10.8, 5.2)
    ax.text(5, 4.95, "How try / except / else / finally run", ha="center", fontsize=13)
    t = box(ax, 5, 4.2, 2.6, 0.6, "try:\n  amount = Decimal(raw)", LIGHT["blue"], BLUE, mono=True)
    ex = box(
        ax,
        2.3,
        2.7,
        3.0,
        0.75,
        "except InvalidOperation:\n  handle bad input",
        LIGHT["red"],
        RED,
        mono=True,
        fontsize=9,
    )
    el = box(
        ax,
        7.4,
        2.7,
        2.6,
        0.75,
        "else:\n  use amount",
        LIGHT["green"],
        GREEN,
        mono=True,
        fontsize=9,
    )
    fi = box(
        ax,
        5,
        1.2,
        3.4,
        0.7,
        "finally:\n  clean up (always)",
        LIGHT["orange"],
        ORANGE,
        mono=True,
        fontsize=9,
    )
    arrow(ax, t["bottom"], ex["top"], RED, "raised a matching\nexception", label_offset=(-0.9, 0.1))
    arrow(ax, t["bottom"], el["top"], GREEN, "no exception", label_offset=(0.8, 0.1))
    arrow(ax, ex["bottom"], fi["left"], GREY, rad=0.25)
    arrow(ax, el["bottom"], fi["right"], GREY, rad=-0.25)
    # Unhandled exception: an elbow-shaped dashed path that bypasses except/else.
    ax.plot([6.3, 9.75, 9.75], [4.2, 4.2, 1.05], color=GREY, lw=1.2, ls="--")
    arrow(ax, (9.75, 1.05), (6.7, 1.05), GREY)
    ax.text(
        9.85,
        2.7,
        "any other\nexception",
        fontsize=8.5,
        color=GREY,
        ha="left",
        va="center",
    )
    arrow(ax, fi["bottom"], (5, 0.45), GREY)
    ax.text(
        5.15,
        0.6,
        "...then it propagates to the caller",
        fontsize=8.5,
        color=GREY,
        ha="left",
    )
    ax.text(
        5,
        0.05,
        "Keep the try block small: only the line that can raise what you handle.",
        ha="center",
        fontsize=9,
        color=GREY,
    )
    save(fig, L07 / "try_flow.png")


def error_quarantine() -> None:
    fig, ax = new_canvas(11.5, 4.6)
    ax.text(5.75, 4.35, "Quarantine bad records instead of crashing", ha="center", fontsize=13)
    lines = [
        ("1", "QK1,+2547...,1500", True),
        ("2", "garbage", False),
        ("3", "QK3,0712...,50", False),
        ("4", "QK4,+2567...,250", True),
        ("5", "QK5,+2507...,-3", False),
    ]
    ax.text(1.75, 3.75, "input lines", ha="center", fontsize=10, weight="bold")
    for i, (number, text, _) in enumerate(lines):
        ax.text(
            0.35, 3.25 - i * 0.55, number, fontsize=8.5, color=GREY, family="monospace", va="center"
        )
        box(ax, 1.9, 3.25 - i * 0.55, 2.6, 0.42, text, "#f7f7f7", GREY, mono=True, fontsize=8.5)
    step = box(
        ax,
        5.4,
        2.15,
        2.5,
        1.5,
        "for each line:\n  try:\n    parse_record\n    validate",
        LIGHT["blue"],
        BLUE,
        mono=True,
        fontsize=9,
    )
    arrow(ax, (3.3, 2.15), step["left"])
    good = box(
        ax,
        9.4,
        3.15,
        3.4,
        0.95,
        "records\nQK1 1500\nQK4  250",
        LIGHT["green"],
        GREEN,
        mono=True,
        fontsize=9,
    )
    bad = box(
        ax,
        9.4,
        1.2,
        3.4,
        1.25,
        "errors (line, reason)\n2 expected 3 fields\n3 phone not E.164\n5 bad amount",
        LIGHT["red"],
        RED,
        mono=True,
        fontsize=8.5,
    )
    arrow(ax, step["right"], good["left"], GREEN, "else", label_offset=(0, 0.25))
    arrow(
        ax,
        step["right"],
        bad["left"],
        RED,
        "except Record-/\nValidationError",
        label_offset=(-0.55, -0.5),
    )
    ax.text(
        5.75,
        0.1,
        "Bugs (AttributeError, KeyError...) are NOT caught: they must crash and be fixed. "
        "Alert if the error rate jumps.",
        ha="center",
        fontsize=8.8,
        color=GREY,
    )
    save(fig, L07 / "error_quarantine.png")


# --------------------------------------------------------------------------- lesson 08
def path_anatomy() -> None:
    fig, ax = new_canvas(11, 4.4)
    ax.text(5.5, 4.2, "The anatomy of a pathlib.Path", ha="center", fontsize=13)
    parts = [
        ("data/reports/2024/", LIGHT["blue"], BLUE),
        ("maize_prices.final", LIGHT["green"], GREEN),
        (".csv", LIGHT["orange"], ORANGE),
    ]
    char_w = 0.205  # width of one monospace character at fontsize 14 (in data units)
    x = 0.9
    spans = []
    for text, face, edge in parts:
        w = len(text) * char_w
        ax.add_patch(
            FancyBboxPatch(
                (x, 2.45),
                w,
                0.62,
                boxstyle="round,pad=0.02",
                facecolor=face,
                edgecolor=edge,
                lw=1.4,
            )
        )
        ax.text(x + w / 2, 2.76, text, ha="center", va="center", fontsize=14, family="monospace")
        spans.append((x, x + w))
        x += w + 0.06

    def brace(x0, x1, y, label, color, below=True):
        dy = -0.18 if below else 0.18
        ax.plot([x0, x0, x1, x1], [y, y + dy, y + dy, y], color=color, lw=1.4)
        ax.text(
            (x0 + x1) / 2,
            y + dy * 2.2,
            label,
            ha="center",
            va="top" if below else "bottom",
            fontsize=9.5,
            family="monospace",
            color=color,
        )

    (p0, p1), (s0, s1), (x0, x1) = spans
    brace(p0, p1, 2.35, "path.parent", BLUE)
    brace(s0, s1, 2.35, "path.stem", GREEN)
    brace(x0, x1, 2.35, "path.suffix", ORANGE)
    brace(s0, x1, 3.17, "path.name", GREY, below=False)
    ax.text(
        5.5,
        1.0,
        'Path("data") / "reports" / "2024" / "maize_prices.final.csv"\n'
        'path.with_suffix(".json")  ->  data/reports/2024/maize_prices.final.json',
        ha="center",
        va="center",
        fontsize=9.5,
        family="monospace",
    )
    ax.text(
        5.5,
        0.2,
        "The / operator joins parts with the right separator for Windows, macOS and Linux.",
        ha="center",
        fontsize=9,
        color=GREY,
    )
    save(fig, L08 / "path_anatomy.png")


def file_formats() -> None:
    fig, ax = new_canvas(12, 4.6)
    ax.text(6, 4.35, "The same records in three formats", ha="center", fontsize=13)
    panels = [
        (
            "CSV",
            'market,crop,price\nKisumu,maize,42\nNakuru,"beans, red",110',
            "flat table, every value a string;\nquotes protect commas",
            LIGHT["blue"],
            BLUE,
        ),
        (
            "JSON",
            '[\n  {"market": "Kisumu",\n   "crop": "maize",\n   "price": 42},\n'
            '  {"market": "Nakuru",\n   "crop": "beans, red",\n   "price": 110}\n]',
            "one nested value; typed;\nrewrite the whole file to add",
            LIGHT["orange"],
            ORANGE,
        ),
        (
            "JSON Lines",
            '{"market": "Kisumu", ...}\n{"market": "Nakuru", ...}\n\n+ append a new line\n'
            "  for each new record",
            "one JSON record per line;\nappend + stream like CSV",
            LIGHT["green"],
            GREEN,
        ),
    ]
    for i, (title, body, caption, face, edge) in enumerate(panels):
        cx = 2.0 + i * 4.0
        ax.text(cx, 3.85, title, ha="center", fontsize=11, weight="bold")
        patch = FancyBboxPatch(
            (cx - 1.8, 1.55),
            3.6,
            2.0,
            boxstyle="round,pad=0.05",
            facecolor=face,
            edgecolor=edge,
            lw=1.5,
        )
        ax.add_patch(patch)
        ax.text(cx - 1.65, 3.45, body, ha="left", va="top", fontsize=8.3, family="monospace")
        ax.text(cx, 1.05, caption, ha="center", va="center", fontsize=8.8, color=GREY)
    save(fig, L08 / "file_formats.png")


def atomic_write() -> None:
    fig, ax = new_canvas(11.5, 4.9)
    ax.text(5.75, 4.65, "Overwriting in place versus an atomic write", ha="center", fontsize=13)
    # Row 1: unsafe.
    ax.text(0.15, 3.75, 'open(path, "w")', fontsize=9.5, family="monospace", color=RED)
    unsafe = [
        ('state.json\n{"balance": 1500}', LIGHT["green"], GREEN),
        ("state.json\n(erased: 0 bytes)", LIGHT["red"], RED),
        ('state.json\n{"bala', LIGHT["red"], RED),
    ]
    xs = [2.6, 5.75, 8.9]
    prev = None
    for (text, face, edge), x in zip(unsafe, xs, strict=True):
        b = box(ax, x, 3.3, 2.5, 0.7, text, face, edge, mono=True, fontsize=8.8)
        if prev:
            arrow(ax, prev["right"], b["left"], RED)
        prev = b
    ax.text(5.75, 2.75, "power cut here", fontsize=8.5, color=RED, ha="center")
    ax.text(10.4, 3.3, "corrupt!", fontsize=10, color=RED, va="center", weight="bold")
    # Row 2: atomic.
    ax.text(0.15, 2.15, "atomic write", fontsize=9.5, family="monospace", color=GREEN)
    old = box(
        ax,
        2.6,
        1.0,
        2.5,
        0.7,
        'state.json\n{"balance": 1500}',
        LIGHT["green"],
        GREEN,
        mono=True,
        fontsize=8.8,
    )
    tmp = box(
        ax,
        5.75,
        1.7,
        2.5,
        0.7,
        '.state.json.tmp\n{"balance": 1350}',
        LIGHT["orange"],
        ORANGE,
        mono=True,
        fontsize=8.8,
    )
    new = box(
        ax,
        8.9,
        1.0,
        2.5,
        0.7,
        'state.json\n{"balance": 1350}',
        LIGHT["green"],
        GREEN,
        mono=True,
        fontsize=8.8,
    )
    arrow(
        ax,
        old["top"],
        tmp["left"],
        ORANGE,
        "1. write + fsync\n   a temp file",
        label_offset=(-1.0, 0.35),
    )
    arrow(ax, tmp["right"], (8.9, 1.36), GREEN, "2. os.replace", label_offset=(0.55, 0.2))
    arrow(ax, old["right"], new["left"], GREY)
    ax.text(
        5.75,
        0.78,
        "old file untouched until the swap",
        fontsize=8.5,
        color=GREY,
        ha="center",
        va="center",
    )
    ax.text(
        5.75,
        0.15,
        "Readers see the complete old file or the complete new one, never a mixture.",
        ha="center",
        fontsize=9,
        color=GREY,
    )
    save(fig, L08 / "atomic_write.png")


DIAGRAMS: dict[str, Callable[[], None]] = {
    "names_and_objects": names_and_objects,
    "float_precision": float_precision,
    "operator_precedence": operator_precedence,
    "if_elif_flow": if_elif_flow,
    "training_loop_flow": training_loop_flow,
    "loop_patterns": loop_patterns,
    "parameter_kinds": parameter_kinds,
    "legb_scope": legb_scope,
    "closure_factory": closure_factory,
    "string_indexing": string_indexing,
    "text_cleaning_pipeline": text_cleaning_pipeline,
    "unicode_encoding": unicode_encoding,
    "sliding_window": sliding_window,
    "list_aliasing": list_aliasing,
    "batches_and_split": batches_and_split,
    "hash_table": hash_table,
    "set_operations": set_operations,
    "vocabulary_pipeline": vocabulary_pipeline,
    "exception_hierarchy": exception_hierarchy,
    "try_flow": try_flow,
    "error_quarantine": error_quarantine,
    "path_anatomy": path_anatomy,
    "file_formats": file_formats,
    "atomic_write": atomic_write,
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*", help="diagram names to build (default: all)")
    parser.add_argument("--list", action="store_true", help="list available diagrams")
    args = parser.parse_args()
    if args.list:
        print("\n".join(DIAGRAMS))
        return
    for name in args.names or DIAGRAMS:
        DIAGRAMS[name]()


if __name__ == "__main__":
    main()
