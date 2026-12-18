# PDF to markdown (ingest step 1)

The script `scripts/pdf_to_md.py` turns PDFs (and DOCX) into `.md` files the AI can read in full.
Only orchestrate it: collect the details, run it, report back. Never write a new conversion script, and never edit this one.

## 1. Details

- **Source:** normally `<brain>/_raw/_pdf/` (searched recursively; subfolders are mirrored), or one file.
- **Output:** normally `<brain>/_raw/_md/`.
- **Mode:** `full` by default (all pages, plain text, page markers). Use `rich` only if the researcher asks for it,
  or the PDFs are data-heavy (tables, figures) or scanned.

If the researcher gives other folders, use them. Don't guess paths; ask for the full path if one is unclear.

## 2. Preflight

- Check `python3 -c "import pymupdf"` (on Windows `python`). `rich` also needs `pymupdf4llm`; DOCX needs `python-docx`.
- If a package is missing, don't install silently, and don't hand the researcher a terminal task. Ask once whether you
  may install it, then run `python3 -m pip install pymupdf` yourself (add `--user`, or `--break-system-packages` if
  pip refuses).

## 3. Run

Quote all paths (they often contain spaces):

```
python3 "<skill>/scripts/pdf_to_md.py" "<source>" "<output>" --mode full
```

## 4. Existing files

The script never overwrites by default; it prints `SKIP` for existing `.md` files. If any were skipped and the
researcher expected new text, list them and ask before re-running with `--overwrite`.

## 5. Report

- Counts: converted / skipped / failed / warnings, with every failure and its reason.
- Every `WARN` (very little text, probably a scanned PDF): offer `--mode rich` (OCR works only if Tesseract is installed),
  or suggest getting a better copy of the paper.
- Say plainly if everything went through cleanly. Don't summarize the papers here; that is step 4.
