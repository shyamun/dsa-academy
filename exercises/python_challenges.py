"""Auto-checked Python coding challenges.

Each challenge is either *function-based* (hidden tests call your function and
compare results) or *output-based* (your program's printed output is compared
with the expected output). ``tests/test_sandbox_and_exercises.py`` runs every
reference solution against its own tests in the sandbox.

Add challenges to ``CHALLENGES`` with :func:`ch`; ``topic`` must be a curriculum topic id.
"""
from __future__ import annotations

from core.sandbox import RESULT_MARKER


def ch(id, topic, title, difficulty, prompt, starter, solution, *, tests=None, expected_output=None, stdin="",
       hints=(), explanation="", setup=""):
    return {"id": id, "topic": topic, "title": title, "difficulty": difficulty, "prompt": prompt,
            "starter": starter.strip("\n") + "\n", "solution": solution.strip("\n") + "\n", "tests": tests or [],
            "expected_output": expected_output, "stdin": stdin, "hints": list(hints), "explanation": explanation,
            "setup": setup, "language": "python"}


CHALLENGES: list[dict] = [
    # ---- foundations.complexity.algorithms_intro ----
    ch("dsa.intro.max_index", "foundations.complexity.algorithms_intro", "Position of the maximum", "beginner",
       "Return the index of the largest value in the list `nums`. If the largest value appears more than once, "
       "return the **first** index where it appears. Return `-1` for an empty list. Do not use `max` or "
       "`index`: write the loop yourself.",
       "def max_index(nums):\n    pass",
       "def max_index(nums):\n"
       "    if not nums:\n"
       "        return -1\n"
       "    best = 0\n"
       "    for i in range(1, len(nums)):\n"
       "        if nums[i] > nums[best]:\n"
       "            best = i\n"
       "    return best",
       tests=[("max_index([3, 9, 2, 9, 4])", 1), ("max_index([7])", 0), ("max_index([])", -1),
              ("max_index([-5, -2, -9])", 1), ("max_index([1, 2, 3, 4, 10])", 4), ("max_index([10, 1, 2])", 0),
              ("max_index([4, 4, 4, 4])", 0), ("max_index([2.5, -1, 2.5, 0])", 0)],
       hints=["Keep the index of the best value seen so far, not the value itself.",
              "Start from index 0 rather than from a value such as 0: the list may hold only negative numbers.",
              "Use a strict `>` so that a later equal value does not replace the first one."],
       explanation="Invariant: after examining indices 0..i, `best` is the first index of the largest value among "
                   "them. A strict comparison keeps the first of equal values. The loop makes n - 1 comparisons.")
    ,
    ch("dsa.intro.count_pair_sums", "foundations.complexity.algorithms_intro", "Count pairs with a given sum",
       "beginner",
       "Return how many pairs of **positions** `i < j` satisfy `nums[i] + nums[j] == target`. Each pair of positions "
       "counts once, an element is never paired with itself, and equal values at different positions are different "
       "pairs. For example `count_pair_sums([2, 2, 2], 4)` is 3.",
       "def count_pair_sums(nums, target):\n    pass",
       "def count_pair_sums(nums, target):\n"
       "    count = 0\n"
       "    for i in range(len(nums)):\n"
       "        for j in range(i + 1, len(nums)):\n"
       "            if nums[i] + nums[j] == target:\n"
       "                count += 1\n"
       "    return count",
       tests=[("count_pair_sums([1, 2, 3, 4], 5)", 2), ("count_pair_sums([], 3)", 0),
              ("count_pair_sums([6], 6)", 0), ("count_pair_sums([3], 6)", 0), ("count_pair_sums([3, 3], 6)", 1),
              ("count_pair_sums([2, 2, 2, 2], 4)", 6), ("count_pair_sums([1, 5, 7, -1, 5], 6)", 3),
              ("count_pair_sums([0, 0, 0], 1)", 0), ("count_pair_sums([-3, 3, 0, 0], 0)", 2)],
       hints=["Two nested loops visit every pair of positions. Which range must the inner loop use so that each "
              "pair is visited exactly once?",
              "`range(i + 1, len(nums))` skips j == i (pairing an element with itself) and j < i (a pair seen "
              "already)."],
       explanation="The inner loop starts at i + 1, so it visits each unordered pair of positions once: "
                   "n(n - 1)/2 checks in total. Counting j == i would pair 3 with itself for target 6; letting j run "
                   "over every index would count each pair twice. A dictionary of counts solves it in one pass; the "
                   "hashing lessons show how."),
]

CHALLENGE_BY_ID = {c["id"]: c for c in CHALLENGES}


def build_harness(ch: dict) -> str:
    """Python source appended after the learner's code to check function-based tests."""
    lines = ["import json as _academy_json, math as _academy_math", ch.get("setup", ""),
             "def _academy_cmp(got, exp, approx):",
             "    if approx:",
             "        if isinstance(exp, (list, tuple)):",
             "            return len(got) == len(exp) and all(_academy_math.isclose(a, b, rel_tol=1e-6, abs_tol=1e-9) "
             "for a, b in zip(got, exp))",
             "        return _academy_math.isclose(got, exp, rel_tol=1e-6, abs_tol=1e-9)",
             "    return got == exp",
             "_academy_tests = " + repr([(t[0], repr(t[1]), len(t) > 2 and t[2] == "approx") for t in ch["tests"]])]
    lines += [
        "for _expr, _exp_src, _approx in _academy_tests:",
        "    _exp = eval(_exp_src)",
        "    try:",
        "        _got = eval(_expr)",
        "        _ok = bool(_academy_cmp(_got, _exp, _approx))",
        "        _shown = repr(_got)[:300]",
        "    except Exception as _e:",
        "        _ok, _shown = False, f'{type(_e).__name__}: {_e}'[:300]",
        f"    print({RESULT_MARKER!r} + _academy_json.dumps({{'test': _expr, 'passed': _ok, 'got': _shown, "
        "'expected': _exp_src}))",
    ]
    return "\n".join(lines) + "\n"

