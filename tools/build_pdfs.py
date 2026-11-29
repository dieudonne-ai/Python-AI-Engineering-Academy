"""Render each lesson's ``lesson.md`` into a printable PDF handout.

The academy's Markdown uses a small, predictable subset (headings, paragraphs,
bullet/numbered lists, fenced code, tables, images, block quotes and horizontal
rules), so a compact converter built on ReportLab is enough and keeps the toolchain
pure Python — no LaTeX or browser required.

Usage:
    python tools/build_pdfs.py                  # rebuild every handout
    python tools/build_pdfs.py --only lesson-08 # only lessons whose path contains TEXT
Output:
    docs/pdf/<module>--<lesson>.pdf
"""

from __future__ import annotations

import argparse
import html
import re
import unicodedata
from pathlib import Path

import matplotlib
from fontTools.ttLib import TTFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as RLTTFont
from reportlab.platypus import (
    HRFlowable,
    Image,
    ListFlowable,
    ListItem,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "docs" / "pdf"

# DejaVu ships with matplotlib (a project dependency), so it is always available and
# covers far more Unicode than the PDF base-14 fonts.
FONT_DIR = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
FONTS = {
    "Body": "DejaVuSans.ttf",
    "Body-Bold": "DejaVuSans-Bold.ttf",
    "Body-Italic": "DejaVuSans-Oblique.ttf",
    "Mono": "DejaVuSansMono.ttf",
}
for font_name, file_name in FONTS.items():
    pdfmetrics.registerFont(RLTTFont(font_name, str(FONT_DIR / file_name)))
pdfmetrics.registerFontFamily(
    "Body", normal="Body", bold="Body-Bold", italic="Body-Italic", boldItalic="Body-Bold"
)

# Characters the font cannot draw are replaced so the PDF never shows empty boxes.
SUPPORTED = set(TTFont(str(FONT_DIR / FONTS["Body"]))["cmap"].getBestCmap())
REPLACEMENTS = {"✅": "[yes]", "❌": "[no]", "⚠️": "Warning:", "⚠": "Warning:", "️": ""}

ACCENT = colors.HexColor("#3b6ea8")
CODE_BG = colors.HexColor("#f4f6f8")

base = getSampleStyleSheet()
STYLES = {
    "h1": ParagraphStyle("h1", parent=base["Title"], fontName="Body-Bold", fontSize=20,
                         textColor=ACCENT, spaceAfter=10),
    "h2": ParagraphStyle("h2", parent=base["Heading2"], fontName="Body-Bold", fontSize=14,
                         textColor=ACCENT, spaceBefore=12, spaceAfter=6),
    "h3": ParagraphStyle("h3", parent=base["Heading3"], fontName="Body-Bold", fontSize=11.5,
                         spaceBefore=8, spaceAfter=4),
    "body": ParagraphStyle("body", parent=base["BodyText"], fontName="Body", fontSize=9.5,
                           leading=13.5, spaceAfter=5),
    "quote": ParagraphStyle("quote", parent=base["BodyText"], fontName="Body-Italic",
                            fontSize=9, leading=12.5, textColor=colors.HexColor("#555555"),
                            leftIndent=12, spaceAfter=6),
    "code": ParagraphStyle("code", fontName="Mono", fontSize=8, leading=10.5,
                           backColor=CODE_BG, borderPadding=6, leftIndent=6, rightIndent=6,
                           spaceBefore=4, spaceAfter=8),
    "cell": ParagraphStyle("cell", fontName="Body", fontSize=8, leading=10),
    "cell_head": ParagraphStyle("cell_head", fontName="Body-Bold", fontSize=8, leading=10,
                                textColor=colors.white),
    "caption": ParagraphStyle("caption", fontName="Body-Italic", fontSize=8,
                              alignment=TA_CENTER, textColor=colors.grey, spaceAfter=8),
}  # fmt: skip


def clean_text(text: str) -> str:
    # ReportLab does no glyph shaping, so prefer precomposed characters (NFC): "ṣ" as
    # one glyph renders far better than "s" followed by a combining dot below.
    text = unicodedata.normalize("NFC", text)
    for old, new in REPLACEMENTS.items():
        text = text.replace(old, new)
    # Collapse runs of glyphs the font lacks (e.g. Ethiopic script) into one marker.
    out, in_gap = [], False
    for ch in text:
        if ord(ch) in SUPPORTED or ch in "\n\t":
            out.append(ch)
            in_gap = False
        elif not in_gap:
            out.append("[non-Latin script]")
            in_gap = True
    return "".join(out)


def inline(text: str) -> str:
    """Convert inline Markdown (code, bold, italics, links) to ReportLab markup."""
    text = clean_text(text)
    # 1. Pull code spans out first so their contents are not treated as markup.
    spans: list[str] = []

    def stash(match: re.Match) -> str:
        code = html.escape(match.group(1), quote=False)
        spans.append(f'<font face="Mono" color="#8a3b12">{code}</font>')
        return f"\x00{len(spans) - 1}\x00"

    text = re.sub(r"`([^`]+)`", stash, text)
    # 2. Escape and convert emphasis/links (these may now wrap code placeholders).
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", text)
    text = re.sub(r"(?<![\w\x00])_(?!\s)(.+?)(?<!\s)_(?![\w\x00])", r"<i>\1</i>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<font color="#3b6ea8">\1</font>', text)
    # 3. Restore code spans.
    return re.sub(r"\x00(\d+)\x00", lambda m: spans[int(m.group(1))], text)


def split_row(line: str) -> list[str]:
    """Split a Markdown table row, respecting `code spans` and escaped pipes (``\\|``)."""
    cells, current, in_code = [], "", False
    for ch in line.strip().strip("|"):
        if ch == "`":
            in_code = not in_code
        if ch == "|" and current.endswith("\\"):
            current = current[:-1] + ch  # GitHub-style escaped pipe: keep a literal "|"
        elif ch == "|" and not in_code:
            cells.append(current.strip())
            current = ""
        else:
            current += ch
    cells.append(current.strip())
    return cells


def make_table(rows: list[list[str]], width: float) -> Table:
    header, body = rows[0], rows[1:]
    data = [[Paragraph(inline(c), STYLES["cell_head"]) for c in header]]
    data += [[Paragraph(inline(c), STYLES["cell"]) for c in row] for row in body]
    table = Table(data, colWidths=[width / len(header)] * len(header), repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), ACCENT),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, CODE_BG]),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c8d0da")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    return table


def make_image(path: Path, alt: str, max_width: float) -> list:
    image = Image(str(path))
    scale = min(1.0, max_width / image.imageWidth)
    image.drawWidth = image.imageWidth * scale
    image.drawHeight = image.imageHeight * scale
    return [image, Paragraph(inline(alt), STYLES["caption"])]


LIST_ITEM = re.compile(r"^(\s*)([-*]|\d+\.)\s+(.*)$")


def markdown_to_flowables(md: str, base_dir: Path, width: float) -> list:
    flow: list = []
    lines = md.splitlines()
    i = 0
    paragraph: list[str] = []

    def flush_paragraph() -> None:
        if paragraph:
            flow.append(Paragraph(inline(" ".join(paragraph)), STYLES["body"]))
            paragraph.clear()

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("```"):
            flush_paragraph()
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            flow.append(Preformatted(clean_text("\n".join(code_lines)), STYLES["code"]))
        elif not stripped:
            flush_paragraph()
        elif stripped.startswith("#"):
            flush_paragraph()
            level = len(stripped) - len(stripped.lstrip("#"))
            style = STYLES[f"h{min(level, 3)}"]
            flow.append(Paragraph(inline(stripped[level:].strip()), style))
        elif stripped == "---":
            flush_paragraph()
            flow.append(HRFlowable(width="100%", color=colors.HexColor("#d0d7de"), spaceBefore=4))
        elif stripped.startswith("![") and "](" in stripped:
            flush_paragraph()
            alt = stripped[2 : stripped.index("]")]
            target = stripped[stripped.index("](") + 2 : -1]
            image_path = base_dir / target
            if image_path.is_file():
                flow.extend(make_image(image_path, alt, width))
        elif stripped.startswith(">"):
            flush_paragraph()
            flow.append(Paragraph(inline(stripped.lstrip("> ")), STYLES["quote"]))
        elif stripped.startswith("|"):
            flush_paragraph()
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                row = split_row(lines[i])
                if not all(re.fullmatch(r":?-{3,}:?", c) for c in row):
                    rows.append(row)
                i += 1
            flow.append(make_table(rows, width))
            flow.append(Spacer(1, 6))
            continue
        elif LIST_ITEM.match(line):
            flush_paragraph()
            items, ordered = [], LIST_ITEM.match(line).group(2)[0].isdigit()
            while i < len(lines) and (match := LIST_ITEM.match(lines[i])):
                text = match.group(3)
                i += 1
                # Continuation lines are indented and are not new list items.
                while (
                    i < len(lines)
                    and lines[i].startswith("   ")
                    and lines[i].strip()
                    and not LIST_ITEM.match(lines[i])
                ):
                    text += " " + lines[i].strip()
                    i += 1
                items.append(ListItem(Paragraph(inline(text), STYLES["body"]), leftIndent=14))
            flow.append(
                ListFlowable(
                    items,
                    bulletType="1" if ordered else "bullet",
                    start="1" if ordered else None,
                    bulletFontName="Body",
                    bulletFontSize=8 if not ordered else 9,
                    leftIndent=14,
                )
            )
            continue
        else:
            paragraph.append(stripped)
        i += 1
    flush_paragraph()
    return flow


def footer(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("Body", 7.5)
    canvas.setFillColor(colors.grey)
    canvas.drawString(2 * cm, 1.2 * cm, "Python & AI Engineering Academy")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {doc.page}")
    canvas.restoreState()


def build_pdf(lesson_md: Path) -> Path:
    module_dir = lesson_md.parent.parent.name
    out = OUT_DIR / f"{module_dir}--{lesson_md.parent.name}.pdf"
    doc = SimpleDocTemplate(
        str(out),
        pagesize=A4,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
        topMargin=1.8 * cm,
        bottomMargin=2 * cm,
        title=lesson_md.read_text(encoding="utf-8").splitlines()[0].lstrip("# "),
        author="Python & AI Engineering Academy",
    )
    flow = markdown_to_flowables(lesson_md.read_text(encoding="utf-8"), lesson_md.parent, doc.width)
    doc.build(flow, onFirstPage=footer, onLaterPages=footer)
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Render lesson.md files into PDF handouts.")
    parser.add_argument(
        "--only",
        metavar="TEXT",
        help="only build lessons whose path contains TEXT (avoids rewriting unchanged PDFs)",
    )
    args = parser.parse_args()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    lessons = sorted((ROOT / "modules").glob("*/lesson-*/lesson.md"))
    selected = [md for md in lessons if not args.only or args.only in md.as_posix()]
    if not selected:
        parser.error(f"no lesson matches {args.only!r}")
    for lesson_md in selected:
        out = build_pdf(lesson_md)
        print(f"wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
