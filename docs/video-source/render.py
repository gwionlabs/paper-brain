#!/usr/bin/env python3
"""Render the paper-brain explainer. usage: render.py [still SCENE T OUT.png] | [all]"""
import math, os, subprocess, sys
import cairocffi as cairo

W, H, FPS = 1280, 720, 30
BG = (0.965, 0.953, 0.933); INK = (0.12, 0.137, 0.157); MUTED = (0.47, 0.49, 0.53)
ACC = (0.784, 0.333, 0.239); TEAL = (0.165, 0.498, 0.478); CARD = (1, 1, 1); LINE = (0.86, 0.84, 0.81)
GOLD = (0.85, 0.62, 0.18); DARK = (0.13, 0.15, 0.17)
SANS, MONO = "DM Sans", "DejaVu Sans Mono"


def clamp(x, a=0, b=1): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def win(t, a, d=0.5): return ease((t - a) / d)


def rgba(c, a=1): return (*c, a)


def rr(cx, x, y, w, h, r):
    cx.new_path(); cx.arc(x + w - r, y + r, r, -math.pi / 2, 0); cx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); cx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); cx.close_path()


def box(cx, x, y, w, h, fill=CARD, a=1, r=14, stroke=LINE, shadow=True):
    if a <= 0: return
    if shadow:
        rr(cx, x + 2, y + 5, w, h, r); cx.set_source_rgba(0, 0, 0, 0.06 * a); cx.fill()
    rr(cx, x, y, w, h, r); cx.set_source_rgba(*fill, a); cx.fill_preserve()
    if stroke: cx.set_source_rgba(*stroke, a); cx.set_line_width(1.5); cx.stroke()
    else: cx.new_path()


def text(cx, s, x, y, size=28, col=INK, a=1, bold=False, font=SANS, anchor="l", italic=False):
    if a <= 0 or not s: return 0
    cx.select_font_face(font, cairo.FONT_SLANT_ITALIC if italic else cairo.FONT_SLANT_NORMAL,
                        cairo.FONT_WEIGHT_BOLD if bold else cairo.FONT_WEIGHT_NORMAL)
    cx.set_font_size(size)
    w = cx.text_extents(s)[4]
    xx = x - w / 2 if anchor == "c" else x - w if anchor == "r" else x
    cx.move_to(xx, y); cx.set_source_rgba(*col, a); cx.show_text(s)
    return w


def tw(cx, s, size, bold=False, font=SANS):
    cx.select_font_face(font, 0, cairo.FONT_WEIGHT_BOLD if bold else 0); cx.set_font_size(size)
    return cx.text_extents(s)[4]


def typed(s, t, a, cps=28):
    n = int(clamp((t - a) * cps, 0, len(s))); return s[:n]


def arrow(cx, x1, y1, x2, y2, a=1, col=MUTED, p=1.0):
    if a <= 0 or p <= 0: return
    x2, y2 = x1 + (x2 - x1) * p, y1 + (y2 - y1) * p
    cx.set_source_rgba(*col, a); cx.set_line_width(3); cx.move_to(x1, y1); cx.line_to(x2, y2); cx.stroke()
    ang = math.atan2(y2 - y1, x2 - x1)
    cx.move_to(x2, y2)
    for s in (2.6, -2.6):
        cx.line_to(x2 - 14 * math.cos(ang + s * 0.18), y2 - 14 * math.sin(ang + s * 0.18))
    cx.close_path(); cx.fill()


def doc_icon(cx, x, y, s=1, col=ACC, a=1, label=None):
    w, h = 46 * s, 58 * s
    box(cx, x, y, w, h, CARD, a, 6 * s, stroke=col)
    cx.set_source_rgba(*col, a)
    rr(cx, x, y + h - 18 * s, w, 18 * s, 6 * s); cx.fill()
    if label: text(cx, label, x + w / 2, y + h - 5 * s, 11 * s, (1, 1, 1), a, True, anchor="c")
    for i in range(3):
        cx.set_source_rgba(*LINE, a); cx.rectangle(x + 8 * s, y + (10 + i * 8) * s, (30 - (i == 2) * 10) * s, 3 * s); cx.fill()


def folder_icon(cx, x, y, s=1, col=GOLD, a=1):
    cx.set_source_rgba(*col, a)
    rr(cx, x, y, 22 * s, 10 * s, 3 * s); cx.fill()
    rr(cx, x, y + 5 * s, 40 * s, 28 * s, 4 * s); cx.fill()


def header(cx, t, n, title, dur):
    a = win(t, 0.0, 0.4) * (1 - win(t, dur - 0.35, 0.35))
    # progress pills
    for i in range(6):
        cx.set_source_rgba(*(ACC if i < n else LINE), a); rr(cx, 60 + i * 34, 48, 26, 6, 3); cx.fill()
    text(cx, f"STEP {n} OF 6", 60, 92, 15, ACC, a, True)
    text(cx, title, 60, 132, 38, INK, a, True)


def caption(cx, t, s, dur, start=0.3):
    a = win(t, start, 0.5) * (1 - win(t, dur - 0.35, 0.35))
    text(cx, s, W / 2, H - 46, 22, MUTED, a, anchor="c")


def fade_all(t, dur): return win(t, 0, 0.4) * (1 - win(t, dur - 0.35, 0.35))


# ---------------- scenes ----------------

def s_title(cx, t, d):
    a = fade_all(t, d)
    # little network of nodes
    nodes = [(880, 250), (1010, 190), (1100, 320), (960, 380), (1150, 470), (1020, 520), (860, 470)]
    edges = [(0, 1), (1, 2), (0, 3), (2, 3), (2, 4), (3, 5), (4, 5), (5, 6), (6, 3), (0, 6)]
    for i, (p, q) in enumerate(edges):
        pa = win(t, 0.6 + i * 0.12, 0.5) * a
        cx.set_source_rgba(*LINE, pa); cx.set_line_width(3)
        cx.move_to(*nodes[p]); cx.line_to(*nodes[q]); cx.stroke()
    for i, (x, y) in enumerate(nodes):
        na = win(t, 0.3 + i * 0.1, 0.4) * a
        col = [ACC, TEAL, GOLD][i % 3]
        cx.set_source_rgba(*col, na); cx.arc(x, y, 16 + (i % 2) * 8, 0, 2 * math.pi); cx.fill()
    ya = win(t, 0.2, 0.6) * a
    text(cx, "PAPER BRAIN", 100, 250, 20, ACC, ya, True)
    text(cx, "Set up a literature", 100, 320, 56, INK, ya, True)
    text(cx, "brain for your project", 100, 386, 56, INK, ya, True)
    text(cx, "in six steps, with Claude, ChatGPT or Copilot", 100, 440, 26, MUTED, win(t, 0.9, 0.6) * a)


def s_what(cx, t, d):
    a = fade_all(t, d)
    text(cx, "What you get", 60, 110, 40, INK, a, True)
    # PDFs on left
    for i in range(4):
        doc_icon(cx, 110 + (i % 2) * 64, 220 + (i // 2) * 80, 1, ACC, win(t, 0.3 + i * 0.1) * a, "PDF")
    text(cx, "your papers", 160, 410, 20, MUTED, win(t, 0.6) * a, anchor="c")
    arrow(cx, 270, 300, 420, 300, win(t, 1.0) * a, MUTED, win(t, 1.0, 0.6))
    # AI chip
    box(cx, 430, 255, 130, 90, DARK, win(t, 1.3) * a, 18, stroke=None)
    text(cx, "AI", 495, 312, 34, (1, 1, 1), win(t, 1.3) * a, True, anchor="c")
    arrow(cx, 570, 300, 700, 300, win(t, 1.7) * a, MUTED, win(t, 1.7, 0.6))
    # three outputs
    outs = [("Paper summaries", "one page per paper, with page numbers", ACC),
            ("Concept pages", "ideas that run across papers, and the debates", TEAL),
            ("Your ideas", "kept apart from what the papers say", GOLD)]
    for i, (h, sub, col) in enumerate(outs):
        aa = win(t, 2.1 + i * 0.5) * a
        y = 190 + i * 115
        box(cx, 720, y, 480, 95, CARD, aa)
        cx.set_source_rgba(*col, aa); rr(cx, 720, y, 10, 95, 5); cx.fill()
        text(cx, h, 750, y + 42, 26, INK, aa, True)
        text(cx, sub, 750, y + 74, 18, MUTED, aa)
    caption(cx, t, "The AI organizes. You read, judge, and own the ideas.", d, 4.2)


def terminal(cx, x, y, w, h, lines, a):
    box(cx, x, y, w, h, DARK, a, 14, stroke=None)
    for i, c in enumerate([(0.93, 0.42, 0.37), (0.96, 0.75, 0.3), (0.4, 0.78, 0.45)]):
        cx.set_source_rgba(*c, a); cx.arc(x + 24 + i * 20, y + 22, 6, 0, 2 * math.pi); cx.fill()
    for i, (s, col) in enumerate(lines):
        text(cx, s, x + 26, y + 70 + i * 34, 19, col, a, font=MONO)


def s_install(cx, t, d):
    header(cx, t, 1, "Download and install: no terminal", d)
    a = fade_all(t, d)
    # 1 download
    aa = win(t, 0.4) * a
    box(cx, 60, 180, 340, 300, CARD, aa)
    text(cx, "github.com / ... / paper-brain", 82, 220, 15, MUTED, aa, font=MONO)
    cx.set_source_rgba(*LINE, aa); cx.rectangle(60, 238, 340, 1.5); cx.fill()
    btn = win(t, 0.8) * a
    box(cx, 230, 262, 140, 44, TEAL, btn, 8, stroke=None)
    text(cx, "Code", 300, 291, 20, (1, 1, 1), btn, True, anchor="c")
    dz = win(t, 1.3) * a
    box(cx, 170, 318, 200, 44, CARD, dz, 8)
    text(cx, "Download ZIP", 270, 347, 19, INK, dz, anchor="c")
    text(cx, "1. Download, then", 82, 420, 20, INK, aa, True)
    text(cx, "double-click to unzip", 82, 448, 20, INK, aa, True)
    # 2a Claude: upload
    ca = win(t, 2.2) * a
    box(cx, 430, 180, 380, 300, CARD, ca)
    cx.set_source_rgba(*ACC, ca); rr(cx, 430, 180, 380, 10, 5); cx.fill()
    text(cx, "Claude", 455, 228, 26, INK, ca, True)
    text(cx, "Customize > Skills > Upload", 455, 262, 18, MUTED, ca)
    p = ease((t - 3.0) / 0.9)
    if t > 3.0:
        doc_icon(cx, 470 + 150 * p, 290 + 20 * math.sin(p * math.pi) * -1, 1, ACC, ca, "ZIP")
    ok = win(t, 4.0) * a
    box(cx, 455, 400, 330, 48, (0.92, 0.97, 0.95), ok, 10, stroke=None)
    text(cx, "paper-brain   ON", 475, 432, 19, TEAL, ok, True)
    cx.set_source_rgba(*TEAL, ok); rr(cx, 720, 414, 46, 22, 11); cx.fill()
    cx.set_source_rgba(1, 1, 1, ok); cx.arc(755, 425, 8, 0, 2 * math.pi); cx.fill()
    # 2b Codex / Copilot: double-click
    da = win(t, 4.6) * a
    box(cx, 840, 180, 380, 300, CARD, da)
    cx.set_source_rgba(*TEAL, da); rr(cx, 840, 180, 380, 10, 5); cx.fill()
    text(cx, "Codex or Copilot", 865, 228, 26, INK, da, True)
    text(cx, "double-click the installer", 865, 262, 18, MUTED, da)
    for i, (n, st) in enumerate([("Install-Mac.command", 5.2), ("Install-Windows.bat", 5.5)]):
        fa = win(t, st) * a
        doc_icon(cx, 870, 290 + i * 80, 0.9, GOLD, fa)
        text(cx, n, 925, 325 + i * 80, 18, INK, fa, font=MONO)
    pulse = win(t, 6.0, 0.2) * (1 - win(t, 6.4, 0.3)) * a
    cx.set_source_rgba(*GOLD, 0.35 * pulse); cx.arc(891, 316, 40, 0, 2 * math.pi); cx.fill()
    done = win(t, 6.6) * a
    text(cx, "\u2192 All done. Restart the app.", 865, 458, 19, TEAL, done, True)
    caption(cx, t, "Claude needs nothing else. It sets up the PDF conversion itself.", d, 2.6)


def s_tool(cx, t, d):
    header(cx, t, 2, "Pick a tool that can open your folders", d)
    a = fade_all(t, d)
    cards = [("Claude", "desktop app + Add folder", "or Claude Code", ACC),
             ("ChatGPT", "use the Codex app", "sign in with ChatGPT", TEAL),
             ("GitHub Copilot", "VS Code, Agent mode", "free for many students", GOLD)]
    for i, (h, l1, l2, col) in enumerate(cards):
        aa = win(t, 0.5 + i * 0.4) * a
        x = 60 + i * 395
        box(cx, x, 190, 365, 230, CARD, aa)
        cx.set_source_rgba(*col, aa); cx.arc(x + 50, 245, 22, 0, 2 * math.pi); cx.fill()
        cx.set_source_rgba(1, 1, 1, aa); cx.set_line_width(4); cx.move_to(x + 40, 246); cx.line_to(x + 48, 254)
        cx.line_to(x + 62, 236); cx.stroke()
        text(cx, h, x + 30, 315, 30, INK, aa, True)
        text(cx, l1, x + 30, 355, 20, INK, aa)
        text(cx, l2, x + 30, 385, 18, MUTED, aa)
    wa = win(t, 2.4) * a
    box(cx, 60, 450, 1150, 64, (0.99, 0.95, 0.93), wa, 12, stroke=(0.93, 0.8, 0.75))
    text(cx, "Not enough: a plain browser chat or Microsoft 365 Copilot cannot read your folders or run the scripts.",
         85, 490, 20, ACC, wa)
    caption(cx, t, "Setup details for each tool: docs/SETUP.md", d, 3.0)


def chat(cx, x, y, w, msgs, t, a):
    """msgs: list of (who, text, start). who = 'you' or 'ai'."""
    yy = y
    for who, s, st in msgs:
        ma = win(t, st, 0.35) * a
        if ma <= 0: continue
        shown = typed(s, t, st, 45) if who == "you" else s
        lines = wrap(cx, shown, w - 60, 20)
        h = 22 + 30 * len(lines)
        bw = min(w, max(tw(cx, l, 20) for l in lines) + 44) if lines else 60
        bx = x + w - bw if who == "you" else x
        col = (0.93, 0.89, 0.85) if who == "you" else CARD
        box(cx, bx, yy, bw, h, col, ma, 16, stroke=None if who == "you" else LINE)
        for i, l in enumerate(lines):
            text(cx, l, bx + 22, yy + 36 + i * 30, 20, INK, ma, bold=False)
        yy += h + 16
    return yy


def wrap(cx, s, maxw, size):
    out, cur = [], ""
    for wd in s.split(" "):
        test = (cur + " " + wd).strip()
        if tw(cx, test, size) > maxw and cur: out.append(cur); cur = wd
        else: cur = test
    if cur: out.append(cur)
    return out


def s_create(cx, t, d):
    header(cx, t, 3, "Open your project and ask", d)
    a = fade_all(t, d)
    # folder tree left
    ta = win(t, 0.4) * a
    box(cx, 60, 180, 380, 340, CARD, ta)
    text(cx, "my-research-project", 110, 222, 20, INK, ta, True); folder_icon(cx, 75, 200, 0.7, GOLD, ta)
    rows = ["02_LITERATURE", "_raw / _pdf", "_raw / _md", "01_paper-summaries", "02_concepts", "03_ideas", "wiki-index.md"]
    for i, r in enumerate(rows):
        ra = win(t, 4.2 + i * 0.18, 0.3) * a
        ind = 0 if i == 0 else 1
        x = 100 + ind * 26
        if r.endswith(".md"): doc_icon(cx, x, 245 + i * 38, 0.36, TEAL, ra)
        else: folder_icon(cx, x, 252 + i * 38, 0.55, GOLD, ra)
        text(cx, r, x + 32, 270 + i * 38, 18, INK, ra, font=MONO if i else SANS, bold=i == 0)
    # chat right
    chat(cx, 480, 180, 740, [
        ("you", "Use the paper-brain skill to set up a paper brain in 02_LITERATURE for my project on platform ecosystems.", 0.8),
        ("ai", "I'd put the brain in my-research-project/02_LITERATURE. OK?", 3.0),
        ("you", "Yes.", 3.7),
        ("ai", "Done: folders and wiki-index.md created. Put your PDFs into _raw/_pdf.", 4.3),
    ], t, a)
    caption(cx, t, "The AI asks before it creates anything.", d, 4.5)


def s_pdfs(cx, t, d):
    header(cx, t, 4, "Add all the papers for your project", d)
    a = fade_all(t, d)
    ta = win(t, 0.3) * a
    box(cx, 640, 190, 560, 345, CARD, ta)
    folder_icon(cx, 670, 215, 0.8, GOLD, ta)
    text(cx, "02_LITERATURE / _raw / _pdf", 715, 240, 20, INK, ta, True, font=MONO)
    names = ["2002_Katila & Ahuja_AMJ_Something old....pdf", "2005_Smith & Tushman_OS_Managing strategic....pdf",
             "2018_Jacobides et al_SMJ_Towards a theory....pdf", "2018_Kapoor_JOD_Ecosystems broadening....pdf"]
    for i, n in enumerate(names):
        st = 0.8 + i * 0.6
        p = ease((t - st) / 0.7)
        if t < st: continue
        sx, sy = 150 + i * 50, 300 + (i % 2) * 60
        ex, ey = 670, 270 + i * 50
        x, y = sx + (ex - sx) * p, sy + (ey - sy) * p - math.sin(p * math.pi) * 60
        s = 1 - 0.55 * p
        doc_icon(cx, x, y, s, ACC, a, "PDF")
        if p >= 1: text(cx, n, 700, ey + 22, 16, INK, a, font=MONO)
    more = win(t, 3.3) * a
    box(cx, 670, 472, 170, 38, (0.99, 0.95, 0.93), more, 19, stroke=None)
    text(cx, "+ 36 more ...", 755, 498, 19, ACC, more, True, anchor="c")
    hint = win(t, 3.6) * a
    text(cx, "Name them  Year_Authors_Journal_Title.pdf", 60, 580, 22, INK, hint, True)
    text(cx, "so page names and citations come out clean.", 60, 612, 20, MUTED, hint)
    caption(cx, t, "Typically 20 to 50 for a thesis: this project only, not your whole library.", d, 4.6)


def s_ingest(cx, t, d):
    header(cx, t, 5, "Say: \u201cIngest the papers\u201d", d)
    a = fade_all(t, d)
    steps = [("Convert PDFs to text", False), ("Agree what the brain is for", True), ("Write paper summaries", False),
             ("Check, report takeaways", True), ("Write concept pages", False), ("Final check, update index", False)]
    for i, (s, stop) in enumerate(steps):
        st = 0.5 + i * 1.0
        sa = win(t, st, 0.4) * a
        y = 185 + i * 62
        col = ACC if stop else TEAL
        cx.set_source_rgba(*col, sa); cx.arc(95, y + 20, 18, 0, 2 * math.pi); cx.fill()
        text(cx, str(i + 1), 95, y + 27, 18, (1, 1, 1), sa, True, anchor="c")
        if i < 5:
            cx.set_source_rgba(*LINE, win(t, st + 0.5, 0.4) * a); cx.rectangle(93.5, y + 40, 3, 22); cx.fill()
        text(cx, s, 130, y + 28, 24, INK, sa, bold=stop)
        if stop:
            pa = win(t, st + 0.3, 0.4) * a
            w = tw(cx, s, 24, True)
            box(cx, 150 + w, y + 4, 196, 34, ACC, pa, 17, stroke=None)
            text(cx, "STOP: you decide", 150 + w + 98, y + 28, 17, (1, 1, 1), pa, True, anchor="c")
    # right: sample summary page
    pa = win(t, 3.2) * a
    box(cx, 760, 180, 460, 380, CARD, pa)
    text(cx, "01_paper-summaries/", 785, 212, 15, MUTED, pa, font=MONO)
    text(cx, "Something old, something new", 785, 250, 23, INK, pa, True)
    rows = [("## Research question", True), ("How does search scope shape new products?", False),
            ("## Core argument and findings", True), ("Deeper and wider search raise new", False),
            ("product introduction ...", False), ("(source: 2002_Katila...pdf, p. 3)", "src"),
            ("## Related pages", True), ("[[exploration]]  [[search-depth]]", "link")]
    for i, (r, k) in enumerate(rows):
        ra = win(t, 3.6 + i * 0.25, 0.3) * a
        col = TEAL if k == "link" else ACC if k == "src" else INK if k is True else MUTED
        text(cx, r, 785, 292 + i * 32, 18 if k is not True else 18, col, ra, bold=k is True,
             font=MONO if k in ("src", "link") else SANS)
    caption(cx, t, "Every claim gets a source and a page number.", d, 6.5)


def s_use(cx, t, d):
    header(cx, t, 6, "Use it, and make it yours", d)
    a = fade_all(t, d)
    y = chat(cx, 60, 180, 700, [
        ("you", "How do the papers define ecosystem, and where do they disagree?", 0.5),
        ("ai", "Two views: ecosystem as affiliation, and ecosystem as structure. Each with its sources and page numbers ...", 2.4),
        ("you", "Add my reading to the Kapoor page: the 'structure' view fits my case best.", 4.6),
    ], t, a)
    ra = win(t, 7.0) * a
    box(cx, 800, 180, 420, 230, CARD, ra)
    text(cx, "Good prompts", 825, 220, 22, INK, ra, True)
    for i, p in enumerate(["Add these 4 new papers", "Save this as an idea", "Check the brain (lint)",
                           "Which concepts rest on one paper?"]):
        text(cx, "\u2022 " + p, 830, 262 + i * 36, 19, INK, win(t, 7.3 + i * 0.25) * a)
    caption(cx, t, "Open the folder in Obsidian to click through the links.", d, 7.5)


def s_end(cx, t, d):
    a = fade_all(t, d)
    text(cx, "Three rules", W / 2, 190, 44, INK, win(t, 0.2) * a, True, anchor="c")
    rules = [("The AI organizes. You judge.", ACC), ("Check the PDF before you cite.", TEAL),
             ("Keep papers off public GitHub.", GOLD)]
    for i, (r, col) in enumerate(rules):
        ra = win(t, 0.8 + i * 0.6) * a
        box(cx, 300, 240 + i * 92, 680, 72, CARD, ra)
        cx.set_source_rgba(*col, ra); rr(cx, 300, 240 + i * 92, 10, 72, 5); cx.fill()
        text(cx, r, 335, 285 + i * 92, 28, INK, ra, True)
    la = win(t, 3.0) * a
    text(cx, "Full guide:  README.md  \u00b7  docs/SETUP.md  \u00b7  docs/FIRST-BRAIN.md", W / 2, 560, 22, MUTED, la,
         anchor="c")


SCENES = [("title", s_title, 4.5), ("what", s_what, 8.0), ("install", s_install, 9.0), ("tool", s_tool, 8.5),
          ("create", s_create, 9.0), ("pdfs", s_pdfs, 7.5), ("ingest", s_ingest, 10.5), ("use", s_use, 11.0),
          ("end", s_end, 6.5)]


def frame(fn, t, d):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); cx = cairo.Context(surf)
    cx.set_source_rgb(*BG); cx.paint()
    fn(cx, t, d)
    return surf


def render_scene(name, fn, d, out):
    tmp = out + ".part.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast",
                          "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for i in range(int(round(d * FPS))):
        p.stdin.write(bytes(frame(fn, i / FPS, d).get_data()))
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)


if __name__ == "__main__":
    if sys.argv[1] == "still":
        name, t, out = sys.argv[2], float(sys.argv[3]), sys.argv[4]
        n, fn, d = next(s for s in SCENES if s[0] == name)
        frame(fn, t, d).write_to_png(out)
    else:
        os.makedirs("parts", exist_ok=True)
        with open("parts/list.txt", "w") as f:
            for n, fn, d in SCENES:
                render_scene(n, fn, d, f"parts/{n}.mp4"); f.write(f"file '{n}.mp4'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", "parts/list.txt", "-c", "copy",
                        "-movflags", "+faststart", "paper-brain-explainer.mp4"], check=True)
