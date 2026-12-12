# App feature list (agreed)

Written by Claude on 2026-12-12 and **agreed by the owner on 2026-12-12**. `APP_PCT` in `tools/update_status.py` is
the score below, and `STATUS.txt` shows it.

- **When a feature's state changes** (for example a visualisation is built and tested): update its row and the score,
  set `APP_PCT` to the new score and run `tools/update_status.py`. No need to ask.
- **Ask the owner first** before you add, remove or re-weight features.

## How the score works

Each feature counts equally. A feature scores 1 when it works, 0 when it does not exist, and a fraction when it is
partly built (the fraction is stated). The app percentage is the average.

"Works" means the code exists and the automated tests cover it on Linux. A Windows click-through has not been done
in this round; see `desktop_pending.md`.

## Features

| # | Feature | State | Score |
|---|---|---|---|
| 1 | **Dashboard**: curriculum progress, weekly activity, continue where you left off, recommended next lessons, weak topics | Works | 1 |
| 2 | **Learn**: curriculum tree, topic overview, lesson reader with maths, diagrams and runnable code | Works | 1 |
| 3 | **Python Playground**: sandboxed runner, auto-checked challenges with hints and explanations | Works | 1 |
| 4 | **Quizzes and assessments**: five question types, graded with explanations | Works | 1 |
| 5 | **Notes**: notes on topics and named revision lists | Works | 1 |
| 6 | **Revision**: spaced-repetition review cards | Works | 1 |
| 7 | **Interview preparation**: question bank by category, mock interview, readiness view | Works | 1 |
| 8 | **Progress analytics** | Works | 1 |
| 9 | **Settings**: themes, font size, reduced motion, optional AI tutor | Works | 1 |
| 10 | **Algorithm visualisations**: step-through animations for the core topics (target list below) | 7 of 12 built | 0.583 |
| 11 | **Complexity lab**: run your own function at doubling sizes from the Playground and see the times, the doubling ratios and the fitted growth exponent on a chart | Not started | 0 |
| 12 | **Timeout feedback on challenges**: when a solution passes the small tests but times out on the large one, say so plainly and suggest which part is likely too slow | Works: names the test that ran out of time and points at likely slow lines | 1 |

**Score: (10 + 0.583) / 12 = 88.2%, shown as 88%** (rounded down). This is `APP_PCT`.

## Visualisation target list (feature 10)

| Visualisation | Topic | State |
|---|---|---|
| Growth of complexity classes | foundations.complexity.asymptotic_notation | Built (`growth_curves`) |
| Binary search (`bisect_left`) | searching_sorting.searching.binary_search | Built (`binary_search`) |
| Binary heap push and pop | trees.heaps.binary_heap | Built (`binary_heap`) |
| Recursion call stack and tree | foundations.recursion.recursion_basics | Built (`recursion_stack`) |
| Two pointers and sliding window | linear_structures.arrays_strings | Built (`two_pointers`) |
| Hash table with chaining or probing | linear_structures.hashing.hash_tables | Built (`hash_table`) |
| Linked list insert and reverse | linear_structures.linked_lists | Built (`linked_list`) |
| Merge sort and quicksort | searching_sorting.sorting | Planned |
| BST insert, search and delete | trees.bst | Planned |
| BFS and DFS on a grid or graph | graphs | Planned |
| Dijkstra's shortest paths | graphs | Planned |
| Dynamic programming table filling | algorithm_design | Planned |

Each visualisation draws from a trace of the real algorithm, and `tests/test_dsa_visualizations.py` checks the
traces against the standard library where one exists.
