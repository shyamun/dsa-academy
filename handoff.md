# Handoff – DSA Academy

Last updated: 2026-12-11. `CLAUDE.md` explains the engine and how to add each kind of content. `CHECKLIST.md` has
the task list.

## Repository

GitHub: `shyamun/dsa-academy`, default branch `main`. The owner wants other Claude sessions (including other
accounts) and other AI agents to continue the work from `CLAUDE.md` and this file. `AGENTS.md` points non-Claude
agents (Codex, Copilot, Cursor and others) to `CLAUDE.md`. The folder sits inside the owner's `website` folder,
which is a separate Git repository; never touch that one.

## Origin

On 2026-12-11 this folder was created by copying the engine of AI & ML Academy (`../aiml-academy`, commit `ef31122`
on `main`). The AI/ML content and AI/ML-only pages were not copied. AI & ML Academy itself was not changed.

**Copied:** `main.py`, `run.bat`, `pytest.ini`, `requirements.txt`, `config/`, `core/` (without `sql_engine.py`),
`database/`, the curriculum engine (`curriculum.py`, `lesson_loader.py`, `schema.py`), `exercises/quiz_engine.py`,
`exercises/python_samples.py`, the bank loaders (`question_bank/__init__.py`, `interview_bank/__init__.py`), the
visualisation engine (`engine.py`, `mpl_theme.py`, the `figures.py` machinery), and every `ui/` page and widget except
those listed below. Also copied: `tools/update_status.py`, `build_tracker.py`, `next_tasks.py`, and the generic
`tools/dev/` helpers.

**Not copied:** lessons, the quiz, interview and challenge banks, the SQL problems and SQL playground, the model
encyclopedia (`model_library/`, `algorithms/`), all labs, the projects library, the resources catalogue, the roadmap
page and its two source roadmaps, the AI/ML visualisations and figures, `assets/datasets`, the docs, and `user_data/`.

## Changes made while copying

- **Name:** `APP_NAME = "DSA Academy"` and `APP_ORG = "DSAAcademy"`, so settings and data are separate from AI & ML
  Academy. Window title, tutor prompt, launcher and requirements header were updated.
- **Sections (10):** Dashboard, Learn, Interactive Visualizations, Python Playground, Quizzes & Assessments, Notes,
  Revision, Interview Preparation, Progress Analytics and Settings (`core/navigation.py`). The dashboard flow reads
  Learn → Visualize → Code → Practice → Revise → Interview.
- **Links to removed pages are gone:** SQL code blocks, SQL problems, encyclopedia `model:` links and the
  `[[model:…]]` lesson directive, and project and resource bookmarks. The topic tree has no "Source" column and no "From original roadmaps" filter.
  `curriculum/roadmaps.py` keeps empty hooks, so a roadmap can be added later.
- **Settings:** removed the SQL time limit and the PyTorch hardware card. Optional libraries are now
  `sortedcontainers` and `networkx`.
- **Interview bank:** DSA categories (Complexity, Arrays & Strings, Hashing, …, Dynamic Programming) and kinds
  (conceptual, coding, complexity analysis, approach comparison, scenario).
- **AI tutor:** the "Explain SQL" task is replaced by "Explain the complexity".
- **Empty registries that still work:** `CHALLENGES = []`, `VISUALIZATIONS = ()`, `FIGURES = {}`, and no `*_q.py` or
  `*_iq.py` modules yet.
- **Status:** `STATUS.txt` reads "App: not estimated yet". `APP_PCT` in `tools/update_status.py` is `None` until the
  DSA feature list is agreed. Curriculum = lessons ÷ topics (0.0%).
- **Requirements:** pandas, SciPy and scikit-learn were removed, and the start-up pre-warm no longer imports them.
- **Tests rewritten:** `test_curriculum_and_content.py`, `test_sandbox_and_exercises.py` (it includes a built-in
  sample challenge, so the harness is tested while the bank is empty), `test_gui.py` (every section and every topic
  page opens) and `test_rendering_and_viz.py`. `test_repositories.py` and `test_wheel_guard.py` are unchanged.

## Verified on 2026-12-11

- Full suite: **43 passed, 2 skipped**. Two runs took 3 min 43 s and 4 min 16 s on the owner's laptop. Both skips
  are empty parameter sets: no lessons and no challenges yet.
- On 2026-12-11 at 22:31 the user started the app with `run.bat`. That created `.venv` and `user_data/`. The log shows
  "Curriculum synchronised: 96 topics, 0 lessons" and "DSA Academy 0.1.0 started in 2726 ms", with no errors.

## Open decisions (ask the user)

1. **Syllabus:** `curriculum/catalog/*.py` is a draft (8 domains, 27 modules, 96 topics). Review its order, scope and
   topic choice before writing lessons.
2. **Language:** Python only, which the current sandbox runs, or also C++/Java, which needs compilers and a new runner.
3. **AI & ML features to bring back in DSA form:** an algorithm encyclopedia (complexities and trade-offs), projects,
   resources (free books and courses), and a roadmap (for example, a problem sheet mapped onto topics).
4. **First visualisations:** for example sorting, linked lists, tree traversals, BFS/DFS and DP tables. AI & ML
   Academy has two that could be adapted: the Python execution tracer (`visualizations/viz_python.py`, `ExecutionViz`:
   frames and heap, useful for recursion) and the grid search animation (`visualizations/viz_ai.py`, `SearchViz`, with
   `algorithms/search.py`: BFS, UCS and A* on mazes). AI & ML Academy is a separate repository
   (`shyamun/aiml-academy`), so a session without access to it must build these from scratch.

## Rules

- Never delete or overwrite `user_data/`. Never commit it or secrets.
- Do not touch the parent `website` repository.
- No placeholder or invented content. Every number in a lesson must come from a real run.
- Raise a percentage only when the work behind it is done and tested.
- Lesson code must not need the network or packages outside `requirements.txt`.

## Known leftovers

- Some `ui/` files still have imports AI & ML Academy already left unused. They are harmless.
- The database still has the AI & ML Academy tables for projects and experiments. The repositories were kept intact;
  the UI does not use those two.
