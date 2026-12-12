# Handoff – DSA Academy

Last updated: 2026-12-12. `CLAUDE.md` explains the engine and how to add each kind of content. `CHECKLIST.md` has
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

## Curriculum work log

### 2026-12-12 (branch `claude/dsa-curriculum-build`, from `claude/complexity-lessons-intro`)

The owner asked for the curriculum to continue at a high standard without asking about each lesson. The
`claude/complexity-lessons-intro` branch was left untouched; all new work is on `claude/dsa-curriculum-build`.

- **Syllabus reviewed and kept.** The 96-topic outline covers placement preparation well, so it was not restructured
  (restructuring still needs the owner's word). A gap worth raising with the owner: design problems such as an LRU
  cache or a rate limiter.
- **Module `foundations.complexity` is now complete (6 of 6 lessons).** Added `space_complexity.md`,
  `amortized_analysis.md` and `recurrences.md`, each with 3 coding challenges, 12 quiz questions and 2–3 interview
  questions (totals now: 16 challenges, 72 quiz questions, 13 interview questions).
- **Standard raised for these lessons** (keep it for new ones):
  - Challenges test the complexity, not only the answer. Space challenges measure peak memory with `tracemalloc`
    (for example, in-place rotation must stay below n bytes extra); time challenges use inputs big enough that a
    slower approach times out (100,000-deep chains, 300,000 queue operations, n = 10^18).
  - Every challenge was checked against its starter and against at least one plausible wrong answer (copying instead
    of rotating, recursive DFS on a deep chain, float log in the master theorem, `<=` in the resize bound, and so on).
    Each wrong answer fails at least one test.
  - Expected values in tests come from running the reference solution, never from mental arithmetic.
  - Derivations are written out exactly (for example, binary-counter flips = 2n − popcount(n)), and every number in
    the prose matches a printed line of the lesson's own code.
  - Numbers that depend on the Python version (byte sizes, `sys.getsizeof`) are printed only as comparisons
    (`True`/`False` or "fewer than"), so the lesson output does not change between 3.13 and 3.15.
- **Checks run on Linux, Python 3.13:** `tools/dev/mathcheck.py` and `tools/dev/smoke_lessons.py` on each new lesson,
  then the full test suite: **65 passed, 0 skipped, 0 failed** (Linux, offscreen Qt).
- **Not checked:** a run on the owner's Windows laptop and a click-through of the new lessons in the real app.

- **Module `foundations.python_for_dsa` is now complete (4 of 4 lessons):** `builtin_costs.md`,
  `collections_module.md`, `heapq_bisect.md` and `benchmarking.md`, each with 3 coding challenges, 12 quiz questions
  and 2 interview questions (module totals: 12 challenges, 48 quiz questions, 9 interview questions; whole app: 28
  challenges, 120 quiz questions, 22 interview questions). Same standard as above: comparisons and hashes counted
  exactly with wrapper classes, memory tests with `tracemalloc`, large inputs so that quadratic answers time out, and
  every wrong answer tried fails a test. Timing results in lesson code are printed only as wide-margin comparisons,
  and pseudo-random data comes from a fixed generator, so the output is identical on every run.
- **First three visualisations** (`visualizations/growth.py`, `binary_search.py`, `heap_viz.py`): growth of the
  complexity classes, `bisect_left` step by step, and binary-heap push and pop. Each draws from a trace of the real
  algorithm; `tests/test_dsa_visualizations.py` checks the traces against `bisect` and `heapq`. They are linked from
  the asymptotic-notation, time-complexity and heapq/bisect lessons.
- **App feature list** in `APP_FEATURES.md` (12 features, scores 77%). The owner agreed it as drafted on
  2026-12-12, so `APP_PCT` is 77 and `STATUS.txt` shows "App: 77% done". The rule in `AGENTS.md` and `CLAUDE.md` now
  reads: update the score when a listed feature is finished; ask only before changing the list itself.
- **`desktop_pending.md`** lists the checks that need the owner's Windows desktop, written so that Claude Code in VS
  Code can work through them. Add to it whenever a change cannot be checked in the cloud.
- **New tool `tools/dev/check_outputs.py`** runs every lesson program and compares its output with the lesson's
  Output block. It found two Output blocks whose first line had lost its leading spaces
  (`asymptotic_notation`, `recurrences`); both are fixed and all ten lessons now match.
- **Checks run on Linux, Python 3.13:** mathcheck and smoke on each new lesson, `check_outputs.py` (10 of 10 match),
  then the full suite: **84 passed, 0 skipped, 0 failed** (offscreen Qt). Visualisations were also rendered offscreen
  and looked at in both themes.
- **Not checked:** the Windows run and a click-through in the real app; see `desktop_pending.md`.

- **Module `foundations.recursion` is now complete (3 of 3 lessons):** `recursion_basics.md`,
  `recursion_patterns.md` and `recursion_limits.md`, each with 3 coding challenges, 12 quiz questions and 2 interview
  questions (module totals: 9 challenges, 36 quiz questions, 6 interview questions; whole app: 37 challenges, 156
  quiz questions, 28 interview questions). New techniques in the challenges, worth reusing:
  - `setup` can wrap the learner's function to count recursive calls, because the recursion goes through the global
    name (`dsa.recb.power` limits calls to bit length + 2 and multiplications to 2 × bit length + 1, using a class
    that supports `*` but not `**`).
  - `dsa.recp.evaluate` forbids `eval` by swapping `builtins.eval` only while the learner's function runs (the
    harness itself needs `eval`).
  - `dsa.recl.*` force an iterative answer with 50,000 to 100,000-level inputs, and block raising the limit by
    resetting it to 1000 and replacing `sys.setrecursionlimit` in `setup`.
- **Surprise found and taught:** `sum(f(x) for x in item)` uses two frames per level, because the generator
  expression has a frame of its own, so a recursive nested-list sum fails at nesting depth 600 with the default limit
  of 1000. List comprehensions are inlined since Python 3.12 and add no frame (quiz rl-07 checks this).
- **Fourth visualisation `recursion_stack`** (`visualizations/recursion_viz.py`): the call stack and the recursion
  tree for factorial, Fibonacci (with or without a memo) and fast power, built by running the function and recording
  every call. Tests check the call counts against 2F(n+1) − 1, 2n − 1 and bit length + 1. Feature 10 is now 4 of 12,
  so the score is 77.8%, still shown as 77%.
- **Checks run on Linux, Python 3.13:** mathcheck and smoke on each lesson, `check_outputs.py` (13 of 13 match), every
  challenge against its starter and 3 to 5 wrong answers, then the full suite (97 passed, none skipped).

- **Owner's review notes (2026-12-12) fixed:**
  - `builtin_costs`: the "within 5 times of join" check was flaky on Windows (3.5× to 6.1×). It is now a growth test:
    time 100,000 and 200,000 characters and report whether the time roughly doubles or quadruples (cut at 3×). On
    Linux the plain `+=` ratio was about 1.95 and the second-reference version 4.45 to 4.92.
  - `recurrences` prints the "585 billion years" figure from its own code; `recursion_basics` and
    `recursion_patterns` link to "Recurrences and the Master Theorem".
  - **Wrong answers are tests.** Every challenge has `wrong=[...]`: 103 wrong answers across 37 challenges, at least
    2 each. `test_wrong_answers_are_rejected` (slow) checks a finished test rejects each one, and
    `test_starter_code_does_not_already_pass` now checks every challenge.
  - **Count, don't time.** 14 wrong answers are marked `"timeout"` because only the time limit catches them (listed by
    the marker in `exercises/python_challenges.py`). Each was run with a 125 s limit and still timed out, so raising
    the limit to its 120 s maximum does not let one pass. Six others had passed within 120 s (45 s to 93 s); they are
    now caught by counting tests (`range_sums` counts reads, `remove_value`, `window_max` and `top_k_words` count
    comparisons) or, for `recb.flatten`, a 1,000,000-value input. Correct alternatives (`heapq.nsmallest`,
    `accumulate`, a strict deque, a `not x == val` loop) pass the counting tests.
- **Feature 12, timeout feedback, built.** The harness now prints each result as soon as its test finishes (with the
  time in ms), so a timeout keeps the finished results. `exercises/timeout_feedback.py` reads the learner's code
  (AST, no running) and points at likely slow lines: nested loops, `pop(0)`, `.remove`/`.index`/`.count` or
  `sum`/`sorted` of a whole list inside a loop, `x in list`, list or string concatenation in a loop, per-call loops in
  class methods, and recursion that branches without a memo. The Playground shows "Ran out of time on test k of N",
  marks that row TIMED OUT and later rows "not run", and shows a note above the table. Every timeout-only wrong
  answer gets a specific hint (`tests/test_timeout_feedback.py`). Score now (10 + 0.333) / 12 = 86.1%, shown as 86%.
- **Standards from the review** are now in `AGENTS.md` and `CLAUDE.md`: the owner's Windows laptop is the target;
  count instead of time; growth tests instead of fixed factors; save wrong answers; keep recursion depth tests under
  the default limit unless the lesson is about raising it; machine-sensitive checks go in `desktop_pending.md`.
- **Checks run on Linux, Python 3.13:** `check_outputs.py` (13 of 13 match), mathcheck and smoke on the changed
  lessons, then the full suite (196 passed, none skipped, 5 min 27 s).

- **Module `foundations.math_for_dsa` is now complete (4 of 4 lessons):** `number_theory` (GCD, LCM and primes),
  `modular_arithmetic`, `bit_manipulation` and `combinatorics`. Each has 3 challenges (12 in all, with 4 saved wrong
  answers each, 48 in all), 12 quiz questions (`exercises/question_bank/math_for_dsa_q.py`, ids `nt-`, `ma-`, `bm-`,
  `cb-`) and 2 interview questions (`exercises/interview_bank/math_iq.py`). A new interview category `"math"`
  ("Maths & Bits") was added to `CATEGORIES`.
- **Techniques used in the new challenges, to reuse:**
  - *Counting operations:* an `int` subclass `_Num` in `setup` counts chosen operators (`%`, `//`, `*`, `+`, `^`,
    `&`, `>>`, `divmod`), and the test checks the count against a limit with a wide margin, for example
    `4 * bit_length + 9` multiplications for fast power or `2 * 2^n + 20` additions for subset sums.
  - *Blocking a shortcut:* `setup` wraps the learner's function and, while it runs, replaces `math.gcd`,
    `builtins.pow`, `math.comb`, `math.factorial` or `itertools.permutations` with a function that raises a clear
    message. It also swaps any global name bound to the real function, so `from math import comb` is caught too, and
    restores everything in `finally`.
  - *Memory:* `dsa.bits.single_number` uses `tracemalloc` (peak below one byte per number for 200,000 numbers).
- **Timeout-only wrong answers:** 17 now (3 new: `prime_counts` sieving per query, `binomials` computing factorials
  per query, `count_divisible` checking every number). Each new one was run at 125 s and still timed out.
- **Timeout feedback:** `slow_spots` now also flags a call, inside a loop, to a function of the learner's own that
  loops (the `binomials` per-query factorial helper). No reference solution triggers it.
- **`builtin_costs`:** one cloud run printed "quadruples" for the linear `s += 'x'` loop. The plain loop's ratio is now
  the median of three measurements (the lesson takes about 4 s).
- **Visualisations:** a sieve visualisation was considered for this module but is not on the agreed target list in
  `APP_FEATURES.md`, so it was not built; the next one is two pointers and sliding window with `linear_structures`.
- **Checks run on Linux, Python 3.13:** mathcheck and smoke on each new lesson, `check_outputs.py` (17 of 17 match),
  every new challenge against its starter, its wrong answers and at least one other correct solution, then the full
  suite (241 passed, none skipped).

- **Module `linear_structures.arrays_strings` is now complete (6 of 6 lessons):** `arrays`, `strings`,
  `two_pointers`, `sliding_window`, `prefix_sums` and `matrices`. Each has 3 challenges (18 in all, prefixes
  `dsa.arr.`, `dsa.str.`, `dsa.tp.`, `dsa.sw.`, `dsa.ps.`, `dsa.mat.`, with 4 or 5 saved wrong answers each), 12 quiz
  questions (new file `exercises/question_bank/linear_structures_q.py`, ids `ar-`, `st-`, `tp-`, `sw-`, `ps-`,
  `mt-`) and 2 interview questions (new file `exercises/interview_bank/arrays_iq.py`, category `"arrays"`, built with
  `A = maker("arrays")` and extended with `QUESTIONS += [...]` per lesson).
- **Visualisation `two_pointers` built** (`visualizations/two_pointers.py`, `TwoPointersViz`): four modes (pair sum,
  remove duplicates, fixed window, longest unique run). Each mode is a pure trace function, and
  `tests/test_dsa_visualizations.py::test_two_pointer_traces_match_brute_force` checks them against brute force. It is
  linked from the Two Pointers and Sliding Window lessons. Feature 10 is now 5 of 12 built (0.417), app score
  (10 + 0.417) / 12 = 86.8%, shown as 86%.
- **Techniques used in the new challenges, to reuse:**
  - *Counting reads:* a `list` subclass `_Watched` counts int indexing (+1), slices (+length), iteration and, where
    it matters, `in`, `index` and `count` (+length). A `str` subclass `_WStr` does the same for strings, including
    `find`. Limits are a small multiple of n, such as 3 reads per value.
  - *Counting operations on values:* an `int` subclass `_Num` overrides `__add__`, `__radd__`, `__sub__` and
    `__rsub__` (or `__mul__`) and counts them. `dsa.ps.apply_updates` uses it to allow 3 additions per update however
    wide the range.
  - *Fair memory tests:* start `tracemalloc` **before** building the input, record `before`, call `reset_peak()`,
    then compare `peak - before` with the limit. Otherwise an answer that changes the input in place (for example
    negating values) is charged for the new int objects it creates.
  - *Finished failures:* every non-timeout wrong answer fails a finished test within 10 s; a medium-size counting
    test (for example `few_reads(2000)`) comes before the large input, so an O(n^2) answer fails by count before it
    times out.
- **Timeout-only wrong answers:** 18 now (1 new: the duplicate-swap infinite loop in
  `dsa.arr.first_missing_positive`, checked at 125 s).
- **Lesson facts worth knowing:** the Sliding Window lesson shows the window failing on `[-5, 1, 6]` with target 6,
  and the Prefix Sums lesson fixes the same case with prefix sums and a monotonic deque. Both refer forward to
  `linear_structures.stacks_queues.monotonic_queue`.
- **Checks run on Linux, Python 3.13:** mathcheck and smoke on each new lesson, `check_outputs.py` (23 of 23 match),
  every new challenge against its starter, its wrong answers and at least one other correct solution, then the full
  suite (303 passed, none skipped, 10 min 7 s).

- **Module `linear_structures.hashing` is now complete (3 of 3 lessons):** `hash_tables`, `hash_map_patterns` and
  `sets_membership`. Each has 3 challenges (9 in all, prefixes `dsa.hash.`, `dsa.hmap.`, `dsa.set.`, with 3 to 4
  saved wrong answers each), 12 quiz questions (appended to `exercises/question_bank/linear_structures_q.py`, ids
  `ht-`, `hm-`, `set-`; `st-` was already taken by Strings) and 2 interview questions (new file
  `exercises/interview_bank/hashing_iq.py`, category `"hashing"`, `H = maker("hashing")`).
- **Visualisation `hash_table` built** (`visualizations/hash_viz.py`, `HashTableViz`): separate chaining or linear
  probing with tombstones, one comparison or probe per step, over a deterministic mix of put, get and remove.
  `tests/test_dsa_visualizations.py::test_hash_table_traces_match_a_dict` checks both traces against a set model for
  every slot count, length and input, and checks that every live key stays reachable. It is linked from the hash
  tables lesson (inline under Diagrams) and the sets lesson. Feature 10 is now 6 of 12 built (0.5), app score
  (10 + 0.5) / 12 = 87.5%, shown as 87%.
- **New test techniques:** `_Watched.__contains__` now counts each element `in` looks at (used by `dsa.set.*`, so a
  list-membership answer fails by count before it times out); `_Eq(int)` counts `__eq__` calls with
  `__hash__ = int.__hash__`, so set lookups are counted through the stored element (`dsa.set.longest_consecutive`);
  `_Key` counts comparisons inside a learner's own hash map (`dsa.hash.chained_map`).
- **Timeout-only wrong answers:** still 18; every new O(n^2) wrong answer fails a counting test first.
- **Lesson facts worth knowing:** the hash tables lesson measures linear-probing probes at four load factors against
  Knuth's formulas (for example 2.52 against 2.50 probes per hit at 0.75) and counts at least 39,900 equality checks
  for 400 keys sharing one hash in a real `dict`. The hash map patterns lesson reuses the prefix-sum idea with a
  first-index map (`longest_balanced`).

- **Module `linear_structures.linked_lists` is now complete (4 of 4 lessons):** `singly_linked`, `doubly_linked`,
  `fast_slow_pointers` and `list_manipulation`. Each has 3 challenges (12 in all, prefixes `dsa.ll.`, `dsa.dll.`,
  `dsa.fs.`, `dsa.lm.`, with 4 to 5 saved wrong answers each), 12 quiz questions (appended to
  `exercises/question_bank/linear_structures_q.py`, ids `sll-`, `dll-`, `fsp-`, `lm-`) and 2 interview questions (new
  file `exercises/interview_bank/linked_lists_iq.py`, category `"linked_lists"`, `L = maker("linked_lists")`).
- **Visualisation `linked_list` built** (`visualizations/linked_list_viz.py`, `LinkedListViz`): insert at an index,
  delete at an index, reverse in place and merge two sorted lists, one reference change or comparison per step. Nodes
  keep a fixed place, so only arrows move; the arrows changed in the current step are highlighted. Each mode is a pure
  trace function over a small node heap, and
  `tests/test_dsa_visualizations.py::test_linked_list_traces_match_list_operations` checks them against Python list
  slicing, `sorted` (stable) and counts (reverse writes exactly n links, merge makes at most n + m - 1 comparisons).
  It is linked from the Singly Linked Lists and Reversing and Merging Lists lessons (inline under Diagrams in the
  second). Feature 10 is now 7 of 12 built (0.583), app score (10 + 0.583) / 12 = 88.2%, shown as 88%.
- **Test techniques for lists, to reuse:** the challenge `setup` defines `ListNode` with `next` as a property that
  counts reads in `ListNode.reads`, so limits such as "at most 3 reads of `.next` per node" catch answers that walk
  the list again for every node. `dsa.lm.merge_k` wraps values in an `int` subclass that counts `<` and `>`
  comparisons and allows 4 N log2 k. Memory tests use `tracemalloc` as before, so copying values into a Python list
  fails. A recursive answer fails by `RecursionError` on long lists (the lesson shows recursive reverse failing on
  2,000 nodes).
- **Timeout-only wrong answers:** 19 now (1 new: `dsa.dll.josephus` popping from a Python list).
- **Lesson facts worth knowing:** Reversing and Merging Lists counts the k-way merge exactly: one list after another
  costs about k^2 N / 2 comparisons and merging in pairs about N log2 k (for example 628,394 against 40,469 for
  k = 256, 20 values per list). Merging is stable when ties take from the first list.
- **Checks run on Linux, Python 3.13:** mathcheck and smoke on each new lesson, `check_outputs.py`, every new
  challenge against its starter and its wrong answers, the visualisation drawn in both themes for all four modes,
  then the full suite.


- **Module `linear_structures.stacks_queues` is now complete (4 of 4 lessons):** `stacks`, `queues`,
  `monotonic_stack` and `monotonic_queue`. Each has 3 challenges (12 in all, prefixes `dsa.stk.`, `dsa.que.`,
  `dsa.mono.`, `dsa.mq.`, with 3 to 4 saved wrong answers each), 12 quiz questions (appended to
  `exercises/question_bank/linear_structures_q.py`, ids `stk-`, `que-`, `mst-`, `mqu-`) and 2 interview questions (new
  file `exercises/interview_bank/stacks_queues_iq.py`, category `"stacks_queues"`, `S = maker("stacks_queues")`).
  The sliding window maximum was already a challenge (`dsa.coll.window_max`) and an interview question in the Python
  for DSA module, so the Monotonic Queues lesson links to it and its challenges are the harder uses instead: the
  longest window within a limit (two deques), the shortest run with sum at least T when values can be negative
  (prefix sums and an increasing deque, the follow-on to `dsa.sw.shortest_at_least`) and a dynamic programme whose
  transition is a window maximum (`dsa.mq.best_jump_sum`).
- **No new visualisation.** None is on the `APP_FEATURES.md` target list for this module, so the app stays at 88%.
- **Test techniques for stacks and queues, to reuse:** the challenge `setup` gives the learner a counting `Stack`
  class where the task says "use only stacks" (`dsa.que.two_stack_queue`), and most limits count order comparisons
  on the values with an `int` subclass (`Num`), allowing a small multiple of n. Counting reads on the input list does
  not work here, because an answer that copies the list first slips past the counter; count operations on the values
  instead. For sums (`dsa.mq.shortest_at_least`, `dsa.mq.best_jump_sum`) the subclass also overrides `+` and `-` so
  the running sums keep counting.
- **Timeout-only wrong answers:** still 19; every new O(n^2) or O(nk) wrong answer fails a counting test first.
- **Lesson facts worth knowing:** Stacks counts 47,996,000 characters scanned by repeated `replace("()", "")` for
  4,000 nested pairs (3d^2 - d) and checks 100,000 levels of nesting with a list stack. Queues counts the items moved
  by `list.pop(0)` and the copies made by a growing ring buffer. Monotonic Stacks counts 1,999,000 comparisons for
  the brute-force next greater element on 2,000 falling values against 1,999 for the stack. Monotonic Queues counts
  188,199 comparisons for `max` of every window (n = 2,000, k = 100) against at most 2n - 2 for the deque.
- **Checks run on Linux, Python 3.13:** mathcheck and smoke on each new lesson, `check_outputs.py`, every new
  quiz output and `verify` script, every new challenge against its starter and its wrong answers, alternative
  solutions for the stack challenges, then the full suite before each push.

- **Module `searching_sorting.searching` is now complete (3 of 3 lessons):** `linear_search`, `binary_search` and
  `binary_search_answer`, the first lessons of the Searching and Sorting domain. Each has 3 challenges (9 in all,
  prefixes `dsa.lin.`, `dsa.bin.`, `dsa.bsa.`, with 3 to 4 saved wrong answers each), 12 quiz questions (new file
  `exercises/question_bank/searching_sorting_q.py`, ids `lin-`, `bin-`, `bsa-`) and 2 interview questions (new file
  `exercises/interview_bank/searching_sorting_iq.py`, category `"searching_sorting"`). `bisect_left_right` is already
  an interview question in the Python for DSA module, so the binary search ones are first and last position and the
  rotated array instead. The Binary Search lesson names the existing `binary_search` visualisation in its front
  matter; no new visualisation, so the app stays at 88%.
- **Test techniques for searching, to reuse:** challenges pass a read-only `Probe` sequence that counts `len`, item
  reads and slices, and allow a small multiple of `n.bit_length()` reads (or of the answer range's bit length times
  n for binary search on the answer), so a scan fails a counting test long before any timeout. In
  `searching_sorting.searching.binary_search_answer` the `Probe` also has a read cap that raises `ReadLimit`, so
  scanning every candidate answer fails at once instead of running for hours.
- **Timeout-only wrong answers:** now 20. The new one is `dsa.bsa.max_min_gap`'s "rounds mid down while setting
  lo = mid", which loops forever by design. To give it a specific hint, `exercises/timeout_feedback.py` now spots a
  `while` loop that sets the low end to a `mid` computed as `(lo + hi) // 2` or `lo + (hi - lo) // 2`
  (`test_a_binary_search_stuck_on_two_values_is_found`); no reference solution triggers it.
- **Lesson facts worth knowing:** Linear Search counts 500.5 checks on average for 1,000 values, 2,001 against 1,001
  tests with a sentinel, and 1,498 comparisons for min and max in pairs against 1,998. Binary Search measures the
  worst case at exactly the bit length of n (20 for a million) and shows `lo = mid` stuck on `[1, 3]`. Binary Search
  on the Answer finds the ship capacity 21,553 after 18 checks against 20,556 for a scan, and shows a condition that
  flips twice (`FFTFFFFTTT`) giving index 7 instead of 2.
- **Checks run on Linux, Python 3.13:** mathcheck and smoke on each new lesson, `check_outputs.py`, every new quiz
  output and `verify` script, every new challenge against its starter and its wrong answers, then the full suite
  before each push.


### Next

1. Module `searching_sorting.sorting` (elementary sorts, merge sort, quick sort, heap sort, linear-time sorts,
   sorting in Python). `CHECKLIST.md` lists the lessons in order.
2. The merge sort and quicksort visualisation on the `APP_FEATURES.md` target list belongs with this module.
   Each visualisation built raises feature 10's score by 1/12 of a feature; update `APP_PCT` to match.

## Verified on 2026-12-11

- Full suite: **43 passed, 2 skipped**. Two runs took 3 min 43 s and 4 min 16 s on the owner's laptop. Both skips
  are empty parameter sets: no lessons and no challenges yet.
- On 2026-12-11 at 22:31 the user started the app with `run.bat`. That created `.venv` and `user_data/`. The log shows
  "Curriculum synchronised: 96 topics, 0 lessons" and "DSA Academy 0.1.0 started in 2726 ms", with no errors.

## Open decisions (ask the user)

1. **Syllabus:** `curriculum/catalog/*.py` (8 domains, 27 modules, 96 topics) was reviewed on 2026-12-12 and kept.
   The owner has not signed it off; ask before restructuring it.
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
