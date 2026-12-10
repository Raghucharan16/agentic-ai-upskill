"""Turn every chapter's NOTES.md into a PDF for reading and revision.

    python tools/build_pdfs.py            # all chapters + combined handbook
    python tools/build_pdfs.py ch05 ch06  # only chapters whose folder starts with these

Writes chXX_*/chXX_*.pdf next to each NOTES.md, and pdf/RAG_Study_Notes.pdf with the chapters built.
Needs only reportlab (pip install reportlab). Supports the Markdown used in the notes:
headings, paragraphs, bullet and numbered lists, tables, fenced code, **bold**, *italic*, `code`, [links](url).
"""
import html
import re
import sys
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    KeepTogether, ListFlowable, ListItem, PageBreak, Paragraph, Preformatted,
    SimpleDocTemplate, Spacer, Table, TableStyle,
)

LAB = Path(__file__).resolve().parents[1]

# ---------- fonts: Windows TTFs (full Unicode: → ≈ Σ), else DejaVu, else Helvetica/Courier ----------
def _register_fonts():
    candidates = [
        ("C:/Windows/Fonts", "arial.ttf", "arialbd.ttf", "ariali.ttf", "consola.ttf"),
        ("/usr/share/fonts/truetype/dejavu", "DejaVuSans.ttf", "DejaVuSans-Bold.ttf",
         "DejaVuSans-Oblique.ttf", "DejaVuSansMono.ttf"),
    ]
    for folder, reg, bold, ital, mono in candidates:
        d = Path(folder)
        if all((d / f).exists() for f in (reg, bold, ital, mono)):
            pdfmetrics.registerFont(TTFont("Body", str(d / reg)))
            pdfmetrics.registerFont(TTFont("Body-Bold", str(d / bold)))
            pdfmetrics.registerFont(TTFont("Body-Italic", str(d / ital)))
            pdfmetrics.registerFont(TTFont("Mono", str(d / mono)))
            pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-Bold", italic="Body-Italic")
            return "Body", "Mono"
    return "Helvetica", "Courier"


BODY, MONO = _register_fonts()
INK, MUTED, ACCENT = colors.HexColor("#1f2328"), colors.HexColor("#57606a"), colors.HexColor("#0b5cad")
CODE_BG, RULE = colors.HexColor("#f4f6f8"), colors.HexColor("#d0d7de")

ST = {
    "h1": ParagraphStyle("h1", fontName=f"{BODY}-Bold" if BODY == "Body" else "Helvetica-Bold",
                         fontSize=20, leading=25, textColor=ACCENT, spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName=f"{BODY}-Bold" if BODY == "Body" else "Helvetica-Bold",
                         fontSize=14, leading=18, textColor=INK, spaceBefore=12, spaceAfter=5),
    "h3": ParagraphStyle("h3", fontName=f"{BODY}-Bold" if BODY == "Body" else "Helvetica-Bold",
                         fontSize=11.5, leading=15, textColor=INK, spaceBefore=8, spaceAfter=3),
    "p": ParagraphStyle("p", fontName=BODY, fontSize=10, leading=14.5, textColor=INK, spaceAfter=5, alignment=TA_LEFT),
    "cell": ParagraphStyle("cell", fontName=BODY, fontSize=8.8, leading=11.5, textColor=INK),
    "code": ParagraphStyle("code", fontName=MONO, fontSize=8.3, leading=11, textColor=INK),
}


# ---------- inline markdown -> reportlab mini-HTML ----------
def inline(text):
    parts = re.split(r"(`[^`]+`)", text)
    out = []
    for part in parts:
        if part.startswith("`") and part.endswith("`") and len(part) > 1:
            out.append(f'<font face="{MONO}" color="#953800">{html.escape(part[1:-1])}</font>')
            continue
        s = html.escape(part, quote=False)
        s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<font color="#0b5cad">\1</font>', s)
        s = re.sub(r"\*\*\*([^*]+?)\*\*\*", r"<b><i>\1</i></b>", s)
        s = re.sub(r"\*\*([^*]*?(?:\*[^*]+\*[^*]*?)*)\*\*", r"<b>\1</b>", s)  # bold may contain *italic*
        s = re.sub(r"(?<![\w*])\*(?!\s)([^*<>]+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", s)
        out.append(s)
    return "".join(out)


# ---------- block markdown -> flowables ----------
def code_block(lines):
    pre = Preformatted("\n".join(lines) or " ", ST["code"])
    t = Table([[pre]], colWidths=[170 * mm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CODE_BG), ("BOX", (0, 0), (-1, -1), 0.5, RULE),
        ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return t


def table_block(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
    cells = [r for r in cells if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
    ncol = max(map(len, cells))
    data = []
    for ri, r in enumerate(cells):
        r = r + [""] * (ncol - len(r))
        data.append([Paragraph(f"<b>{inline(c)}</b>" if ri == 0 else inline(c), ST["cell"]) for c in r])
    t = Table(data, colWidths=[170 * mm / ncol] * ncol, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e8eef6")),
        ("GRID", (0, 0), (-1, -1), 0.4, RULE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    return t


def list_block(items, ordered):
    flow = [ListItem(Paragraph(inline(i), ST["p"]), leftIndent=14) for i in items]
    kw = {"bulletType": "1"} if ordered else {"bulletType": "bullet", "start": "•"}
    return ListFlowable(flow, leftIndent=14, bulletFontName=BODY, bulletFontSize=9, **kw)


def md_to_flowables(md):
    lines, out, i = md.splitlines(), [], 0
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if s.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith("```"):
                j += 1
            block = code_block(lines[i + 1 : j])
            # keep a bold caption ("**Title**") together with its code
            if out and isinstance(out[-1], Paragraph) and getattr(out[-1], "_caption", False):
                out[-1] = KeepTogether([out[-1], block])
            else:
                out.append(block)
            out.append(Spacer(1, 6))
            i = j + 1
        elif s.startswith("#"):
            level = min(len(s) - len(s.lstrip("#")), 3)
            out.append(Paragraph(inline(s.lstrip("#").strip()), ST[f"h{level}"]))
            i += 1
        elif s.startswith("|"):
            j = i
            while j < len(lines) and lines[j].strip().startswith("|"):
                j += 1
            out += [table_block(lines[i:j]), Spacer(1, 6)]
            i = j
        elif re.match(r"^\s*([-*]|\d+\.)\s+", line):
            ordered = bool(re.match(r"^\s*\d+\.", line))
            items = []
            while i < len(lines) and lines[i].strip():
                m = re.match(r"^\s*([-*]|\d+\.)\s+(.*)", lines[i])
                if m:
                    items.append(m.group(2))
                elif items:  # continuation line
                    items[-1] += " " + lines[i].strip()
                i += 1
            out += [list_block(items, ordered), Spacer(1, 4)]
        elif s in ("---", "***"):
            out.append(Spacer(1, 8))
            i += 1
        elif not s:
            i += 1
        else:
            para = [s]
            i += 1
            while i < len(lines) and lines[i].strip() and not re.match(r"^\s*(#|```|\||[-*]\s|\d+\.\s)", lines[i]):
                para.append(lines[i].strip())
                i += 1
            text = " ".join(para)
            p = Paragraph(inline(text), ST["p"])
            p._caption = bool(re.fullmatch(r"\*\*[^*]+\*\*", text))
            out.append(p)
    return out


def _footer(title):
    def draw(canvas, doc):
        canvas.saveState()
        canvas.setFont(BODY, 8)
        canvas.setFillColor(MUTED)
        canvas.drawString(20 * mm, 10 * mm, title)
        canvas.drawRightString(190 * mm, 10 * mm, f"page {doc.page}")
        canvas.restoreState()
    return draw


def build(path, story, title):
    doc = SimpleDocTemplate(str(path), pagesize=A4, title=title, author="rag-lab",
                            leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm, bottomMargin=18 * mm)
    doc.build(story, onFirstPage=_footer(title), onLaterPages=_footer(title))


def main(prefixes):
    chapters = sorted(p for p in LAB.glob("ch*/NOTES.md") if not prefixes or p.parent.name.startswith(tuple(prefixes)))
    combined = []
    for notes in chapters:
        name = notes.parent.name
        flow = md_to_flowables(notes.read_text(encoding="utf-8"))
        build(notes.parent / f"{name}.pdf", flow, f"rag-lab · {name}")
        print("wrote", (notes.parent / f"{name}.pdf").relative_to(LAB))
        combined += md_to_flowables(notes.read_text(encoding="utf-8")) + [PageBreak()]
    if combined:  # handbook = every chapter built in this run
        (LAB / "pdf").mkdir(exist_ok=True)
        build(LAB / "pdf" / "RAG_Study_Notes.pdf", combined[:-1], "rag-lab · RAG study notes")
        print("wrote pdf/RAG_Study_Notes.pdf")


if __name__ == "__main__":
    main(sys.argv[1:])
