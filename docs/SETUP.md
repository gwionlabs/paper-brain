# Setup: pick your AI tool

**No terminal needed.** Pick the tool you use and follow its few clicks.
First download this repository: on the GitHub page click **Code → Download ZIP**, then double-click the zip to unzip it.

The AI needs to be able to **open your project folder**. Desktop and editor apps can; a plain browser chat cannot.

---

## A. Claude: recommended, easiest, nothing to install

**Recommended especially for 20+ papers:** Claude can let several AI agents read your papers in parallel, which makes a
large ingest much faster. Codex and Copilot may work through them one batch after another (see FIRST-BRAIN.md).

You only need the Claude desktop app. Claude runs the scripts itself, and installs the one package they need (PyMuPDF, for turning PDFs into text).

1. In Claude, open **Settings → Capabilities** and make sure **Code execution and file creation** is on.
2. Go to **Customize → Skills → + → Upload a skill** and choose `paper-brain.zip` from the `dist` folder.
   (In newer versions: **Plugins → Add → Upload**.) Switch it on.
3. Start a new chat, click **+ → Add folder**, and choose your project folder.
4. Type: *"Use the paper-brain skill to set up a paper brain in 02_LITERATURE."*

Then continue with [FIRST-BRAIN.md](FIRST-BRAIN.md). If Claude asks to install PyMuPDF, say yes.

---

## B. ChatGPT → the **Codex** app

ChatGPT in the browser can't open folders on your computer. Codex is OpenAI's app that can; you sign in with your
ChatGPT account.

1. Install the Codex app and sign in with ChatGPT.
2. Install the skill, **one** of two ways:
   - **Double-click** `Install-Mac.command` (Mac) or `Install-Windows.bat` (Windows) in the unzipped folder, **or**
   - open the unzipped folder in Codex and type: *"Install the paper-brain skill from this folder for me."*
3. Restart Codex, open your project folder, and type:
   *"Use the paper-brain skill to set up a paper brain in 02_LITERATURE."*
4. When Codex asks to run a command, click **Allow**.

---

## C. GitHub Copilot → **VS Code**

> "Copilot" in Word, Teams, Outlook or Edge (Microsoft 365 Copilot) is a different product and can't do this.
> You need **GitHub Copilot** in VS Code. As a student you may get it free through GitHub Education.

1. Install VS Code and the GitHub Copilot extension; sign in.
2. Install the skill, **one** of two ways:
   - **Double-click** `Install-Mac.command` or `Install-Windows.bat`, **or**
   - in VS Code use **File → Open Folder…** on the unzipped folder, open Copilot Chat, switch to **Agent**, and type:
     *"Install the paper-brain skill from this folder for me."*
3. Restart VS Code, **File → Open Folder…** → your project folder.
4. In Copilot Chat (mode **Agent**) type:
   *"Use the paper-brain skill to set up a paper brain in 02_LITERATURE."* Click **Allow** for its commands.

---

## What the double-click installers do

They copy the skill to the folders Claude Code, Codex and Copilot read, and install PyMuPDF, the package that turns PDFs into text. If
Python 3 is missing, they install it (Windows) or open the download page (Mac). Run them again any time to update.

**Security prompts the first time** (normal for small scripts that aren't from an app store):
- **Mac:** "cannot be opened because it is from an unidentified developer" → right-click the file → **Open** → **Open**.
- **Windows:** "Windows protected your PC" → **More info** → **Run anyway**.

## Check that it works

Ask the AI: *"Which skill would you use to build a literature brain, and what will you do first?"*
It should name **paper-brain**. If it says it can't see files, the project folder isn't open yet (step 3).

## Troubleshooting

| Problem | Fix |
|---|---|
| Skill not listed | Restart the app. In Claude, check the skill's switch is on |
| Upload rejected in Claude | Upload `dist/paper-brain.zip` exactly as it is; don't unzip and re-zip it |
| AI says it can't run Python | Ask it: *"Install Python and PyMuPDF for me."* Or use the double-click installer |
| `WARN … very little text` | That PDF is a scan. Get a text version of the paper, or ask the AI to try "rich mode" |

<details><summary>For technical users: terminal install</summary>

```
bash install.sh [all|claude|codex|copilot]                                # Mac / Linux
powershell -ExecutionPolicy Bypass -File install.ps1 [all|claude|codex|copilot]   # Windows
```
Skill folders: Claude Code `~/.claude/skills`, Codex `~/.agents/skills`, Copilot `~/.copilot/skills`
(or per project in `.github/skills/`).
</details>
