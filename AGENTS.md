# AGENTS.md

Instructions for every AI coding agent working in this repository (Codex, Copilot, Cursor, Gemini, Claude and
others).

**[`CLAUDE.md`](CLAUDE.md) is the project guide for all agents, not only Claude. Read all of it before you change
anything.** Then read `handoff.md` (origin and the open decisions), `CHECKLIST.md` (the next tasks) and
`STATUS.txt`.

## Essentials

`CLAUDE.md` has the details.

- **Setup and tests**
  - Windows: run `run.bat` once, then `.venv\Scripts\python.exe -m pytest`.
  - Linux: `apt-get install -y libegl1 libgl1 libxkbcommon0 libfontconfig1 libdbus-1-3`, then
    `python3 -m pip install PySide6 QtAwesome numpy matplotlib SQLAlchemy Pygments Markdown pytest`, then
    `QT_QPA_PLATFORM=offscreen python3 -m pytest`.
- **Before you commit:** every test must pass. Then regenerate the generated files with
  `python tools/build_tracker.py`, `python tools/update_status.py` and `python tools/next_tasks.py`.
- **No invented content:** no placeholders. Every number in a lesson must be printed by the lesson's own code. Never
  invent links, sources or outputs.
- **Offline code:** lesson code runs offline and uses only the standard library and `requirements.txt`.
- **GUI:** PySide6 only.
- **Git:** work on a branch and open a pull request into `main`. Never push to `main` directly, never force-push, and
  never commit `user_data/` or `.venv/`.
- **App percentage:** it is the score in `APP_FEATURES.md` (agreed by the owner). When a listed feature is finished
  and tested, update its score and `APP_PCT` in `tools/update_status.py` to match; no need to ask.
- **The target machine is the owner's laptop** (Windows 11, Python 3.15.2). Cloud sessions run Linux with another
  Python version, so treat their checks as a first pass. Timing, recursion depth and object sizes can differ; list
  anything machine-sensitive in `desktop_pending.md` for a check on Windows.
- **Count, don't time.** Check efficiency by counting calls, comparisons or memory where you can: those results are
  the same on every machine. In lessons, never compare two timings against a fixed factor; compare one function with
  itself at two sizes (a growth test) and leave a wide margin. In challenges, a test that relies only on the time
  limit must fail the slow answer even at the highest limit (120 s), and its wrong answer is marked `"timeout"`.
- **Wrong answers are tests.** Every challenge lists at least two typical wrong answers in `wrong=[...]` (an
  off-by-one, a missed empty input, the slow method); `test_wrong_answers_are_rejected` checks each one fails.
- **Recursion depth:** Windows has a smaller stack than Linux. Keep challenge depth tests under the default
  recursion limit unless the lesson is about raising it, and add a Windows check to `desktop_pending.md` when it is.
- **Ask the owner first** before you restructure the syllabus, add, remove or re-weight features in
  `APP_FEATURES.md`, or add a language other than Python.
