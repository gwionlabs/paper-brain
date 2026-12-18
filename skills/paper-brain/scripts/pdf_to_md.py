#!/usr/bin/env python3
# © 2026 Dr. Jana Thiel (Gwion Labs). PolyForm Noncommercial 1.0.0. See LICENSE.
"""pdf_to_md.py -- convert PDFs (and DOCX) into markdown an AI can read. Part of the paper-brain skill.

Usage:
    python3 pdf_to_md.py INPUT OUTPUT                 # mode "full" (default)
    python3 pdf_to_md.py INPUT OUTPUT --mode rich     # tables as markdown, images saved
    python3 pdf_to_md.py INPUT OUTPUT --overwrite     # replace existing .md files

    INPUT   a folder (searched recursively; subfolders are mirrored) or one .pdf/.docx file
    OUTPUT  folder for the .md files (created if missing)

Modes:
    full  All pages as plain text with "----- Page N -----" markers. Best for papers.
    rich  Tables as markdown, images saved to <name>_images/, OCR of image-only pages
          if Tesseract is installed. For data-heavy or scanned PDFs.

Existing .md files are SKIPPED unless --overwrite is given.
Exit code is 1 if any file failed, otherwise 0.

Requirements:
    pip install pymupdf               # full mode
    pip install pymupdf4llm           # rich mode only
    pip install python-docx           # DOCX files only
"""
import argparse
import re
import sys
from pathlib import Path

SUPPORTED = {".pdf", ".docx"}


def need_fitz():
    try:
        import pymupdf  # PyMuPDF >= 1.24
        return pymupdf
    except ImportError:
        pass
    try:
        import fitz  # older PyMuPDF
        return fitz
    except ImportError:
        sys.exit("ERROR: PyMuPDF is not installed. Run:  pip install pymupdf\n"
                 "(on some systems: python3 -m pip install pymupdf)")


def convert_pdf_full(fitz, src: Path, dst: Path):
    doc = fitz.open(src)
    try:
        pages = [f"----- Page {i} -----\n{p.get_text('text').strip()}" for i, p in enumerate(doc, 1)]
        text = "\n\n".join(pages).strip()
        n = len(doc)
    finally:
        doc.close()
    dst.write_text(f"# {src.name}\n\n_Full-text extraction — {n} page(s)._\n\n"
                   f"## Page text\n\n```\n{text}\n```\n", encoding="utf-8")
    chars = len(re.sub(r"----- Page \d+ -----", "", text).strip())
    return chars, n


def convert_pdf_rich(src: Path, dst: Path):
    try:
        import pymupdf4llm
    except ImportError:
        raise RuntimeError("pymupdf4llm not installed. Run:  pip install pymupdf4llm  (rich mode only)")
    img_dir = dst.parent / f"{dst.stem}_images"
    img_dir.mkdir(parents=True, exist_ok=True)
    md = pymupdf4llm.to_markdown(str(src), write_images=True, image_path=str(img_dir),
                                 image_format="png", dpi=150)
    dst.write_text(f"# {src.name}\n\n_Rich extraction — tables as markdown, images in `{img_dir.name}/`._\n\n{md}",
                   encoding="utf-8")


def convert_docx(src: Path, dst: Path):
    try:
        from docx import Document
    except ImportError:
        raise RuntimeError("python-docx not installed. Run:  pip install python-docx")
    text = "\n".join(p.text for p in Document(src).paragraphs if p.text.strip())
    dst.write_text(f"# {src.name}\n\n_DOCX — plain text extraction._\n\n## Page text\n\n```\n{text}\n```\n",
                   encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input", help="folder (searched recursively) or a single .pdf/.docx file")
    ap.add_argument("output", help="folder for the .md files")
    ap.add_argument("--mode", choices=["full", "rich"], default="full")
    ap.add_argument("--overwrite", action="store_true", help="replace existing .md files (default: skip)")
    a = ap.parse_args()

    src_in = Path(a.input).expanduser().resolve()
    out_dir = Path(a.output).expanduser().resolve()
    if not src_in.exists():
        sys.exit(f"ERROR: input not found: {src_in}")
    if src_in.is_file() and src_in.suffix.lower() not in SUPPORTED:
        sys.exit(f"ERROR: unsupported file type: {src_in.name}")

    if src_in.is_file():
        in_dir, files = src_in.parent, [src_in]
    else:
        in_dir = src_in
        files = sorted(f for f in in_dir.rglob("*") if f.is_file() and f.suffix.lower() in SUPPORTED
                       and not f.name.startswith(("~$", ".")))
    if not files:
        print(f"No PDF/DOCX files found under {in_dir}")
        return 0
    fitz = need_fitz() if any(f.suffix.lower() == ".pdf" for f in files) and a.mode == "full" else None
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"Input : {src_in}\nOutput: {out_dir}\nMode  : {a.mode}\nFiles : {len(files)}\n"
          f"Existing .md files: {'overwrite' if a.overwrite else 'skip'}\n")
    w = len(str(len(files)))
    ok = err = skipped = warned = 0
    for i, src in enumerate(files, 1):
        rel = src.relative_to(in_dir)
        dst = out_dir / rel.parent / f"{src.stem}.md"
        tag = f"[{i:>{w}}/{len(files)}]"
        if dst.exists() and not a.overwrite:
            skipped += 1
            print(f"  {tag}  SKIP {rel}: {dst.name} already exists")
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        try:
            if src.suffix.lower() == ".docx":
                convert_docx(src, dst); res = None
            elif a.mode == "rich":
                convert_pdf_rich(src, dst); res = None
            else:
                res = convert_pdf_full(fitz, src, dst)
            ok += 1
            print(f"  {tag}  OK   {rel}")
            if res and res[0] < 25 * res[1]:
                warned += 1
                print(f"           WARN {rel}: very little text ({res[0]} chars / {res[1]} page(s)), "
                      f"probably scanned; try --mode rich")
        except Exception as e:
            err += 1
            print(f"  {tag}  ERR  {rel}: {e}")
    print(f"\nDone.  {ok} converted | {skipped} skipped | {err} failed | {warned} warnings")
    return 1 if err else 0


if __name__ == "__main__":
    sys.exit(main())
