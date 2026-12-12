# Desktop checks pending (Windows)

Work done in a cloud session can only be checked on Linux with an offscreen display. The items below need the
owner's Windows desktop. They are written for Claude Code in VS Code: work through them in order, fix what fails,
and record the results.

**Branch:** `claude/dsa-curriculum-build`. Do not push to `main`. Commit fixes to this branch.

When an item passes, tick it (`- [x]`) and add the date. When it fails, fix it if the cause is clear (lesson text,
a test threshold, a Windows path), re-run the item, and note what you changed under "Results" at the end. Then add a
line to the "Curriculum work log" in `handoff.md` and run
`python tools/build_tracker.py && python tools/update_status.py && python tools/next_tasks.py` before committing.

## 0. Get the branch and the environment

```bat
git fetch origin
git checkout claude/dsa-curriculum-build
git pull
run.bat
```

`run.bat` creates `.venv` on the first run and starts the app. Close the app again for the next step.

- [ ] The app starts without an error dialog and without a traceback in the terminal.

## 1. Full test suite on Windows

```bat
.venv\Scripts\python.exe -m pytest -q
```

Expected: every test passes, none skipped. On Linux the suite passed in this round (see the work log in
`handoff.md` for the count). The slow tests run every lesson program and every challenge solution, so allow a few
minutes.

- [ ] Full suite passes on Windows.

If a challenge test fails on time only (a solution "timed out"), first re-run that one test. If it still fails,
the Windows machine may be slower than the Linux one: report the timing rather than loosening a test, because each
large test exists so that a slow (for example quadratic) answer fails.

## 2. Lesson programs print what the lessons say

```bat
.venv\Scripts\python.exe tools\dev\check_outputs.py
```

This runs every lesson's Python Implementation block and compares what it prints with the lesson's "Output of this
program" block. Expected: every line says `MATCH`, and the exit code is 0.

Lessons covered: all ten written so far (`foundations.complexity.*` and `foundations.python_for_dsa.*`).

Things that may legitimately differ on Windows, and what to do:

- Timing and memory lines are printed only as `True`/`False` comparisons with wide margins (for example
  "insert(0) over 10 times slower than append: True"). If one prints `False` on Windows, re-run once. If it is still
  `False`, do **not** edit the Output block to say `False`. Widen the margin in the lesson code (for example make the
  input larger), re-run, and update both the code and the Output block together.
- `space_complexity`: the line `depth_only(100000): RecursionError` must still appear. Python 3.12+ on Windows has a
  different C stack size; if the recursion succeeds instead, raise the depth in the lesson code until it fails, and
  update the text that mentions 100000.
- `benchmarking`: the three doubling lines must say `constant`, `linear` and `quadratic`. If one is misclassified,
  re-run with nothing else running. If it still fails, enlarge the sizes in the `for fn, sizes in (...)` loop.

- [ ] `check_outputs.py` reports MATCH for every lesson.

## 3. Lessons render in the app

Start the app (`run.bat`), open **Learn**, and open each lesson below. For each one check: the maths renders as
formulas (no raw `\(` or `$$` visible), tables have borders and aligned columns, code blocks are highlighted, and the
"run in Playground" link on the Python Implementation block opens the Playground with the code and runs it.

| Lesson | Topic id |
|---|---|
| Introduction to Algorithms | foundations.complexity.algorithms_intro |
| Big-O, Big-Ω and Big-Θ | foundations.complexity.asymptotic_notation |
| Analysing Running Time | foundations.complexity.time_complexity |
| Space Complexity | foundations.complexity.space_complexity |
| Amortised Analysis | foundations.complexity.amortized_analysis |
| Recurrence Relations | foundations.complexity.recurrences |
| Time Cost of Python Built-ins | foundations.python_for_dsa.builtin_costs |
| deque, Counter and defaultdict | foundations.python_for_dsa.collections_module |
| heapq and bisect | foundations.python_for_dsa.heapq_bisect |
| Measuring Performance | foundations.python_for_dsa.benchmarking |

- [ ] All ten lessons render correctly (note any formula that shows as raw text, with the lesson and section).
- [ ] The Playground runs each Python Implementation block within the app's 10-second limit.

## 4. Challenges in the Playground

Open **Python Playground → Challenges**. For each module, pick at least these and check that the **reference
solution passes every test** and the **starter code fails**:

- Memory tests (they use `tracemalloc`, which behaves the same on Windows, but check):
  `dsa.space.rotate_in_place`, `dsa.space.min_path_two_rows`, `dsa.builtin.remove_value`, `dsa.heap.kth_largest`.
- Large-input tests (200,000 to 300,000 items): `dsa.coll.window_max`, `dsa.coll.group_anagrams`,
  `dsa.coll.top_k_words`, `dsa.heap.min_rooms`, `dsa.bench.summary`.
- Fake-clock test: `dsa.bench.measure`.

The slow test suite in step 1 already runs every reference solution, so this step is about the app's own
challenge screen: the hints appear one at a time, the explanation shows after a pass, and a failing test shows the
expression, the expected value and what the code returned.

- [ ] Challenge screen works for the challenges above.

## 5. Quizzes and interview questions

- **Quizzes & Assessments**: start a quiz on "Python for DSA" (48 questions) and on "Complexity" (72 questions).
  Answer a few of each type: multiple choice, multiple answers, true/false, code output and numeric. Check that
  correct answers are accepted, wrong ones rejected, and the explanation appears.
- **Interview Preparation**: open the categories Complexity, Hashing, Stacks & Queues, Heaps and Searching &
  Sorting. The new questions should appear, for example "check_complexity_empirically", "benchmark_pitfalls",
  "sliding_window_max" and "kth_largest_heap". Open one and check that its answer renders and its practice link opens
  the matching challenge.

- [ ] Quizzes grade correctly.
- [ ] Interview questions appear under their categories with working practice links.

## 6. Visualisations (new in this round)

Open **Interactive Visualizations**. Three are new: **Growth of Complexity Classes**, **Binary Search** and
**Binary Heap: Push and Pop**. For each:

- Play, pause, step forward and back, scrub with the slider, and change the speed. The keyboard works too: Space,
  Left, Right, Home.
- Change every parameter. The animation should restart with the new values.
- Switch between the dark and light themes in Settings; the drawing should follow the theme.
- **Growth of Complexity Classes:** the "Logarithmic y axis" checkbox was not visible in the offscreen screenshot
  taken in the cloud (the label showed, the box did not). Check that the checkbox is visible and that ticking it
  switches the y axis to a log scale. If it is invisible, look at how `ParamPanel` in `visualizations/engine.py`
  builds `bool` parameters and fix the styling there.
- **Binary Heap:** with 15 values the bottom row of the tree should not overlap; with "falling" order every push
  should climb to the root.
- The lessons "heapq and bisect", "Big-O, Big-Ω and Big-Θ" and "Analysing Running Time" should show buttons for
  their visualisations.

- [ ] All three visualisations work in both themes.
- [ ] The log-scale checkbox is visible and works.

## Results

Record what you found here (date, item, result, any change you made).

-
