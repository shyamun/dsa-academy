# DSA Academy

A desktop app for learning data structures and algorithms in Python. It has lessons, a sandboxed Python
Playground with auto-checked challenges, quizzes, spaced-repetition revision, notes, interview practice and
progress analytics. Everything runs offline. The AI tutor is optional.

The app reuses the engine of AI & ML Academy (PySide6 user interface, SQLite progress database, sandboxed code
runner, lesson renderer and animation player). The AI/ML-specific pages and content were left out.

## Status

| Part | State |
|---|---|
| App engine | Runs. 10 sections, listed below. |
| Curriculum | Outline of 8 domains, 27 modules, 96 topics. 26 lessons written (see `STATUS.txt`). |
| Challenges, quiz questions, interview questions, visualisations | 76 challenges, 312 quiz questions, 54 interview questions, 6 visualisations. |

`STATUS.txt` and `CURRICULUM_TRACKER.md` are generated from the files (see Tools below).

## Run

```bat
run.bat
```

The first run creates `.venv` (with access to the system's site-packages) and installs `requirements.txt`. After
that you can also start the app with `.venv\Scripts\python.exe main.py`. It needs Python 3.11 or newer and was
tested with Python 3.15.2 on Windows 11.

## Test

```bat
.venv\Scripts\python.exe -m pytest                  :: everything
.venv\Scripts\python.exe -m pytest -m "not slow"    :: skip the long content runs
```

Markers: `slow` (runs every lesson program and challenge solution) and `gui` (creates Qt widgets offscreen).

## Sections

| Group | Sections |
|---|---|
| Learn | Dashboard, Learn, Interactive Visualizations |
| Code | Python Playground |
| Practice | Quizzes & Assessments, Notes, Revision, Interview Preparation |
| More | Progress Analytics, Settings |

## Layout

```
config/          paths, constants and user settings
core/            start-up, navigation, sandbox, theme, workers, AI tutor, content index and sync
database/        SQLite + SQLAlchemy models and repositories (progress, quizzes, notes, revision, history)
curriculum/      catalog/ (domains → modules → topics), lesson loader; lessons live in <domain>/<module>/<topic>.md
exercises/       python_challenges.py, timeout_feedback.py, question_bank/, interview_bank/, quiz_engine.py, python_samples.py
visualizations/  animation engine, registry and static figures
ui/              pages and widgets
tools/           update_status.py, build_tracker.py, next_tasks.py and dev/ helpers
tests/           pytest suite
```

## Adding content

`CLAUDE.md` has the full rules for each kind of content: the lesson format, maths and code rules, how to verify
challenges and the workflow. This table is the short version.

| Content | Where | Linked by |
|---|---|---|
| Lesson | `curriculum/<domain>/<module>/<topic>.md` with the 23 sections in `curriculum/lesson_loader.py` | file path = topic id |
| Coding challenge | `CHALLENGES` in `exercises/python_challenges.py`, made with `ch(...)` | `topic` |
| Quiz question | a `QUESTIONS` list in `exercises/question_bank/<name>_q.py` (`mcq`, `multi`, `tf`, `output`, `numeric`) | `topic` |
| Interview question | a `QUESTIONS` list in `exercises/interview_bank/<name>_iq.py`, made with `Q(...)` | `topics` |
| Visualisation | a class in `visualizations/`, registered in `VISUALIZATIONS` in `visualizations/registry.py` | `topics` |

The tests check that every id is unique and that every topic id an item names exists.

## Tools

```bat
.venv\Scripts\python.exe tools\update_status.py   :: writes STATUS.txt
.venv\Scripts\python.exe tools\build_tracker.py   :: writes CURRICULUM_TRACKER.md
.venv\Scripts\python.exe tools\next_tasks.py      :: refreshes the next-task list in CHECKLIST.md
```

## Your data

Progress, notes, settings and logs are stored in `user_data/` next to the code. Git ignores that folder. Set
`ACADEMY_DATA_DIR` to keep the data somewhere else; the tests do this so they never touch your real data.
