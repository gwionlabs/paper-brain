#!/usr/bin/env python3
# © 2026 Dr. Jana Thiel (Gwion Labs). PolyForm Noncommercial 1.0.0. See LICENSE.
"""brain_tool.py -- plan and check a paper brain. Read-only, standard library only.

  python3 -I brain_tool.py plan  BRAIN   papers and proposed page names
  python3 -I brain_tool.py check BRAIN   check all pages; exit 1 if there are problems

Part of the paper-brain skill.
"""
import argparse, re, sys, unicodedata
from collections import Counter
from pathlib import Path

PAPER = ["**Summary**:", "**Sources**:", "**Last updated**:", "## Research question", "## Core argument and findings", "## Related pages"]
CONCEPT = ["**Summary**:", "**Sources**:", "**Last updated**:", "## Definitions", "## Papers in the corpus", "## Related pages"]
LINK = re.compile(r"\[\[([^\]|#]+)")
STOP = set("the a an of and in to for from on with how what is are by at as its it be".split())


def ascii_(s):
    s = s.replace("\ufb01", "fi").replace("\ufb02", "fl").replace("ø", "o").replace("Ø", "O")
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()


def words(s):
    return re.findall(r"[a-z0-9]+", ascii_(s).lower())


def squash(s):
    return "".join(words(s))


def toks(s):
    return set(re.findall(r"[a-z]{5,}|\d{3,}", ascii_(s).lower()))


def read(p):
    return p.read_text(encoding="utf-8", errors="replace")


def nfc(s):
    return unicodedata.normalize("NFC", s)


def slug(stem):
    """2002_Katila & Ahuja_AMJ_Something Old -> 2002-katila-ahuja-something-old"""
    parts = stem.split("_")
    if len(parts) >= 4 and re.match(r"\d{4}", parts[0]):
        parts = parts[:2] + parts[3:]
    return "-".join(words(" ".join(parts)))


def sources(text):
    m = re.search(r"\*\*Sources\*\*:\s*(.+)", text)
    return nfc(m.group(1)).replace("`", "") if m else ""


def quotes(text):
    """Text inside quotation marks, 25 to 400 characters. Straight quotes are paired within a line; odd lines are skipped."""
    out = re.findall(r"\u201c([^\u201c\u201d\n]+)\u201d", text)
    for ln in text.splitlines():
        seg = ln.split('"')
        if len(seg) % 2:
            out += seg[1::2]
    return [q for q in out if 25 <= len(q) <= 400]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["plan", "check"]); ap.add_argument("brain")
    ap.add_argument("--pdf", default="_raw/_pdf"); ap.add_argument("--md", default="_raw/_md")
    ap.add_argument("--papers", default="01_paper-summaries"); ap.add_argument("--concepts", default="02_concepts")
    ap.add_argument("--ideas", default="03_ideas")
    a = ap.parse_args()
    B = Path(a.brain).expanduser()
    if not B.is_dir():
        sys.exit(f"not a folder: {B}")
    pdfs = {nfc(p.stem): p for p in sorted((B / a.pdf).rglob("*.pdf"))}
    mds = {nfc(p.stem): p for p in sorted((B / a.md).rglob("*.md"))} if (B / a.md).is_dir() else {}
    get = lambda d: {p.stem: p for p in sorted((B / d).glob("*.md"))} if (B / d).is_dir() else {}
    papers, concepts, ideas = get(a.papers), get(a.concepts), get(a.ideas)
    src_of = {}
    for s, p in papers.items():
        line = sources(read(p))
        src_of[s] = next((k for k in pdfs if k + ".pdf" in line), None) or next((k for k in mds if k in line), None)
    done = {v for v in src_of.values() if v}

    if a.cmd == "plan":
        print("page name | source file | words | status")
        for k in sorted(set(pdfs) | set(mds)):
            n = len(read(mds[k]).split()) if k in mds else 0
            print(f"{slug(k)} | {k}.pdf | {n or 'NO TEXT YET'} | {'done' if k in done else 'to do'}")
        print(f"\n{len(pdfs)} PDFs, {len(mds)} text files, {len(done)} papers with a page")
        return 0

    bad, note = [], []
    pages = {**papers, **concepts, **ideas}
    for k in sorted(set(pdfs) - done):
        bad.append(f"no summary page for {k}.pdf")
    text = {k: read(p) for k, p in mds.items()}
    vocab = {k: toks(t) for k, t in text.items()}
    df = Counter(w for s in vocab.values() for w in s)
    flat = {k: squash(re.sub(r"-{3,} Page \d+ -{3,}", "", t)) for k, t in text.items()}
    inbound = Counter()
    for s, p in pages.items():
        t = read(p)
        kind = "paper" if s in papers else "concept" if s in concepts else "idea"
        for l in set(LINK.findall(t)):
            l = l.strip()
            if l in pages:
                inbound[l] += l != s
            else:
                bad.append(f"{s}: broken link [[{l}]]")
        if kind == "idea":
            if "**Status**" not in t:
                bad.append(f"{s}: idea page without a status")
            continue
        miss = [h for h in (PAPER if kind == "paper" else CONCEPT) if h not in t]
        if miss:
            bad.append(f"{s}: missing {', '.join(miss)}")
        if t.count("(source:") < 3:
            bad.append(f"{s}: only {t.count('(source:')} source tags")
        nv = t.count("needs verification")
        if nv:
            note.append(f"{s}: {nv} x 'needs verification'")
        body = re.split(r"^## (?:Connections|My reading|Jana's reading)", t, flags=re.M)[0]
        if kind == "paper":
            own = src_of[s]
            if not own:
                bad.append(f"{s}: source file not found in the raw folder"); continue
            if own not in text:
                note.append(f"{s}: no text file, content not checked"); continue
            h = re.search(r"^# (.+)$", t, re.M)
            tw = [w for w in words(h.group(1)) if len(w) > 3 and w not in STOP] if h else []
            head = squash(text[own][:15000])
            if tw and sum(w in head for w in tw) / len(tw) < 0.7:
                note.append(f"{s}: title does not match its source well")
            rare = {w for w in toks(body) if 0 < df[w] <= max(2, len(text) // 18)}
            if len(text) > 2 and len(rare) >= 8:
                sc = {k: len(rare & v) / len(rare) for k, v in vocab.items()}
                best = max(sc, key=sc.get)
                if best != own:
                    bad.append(f"{s}: reads more like {best} than like its own source")
            pool = [own]
        else:
            line = sources(t)
            pool = [k for k in text if k in line]
        for q in quotes(body):
            parts = [squash(x) for x in re.split(r"\[[^\]]*\]|\u2026|\.\.\.", q)]
            parts = [x for x in parts if len(x) > 15]
            if pool and parts and not any(all(x in flat[k] for x in parts) for k in pool):
                note.append(f"{s}: quote not found word for word: \"{q[:80]}\"")
    idx = B / "wiki-index.md"
    if idx.exists():
        listed = {x.strip() for x in LINK.findall(read(idx))}
        for s in sorted((set(papers) | set(concepts)) - listed):
            bad.append(f"{s}: not in wiki-index.md")
        for s in sorted(listed - set(pages)):
            bad.append(f"wiki-index.md: broken link [[{s}]]")
    else:
        bad.append("wiki-index.md is missing")
    for s in sorted(set(concepts) | set(papers)):
        if not inbound[s]:
            note.append(f"{s}: no other page links to it")
    print(f"{len(papers)} paper pages, {len(concepts)} concept pages, {len(ideas)} ideas, {len(pdfs)} PDFs, {len(mds)} text files\n")
    for x in bad:
        print("PROBLEM  " + x)
    for x in note:
        print("look at  " + x)
    print(f"\n{len(bad)} problem(s), {len(note)} thing(s) to look at.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
