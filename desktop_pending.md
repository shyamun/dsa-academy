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

Lessons covered: all twenty-six written so far (`foundations.complexity.*`, `foundations.python_for_dsa.*`,
`foundations.recursion.*`, `foundations.math_for_dsa.*`, `linear_structures.arrays_strings.*` and
`linear_structures.hashing.*`).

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
- `builtin_costs`: the two string lines now use a growth test (100,000 then 200,000 characters) instead of a fixed
  "within 5 times of join" comparison, which was flaky on Windows (3.5× to 6.1×). They must say `roughly doubles
  (linear)` for plain `s += 'x'` and `roughly quadruples (quadratic)` with the second reference. On Linux the ratios
  were about 1.95 and 4.5 to 4.9, so the cut at 3 leaves a wide margin. The plain loop's ratio is now the median
  of three measurements, after one cloud run printed `quadruples` once. If the plain line prints `quadruples` on
  Windows, the C runtime's `realloc` may be copying the string on every step: report the measured ratio (print it
  from `growth`) rather than changing the cut. The whole program took 4.3 s on Linux against the default 10 s limit;
  if it times out in the Playground on Windows, set `runtime:` in the front matter to about 3 times the Windows time.
- `recursion_limits`: written and checked on Python 3.13. Lines that depend on the interpreter, to look at first if
  anything differs on 3.15: "frames added per nesting level by nested_sum_recursive: 2" (the generator expression
  has its own frame), "nesting depth 300 ... 300" and "nesting depth 600 ... RecursionError", and "with the limit at
  6000: sum_to(5000) = 12502500". If 3.15 inlines generator expressions (the count becomes 1), the lesson text that
  explains two frames per level must change with the output: re-run `check_outputs.py`, then rewrite the
  "Hidden frames count too" paragraph, step 5 and step 6 of the code explanation, Common Mistake 3, the Summary line
  and quiz `rl-07` together. Windows has a smaller C stack than Linux. Pure Python calls do not use the C stack on
  3.11+, so raising the limit to 6000 should still work, but if the lesson program crashes (exit code but no
  traceback) instead of printing `sum_to(5000) = 12502500`, lower the raised limit and the depth together, and record
  what worked here.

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
| Recursion Basics | foundations.recursion.recursion_basics |
| Recursion Patterns | foundations.recursion.recursion_patterns |
| Recursion Limits and Iteration | foundations.recursion.recursion_limits |
| GCD, LCM and Primes | foundations.math_for_dsa.number_theory |
| Modular Arithmetic | foundations.math_for_dsa.modular_arithmetic |
| Bit Manipulation | foundations.math_for_dsa.bit_manipulation |
| Counting and Combinatorics | foundations.math_for_dsa.combinatorics |
| Arrays and Dynamic Arrays | linear_structures.arrays_strings.arrays |
| Strings | linear_structures.arrays_strings.strings |
| Two Pointers | linear_structures.arrays_strings.two_pointers |
| Sliding Window | linear_structures.arrays_strings.sliding_window |
| Prefix Sums and Difference Arrays | linear_structures.arrays_strings.prefix_sums |
| 2-D Arrays and Matrices | linear_structures.arrays_strings.matrices |
| How Hash Tables Work | linear_structures.hashing.hash_tables |
| Hash Map Patterns | linear_structures.hashing.hash_map_patterns |
| Sets and Membership Tests | linear_structures.hashing.sets_membership |
| Singly Linked Lists | linear_structures.linked_lists.singly_linked |
| Doubly and Circular Linked Lists | linear_structures.linked_lists.doubly_linked |
| Fast and Slow Pointers | linear_structures.linked_lists.fast_slow_pointers |
| Reversing and Merging Lists | linear_structures.linked_lists.list_manipulation |
| Stacks | linear_structures.stacks_queues.stacks |
| Queues and Deques | linear_structures.stacks_queues.queues |
| Monotonic Stacks | linear_structures.stacks_queues.monotonic_stack |
| Monotonic Queues | linear_structures.stacks_queues.monotonic_queue |
| Linear Search | searching_sorting.searching.linear_search |
| Binary Search | searching_sorting.searching.binary_search |
| Binary Search on the Answer | searching_sorting.searching.binary_search_answer |

- [ ] All thirty-seven lessons render correctly (note any formula that shows as raw text, with the lesson and section).
- [ ] The Playground runs each Python Implementation block within the app's 10-second limit.

## 4. Challenges in the Playground

Open **Python Playground → Challenges**. For each module, pick at least these and check that the **reference
solution passes every test** and the **starter code fails**:

- Memory tests (they use `tracemalloc`, which behaves the same on Windows, but check):
  `dsa.space.rotate_in_place`, `dsa.space.min_path_two_rows`, `dsa.builtin.remove_value`, `dsa.heap.kth_largest`.
- Large-input tests (200,000 to 300,000 items): `dsa.coll.window_max`, `dsa.coll.group_anagrams`,
  `dsa.coll.top_k_words`, `dsa.heap.min_rooms`, `dsa.bench.summary`.
- Fake-clock test: `dsa.bench.measure`.
- Recursion module: `dsa.recb.power` (counts calls and multiplications), `dsa.recb.palindrome` (memory test),
  `dsa.recp.evaluate` (must reject a solution that calls `eval`: paste `def evaluate(text): return eval(text)` and
  check every test fails with "eval is not allowed"), and `dsa.recl.flatten_deep`, `dsa.recl.height`,
  `dsa.recl.postorder` (100,000-level inputs; a recursive answer must fail with RecursionError, and an answer that
  calls `sys.setrecursionlimit` must fail with "raising the recursion limit is not allowed").

The slow test suite in step 1 already runs every reference solution, so this step is about the app's own
challenge screen: the hints appear one at a time, the explanation shows after a pass, and a failing test shows the
expression, the expected value and what the code returned.

- [ ] Challenge screen works for the challenges above.

## 5. Quizzes and interview questions

- **Quizzes & Assessments**: start a quiz on "Python for DSA" (48 questions), "Complexity" (72 questions),
  "Recursion" (36 questions) and "Mathematics for DSA" (48 questions).
  Answer a few of each type: multiple choice, multiple answers, true/false, code output and numeric. Check that
  correct answers are accepted, wrong ones rejected, and the explanation appears.
- **Interview Preparation**: the new "Maths & Bits" category should list 8 questions (gcd_lcm, count_primes,
  power_mod, mod_inverse, single_number, bit_tricks, ncr_mod, inclusion_exclusion). Open the categories Complexity, Hashing, Stacks & Queues, Heaps and Searching &
  Sorting. The new questions should appear, for example "check_complexity_empirically", "benchmark_pitfalls",
  "sliding_window_max" and "kth_largest_heap". The Recursion & Backtracking, Dynamic Programming and Trees
  categories now have recursion questions too ("recursion_cost", "fast_power", "recursive_descent",
  "recursion_error_fix", "memoise_fibonacci", "iterative_postorder"). Open one and check that its answer renders and its practice link opens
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

## 7. Recursion visualisation (added after the first desktop run)

Open **Interactive Visualizations → Recursion: Call Stack and Tree**.

- Try each function: factorial (n up to 8), Fibonacci (n up to 6) and fast power (n up to 40). A larger n is capped,
  and the first caption says so.
- With Fibonacci at n = 6 the tree switches to compact nodes (argument above, value below). Check that no two nodes
  overlap and the text is readable at the window size you normally use.
- Tick **Memoise Fibonacci**: the n = 6 run should end with "11 calls in total"; unticked it says 25. The checkbox
  had the same offscreen rendering issue as the log-scale box: the tick mark showed only when ticked. Check that the
  empty box is visible.
- The three recursion lessons should show a button for this visualisation.

- [ ] Recursion visualisation works in both themes, for all three functions.

## 8. Timeout feedback and wrong-answer tests (added after the review)

The full suite in step 1 now also runs `test_starter_code_does_not_already_pass` for every challenge and the slow
`test_wrong_answers_are_rejected` (103 wrong answers; the 14 marked `"timeout"` must still time out at 5 s).

- In the Playground, open `dsa.time.equal_pairs` and paste the "compares every pair" answer (the first wrong answer in
  `exercises/python_challenges.py`). Run the tests. Expected: tests 1 to 7 pass with a time in ms, test 8 reads
  TIMED OUT, test 9 reads "not run", the status starts "Ran out of time on test 8 of 9", and a note above the table
  points at line 4 (the nested loop).
- Do the same with the plain-recursion answer to `dsa.recp.climb_ways`: the note should mention a memo.
- Counting tests (`dsa.builtin.range_sums`, `dsa.builtin.remove_value`, `dsa.coll.window_max`,
  `dsa.coll.top_k_words`) count reads or comparisons, so they should give the same result on 3.15. If one fails for
  the reference solution, report the count it printed.
- Recursion depth: `dsa.recl.*` tests use 50,000 to 100,000 levels on purpose (an iterative answer is required). If
  the Windows stack is smaller and a test crashes the child process instead of reporting RecursionError, record it.

- [ ] Timeout note and rows look right in both themes.
- [ ] Counting tests and recursion depth tests behave the same on Windows.

## 9. Maths module (added after step 8)

Four new lessons (`foundations.math_for_dsa.*`, listed in step 3) with 12 challenges. Things to check on Windows:

- `combinatorics` builds factorial tables up to 10^6 in its implementation (0.5 s on Linux). It should stay well
  inside the 10 s limit.
- Challenges that block a shortcut while the learner's function runs: `dsa.nt.gcd` (`math.gcd`), `dsa.mod.power_mod`
  and `dsa.mod.inverse` (`pow`), `dsa.comb.arrangements` (`itertools.permutations`) and `dsa.comb.binomials`
  (`math.comb`, `math.factorial`). In the Playground, paste `def arrangements(word):` with
  `from itertools import permutations` and `return len(set(permutations(word)))`: every test should fail with
  "itertools.permutations is blocked".
- Counting tests: `dsa.nt.gcd`, `dsa.nt.factorise`, `dsa.mod.*`, `dsa.bits.hamming_total`, `dsa.bits.subset_sums`.
  Memory test: `dsa.bits.single_number` (`tracemalloc`, below one byte per number for 200,000 numbers). If a reference
  solution fails one of these on 3.15, report the count or the peak.
- Large inputs that take a few hundred ms on Linux: `dsa.nt.prime_counts`, `dsa.comb.binomials` (100,000 queries,
  0.6 s for the reference) and `dsa.comb.count_divisible`.
- Timeout feedback: paste the "computes the three factorials for every query" answer to `dsa.comb.binomials`. The note
  should point at the calls to `fact_mod` inside the loop.

- [ ] Maths challenges behave the same on Windows (blocks, counts, memory, time).

## 10. Arrays and Strings module (added after step 9)

Six new lessons (`linear_structures.arrays_strings.*`, listed in step 3), 18 challenges (`dsa.arr.*`, `dsa.str.*`,
`dsa.tp.*`, `dsa.sw.*`, `dsa.ps.*`, `dsa.mat.*`), 72 quiz questions in a new file
(`exercises/question_bank/linear_structures_q.py`) and 12 interview questions in a new file
(`exercises/interview_bank/arrays_iq.py`, category "Arrays & Strings"). Things to check on Windows:

- **`arrays` lesson, section 3 (list growth).** It appends 100,000 items and watches `sys.getsizeof`. The printed
  lines are comparisons: "resized fewer than 1000 times: True" and "each resize grows the allocation by at least 10%:
  True". CPython's growth rule (about 12.5% plus a little) has been stable for years, but this is the line most
  likely to change on 3.15. If one says `False`, report the number of resizes and the smallest growth ratio rather
  than editing the Output block.
- **`arrays` lesson, section 4 (memory).** `tracemalloc` compares a list of 100,000 ints with `array('q')`. The lines
  "under half the memory" and "about 8 bytes per item" have wide margins; report the peaks if either fails.
- **Memory tests in challenges** (all start `tracemalloc` before building the input and subtract the baseline, so an
  answer that changes the input in place is not penalised): `dsa.arr.merge_into`, `dsa.arr.first_missing_positive`,
  `dsa.mat.rotate` (300 by 300, below a quarter of a new matrix).
- **Counting tests** (count reads or operations, so they should match exactly): `dsa.arr.product_except_self`,
  `dsa.str.first_unique` (a `str` subclass counts `find`, `count`, `in` and slices), `dsa.tp.*`, `dsa.sw.*`,
  `dsa.ps.range_sums`, `dsa.ps.count_sum_k`, `dsa.ps.apply_updates` (an `int` subclass counts additions of each
  update's value), `dsa.mat.search_sorted`. If a reference solution fails one on 3.15, report the count.
- **Large inputs** (200,000 to 300,000 items): `dsa.tp.three_sum` (1,500 values, O(n^2), 0.13 s on Linux),
  `dsa.sw.*`, `dsa.ps.*`, `dsa.mat.spiral_order` (400 by 300). They should finish well inside the 10 s limit.
- **Timeout-only wrong answer:** one new one, the duplicate-swap infinite loop for `dsa.arr.first_missing_positive`
  (checked at 125 s on Linux). Paste it in the Playground: the timeout note should point at the `while` loop.
- **Two Pointers visualisation (new):** open **Two Pointers and Sliding Window** under Linear Structures in
  **Interactive Visualizations**, try all four modes (pair sum, remove duplicates, fixed window, longest
  unique run) and both themes. The Two Pointers and Sliding Window lessons should both show its button.
- **Quizzes:** start a quiz on "Arrays and Strings" (72 questions) and try each question type.
- **Interview Preparation:** "Arrays & Strings" should list 12 questions, with practice links to the matching
  challenges.

- [ ] Arrays and Strings lessons, challenges, quiz and interview questions behave the same on Windows.

## 11. Hashing module (added after step 10)

Three new lessons (`linear_structures.hashing.*`, listed in step 3), 9 challenges (`dsa.hash.*`, `dsa.hmap.*`,
`dsa.set.*`), 36 quiz questions (in `exercises/question_bank/linear_structures_q.py`, ids `ht-`, `hm-`, `set-`), 6
interview questions in a new file (`exercises/interview_bank/hashing_iq.py`, category "Hashing") and one new
visualisation. Things to check on Windows:

- **`hash_tables` lesson, section 1.** `hash(42) = 42` and `hash(-1) = -2` are CPython rules that hold on every
  platform. String hashes are randomised per run, so the lesson prints only that equal strings hash equally.
- **`hash_tables` lesson, section 5 (load factor against probes).** The keys come from a fixed generator, so the
  measured probe counts should match exactly. If they differ, report the four lines.
- **`hash_tables` lesson, section 6 (bad hash).** It counts `__eq__` calls inside a real `dict`. The lines are
  comparisons with wide margins ("at least n(n-1)/4"), because the exact count depends on CPython's probing. If one
  says `False` on 3.15, report the count (print `BadKey.checks`).
- **`sets_membership` lesson, section 1.** It counts `__hash__` and `__eq__` calls for set and list membership. The
  set lines (0 equality checks for misses, 1 per hit) assume distinct integer hashes never share a full hash, which
  is true in CPython; report the numbers if they differ.
- **Counting tests in challenges:** `dsa.hash.chained_map` (counts key comparisons with a `_Key` class),
  `dsa.hmap.*` and `dsa.set.diff_lists`, `dsa.set.common_elements` (count list reads, including `in`, which now
  counts each element it looks at), `dsa.set.longest_consecutive` (an `int` subclass counts `==` calls, at most 4
  per value). If a reference solution fails one on 3.15, report the count.
- **Recursion depth:** `dsa.hash.make_hashable` has a `deep(100)` test, well under the default limit of 1000.
- **Hash Table visualisation (new):** open **Hash Table: Chaining and Probing** under Linear Structures in
  **Interactive Visualizations**. Try both modes, several slot counts and inputs, and both themes. In probing mode
  with 7 slots and input 1, operation 9 (`get(53)`) should walk all 7 slots past a tombstone. The How Hash Tables
  Work and Sets lessons should show its button, and the hash tables lesson shows it inline under Diagrams.
- **Quizzes:** a quiz on "Hashing" should offer 36 questions.
- **Interview Preparation:** "Hashing" should list 6 questions, with practice links to the matching challenges.

- [ ] Hashing lessons, challenges, visualisation, quiz and interview questions behave the same on Windows.

## Results

Record what you found here (date, item, result, any change you made).

-

## Linked lists module (added 2026-12-12)

Four new lessons (`linear_structures.linked_lists.*`, listed in step 3), 12 challenges (`dsa.ll.*`, `dsa.dll.*`,
`dsa.fs.*`, `dsa.lm.*`), 48 quiz questions (in `exercises/question_bank/linear_structures_q.py`, ids `sll-`, `dll-`,
`fsp-`, `lm-`), 8 interview questions in a new file (`exercises/interview_bank/linked_lists_iq.py`, category "Linked
Lists") and one new visualisation. Things to check on Windows:

- **`list_manipulation` lesson, section 1.** Recursive reverse on 2,000 nodes should print a `RecursionError`. It
  depends on the default recursion limit of 1000; if 3.15 raises the default, the line will differ, so report it.
- **`list_manipulation` lesson, k-way merge table.** The comparison counts come from a fixed generator, so they should
  match exactly. If one differs, report the row.
- **Counting tests in challenges:** every list challenge counts reads of `.next` through a property on `ListNode`;
  `dsa.lm.merge_k` also counts value comparisons with an `int` subclass and checks memory with `tracemalloc`. If a
  reference solution fails one on 3.15, report the count.
- **Timeout-only wrong answer:** `dsa.dll.josephus` ("pops from a Python list") must still time out at 125 s.
- **Linked List visualisation (new):** open **Linked List: Insert, Delete, Reverse and Merge** under Linear Structures
  in **Interactive Visualizations**. Try all four modes, several sizes and seeds, and both themes. Check that arrows
  stay visible (skip arrows curve below the nodes, backward arrows above) and that the slash for a null link shows.
  The Singly Linked Lists and Reversing and Merging Lists lessons should show its button.
- [ ] Linked list lessons, challenges, quiz and interview questions behave the same on Windows.

## Stacks and queues module (added 2026-12-12)

Four new lessons (`linear_structures.stacks_queues.*`, listed in step 3), 12 challenges (`dsa.stk.*`, `dsa.que.*`,
`dsa.mono.*`, `dsa.mq.*`), 48 quiz questions (in `exercises/question_bank/linear_structures_q.py`, ids `stk-`, `que-`,
`mst-`, `mqu-`) and 8 interview questions in a new file (`exercises/interview_bank/stacks_queues_iq.py`, category
"Stacks & Queues"). No new visualisation. Things to check on Windows:

- **Counting tests in challenges:** most of these challenges count order comparisons with an `int` subclass, and
  `dsa.mq.shortest_at_least` and `dsa.mq.best_jump_sum` also count through `+` and `-`. If a reference solution
  fails one of them on 3.15, report the count it reached.
- **Program outputs:** every number in the four lessons comes from a fixed input or a fixed generator, so the output
  blocks should match exactly. If one differs, report the lesson and the line.
- **Monotonic Queues lesson, Python Implementation:** the deque traces are wide lines; check that they do not wrap
  in a way that hides the columns.
- [ ] Stacks and queues lessons, challenges, quiz and interview questions behave the same on Windows.

## Searching module (added 2026-12-12)

Three new lessons (`searching_sorting.searching.*`, listed in step 3), 9 challenges (`dsa.lin.*`, `dsa.bin.*`,
`dsa.bsa.*`), 36 quiz questions (new file `exercises/question_bank/searching_sorting_q.py`) and 6 interview
questions (new file `exercises/interview_bank/searching_sorting_iq.py`, category "Searching & Sorting"). Things to
check on Windows:

- **Counting tests in challenges:** these challenges count item reads through a read-only sequence. If a reference
  solution fails one of them on 3.15, report the count it reached.
- **Timeout hint:** submit the saved wrong answer "rounds mid down while setting lo = mid" for "Spread out k
  stations". It should time out and the report should point at the `lo = mid` line.
- **Binary Search lesson:** the Visualise button opens the Binary Search visualisation.
- [ ] Searching lessons, challenges, quiz and interview questions behave the same on Windows.

