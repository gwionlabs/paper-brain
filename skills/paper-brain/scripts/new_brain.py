#!/usr/bin/env python3
# © 2026 Dr. Jana Thiel (Gwion Labs). PolyForm Noncommercial 1.0.0. See LICENSE.
"""new_brain.py -- create an empty paper brain. Part of the paper-brain skill. Standard library only.

    python3 new_brain.py "<brain folder>" --project "My research project"

Creates (and never overwrites):
    <brain folder>/wiki-index.md
    <brain folder>/_raw/_pdf/          put your PDFs here
    <brain folder>/_raw/_md/           full text, made by pdf_to_md.py
    <brain folder>/01_paper-summaries/
    <brain folder>/02_concepts/
    <brain folder>/03_ideas/
"""
import argparse
import datetime
import sys
from pathlib import Path

FOLDERS = ["_raw/_pdf", "_raw/_md", "01_paper-summaries", "02_concepts", "03_ideas"]

INDEX = """# Wiki index: {project}

Kept with the skill `paper-brain`.

**Purpose:** _(to agree with the AI in ingest step 2: what the brain is for; the questions you read with)_
**Corpus:** _(which papers, how many, what was left out)_
**Extra section on every paper page:** none
**Scope notes:** none

**Last updated**: {today}

---

## Paper notes

_(none yet. After the ingest: grouped by theme, one line each: link to the paper page, then its main point)_

## Concept pages

_(none yet. Agreed list with approval date; after step 6: grouped, one line each: link to the concept page, then its meaning)_
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("brain", help="folder for the brain, e.g. .../MyProject/02_LITERATURE")
    ap.add_argument("--project", default=None, help="project name for wiki-index.md")
    a = ap.parse_args()
    b = Path(a.brain).expanduser().resolve()
    project = a.project or (b.parent.name if b.name.lower().endswith("literature") else b.name)
    made = []
    for f in FOLDERS:
        p = b / f
        if not p.exists():
            p.mkdir(parents=True); made.append(f + "/")
    idx = b / "wiki-index.md"
    if not idx.exists():
        idx.write_text(INDEX.format(project=project, today=datetime.date.today().isoformat()), encoding="utf-8")
        made.append("wiki-index.md")
    print(f"Brain folder: {b}")
    print("Created: " + (", ".join(made) if made else "nothing (everything already existed)"))
    print(f"Next: put the PDFs into {b / '_raw' / '_pdf'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
