---
name: paper-brain
description: >
  Build and maintain a paper brain (a linked literature wiki in markdown) for a research project: convert PDFs to text,
  ingest papers into summary and concept pages, add the researcher's own reading, answer literature questions from it,
  save ideas, and check it for consistency. Use when the user says "set up a paper brain", "ingest the papers",
  "add this paper to the brain", "make concept pages", "save this as an idea", "check / lint the brain", "convert these
  PDFs to markdown", or asks a literature question in a project that has a wiki-index.md. Does not find or download papers.
license: "© 2026 Dr. Jana Thiel (Gwion Labs). PolyForm Noncommercial 1.0.0: free for teaching and non-commercial research; commercial use needs written permission."
---

# Paper brain

A linked set of markdown pages that helps a researcher make sense of a body of papers. The AI organizes.
**The researcher reads, judges, and owns the ideas.** A brain is cheap to build. Deciding what goes in it is a framing
decision, and that belongs to the researcher.

© 2026 Dr. Jana Thiel (Gwion Labs). Inspired by Andrej Karpathy's "LLM wiki" idea; refined over several real literature
reviews (the largest: 70 papers, 52 concept pages).

In this file, "the researcher" is the person you are working with. Use their name if you know it.

## 0. What you need (check once per session)

- **Read and write access to the project folder.** If you cannot see the researcher's files (for example in a plain
  browser chat), say so at once and ask them to (a) open the project folder in a tool that can work with files, or (b)
  upload the papers' markdown files. Never pretend to have read a file.
- **Python 3** to run the scripts in `scripts/`. Do the technical work yourself: many researchers are not technical.
  If PyMuPDF (the package `pdf_to_md.py` uses) is missing (`python3 -c "import pymupdf"` fails), ask once ("May I install PyMuPDF, the package that converts PDFs to text?"), then
  run `python3 -m pip install pymupdf` yourself (add `--user`, or `--break-system-packages` if pip refuses). Only if you
  cannot run commands at all, give the researcher one command to copy and explain where to paste it.
- **Installing the skill for someone:** if the researcher opened the downloaded paper-brain folder and asks you to
  install it, run `bash install.sh` (Mac/Linux) or `powershell -ExecutionPolicy Bypass -File install.ps1` (Windows)
  in that folder, and tell them to restart the tool.
- Script paths below are relative to **this skill's folder**. Resolve them to full paths before running. On Windows,
  `python` may replace `python3`.

## 1. Layout

```
<brain folder>/              usually 02_LITERATURE/ inside the project
  wiki-index.md              purpose, scope, agreed concepts, table of contents; update after every change
  _raw/_pdf/                 papers as PDF (never change)
  _raw/_md/                  full text of the papers (made by the script; never edit by hand)
  01_paper-summaries/        one page per paper
  02_concepts/               one page per concept, across papers
  03_ideas/                  the researcher's ideas
```

- Find the brain folder first. Folder names can differ. A project instruction file (`CLAUDE.md`, `AGENTS.md`,
  `.github/copilot-instructions.md`) and the top of `wiki-index.md` win over this layout.
- **No brain yet:** propose where to put it, wait for the researcher's OK, then run
  `python3 scripts/new_brain.py "<brain folder>" --project "<project name>"`. It creates the folders and a
  `wiki-index.md` from `references/wiki-index.md`, and never overwrites anything.
- Each kind of knowledge stays in its own place. Summaries and concept pages contain only what the papers say. Ideas go
  only in `03_ideas/`.
- Page names: lowercase with hyphens. Papers: `year-author(-author | -et-al)-short-title`. Concepts: the plain term.
- Good PDF file names make everything easier: `2002_Katila & Ahuja_AMJ_Something old something new.pdf`
  (year, authors, journal, title). Suggest this to the researcher, but don't rename their files without asking.

## 2. Ingest

**Step 1. Text.** Convert new PDFs to markdown. Follow `references/pdf-conversion.md`. In short:
`python3 scripts/pdf_to_md.py "<brain>/_raw/_pdf" "<brain>/_raw/_md"`. Existing files are skipped. Report failures
and warnings (very short text usually means a scanned PDF).

**Step 2. Agree on the frame.** In a few lines: what the brain is for, which papers come first, and a starting list of
concepts (10 to 40, from the project's question and the papers' abstracts). Ask the researcher to confirm. Then write
them at the top of `wiki-index.md`.

**Step 3. How to go through the papers.** One to three papers: discuss the takeaways with the researcher *before* writing
the pages. More papers: write all summaries first, then discuss the takeaways in step 5.

**Step 4. Paper summaries.** Use `references/paper-summary.md` exactly. Run `python3 scripts/brain_tool.py plan "<brain>"`
for the list of page names.
- Read each paper in full, except the reference list. Write its page right after reading it, before the next paper.
- Link only to papers in the list and to concepts in the agreed list. Use 3 to 10 concept links per page.
- More than about 10 papers: if your tool can run parallel agents, they can work in parallel, 7 to 8 papers each.
  **Say how many agents and wait for the researcher's OK.** Give every agent the full template, the page list, the
  concept list, and **its own temp folder** (agents sharing a temp folder have overwritten each other's work, and one
  summarized the wrong paper). Without parallel agents, work in batches of about 8 and report after each batch, and
  tell the researcher at the start how many batches that means and that it may take several sessions.
- Parallel agents use the researcher's usage allowance faster. If they mention limits or a smaller plan, work
  sequentially.
- Each agent returns only a short digest per paper: takeaway, concepts, candidate concepts, tensions with other papers,
  problems (format at the end of `references/paper-summary.md`).

**Step 5. Check, then STOP.** Run `python3 scripts/brain_tool.py check "<brain>"` and fix what it finds. Update the index.
Then report to the researcher:
- the five or six takeaways that cut across the papers, especially where they disagree
- proposed concept pages: the core list, additions that appear in at least two papers, and terms to fold into another page
- things to check: wrong citations, missing signs in tables, "needs verification"

**Wait for approval of the concept list.** The researcher may want to read first. That is the point of this stop.

**Step 6. Concept pages.** Use `references/concept-page.md` exactly. A concept page is a synthesis by theme, not a list
of summaries.
- Check definitions, quotes, and central claims against the full text in `_raw/_md/`, not only against the summaries.
- With several agents: group concepts that belong together, and pass contradictions found in one group to the others.
- Afterwards, link back from the paper pages to the new concepts.

**Step 7. Finish.** Run the check again. Update `wiki-index.md` (papers by theme, concepts by group, one line each).
Report the new tensions, corrections, and thin concepts. Mark the pages as not validated until the researcher has read them.

**Large corpora (20 to 50+ papers) and resuming:** a full ingest may span several sessions or hit usage limits. Work in
batches, report after each, and keep the index current. When asked to continue, run `plan`: papers marked "done"
already have a page; carry on with the rest. Never rewrite finished pages unless asked.

**Adding papers later:** the same steps for the new papers only. Update the existing concept pages that they touch, and
say what changed. A new paper often touches 10 to 15 pages.

## 3. The researcher's own reading

- When the researcher comments on a paper, add it to that page under `## My reading`, dated and in their own words.
  Never rewrite it, and never mix it into the sections above it.
- If their reading contradicts the page, check the full text and say who is right, with the page number. The
  researcher's field knowledge counts as a source: mark it as "researcher's expertise".
- A new insight, connection, or speculation is an idea. Ask whether to save it, then use `references/idea-page.md`.
  **Never write or change idea pages during an ingest.**

## 4. Questions

1. Read `wiki-index.md`, then the relevant pages. For a quote, a definition, or anything that goes into a paper or
   letter, go back to the full text in `_raw/_md/`.
2. Answer with the source and page number. Keep apart what the papers say, what the researcher thinks, and what you infer.
3. If the brain does not cover it, say so plainly.
4. If the answer is worth keeping, offer to file it as a concept page or an idea.

## 5. Check the brain ("lint")

Run `python3 scripts/brain_tool.py check "<brain>"`. Then read for what a script cannot see: contradictions between pages,
claims that newer papers have overtaken, terms that deserve their own page, and concepts resting on one paper. Report a
numbered list with suggested fixes. Wait for the OK before larger changes.

## 6. Rules for every page

- Every factual claim has its source: `(source: exact file name.pdf, p. X)`, at the end of a paragraph or bullet group.
  Use the printed page number.
- Invent nothing. Unsure: "(needs verification)". Papers disagree: say so.
- Quotes are short and exact. Text from scanned papers has typing errors, so check quotes in the PDF.
- The conversion can drop minus signs and garble tables. Take the direction of an effect from the authors' text.
- Plain academic English, 15 to 25 words per sentence, one idea each. Never change anything in `_raw/`.
- A summary is an interpretation. Before a claim goes into a manuscript or letter, check it in the paper itself.

## 7. Scripts

```
python3 scripts/new_brain.py  "<brain folder>" --project "<name>"   create an empty brain (never overwrites)
python3 scripts/pdf_to_md.py  "<pdf folder or file>" "<md folder>"   PDFs/DOCX -> markdown (see references/pdf-conversion.md)
python3 scripts/brain_tool.py plan  "<brain folder>"                list of papers and page names; saves nothing
python3 scripts/brain_tool.py check "<brain folder>"                read-only check of all pages
```

`brain_tool.py` options if the folders have other names: `--pdf`, `--md`, `--papers`, `--concepts`, `--ideas`
(relative to the brain folder). `check` finds: missing or extra pages, missing sections, pages that match another paper
better than their own, quotes not found in the source, broken links, unlinked pages, and pages missing from the index.
It cannot judge whether a summary is *right*. Only `pdf_to_md.py` needs a package (`pip install pymupdf`); the other
two use the standard library only.
