"""Assemble the PDF edition from the book chapters and render it with Quarto (Typst).

Steps:
  1. Concatenate book/00-*.md ... book/12-*.md and the appendices, in order,
     into _build/pdf/book.qmd (chapter 0's own title block is skipped: the cover replaces it).
  2. Write a small stand-alone Quarto project in _build/pdf/ that uses the Typst
     template in meta/templates/ and the shared filter meta/filters/book.lua.
  3. Run `quarto render` there and copy the result to _site/downloads/Beyond-the-Prompt.pdf
     (and to _build/Beyond-the-Prompt.pdf).

Run from the repository root:  python3 meta/scripts/build_pdf.py
Environment: BTP_REPO (owner/name, for absolute links), QUARTO (path to quarto, default "quarto").
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOOK = ROOT / "book"
OUT = ROOT / "_build" / "pdf"
PDF_NAME = "Beyond-the-Prompt.pdf"


def chapter_files() -> list[Path]:
    chapters = sorted(BOOK.glob("[0-9][0-9]-*.md"))
    appendices = sorted(BOOK.glob("Appendix-*.md"))
    if len(chapters) != 13 or len(appendices) != 5:
        raise SystemExit(f"expected 13 chapters and 5 appendices, found {len(chapters)} and {len(appendices)}")
    return chapters + appendices


def body_of(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    if path.name.startswith("00-"):
        m = re.search(r"^# Chapter 0\b", text, re.M)
        if not m:
            raise SystemExit("Chapter 0 heading not found")
        text = text[m.start():]
    return text.rstrip() + "\n"


MAX_W_IN = 6.3   # A4 text width with 2.4 cm margins is about 6.4 in
MAX_H_IN = 8.6   # leave room for a caption on the page


def _fit_image(m: "re.Match") -> str:
    path, h, w = m.group(1), float(m.group(2)), float(m.group(3))
    scale = min(1.0, MAX_W_IN / w, MAX_H_IN / h)
    return f'image("{path}", height: {h * scale:.2f}in, width: {w * scale:.2f}in)'


def main() -> int:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    parts = []
    appendix_started = False
    for f in chapter_files():
        if f.name.startswith("Appendix-") and not appendix_started:
            parts.append("```{=typst}\n#btp-appendix-start()\n```\n")
            appendix_started = True
        parts.append(body_of(f))
    text = "\n\n".join(parts)
    # GitHub renders ```mermaid blocks; Quarto draws them (with headless Chrome) only as {mermaid} cells.
    text = re.sub(r"^```mermaid\s*$", "```{mermaid}", text, flags=re.M)
    (OUT / "book.qmd").write_text(text, encoding="utf-8")

    rel = os.path.relpath(ROOT, OUT)
    (OUT / "_quarto.yml").write_text(f"""project:
  type: default
format:
  typst:
    papersize: a4
    margin:
      x: 2.4cm
      top: 2.6cm
      bottom: 2.4cm
    fontsize: 10.5pt
    fig-width: 6
    fig-format: png
    fig-dpi: 200
    mainfont: "Libertinus Serif"
    toc: false
    include-in-header: {rel}/meta/templates/publisher.typ
    include-before-body: {rel}/meta/templates/cover.typ
    keep-typ: true
    filters:
      - {rel}/meta/filters/book.lua
""", encoding="utf-8")

    env = dict(os.environ, BTP_PDF="1", BTP_ROOT=str(ROOT))
    quarto = os.environ.get("QUARTO", "quarto")
    subprocess.run([quarto, "render", "book.qmd", "--to", "typst"], cwd=OUT, env=env, check=True)

    # Quarto gives each diagram its natural size, so wide or tall diagrams run off the page.
    # Shrink every image to fit the text area (keeping its proportions), then compile again.
    typ = OUT / "book.typ"
    source = typ.read_text(encoding="utf-8")
    fitted = re.sub(r'image\("([^"]+)", height: ([\d.]+)in, width: ([\d.]+)in\)', _fit_image, source)
    if fitted != source:
        typ.write_text(fitted, encoding="utf-8")
        subprocess.run([quarto, "typst", "compile", "book.typ", "book.pdf"], cwd=OUT, env=env, check=True)

    pdf = OUT / "book.pdf"
    shutil.copy(pdf, ROOT / "_build" / PDF_NAME)
    site_dl = ROOT / "_site" / "downloads"
    if (ROOT / "_site").exists():
        site_dl.mkdir(exist_ok=True)
        shutil.copy(pdf, site_dl / PDF_NAME)
    print(f"build_pdf: wrote _build/{PDF_NAME} ({pdf.stat().st_size // 1024} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
