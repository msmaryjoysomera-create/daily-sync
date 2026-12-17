# Sync Up – sandbox copy (read this first)

This folder is a **sandbox copy** of Sync Up, Columbia Cabinets' task app, as it was on 2026-12-17. EHL (Evan) uses it to try ideas. **Nothing here may touch the live app or its data.**

## Rules

- **No real database.** Never put a real Supabase URL or key into any file here. The code points at `https://sandbox.supabase.co`, which doesn't exist. `make-sandbox.py` refuses to build if index.html names any other Supabase project.
- **Don't deploy or publish.** No `git push` to the live repo, no Vercel. The live app is deployed by Mary, from her own copy.
- **Don't run the live-only scripts.** `scripts/backup.mjs`, `scripts/import-calendar.mjs` and `api/mcp.js` are copies for reference only. They need keys that aren't here.

## How to test a change

1. Edit `source/index.html` (the whole app is this one file).
2. Rebuild the sandbox from the sandbox folder: `python3 source/scripts/make-sandbox.py`. This writes `Sync Up Sandbox.html` next to `source/`.
3. Open `Sync Up Sandbox.html` in a browser, or reload it. It runs the real app against a pretend database kept in that browser's localStorage (key `sync-up-sandbox-db`).
4. The orange **SANDBOX** badge has a **Reset** button that brings back the fresh sample data.

If you can't run Python, you can still edit `source/index.html` and describe or share the change. Mary's copy is where changes get built and tested against the live setup.

## How the app is built

- **The page:** `index.html` holds all the HTML, CSS and one `<script type="module">`. It uses Supabase (supabase-js from a CDN) for data, sign-in and live updates.
- **Profiles:** `who` is `'evan'` (shown as **EHL**), `'mary'` or `'sarah'`.
  - EHL's pages are drawn by `renderTodo()` / `renderDashboard()` in `#todoList`, with an Outlook To Do look.
  - Mary's and Sarah's pages are drawn by `render()` into `#board`, with task panels from `taskEl` (Mary) and `basicTaskEl` (Sarah).
  - `PROFILE_VIEWS` lists each profile's pages.
- **Startup order matters.** Any new `const`/`let` used while drawing must be declared **above the `setWho(who);` call**, about a third of the way into the script. Otherwise the app fails on load with "Cannot access … before initialization". Function declarations are fine anywhere.
- **Tables** (see `supabase-setup.sql`):
  - **`tasks`:** assignee, tag (= list name), status `todo`/`doing`/`done`, due_date, notes, steps, pinned (Important/starred), position (dragged order), source (`evan`/`sarah`/`claude` for hand-offs), waiting_on, repeat (JSON rule like Outlook's), snooze_until (Pushed Out), and phone/email/website/sf_url.
  - **`sticky_notes`:** several kinds of row, told apart by `color`. `tag` = a saved list. `note` = a note. `reason` = a hand-off reason. `prefs` (title `dashboard`) = a profile's Dashboard choices, including `stacks`, the saved column layout.
  - **`task_photos`:** photos, plus documents stored under `<task id>/docs/`.
  - **`daily_review`:** Daily Review checkmarks per day, including `task:<id>` and `event:<id>` "Discussed" marks.
  - **`calendar_events`:** EHL's Outlook calendar, copied in for Mary's Daily Review.
- **Hand-offs:** EHL's "Done, hand the rest to Mary" creates a Mary task (source `evan`) shown under **EHL Hand-offs**. Sarah's goes through the database function `hand_off_sarah_task` and shows under **Sarah Hand-offs**. The sandbox imitates both.
- **Logins:** the live app has a team passcode login, which sees all three profiles, plus a separate login for Sarah that only sees Sarah. The sandbox skips sign-in.
- **Style:** match the surrounding code: plain DOM and template strings, short comments in plain English, no frameworks or build step.
