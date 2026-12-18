# Your first paper brain, step by step

About an hour for 10 papers, most of it your reading. Copy the prompts in *italics*; adjust the parts in `<…>`.

## 1. Create the brain

Open your project folder in your AI tool (see [SETUP.md](SETUP.md)) and say:

> *Use the paper-brain skill to set up a paper brain in `02_LITERATURE` for my project on `<topic, one sentence>`.*

The AI proposes the place, waits for your OK, and creates the folders and `wiki-index.md`.

## 2. Add papers

Copy 5–15 central PDFs into `02_LITERATURE/_raw/_pdf/`. Name them `Year_Authors_Journal_Title.pdf` if you can.

## 3. Ingest

> *Ingest the papers in the brain.*

What happens:

1. **Text.** The AI converts the PDFs to markdown and reports any scanned or broken files.
2. **Frame (stop 1).** It proposes what the brain is for and 10–40 starting concepts.
   **Correct this list.** It is your framing of the field: add the terms you care about, cut the ones you don't.
3. **Summaries.** One page per paper, every claim with `(source: file.pdf, p. X)`.
4. **Takeaways (stop 2).** It runs the checker, then reports cross-cutting takeaways, disagreements and the proposed
   concept pages. **Read a few summaries now.** Then approve or edit the concept list.
5. **Concept pages.** Synthesis across papers, checked against the full text.
6. **Finish.** Final check, updated index, a list of open issues.

## 4. Use it

Open `wiki-index.md` in any markdown viewer. [Obsidian](https://obsidian.md) (free) shows the `[[links]]` as clickable
links and a graph. VS Code works too.

Useful prompts:

| You want to… | Say |
|---|---|
| ask the literature | *What does the brain say about `<question>`? Give page numbers.* |
| record your view | *Add my reading to the `<paper>` page: `<your notes>`.* |
| keep an idea | *Save this as an idea: `<idea>`.* |
| add new papers | *I put 4 new papers in `_raw/_pdf`. Add them to the brain and tell me which pages changed.* |
| check quality | *Check the brain (lint) and list what needs fixing.* |
| prepare writing | *Which concepts rest on only one paper? Where do the papers contradict each other?* |

## 5. Before you cite anything

The brain helps you read faster; it doesn't replace reading. Before a claim goes into your thesis or a paper, open the
PDF at the page given and check it.
