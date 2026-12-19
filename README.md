# Paper brain

**A literature brain for your research project, built and kept up to date by an AI assistant.**

You put your papers (PDFs) in a folder. The AI turns them into a linked set of markdown pages:

- one **summary page per paper** (question, method, findings, page-numbered sources)
- one **concept page per idea** that runs across papers (definitions, debates, who says what)
- your **own ideas**, kept separate from what the papers say

Then you can ask the brain questions ("How do the papers define ambidexterity, and where do they disagree?") and get
answers with page numbers. The brain is plain text on your computer, so it works with any tool and lasts.

The AI organizes. **You read, judge, and own the ideas.** The AI stops twice to ask you: once to agree what the brain is
for, and once to approve the list of concepts.

📺 New here? Watch two short videos. They start muted, so click the speaker icon for sound. The narration uses an AI voice.

<table><tr><td width="50%">

**1. Set up your brain** (84 seconds)

[VIDEO 1 HERE](https://github.com/user-attachments/assets/d1488622-1a75-455a-a078-351c37c1c46e)

</td><td width="50%">

**2. Use your brain** (79 seconds)

https://github.com/user-attachments/assets/fa9629a9-0d56-499f-8288-1fdde8478d80

</td></tr></table>

---

## What's in this repository

```
skills/paper-brain/         the skill (works with Claude, ChatGPT/Codex, GitHub Copilot)
  SKILL.md                  instructions the AI follows
  references/               page templates (paper, concept, idea, index) and PDF-conversion steps
  scripts/new_brain.py      creates the empty brain folders
  scripts/pdf_to_md.py      turns PDFs into text the AI can read in full
  scripts/brain_tool.py     lists papers and checks the brain for errors
dist/paper-brain.zip        the same skill, zipped, for uploading to Claude or ChatGPT
Install-Mac.command         double-click installer (Mac)
Install-Windows.bat         double-click installer (Windows)
install.sh / install.ps1    the same, for the terminal
docs/                       setup per tool, first-brain walkthrough, ready-to-use prompts
templates/AGENTS.md         optional note for your project folder
```

## Quick start (10 minutes, no terminal)

1. **Download:** on this page click **Code → Download ZIP**, then double-click the zip to unzip it.
2. **Install, depending on your AI tool:**

   | You use… | What to do |
   |---|---|
   | **Claude** (desktop app), *recommended* | Upload `dist/paper-brain.zip` under **Customize → Skills**. Nothing else to install. |
   | **ChatGPT** | Use the **Codex** app (sign in with ChatGPT). Double-click `Install-Mac.command` or `Install-Windows.bat`. |
   | **GitHub Copilot** | Use **VS Code**. Double-click `Install-Mac.command` or `Install-Windows.bat`. |
   | Microsoft 365 Copilot, or a browser-only chat | Not suitable: they can't open your folders. |

   Click-by-click for each tool: [`docs/SETUP.md`](docs/SETUP.md).
3. **Open your project folder** in the app and type:

   > *Use the paper-brain skill to set up a paper brain in `02_LITERATURE` for my project on <topic>.*

   Then follow [`docs/FIRST-BRAIN.md`](docs/FIRST-BRAIN.md).

## Suggested project layout

```
my-research-project/
  AGENTS.md                 optional: tells the AI where the brain is (copy from templates/)
  02_LITERATURE/            ← the brain
    wiki-index.md
    _raw/_pdf/              your PDFs go here
    _raw/_md/               full text (made by the script)
    01_paper-summaries/
    02_concepts/
    03_ideas/
```

Name PDFs like `2002_Katila & Ahuja_AMJ_Something old something new.pdf` (year, authors, journal, title). Page names
and citations then come out clean.

## Good habits

- **Put in all the papers for this project** (typically 20–50 for a thesis), not your whole library. The AI works through them in batches; if a session ends, say *"Continue the paper-brain ingest."*
- **Read the pages.** Summaries are interpretations. Before a claim goes into your thesis, check it in the paper.
  The AI marks doubtful points "(needs verification)".
- **Write your own reading** into the brain ("Add my reading to the Katila page: …"). It is stored in your words,
  under `## My reading`, and never rewritten.
- **Keep it in a synced folder or Git**, so you have history and a backup.
- **Copyright:** the PDFs and their full text stay on your computer. Don't commit `_raw/` to a public repository.

## Updating

Download the new version and double-click the installer again (Claude: re-upload `dist/paper-brain.zip`). Your brains are untouched.

## License and copyright

© 2026 Dr. Jana Thiel. Developed under the Gwion Labs project.

Free for personal, teaching, academic and non-commercial research use under the
[PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0)
(see [`LICENSE`](LICENSE)). Keep the copyright notice when you share or adapt it.
Commercial use requires written permission from the author.

PyMuPDF, which the PDF script uses, is installed separately and has its own license (AGPL v3).

## Acknowledgements

The general idea of an LLM-maintained wiki comes from Andrej Karpathy's
["LLM Wiki" idea file](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f) (April 2026).
Paper brain is an independent implementation for academic research, with its own workflow,
page templates, checks and PDF pipeline.
