"""Turn the PR review notes in notes/*.md into PDFs.

    python tools/notes_to_pdf.py

Writes pdf/<note>.pdf for each note and pdf/PR_Review_Notes.pdf with all of them combined.
Reuses the Markdown renderer from rag-lab/tools/build_pdfs.py (needs reportlab).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "rag-lab" / "tools"))
from build_pdfs import PageBreak, build, md_to_flowables  # noqa: E402

out = ROOT / "pdf"
out.mkdir(exist_ok=True)
combined = []
for note in sorted((ROOT / "notes").glob("*.md")):
    md = note.read_text(encoding="utf-8")
    build(out / f"{note.stem}.pdf", md_to_flowables(md), f"PR reviews · {note.stem}")
    combined += md_to_flowables(md) + [PageBreak()]
    print("wrote", f"pdf/{note.stem}.pdf")
if combined:
    build(out / "PR_Review_Notes.pdf", combined[:-1], "PR review notes")
    print("wrote pdf/PR_Review_Notes.pdf")
