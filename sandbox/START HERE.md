# Sync Up sandbox: START HERE

This is a **practice copy of Sync Up** as it was on **December 17, 2026**, for trying ideas with your own Claude. It is completely separate from the real Sync Up:

- It uses **made-up sample tasks**, not real ones.
- It **can't reach** the live app or its data. Nothing you do here changes what Mary, Sarah or you see in the real Sync Up.
- An orange **SANDBOX** badge at the top reminds you which one you're in.

## What's in the folder

| File | What it is |
|---|---|
| **Sync Up Sandbox.html** | The app. Double-click it to open it in your browser. |
| **source/** | The app's code, for Claude to work on. `source/index.html` is the whole app. |
| **source/CLAUDE.md** | Instructions for Claude: how the app is built and the sandbox rules. |

## Try it

1. Copy the whole folder from Egnyte to your computer, for example to your Desktop.
2. Double-click **Sync Up Sandbox.html**. It opens in Chrome or Safari, with no sign-in.
3. Pick EHL, Mary or Sarah and use it like the real app. Your changes are kept in that browser on that computer.
4. To start over with fresh sample tasks, click **Reset** on the orange badge.

## Work on ideas with Claude

**Claude Code** (the desktop app's Code tab):
1. Open the sandbox folder.
2. Ask for what you want, for example: "Add a 'Waiting on client' list to EHL's dashboard". Claude reads `source/CLAUDE.md` on its own.
3. Claude changes `source/index.html` and rebuilds `Sync Up Sandbox.html`. Reload the sandbox page in your browser to see the change.

**Claude on the web or the desktop chat:**
1. Upload `source/index.html` and `source/CLAUDE.md` to a chat or a Project.
2. Describe your idea.
3. Ask Claude to give you the updated `index.html` and save it over `source/index.html`.
4. To see the change, rebuild the sandbox (ask Mary or Claude Code to run `python3 source/scripts/make-sandbox.py`). Or just describe the idea to Mary.

## When you like an idea

Send Mary the changed `source/index.html`, or a short description of the idea. She'll bring it into the real Sync Up and test it there. **Please don't upload or install anything from this folder onto the live site.**
