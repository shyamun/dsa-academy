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
       hints=(), explanation="", setup="", wrong=()):
    """`wrong` lists typical wrong answers as `(label, code)`, or `(label, code, "timeout")` when only the time
    limit rejects it. They are never shown to the learner; `test_wrong_answers_are_rejected` runs each one."""
    return {"id": id, "topic": topic, "title": title, "difficulty": difficulty, "prompt": prompt,
            "starter": starter.strip("\n") + "\n", "solution": solution.strip("\n") + "\n", "tests": tests or [],
            "expected_output": expected_output, "stdin": stdin, "hints": list(hints), "explanation": explanation,
            "setup": setup, "language": "python",
            "wrong": [{"label": w[0], "code": w[1].strip("\n") + "\n", "timeout": len(w) > 2 and w[2] == "timeout"}
                      for w in wrong]}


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
                   "them. A strict comparison keeps the first of equal values. The loop makes n - 1 comparisons.",
       wrong=[("uses >=, so it returns the last of equal maxima",
               "def max_index(nums):\n"
               "    if not nums:\n"
               "        return -1\n"
               "    best = 0\n"
               "    for i in range(1, len(nums)):\n"
               "        if nums[i] >= nums[best]:\n"
               "            best = i\n"
               "    return best"),
              ("starts the best value at 0, so an all-negative list goes wrong",
               "def max_index(nums):\n"
               "    best, best_value = -1, 0\n"
               "    for i, x in enumerate(nums):\n"
               "        if x > best_value:\n"
               "            best, best_value = i, x\n"
               "    return best"),
              ("returns 0 for an empty list",
               "def max_index(nums):\n"
               "    best = 0\n"
               "    for i in range(1, len(nums)):\n"
               "        if nums[i] > nums[best]:\n"
               "            best = i\n"
               "    return best")])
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
                   "hashing lessons show how.",
       wrong=[("lets j start at i, so an element pairs with itself",
               "def count_pair_sums(nums, target):\n"
               "    count = 0\n"
               "    for i in range(len(nums)):\n"
               "        for j in range(i, len(nums)):\n"
               "            if nums[i] + nums[j] == target:\n"
               "                count += 1\n"
               "    return count"),
              ("counts pairs of distinct values, not positions",
               "def count_pair_sums(nums, target):\n"
               "    values = set(nums)\n"
               "    return sum(1 for x in values for y in values if x < y and x + y == target)"),
              ("counts each pair twice (i, j) and (j, i)",
               "def count_pair_sums(nums, target):\n"
               "    count = 0\n"
               "    for i in range(len(nums)):\n"
               "        for j in range(len(nums)):\n"
               "            if i != j and nums[i] + nums[j] == target:\n"
               "                count += 1\n"
               "    return count")]),
    # ---- foundations.complexity.asymptotic_notation ----
    ch("dsa.bigo.smallest_n0", "foundations.complexity.asymptotic_notation", "Find the Big-O threshold n0",
       "intermediate",
       "`f` and `g` are functions of a positive integer `n`, and `c` is a positive number. Return the smallest "
       "`n0` in `1..limit` such that `f(n) <= c * g(n)` holds for **every** `n` from `n0` up to and including "
       "`limit`. Return `-1` if the inequality fails at `n = limit` itself.\n\n"
       "Careful: an inequality can hold for a small `n`, fail for a while, and then hold again.",
       "def smallest_n0(f, g, c, limit):\n    pass",
       "def smallest_n0(f, g, c, limit):\n"
       "    n0 = -1\n"
       "    for n in range(limit, 0, -1):\n"
       "        if f(n) <= c * g(n):\n"
       "            n0 = n\n"
       "        else:\n"
       "            break\n"
       "    return n0",
       tests=[("smallest_n0(lambda n: 3*n*n + 5*n + 2, lambda n: n*n, 4, 1000)", 6),
              ("smallest_n0(lambda n: 3*n*n + 5*n + 2, lambda n: n*n, 10, 1000)", 1),
              ("smallest_n0(lambda n: 3*n*n + 5*n + 2, lambda n: n*n, 3, 1000)", -1),
              ("smallest_n0(lambda n: n*n, lambda n: n*n - 4*n + 5, 2, 100)", 7),
              ("smallest_n0(lambda n: 100*n, lambda n: n*n, 1, 500)", 100),
              ("smallest_n0(lambda n: n*n, lambda n: n, 50, 50)", 1),
              ("smallest_n0(lambda n: n*n, lambda n: n, 50, 51)", -1),
              ("smallest_n0(lambda n: 7, lambda n: 1, 7, 20)", 1),
              ("smallest_n0(lambda n: n, lambda n: 1, 1, 1)", 1),
              ("smallest_n0(lambda n: 100*n, lambda n: n*n, 1, 100)", 100)],
       hints=["Scanning upwards and returning the first n that works is wrong: try f(n) = n*n, "
              "g(n) = n*n - 4*n + 5, c = 2, which holds at n = 1, fails at n = 2..6 and holds from 7 on.",
              "Start at `limit` and walk down while the inequality holds. The last n where it held is n0.",
              "The inequality is `<=`, not `<`: equality counts."],
       explanation="Walking down from `limit` finds the longest run of valid n that ends at `limit`; the first "
                   "failure ends the run. It makes at most `limit` checks. Remember that a check up to a finite "
                   "limit is only evidence for a Big-O claim: the proof is algebra, such as "
                   "3n^2 + 5n + 2 <= 4n^2 once n^2 - 5n - 2 >= 0, that is n >= 6.",
       wrong=[("scans upwards and returns the first n where the inequality holds",
               "def smallest_n0(f, g, c, limit):\n"
               "    for n in range(1, limit + 1):\n"
               "        if f(n) <= c * g(n):\n"
               "            return n\n"
               "    return -1"),
              ("returns the last failing n instead of the first n after it",
               "def smallest_n0(f, g, c, limit):\n"
               "    n0 = -1\n"
               "    for n in range(limit, 0, -1):\n"
               "        if f(n) <= c * g(n):\n"
               "            n0 = n\n"
               "        else:\n"
               "            return n\n"
               "    return n0")]),
    ch("dsa.bigo.crossover", "foundations.complexity.asymptotic_notation", "When does the quadratic lose?",
       "beginner",
       "Algorithm A makes `a * n` steps on an input of size `n`; algorithm B makes `b * n * n` steps. `a` and `b` are "
       "positive integers. Return the smallest integer `n >= 1` for which B makes **strictly more** steps than A. "
       "Use integer arithmetic; a loop is allowed but a formula is better.",
       "def crossover(a, b):\n    pass",
       "def crossover(a, b):\n"
       "    # b*n*n > a*n  <=>  b*n > a  <=>  n > a / b  (n >= 1)\n"
       "    return a // b + 1",
       tests=[("crossover(100, 1)", 101), ("crossover(100, 3)", 34), ("crossover(6, 2)", 4), ("crossover(5, 10)", 1),
              ("crossover(1, 1)", 2), ("crossover(1000, 7)", 143), ("crossover(12, 4)", 4), ("crossover(2, 3)", 1)],
       hints=["Divide both sides of b*n*n > a*n by n (which is positive).",
              "You need the smallest integer strictly greater than a / b. What happens when b divides a exactly?"],
       explanation="b n^2 > a n is the same as n > a / b. The smallest integer strictly greater than a / b is "
                   "a // b + 1, whether or not b divides a. Using ceil(a / b) fails when b divides a, because at "
                   "n = a / b the two costs are equal, not strictly ordered. However large a is, the quadratic "
                   "eventually costs more: that is what n^2 not being O(n) means.",
       wrong=[("returns a // b, missing the strict inequality",
               "def crossover(a, b):\n"
               "    return max(1, a // b)"),
              ("rounds a / b up, which is wrong when b divides a",
               "import math\n"
               "def crossover(a, b):\n"
               "    return max(1, math.ceil(a / b))"),
              ("looks for b*n*n >= a*n instead of >",
               "def crossover(a, b):\n"
               "    n = 1\n"
               "    while b * n * n < a * n:\n"
               "        n += 1\n"
               "    return n")]),
    # ---- foundations.complexity.time_complexity ----
    ch("dsa.time.halving_steps", "foundations.complexity.time_complexity", "Count the halving steps", "beginner",
       "Return how many times the body of this loop runs for a non-negative integer `n`:\n\n"
       "```python-norun\nwhile n > 0:\n    n //= 2\n```\n\n"
       "Get the exact count for every `n`, including 0 and very large values such as `10**18`.",
       "def halving_steps(n):\n    pass",
       "def halving_steps(n):\n"
       "    steps = 0\n"
       "    while n > 0:\n"
       "        n //= 2\n"
       "        steps += 1\n"
       "    return steps",
       tests=[("halving_steps(0)", 0), ("halving_steps(1)", 1), ("halving_steps(2)", 2), ("halving_steps(7)", 3),
              ("halving_steps(8)", 4), ("halving_steps(1023)", 10), ("halving_steps(1024)", 11),
              ("halving_steps(10**6)", 20), ("halving_steps(2**53 - 1)", 53), ("halving_steps(10**18)", 60)],
       hints=["Trace n = 8 by hand: 8, 4, 2, 1, 0. How many halvings was that?",
              "The answer is floor(log2 n) + 1 for n >= 1, but computing it with floating-point `math.log2` can be "
              "wrong for large n. Simulate the loop, or use `n.bit_length()`."],
       explanation="Each iteration removes the lowest binary digit of n, so the loop runs once per binary digit: "
                   "floor(log2 n) + 1 times for n >= 1, which is exactly `n.bit_length()`. It is Θ(log n): 10**18 "
                   "needs only 60 steps. `int(math.log2(2**53 - 1)) + 1` gives 54, because the float log2 of that "
                   "number rounds up to exactly 53.0.",
       wrong=[("uses floor(log2(n)) + 1 with floats, wrong near powers of two",
               "import math\n"
               "def halving_steps(n):\n"
               "    return 0 if n == 0 else math.floor(math.log2(n)) + 1"),
              ("returns bit_length - 1, one short",
               "def halving_steps(n):\n"
               "    return max(0, n.bit_length() - 1)")]),
    ch("dsa.time.doubling_work", "foundations.complexity.time_complexity", "Total work of a doubling loop",
       "intermediate",
       "This code runs `work()` many times:\n\n"
       "```python-norun\ni = 1\nwhile i < n:\n    for j in range(i):\n        work()\n    i *= 2\n```\n\n"
       "Return the exact number of calls to `work()` for a non-negative integer `n`, **without** running the inner "
       "loop: the tests include `n = 10**12`, so your function must not do anything n times.",
       "def doubling_work(n):\n    pass",
       "def doubling_work(n):\n"
       "    total = 0\n"
       "    i = 1\n"
       "    while i < n:\n"
       "        total += i          # the inner loop would run i times\n"
       "        i *= 2\n"
       "    return total",
       tests=[("doubling_work(0)", 0), ("doubling_work(1)", 0), ("doubling_work(2)", 1), ("doubling_work(3)", 3),
              ("doubling_work(8)", 7), ("doubling_work(9)", 15), ("doubling_work(1000)", 1023),
              ("doubling_work(1024)", 1023), ("doubling_work(1025)", 2047),
              ("doubling_work(10**12)", 1099511627775)],
       hints=["For n = 9 the outer loop runs with i = 1, 2, 4, 8. Add up the inner loop's lengths.",
              "Keep the outer loop (it runs only about log2 n times) and replace the inner loop by `total += i`.",
              "Check the boundary: the outer loop needs i < n, so for n = 8 the value i = 8 is not used."],
       explanation="The inner loop runs 1 + 2 + 4 + ... + 2^(k-1) = 2^k - 1 times, where 2^k is the first power of "
                   "two that is at least n. Because 2^(k-1) < n, the total is less than 2n: the code is Θ(n) even "
                   "though it has two nested loops. The function itself takes Θ(log n) steps.",
       wrong=[("runs the inner loop, so n = 10**12 never finishes",
               "def doubling_work(n):\n"
               "    total = 0\n"
               "    i = 1\n"
               "    while i < n:\n"
               "        for _ in range(i):\n"
               "            total += 1\n"
               "        i *= 2\n"
               "    return total", "timeout"),
              ("loops while i <= n, one doubling too many",
               "def doubling_work(n):\n"
               "    total, i = 0, 1\n"
               "    while i <= n:\n"
               "        total += i\n"
               "        i *= 2\n"
               "    return total"),
              ("returns n - 1, true only when n is a power of two",
               "def doubling_work(n):\n"
               "    return max(0, n - 1)")]),
    ch("dsa.time.equal_pairs", "foundations.complexity.time_complexity", "Equal pairs in linear time",
       "intermediate",
       "Return the number of index pairs `i < j` with `nums[i] == nums[j]`. The values are hashable. The tests include "
       "lists of 200,000 values, so an algorithm that compares every pair (about 2 * 10^10 comparisons) will run "
       "out of time: find an O(n) method.",
       "def equal_pairs(nums):\n    pass",
       "def equal_pairs(nums):\n"
       "    counts = {}\n"
       "    pairs = 0\n"
       "    for x in nums:\n"
       "        seen = counts.get(x, 0)\n"
       "        pairs += seen          # x pairs with every earlier copy of itself\n"
       "        counts[x] = seen + 1\n"
       "    return pairs",
       tests=[("equal_pairs([1, 2, 1, 1])", 3), ("equal_pairs([])", 0), ("equal_pairs([5])", 0),
              ("equal_pairs([3, 3])", 1), ("equal_pairs([1, 2, 3, 4])", 0), ("equal_pairs([7, 7, 7, 7, 7])", 10),
              ('equal_pairs(["a", "b", "a", "b", "a"])', 4),
              ("equal_pairs([i % 7 for i in range(200000)])", 2857042858),
              ("equal_pairs(list(range(200000)) + [5])", 1)],
       hints=["When you reach a value, how many pairs does it complete? One for every earlier copy of the same value.",
              "Keep a dictionary from value to how many times you have seen it so far.",
              "Alternatively, count every value first: a value that occurs k times forms k(k - 1)/2 pairs."],
       explanation="Each dictionary lookup and update costs O(1) on average, so one pass costs O(n), against "
                   "n(n - 1)/2 comparisons for the pairwise method. A value seen k times contributes "
                   "0 + 1 + ... + (k - 1) = k(k - 1)/2 pairs, the same triangle sum as the nested loop with j > i.",
       wrong=[("compares every pair, about 2 * 10^10 comparisons",
               "def equal_pairs(nums):\n"
               "    count = 0\n"
               "    for i in range(len(nums)):\n"
               "        for j in range(i + 1, len(nums)):\n"
               "            if nums[i] == nums[j]:\n"
               "                count += 1\n"
               "    return count", "timeout"),
              ("adds c * c for each value, counting each element with itself",
               "from collections import Counter\n"
               "def equal_pairs(nums):\n"
               "    return sum(c * c for c in Counter(nums).values())"),
              ("adds c * (c + 1) // 2, off by one per value",
               "from collections import Counter\n"
               "def equal_pairs(nums):\n"
               "    return sum(c * (c + 1) // 2 for c in Counter(nums).values())")]),
    # ---- foundations.complexity.space_complexity ----
    ch("dsa.space.rotate_in_place", "foundations.complexity.space_complexity", "Rotate a list in place",
       "intermediate",
       "Rotate the list `nums` to the right by `k` steps **in place**: change `nums` itself and return nothing. "
       "For example `[1, 2, 3, 4, 5, 6, 7]` with `k = 3` becomes `[5, 6, 7, 1, 2, 3, 4]`. `k` may be larger than "
       "the length, and the list may be empty.\n\n"
       "Use O(1) extra space: one test rotates 200,000 numbers and checks that your function's peak extra memory "
       "is far below the size of a copy of the list.",
       "def rotate(nums, k):\n    pass",
       "def rotate(nums, k):\n"
       "    n = len(nums)\n"
       "    if n == 0:\n"
       "        return\n"
       "    k %= n\n"
       "\n"
       "    def reverse(lo, hi):\n"
       "        while lo < hi:\n"
       "            nums[lo], nums[hi] = nums[hi], nums[lo]\n"
       "            lo += 1\n"
       "            hi -= 1\n"
       "\n"
       "    reverse(0, n - 1)       # 7 6 5 4 3 2 1\n"
       "    reverse(0, k - 1)       # 5 6 7 | 4 3 2 1\n"
       "    reverse(k, n - 1)       # 5 6 7 | 1 2 3 4",
       tests=[("rotated([1, 2, 3, 4, 5, 6, 7], 3)", [5, 6, 7, 1, 2, 3, 4]),
              ("rotated([1, 2, 3, 4, 5, 6, 7], 0)", [1, 2, 3, 4, 5, 6, 7]),
              ("rotated([1, 2, 3, 4, 5, 6, 7], 7)", [1, 2, 3, 4, 5, 6, 7]),
              ("rotated([1, 2, 3, 4, 5, 6, 7], 10)", [5, 6, 7, 1, 2, 3, 4]),
              ("rotated([1, 2], 1)", [2, 1]), ("rotated([9], 5)", [9]), ("rotated([], 3)", []),
              ('rotated(["a", "b", "c", "d"], 1)', ["d", "a", "b", "c"]),
              ("rotated(list(range(200000)), 77) == list(range(199923, 200000)) + list(range(199923))", True),
              ("extra_memory_is_small(200000, 77)", True)],
       setup="import tracemalloc as _tm\n"
             "def rotated(nums, k):\n"
             "    rotate(nums, k)\n"
             "    return nums\n"
             "def extra_memory_is_small(n, k):\n"
             "    nums = list(range(n))\n"
             "    _tm.start()\n"
             "    rotate(nums, k)\n"
             "    peak = _tm.get_traced_memory()[1]\n"
             "    _tm.stop()\n"
             "    return peak < n  # a copy of the list needs about 8 bytes per item",
       hints=["`nums = nums[-k:] + nums[:-k]` builds a new list and only rebinds the local name: the caller's list "
              "does not change.",
              "Reduce k first with `k %= len(nums)`, and handle the empty list.",
              "Reverse the whole list, then reverse the first k items, then reverse the rest. Each reversal swaps "
              "from both ends with two indices."],
       explanation="Each reversal swaps pairs from the two ends, so the whole rotation makes about n swaps: Θ(n) "
                   "time and Θ(1) auxiliary space. A slice-based answer such as `nums[:] = nums[-k:] + nums[:-k]` "
                   "is correct but builds two slices and their concatenation, Θ(n) extra memory, which the last "
                   "test detects.",
       wrong=[("builds a new list with slices, O(n) extra memory",
               "def rotate(nums, k):\n"
               "    if nums:\n"
               "        k %= len(nums)\n"
               "        nums[:] = nums[-k:] + nums[:-k]"),
              ("forgets k %= n",
               "def rotate(nums, k):\n"
               "    n = len(nums)\n"
               "    k = k  # forgot modulo\n"
               "    def rev(lo, hi):\n"
               "        while lo < hi:\n"
               "            nums[lo], nums[hi] = nums[hi], nums[lo]; lo += 1; hi -= 1\n"
               "    rev(0, n - 1); rev(0, k - 1); rev(k, n - 1)"),
              ("rebinds the local name, so the caller's list is unchanged",
               "def rotate(nums, k):\n"
               "    if nums:\n"
               "        k %= len(nums)\n"
               "        nums = nums[-k:] + nums[:-k]")]),
    ch("dsa.space.max_depth_iterative", "foundations.complexity.space_complexity", "Tree depth without recursion",
       "intermediate",
       "A binary tree is either `None` or a tuple `(left, value, right)`. Return the number of nodes on the longest "
       "path from the root down to a leaf (0 for an empty tree).\n\n"
       "The tests include a tree that is a chain of 100,000 nodes. A recursive solution needs 100,000 stack frames "
       "and raises `RecursionError` in CPython, so use an explicit stack or queue.",
       "def max_depth(root):\n    pass",
       "def max_depth(root):\n"
       "    best = 0\n"
       "    stack = [(root, 1)] if root is not None else []\n"
       "    while stack:\n"
       "        node, depth = stack.pop()\n"
       "        best = max(best, depth)\n"
       "        left, _, right = node\n"
       "        if left is not None:\n"
       "            stack.append((left, depth + 1))\n"
       "        if right is not None:\n"
       "            stack.append((right, depth + 1))\n"
       "    return best",
       tests=[("max_depth(None)", 0), ("max_depth((None, 1, None))", 1),
              ("max_depth(((None, 2, None), 1, None))", 2),
              ("max_depth(((None, 2, None), 1, ((None, 4, None), 3, None)))", 3),
              ("max_depth(balanced(1, 1023))", 10), ("max_depth(balanced(1, 1024))", 11),
              ("max_depth(chain(1000, 'left'))", 1000), ("max_depth(chain(100000, 'left'))", 100000),
              ("max_depth(chain(100000, 'right'))", 100000)],
       setup="def balanced(lo, hi):\n"
             "    if lo > hi:\n"
             "        return None\n"
             "    mid = (lo + hi) // 2\n"
             "    return (balanced(lo, mid - 1), mid, balanced(mid + 1, hi))\n"
             "def chain(n, side):\n"
             "    node = None\n"
             "    for v in range(n):\n"
             "        node = (node, v, None) if side == 'left' else (None, v, node)\n"
             "    return node",
       hints=["Push `(node, depth)` pairs on a list used as a stack. When you pop a node, its children get depth + 1.",
              "Keep the largest depth you have popped so far.",
              "A queue (`collections.deque`) processed level by level also works: count the levels."],
       explanation="Every node is pushed and popped once, so the time is Θ(n). The stack holds at most about one "
                   "pending sibling per level, which is O(h) for height h: about log2 n entries for a balanced tree "
                   "and a handful for a chain, because a chain has no siblings. The recursive version also uses "
                   "Θ(h) space, but on the call stack, which CPython limits to about 1000 frames.",
       wrong=[("counts edges instead of nodes (off by one)",
               "def max_depth(root):\n"
               "    best = 0\n"
               "    stack = [(root, 0)] if root is not None else []\n"
               "    while stack:\n"
               "        node, depth = stack.pop()\n"
               "        best = max(best, depth)\n"
               "        if node[0] is not None: stack.append((node[0], depth + 1))\n"
               "        if node[2] is not None: stack.append((node[2], depth + 1))\n"
               "    return best"),
              ("recursive, fails on a very deep tree",
               "def max_depth(root):\n"
               "    if root is None:\n"
               "        return 0\n"
               "    return 1 + max(max_depth(root[0]), max_depth(root[2]))")]),
    ch("dsa.space.min_path_two_rows", "foundations.complexity.space_complexity", "Cheapest path with one row",
       "intermediate",
       "`grid` is a list of rows of non-negative integers. Start at the top-left cell and move only right or down to "
       "the bottom-right cell. Return the smallest possible sum of the cells on the path, including both ends.\n\n"
       "Use O(number of columns) extra memory: do not build a second grid. One test uses a 600 x 600 grid.",
       "def min_path_sum(grid):\n    pass",
       "def min_path_sum(grid):\n"
       "    cols = len(grid[0])\n"
       "    best = [0] * cols\n"
       "    for r, row in enumerate(grid):\n"
       "        for c in range(cols):\n"
       "            if r == 0 and c == 0:\n"
       "                best[c] = row[0]\n"
       "            elif r == 0:\n"
       "                best[c] = best[c - 1] + row[c]       # only from the left\n"
       "            elif c == 0:\n"
       "                best[c] = best[c] + row[c]           # only from above\n"
       "            else:\n"
       "                best[c] = min(best[c], best[c - 1]) + row[c]\n"
       "    return best[-1]",
       tests=[("min_path_sum([[1, 3, 1], [1, 5, 1], [4, 2, 1]])", 7), ("min_path_sum([[5]])", 5),
              ("min_path_sum([[1, 2, 3]])", 6), ("min_path_sum([[1], [2], [3]])", 6),
              ("min_path_sum([[1, 2], [1, 1]])", 3), ("min_path_sum([[0, 0, 0], [0, 0, 0]])", 0),
              ("min_path_sum([[1, 9, 9], [1, 9, 9], [1, 1, 1]])", 5),
              ("min_path_sum([[(r * 7 + c * 13) % 10 for c in range(600)] for r in range(600)])", 1797),
              ("grid_without_copies(600)", 1797)],
       setup="import tracemalloc as _tm\n"
             "def grid_without_copies(n):\n"
             "    grid = [[(r * 7 + c * 13) % 10 for c in range(n)] for r in range(n)]\n"
             "    _tm.start()\n"
             "    answer = min_path_sum(grid)\n"
             "    peak = _tm.get_traced_memory()[1]\n"
             "    _tm.stop()\n"
             "    return answer if peak < 40 * n * n // 10 else 'used memory for a second grid'",
       hints=["The best cost to reach cell (r, c) is grid[r][c] plus the smaller of the best costs to reach the cell "
              "above and the cell to the left.",
              "Row r needs only row r - 1. Keep one list `best` of length cols: before you update `best[c]` it holds "
              "the value from the row above, and `best[c - 1]` already holds this row's value.",
              "The first row can only be reached from the left, and the first column only from above."],
       explanation="A full table needs rows × cols cells. Updating one row of length cols from left to right works "
                   "because `best[c]` still holds the cell above when you read it, and `best[c - 1]` was just "
                   "updated to the cell on the left. Time stays Θ(rows × cols); auxiliary space drops to Θ(cols). "
                   "Do not overwrite `grid` itself to save memory unless the caller allows it: that changes the "
                   "input.",
       wrong=[("keeps the full table instead of two rows",
               "def min_path_sum(grid):\n"
               "    R, C = len(grid), len(grid[0])\n"
               "    t = [[0] * C for _ in range(R)]\n"
               "    for r in range(R):\n"
               "        for c in range(C):\n"
               "            if r == 0 and c == 0: t[r][c] = grid[0][0]\n"
               "            elif r == 0: t[r][c] = t[r][c-1] + grid[r][c]\n"
               "            elif c == 0: t[r][c] = t[r-1][c] + grid[r][c]\n"
               "            else: t[r][c] = min(t[r-1][c], t[r][c-1]) + grid[r][c]\n"
               "    return t[-1][-1]"),
              ("greedy: always steps to the smaller neighbour",
               "def min_path_sum(grid):\n"
               "    r = c = 0; total = grid[0][0]\n"
               "    R, C = len(grid), len(grid[0])\n"
               "    while (r, c) != (R - 1, C - 1):\n"
               "        if r == R - 1: c += 1\n"
               "        elif c == C - 1: r += 1\n"
               "        elif grid[r + 1][c] < grid[r][c + 1]: r += 1\n"
               "        else: c += 1\n"
               "        total += grid[r][c]\n"
               "    return total"),
              ("treats the cells above the first row as 0",
               "def min_path_sum(grid):\n"
               "    C = len(grid[0]); best = [0] * C\n"
               "    for r, row in enumerate(grid):\n"
               "        for c in range(C):\n"
               "            if c == 0: best[c] = best[c] + row[c]\n"
               "            else: best[c] = min(best[c], best[c - 1]) + row[c]\n"
               "    return best[-1]")]),
    # ---- foundations.complexity.amortized_analysis ----
    ch("dsa.amort.resize_copies", "foundations.complexity.amortized_analysis", "Copies made by a growing array",
       "beginner",
       "A dynamic array starts with capacity `start`. Appending to a full array (size == capacity) allocates "
       "`capacity * factor` slots and copies every existing element before writing the new one. Return the total "
       "number of elements copied during `n` appends to an empty array.\n\n"
       "`start` and `factor` are positive integers with `factor >= 2`. The tests include `n = 10**15`, so do not "
       "simulate the appends one by one.",
       "def resize_copies(n, start=1, factor=2):\n    pass",
       "def resize_copies(n, start=1, factor=2):\n"
       "    total = 0\n"
       "    capacity = start\n"
       "    while capacity < n:          # a resize happens when appending item capacity + 1\n"
       "        total += capacity        # every element is copied\n"
       "        capacity *= factor\n"
       "    return total",
       tests=[("resize_copies(0)", 0), ("resize_copies(1)", 0), ("resize_copies(2)", 1), ("resize_copies(17)", 31),
              ("resize_copies(16)", 15), ("resize_copies(1000)", 1023), ("resize_copies(10000)", 16383),
              ("resize_copies(100, start=8)", 120), ("resize_copies(100, factor=3)", 121),
              ("resize_copies(10, start=10)", 0), ("resize_copies(11, start=10)", 10),
              ("resize_copies(10**15)", 1125899906842623)],
       hints=["With start 1 and factor 2, the resizes copy 1, 2, 4, 8, ... elements. Which of those happen for n "
              "appends?",
              "A resize from capacity c happens only if there is an append number c + 1, that is, if c < n.",
              "Loop over the capacities, not over the appends: there are only about log n of them."],
       explanation="The copies are start + start·f + start·f^2 + ... over every capacity below n: a geometric sum "
                   "that is less than n · f / (f - 1), so at most 2n for doubling. That is why each append costs O(1) "
                   "amortised. The function itself runs in Θ(log n) steps.",
       wrong=[("copies when capacity equals n, one resize too many",
               "def resize_copies(n, start=1, factor=2):\n"
               "    total, c = 0, start\n"
               "    while c <= n:\n"
               "        total += c; c *= factor\n"
               "    return total"),
              ("simulates every append, O(n) instead of O(log n)",
               "def resize_copies(n, start=1, factor=2):\n"
               "    cap, size, total = start, 0, 0\n"
               "    for _ in range(n):\n"
               "        if size == cap:\n"
               "            total += size; cap *= factor\n"
               "        size += 1\n"
               "    return total", "timeout")]),
    ch("dsa.amort.counter_flips", "foundations.complexity.amortized_analysis", "Total flips of a binary counter",
       "intermediate",
       "A binary counter starts at 0 and is incremented `n` times. Each increment flips every trailing 1 to 0 and "
       "then one 0 to 1 (for example 0111 -> 1000 flips 4 bits). Return the total number of bit flips over all `n` "
       "increments. The tests include `n = 10**18`.",
       "def counter_flips(n):\n    pass",
       "def counter_flips(n):\n"
       "    # Bit j changes once every 2**j increments: floor(n / 2**j) times in total.\n"
       "    total = 0\n"
       "    while n > 0:\n"
       "        total += n\n"
       "        n //= 2\n"
       "    return total",
       tests=[("counter_flips(0)", 0), ("counter_flips(1)", 1), ("counter_flips(2)", 3), ("counter_flips(3)", 4),
              ("counter_flips(4)", 7), ("counter_flips(16)", 31), ("counter_flips(1000)", 1994),
              ("counter_flips(1024)", 2047), ("counter_flips(10**18)", 1999999999999999976),
              ("counter_flips(2**60 - 1)", 2**61 - 62)],
       hints=["Simulate small cases first: 1 increment flips 1 bit, 2 increments flip 1 + 2 = 3, 4 flip 7.",
              "How often does the lowest bit change? Every increment. The next bit? Every second increment.",
              "Sum floor(n / 2**j) over j, or use the closed form 2n minus the number of 1 bits in n."],
       explanation="The lowest bit flips n times, the next floor(n/2) times, and so on, so the total is "
                   "n + n/2 + n/4 + ... < 2n. Exactly, it is 2n - popcount(n), where popcount counts the 1 bits. One "
                   "increment can flip about log2 n bits, but the amortised cost per increment is under 2.",
       wrong=[("uses float division n / 2**j, which loses precision for large n",
               "import math\n"
               "def counter_flips(n):\n"
               "    return sum(int(n / 2**j) for j in range(0, 64))"),
              ("simulates every increment, O(n log n) work instead of a formula",
               "def counter_flips(n):\n"
               "    bits, total = [], 0\n"
               "    for _ in range(n):\n"
               "        i = 0\n"
               "        while i < len(bits) and bits[i]:\n"
               "            bits[i] = 0; i += 1; total += 1\n"
               "        if i == len(bits): bits.append(1)\n"
               "        else: bits[i] = 1\n"
               "        total += 1\n"
               "    return total", "timeout")]),
    ch("dsa.amort.two_stack_queue", "foundations.complexity.amortized_analysis", "Queue from two stacks",
       "intermediate",
       "Implement a first-in, first-out queue class `MyQueue` using only Python lists as stacks (`append` and "
       "`pop()` from the end, `len`, and reading the last item). It needs `push(x)`, `pop()` (remove and return the "
       "oldest item), `peek()` (return it without removing) and `empty()`. `pop` and `peek` are only called on a "
       "non-empty queue.\n\n"
       "Every operation must be O(1) amortised: one test runs 300,000 operations.",
       "class MyQueue:\n"
       "    def __init__(self):\n"
       "        pass\n"
       "\n"
       "    def push(self, x):\n"
       "        pass\n"
       "\n"
       "    def pop(self):\n"
       "        pass\n"
       "\n"
       "    def peek(self):\n"
       "        pass\n"
       "\n"
       "    def empty(self):\n"
       "        pass",
       "class MyQueue:\n"
       "    def __init__(self):\n"
       "        self.inbox = []      # newest item on top\n"
       "        self.outbox = []     # oldest item on top\n"
       "\n"
       "    def push(self, x):\n"
       "        self.inbox.append(x)\n"
       "\n"
       "    def _refill(self):\n"
       "        if not self.outbox:  # move only when outbox is empty, so each item moves once\n"
       "            while self.inbox:\n"
       "                self.outbox.append(self.inbox.pop())\n"
       "\n"
       "    def pop(self):\n"
       "        self._refill()\n"
       "        return self.outbox.pop()\n"
       "\n"
       "    def peek(self):\n"
       "        self._refill()\n"
       "        return self.outbox[-1]\n"
       "\n"
       "    def empty(self):\n"
       "        return not self.inbox and not self.outbox",
       tests=[("run([('push', 1), ('push', 2), ('peek',), ('pop',), ('empty',)])", [None, None, 1, 1, False]),
              ("run([('empty',)])", [True]),
              ("run([('push', 1), ('pop',), ('empty',)])", [None, 1, True]),
              ("run([('push', 1), ('push', 2), ('pop',), ('push', 3), ('pop',), ('pop',), ('empty',)])",
               [None, None, 1, None, 2, 3, True]),
              ("run([('push', 'a'), ('push', 'b'), ('push', 'c'), ('pop',), ('push', 'd'), ('peek',), ('pop',), "
               "('pop',), ('pop',)])", [None, None, None, 'a', None, 'b', 'b', 'c', 'd']),
              ("big_mixed(300000)", 29999800000)],
       setup="def run(ops):\n"
             "    q = MyQueue()\n"
             "    return [getattr(q, op[0])(*op[1:]) for op in ops]\n"
             "def big_mixed(n):\n"
             "    q, total = MyQueue(), 0\n"
             "    for i in range(n):\n"
             "        if i % 3 == 2:\n"
             "            total += q.peek()\n"
             "            q.pop()\n"
             "        else:\n"
             "            q.push(i)\n"
             "    while not q.empty():\n"
             "        total += q.pop()\n"
             "    return total",
       hints=["Push onto one list. To get the oldest item you need the other end of that list, which a stack cannot "
              "reach cheaply.",
              "Moving every item from one stack to another reverses their order, so the oldest item ends up on top.",
              "Only move items when the second stack is empty. If you move them back after every pop, each pop costs "
              "O(n)."],
       explanation="Each item is pushed onto inbox once, moved to outbox at most once and popped once, so n "
                   "operations cost O(n) in total: O(1) amortised each, although one pop can move many items. "
                   "Moving items back to inbox after each pop, or using `list.pop(0)`, makes the 300,000-operation "
                   "test quadratic.",
       wrong=[("moves every item back after each pop, O(n) per operation",
               "class MyQueue:\n"
               "    def __init__(self): self.a = []\n"
               "    def push(self, x): self.a.append(x)\n"
               "    def pop(self):\n"
               "        b = []\n"
               "        while self.a: b.append(self.a.pop())\n"
               "        x = b.pop()\n"
               "        while b: self.a.append(b.pop())\n"
               "        return x\n"
               "    def peek(self):\n"
               "        x = self.pop(); self.a.insert(0, x); return x\n"
               "    def empty(self): return not self.a", "timeout"),
              ("one stack only: returns items in last-in first-out order",
               "class MyQueue:\n"
               "    def __init__(self): self.a = []\n"
               "    def push(self, x): self.a.append(x)\n"
               "    def pop(self): return self.a.pop()\n"
               "    def peek(self): return self.a[-1]\n"
               "    def empty(self): return not self.a")]),
    # ---- foundations.complexity.recurrences ----
    ch("dsa.rec.evaluate_recurrence", "foundations.complexity.recurrences", "Evaluate a divide-and-conquer recurrence",
       "intermediate",
       "Return the exact value of the recurrence\n\n"
       "    T(n) = a * T(n // b) + n**d   for n >= b\n"
       "    T(n) = 1                      for n < b\n\n"
       "for non-negative integers `n` and `d`, `a >= 1` and `b >= 2`. The tests include `a = 3` and `n = 10**18`. "
       "Calling `T(n // b)` `a` times would make about 3^37 calls there, so notice that all `a` subproblems are the "
       "same.",
       "def evaluate(a, b, d, n):\n    pass",
       "def evaluate(a, b, d, n):\n"
       "    # Walk down the single chain of sizes n, n // b, n // b**2, ... then build T back up.\n"
       "    sizes = []\n"
       "    while n >= b:\n"
       "        sizes.append(n)\n"
       "        n //= b\n"
       "    value = 1                      # T of the first size below b\n"
       "    for size in reversed(sizes):\n"
       "        value = a * value + size ** d\n"
       "    return value",
       tests=[("evaluate(2, 2, 1, 1)", 1), ("evaluate(2, 2, 1, 2)", 4), ("evaluate(2, 2, 1, 8)", 32),
              ("evaluate(1, 2, 0, 1024)", 11), ("evaluate(2, 2, 0, 1024)", 2047),
              ("evaluate(4, 2, 1, 16)", 496), ("evaluate(2, 3, 2, 100)", 12750),
              ("evaluate(3, 2, 1, 10**6)", 5178016663), ("evaluate(1, 10, 1, 999)", 1099),
              ("evaluate(3, 2, 1, 10**18)", 58847625880429507386215455294)],
       hints=["`T(n // b)` is the same number every time you need it. Compute it once and multiply by a.",
              "There is then only one call per level, so the depth is about log_b n: fine even for 10**18.",
              "Python integers never overflow, so the exact value can have dozens of digits."],
       explanation="With the repeated call computed once, the work is Θ(log_b n) arithmetic steps. Evaluating a "
                   "recurrence exactly like this is how you test a closed form or a master-theorem prediction: the "
                   "ratio T(2n) / T(n) is about 2^(log_b a), 2^d or a bit more than 2^d, depending on the case.",
       wrong=[("wrong base case: T(n) = 0 instead of 1 for n < b",
               "def evaluate(a, b, d, n):\n"
               "    value, sizes = 0, []\n"
               "    while n >= b:\n"
               "        sizes.append(n); n //= b\n"
               "    for size in reversed(sizes):\n"
               "        value = a * value + size ** d\n"
               "    return value"),
              ("makes a recursive calls instead of one call times a",
               "def evaluate(a, b, d, n):\n"
               "    if n < b:\n"
               "        return 1\n"
               "    return sum(evaluate(a, b, d, n // b) for _ in range(a)) + n ** d", "timeout")]),
    ch("dsa.rec.master_case", "foundations.complexity.recurrences", "Which master theorem case?", "intermediate",
       "For `T(n) = a T(n/b) + Θ(n**d)` with integers `a >= 1`, `b >= 2` and `d >= 0`, return the asymptotic "
       "solution as a string:\n\n"
       "- `\"n^c\"` when the leaves dominate (d < log_b a), with `c` written as `log_b a` rounded to 3 decimals, "
       "for example `\"n^1.585\"`, or as an integer if it is a whole number, for example `\"n^2\"`;\n"
       "- `\"n^d log n\"` when d = log_b a, for example `\"n^1 log n\"` (and `\"log n\"` when d = 0);\n"
       "- `\"n^d\"` when the root dominates, for example `\"n^3\"` (and `\"1\"` when d = 0).\n\n"
       "Careful: `math.log(125, 5)` is `3.0000000000000004` in floating point, so compare with integers where you "
       "can.",
       "def master_case(a, b, d):\n    pass",
       "def master_case(a, b, d):\n"
       "    import math\n"
       "    power = b ** d                 # compare b^d with a exactly instead of d with log_b a\n"
       "    if power == a:\n"
       "        return \"log n\" if d == 0 else f\"n^{d} log n\"\n"
       "    if power > a:\n"
       "        return \"1\" if d == 0 else f\"n^{d}\"\n"
       "    # leaves dominate: is log_b a a whole number?\n"
       "    c, k = 0, 1\n"
       "    while k < a:\n"
       "        k *= b\n"
       "        c += 1\n"
       "    if k == a:\n"
       "        return f\"n^{c}\"\n"
       "    return f\"n^{math.log(a) / math.log(b):.3f}\"",
       tests=[("master_case(2, 2, 1)", "n^1 log n"), ("master_case(1, 2, 0)", "log n"),
              ("master_case(2, 2, 0)", "n^1"), ("master_case(3, 2, 1)", "n^1.585"), ("master_case(4, 2, 1)", "n^2"),
              ("master_case(2, 2, 2)", "n^2"), ("master_case(7, 2, 2)", "n^2.807"),
              ("master_case(1, 2, 1)", "n^1"), ("master_case(8, 2, 3)", "n^3 log n"),
              ("master_case(125, 5, 3)", "n^3 log n"), ("master_case(125, 5, 2)", "n^3"),
              ("master_case(1, 3, 0)", "log n"), ("master_case(9, 3, 1)", "n^2"), ("master_case(2, 4, 1)", "n^1")],
       hints=["The critical exponent is log_b a. Compare it with d.",
              "d < log_b a is the same as b**d < a for these integer inputs, and equality is b**d == a. Integer "
              "comparisons are exact; floating-point logarithms are not.",
              "To print log_b a as an integer when it is one, check whether some power of b equals a."],
       explanation="b^d against a decides the case: the root's work n^d against the a^(log_b n) = n^(log_b a) "
                   "leaves. Case 1 gives Θ(n^(log_b a)), case 2 Θ(n^d log n), case 3 Θ(n^d). Comparing with "
                   "floating-point logarithms misclassifies inputs such as a = 125, b = 5, d = 3, which is exactly "
                   "case 2.",
       wrong=[("compares log_b(a) with d using floats, so exact cases are missed",
               "import math\n"
               "def master_case(a, b, d):\n"
               "    c = math.log(a, b)\n"
               "    if c == d:\n"
               '        return "log n" if d == 0 else f"n^{d} log n"\n'
               "    if d > c:\n"
               '        return "1" if d == 0 else f"n^{d}"\n'
               '    return f"n^{round(c)}" if c == int(c) else f"n^{c:.3f}"'),
              ("forgets that d = 0 in case 2 gives log n, not n^0 log n",
               "import math\n"
               "def master_case(a, b, d):\n"
               "    if b ** d == a:\n"
               '        return f"n^{d} log n"\n'
               "    if b ** d > a:\n"
               '        return f"n^{d}"\n'
               "    c = math.log(a) / math.log(b)\n"
               '    return f"n^{round(c)}" if abs(c - round(c)) < 1e-9 else f"n^{c:.3f}"')]),
    ch("dsa.rec.hanoi_moves", "foundations.complexity.recurrences", "Towers of Hanoi", "beginner",
       "Return the list of moves that transfers `n` discs from peg `\"A\"` to peg `\"C\"`, using peg `\"B\"`, "
       "never placing a larger disc on a smaller one. Each move is a two-letter string such as `\"AC\"` (top disc "
       "of A onto C). Use the fewest possible moves.",
       "def hanoi_moves(n, src=\"A\", dst=\"C\", via=\"B\"):\n    pass",
       "def hanoi_moves(n, src=\"A\", dst=\"C\", via=\"B\"):\n"
       "    if n == 0:\n"
       "        return []\n"
       "    return (hanoi_moves(n - 1, src, via, dst)      # park n - 1 discs on the spare peg\n"
       "            + [src + dst]                         # move the largest disc\n"
       "            + hanoi_moves(n - 1, via, dst, src))  # bring the n - 1 discs back on top",
       tests=[("hanoi_moves(0)", []), ("hanoi_moves(1)", ["AC"]), ("hanoi_moves(2)", ["AB", "AC", "BC"]),
              ("hanoi_moves(3)", ["AC", "AB", "CB", "AC", "BA", "BC", "AC"]),
              ("len(hanoi_moves(10))", 1023), ("len(hanoi_moves(16))", 65535),
              ("is_valid_solution(hanoi_moves(10), 10)", True), ("is_valid_solution(hanoi_moves(13), 13)", True)],
       setup="def is_valid_solution(moves, n):\n"
             "    pegs = {'A': list(range(n, 0, -1)), 'B': [], 'C': []}\n"
             "    for m in moves:\n"
             "        a, b = m[0], m[1]\n"
             "        if not pegs[a] or (pegs[b] and pegs[b][-1] < pegs[a][-1]):\n"
             "            return False\n"
             "        pegs[b].append(pegs[a].pop())\n"
             "    return pegs['C'] == list(range(n, 0, -1)) and len(moves) == 2 ** n - 1",
       hints=["To move the largest disc from A to C, the other n - 1 discs must all be on B.",
              "So: move n - 1 discs from A to B (using C), move the largest disc, move n - 1 discs from B to C (using "
              "A).",
              "The base case is n = 0: no moves."],
       explanation="T(n) = 2T(n - 1) + 1 with T(0) = 0 gives T(n) = 2^n - 1, and no solution can be shorter, "
                   "because the largest disc must move at least once and everything else must move off it and back "
                   "on. The list has 2^n - 1 moves, so the time is Θ(2^n) (plus list copying from the `+`), while the "
                   "recursion is only n deep.",
       wrong=[("swaps the roles of the spare and target pegs",
               'def hanoi_moves(n, src="A", dst="C", via="B"):\n'
               "    if n == 0:\n"
               "        return []\n"
               "    return hanoi_moves(n - 1, src, dst, via) + [src + dst] + hanoi_moves(n - 1, via, src, dst)"),
              ("base case only at n == 1, so n = 0 recurses until RecursionError",
               'def hanoi_moves(n, src="A", dst="C", via="B"):\n'
               "    if n == 1:\n"
               "        return [src + dst]\n"
               "    return hanoi_moves(n - 1, src, via, dst) + [src + dst] + hanoi_moves(n - 1, via, dst, src)"),
              ("moves the largest disc first, so a larger disc lands on a smaller one",
               'def hanoi_moves(n, src="A", dst="C", via="B"):\n'
               "    if n == 0:\n"
               "        return []\n"
               "    return [src + dst] + hanoi_moves(n - 1, src, via, dst) + hanoi_moves(n - 1, via, dst, src)")]),
    # ---- foundations.python_for_dsa.builtin_costs ----
    ch("dsa.builtin.first_repeat", "foundations.python_for_dsa.builtin_costs", "First value seen twice",
       "beginner",
       "Read `nums` from left to right and return the first value that you have already seen earlier in the list. "
       "For `[3, 1, 4, 1, 5, 9, 2, 6, 5]` that is `1`: the second `1` comes before the second `5`. Return `None` if "
       "no value repeats.\n\n"
       "Make it O(n): one test has 300,001 numbers with the only repeat at the very end.",
       "def first_repeat(nums):\n    pass",
       "def first_repeat(nums):\n"
       "    seen = set()                  # average O(1) membership and insertion\n"
       "    for x in nums:\n"
       "        if x in seen:\n"
       "            return x\n"
       "        seen.add(x)\n"
       "    return None",
       tests=[("first_repeat([3, 1, 4, 1, 5, 9, 2, 6, 5])", 1), ("first_repeat([2, 5, 5, 2])", 5),
              ("first_repeat([7, 7])", 7), ("first_repeat([1, 2, 3])", None), ("first_repeat([])", None),
              ('first_repeat(["a", "b", "a"])', "a"), ("first_repeat([-1, 0, -1, 0])", -1),
              ("first_repeat(list(range(300000)) + [299999])", 299999),
              ("first_repeat(list(range(300000)) + [0])", 0)],
       hints=["`x in nums[:i]` reads like one step, but it copies i items and then scans them.",
              "Keep the values you have already passed in a structure with fast membership tests.",
              "A set answers `x in seen` in O(1) on average, so one pass is O(n) in total."],
       explanation="Checking each value against the part of the list before it costs O(i) at position i, so "
                   "O(n^2) in total, whether you write it as `x in nums[:i]` or `nums.count(x) > 1`. A set of the "
                   "values seen so far answers each membership question in average O(1), so one pass is O(n) time "
                   "and O(n) extra space.",
       wrong=[("keeps seen values in a list, O(n) per membership test",
               "def first_repeat(nums):\n"
               "    seen = []\n"
               "    for x in nums:\n"
               "        if x in seen:\n"
               "            return x\n"
               "        seen.append(x)\n"
               "    return None", "timeout"),
              ("returns the first value that occurs twice anywhere, not the first repeat",
               "def first_repeat(nums):\n"
               "    for x in nums:\n"
               "        if nums.count(x) > 1:\n"
               "            return x\n"
               "    return None")]),
    ch("dsa.builtin.remove_value", "foundations.python_for_dsa.builtin_costs", "Remove every copy of a value in place",
       "intermediate",
       "Remove every item equal to `val` from the list `nums` **in place**: change `nums` itself so that it holds "
       "the other items in their original order, and return nothing. `[3, 2, 2, 3]` with `val = 3` becomes "
       "`[2, 2]`.\n\n"
       "Use O(n) time and O(1) extra space: one test counts the comparisons your code makes (at most 3 per item), "
       "one removes 100,000 items from a list of 200,000, and another checks that your function's peak extra "
       "memory is far below the size of a copy of the list.",
       "def remove_value(nums, val):\n    pass",
       "def remove_value(nums, val):\n"
       "    write = 0                     # next position for an item we keep\n"
       "    for read in range(len(nums)):\n"
       "        if nums[read] != val:\n"
       "            nums[write] = nums[read]\n"
       "            write += 1\n"
       "    del nums[write:]              # drop the leftover tail once",
       tests=[("removed([3, 2, 2, 3], 3)", [2, 2]), ("removed([0, 1, 2, 2, 3, 0, 4, 2], 2)", [0, 1, 3, 0, 4]),
              ("removed([1, 1, 1], 1)", []), ("removed([], 5)", []), ("removed([4, 5, 6], 9)", [4, 5, 6]),
              ('removed(["a", "b", "a", "c"], "a")', ["b", "c"]), ("few_comparisons(4000)", True),
              ("removed([i % 2 for i in range(200000)], 0) == [1] * 100000", True),
              ("extra_memory_is_small(200000)", True)],
       setup="import tracemalloc as _tm\n"
             "def removed(nums, val):\n"
             "    remove_value(nums, val)\n"
             "    return nums\n"
             "def extra_memory_is_small(n):\n"
             "    nums = [i % 10 for i in range(n)]\n"
             "    _tm.start()\n"
             "    remove_value(nums, 1)\n"
             "    peak = _tm.get_traced_memory()[1]\n"
             "    _tm.stop()\n"
             "    return peak < 3 * n and nums == [i % 10 for i in range(n) if i % 10 != 1]\n"
             "class _Item:\n"
             "    compares = 0\n"
             "    def __init__(self, v):\n"
             "        self.v = v\n"
             "    def __eq__(self, other):\n"
             "        _Item.compares += 1\n"
             "        return self.v == getattr(other, 'v', other)\n"
             "    def __ne__(self, other):\n"
             "        _Item.compares += 1\n"
             "        return self.v != getattr(other, 'v', other)\n"
             "    __hash__ = None\n"
             "def few_comparisons(n):\n"
             "    nums = [_Item(i % 2) for i in range(n)]\n"
             "    _Item.compares = 0\n"
             "    remove_value(nums, _Item(0))\n"
             "    compares = _Item.compares\n"
             "    return compares <= 3 * n and [x.v for x in nums] == [1] * (n // 2)\n",
       hints=["`while val in nums: nums.remove(val)` scans from the start and shifts the tail on every removal.",
              "Walk the list once with a read index, and keep a second write index for the next item to keep.",
              "Copy each kept item to `nums[write]`, then delete everything from `write` to the end in one step."],
       explanation="Each `list.remove` scans to the first match and shifts every later item left, so removing k "
                   "copies costs O(kn), which is O(n^2) when k is a fraction of n. The read and write indices "
                   "visit each item once and move each kept item at most once, then `del nums[write:]` trims the "
                   "tail in one O(n) step. A list comprehension is O(n) time too, but it builds a second list of "
                   "up to n items, and `nums = [...]` would not even change the caller's list.",
       wrong=[("rebinds the name, so the caller's list is unchanged",
               "def remove_value(nums, val):\n"
               "    nums = [x for x in nums if x != val]"),
              ("builds a full copy with nums[:] = [...], O(n) extra memory",
               "def remove_value(nums, val):\n"
               "    nums[:] = [x for x in nums if x != val]"),
              ("calls nums.remove(val) repeatedly, O(n^2) time",
               "def remove_value(nums, val):\n"
               "    while val in nums:\n"
               "        nums.remove(val)")]),
    ch("dsa.builtin.range_sums", "foundations.python_for_dsa.builtin_costs", "Answer many range-sum queries",
       "intermediate",
       "Given a list of integers `nums` and a list of queries `(i, j)` with `0 <= i <= j <= len(nums)`, return a "
       "list with `sum(nums[i:j])` for every query, in order. For `nums = [3, -1, 4, 1, 5]`, the query `(1, 3)` "
       "gives `-1 + 4 = 3`.\n\n"
       "Each query must cost O(1) after O(n) preparation: one test has 150,000 numbers and 150,000 queries, and "
       "another counts how many items of `nums` your code reads (at most 3 per number are allowed).",
       "def range_sums(nums, queries):\n    pass",
       "def range_sums(nums, queries):\n"
       "    prefix = [0]\n"
       "    for x in nums:\n"
       "        prefix.append(prefix[-1] + x)   # prefix[i] = sum(nums[:i])\n"
       "    return [prefix[j] - prefix[i] for i, j in queries]",
       tests=[("range_sums([3, -1, 4, 1, 5], [(0, 5), (1, 3), (2, 2), (4, 5), (0, 1)])", [12, 3, 0, 5, 3]),
              ("range_sums([], [(0, 0)])", [0]), ("range_sums([7], [(0, 1), (1, 1), (0, 0)])", [7, 0, 0]),
              ("range_sums([10**18, 10**18], [(0, 2)])", [2 * 10**18]),
              ("range_sums([5, 5, 5], [])", []), ("few_reads(4000)", True),
              ("checksum(range_sums(big_nums(150000), lcg_queries(150000, 150000)))", (150000, 878351186))],
       setup="def lcg_queries(n, q, seed=12345):\n"
             "    out, s = [], seed\n"
             "    for _ in range(q):\n"
             "        s = (s * 1103515245 + 12345) % 2**31\n"
             "        i = s % (n + 1)\n"
             "        s = (s * 1103515245 + 12345) % 2**31\n"
             "        j = s % (n + 1)\n"
             "        out.append((min(i, j), max(i, j)))\n"
             "    return out\n"
             "def big_nums(n):\n"
             "    return [(i * 7919) % 1001 - 500 for i in range(n)]\n"
             "def checksum(sums):\n"
             "    return len(sums), sum((k + 1) * v for k, v in enumerate(sums)) % 1_000_000_007\n"
             "class _CountingList(list):\n"
             "    reads = 0\n"
             "    def __getitem__(self, k):\n"
             "        v = list.__getitem__(self, k)\n"
             "        _CountingList.reads += len(v) if isinstance(k, slice) else 1\n"
             "        return v\n"
             "    def __iter__(self):\n"
             "        for i in range(len(self)):\n"
             "            _CountingList.reads += 1\n"
             "            yield list.__getitem__(self, i)\n"
             "def few_reads(n):\n"
             "    plain, queries = big_nums(n), lcg_queries(n, n)\n"
             "    nums = _CountingList(plain)\n"
             "    _CountingList.reads = 0\n"
             "    got = range_sums(nums, queries)\n"
             "    reads = _CountingList.reads\n"
             "    return reads <= 3 * n and got == [sum(plain[i:j]) for i, j in queries]\n",
       hints=["`sum(nums[i:j])` copies j - i items and then adds them: O(n) per query, O(nq) in total.",
              "Precompute one list where entry i is the sum of the first i numbers.",
              "With `prefix[i] = sum(nums[:i])`, the sum of `nums[i:j]` is `prefix[j] - prefix[i]`."],
       explanation="Slicing and summing costs O(j - i) per query, so 150,000 queries over 150,000 numbers can mean "
                   "billions of additions. One pass builds prefix sums in O(n); after that every query is one "
                   "subtraction, so the total is O(n + q) time and O(n) extra space. Python integers do not "
                   "overflow, so large values are safe.",
       wrong=[("sums a slice for every query, O(n) per query",
               "def range_sums(nums, queries):\n"
               "    return [sum(nums[i:j]) for i, j in queries]"),
              ("off by one: uses prefix[j + 1] - prefix[i]",
               "def range_sums(nums, queries):\n"
               "    prefix = [0]\n"
               "    for x in nums:\n"
               "        prefix.append(prefix[-1] + x)\n"
               "    prefix.append(prefix[-1])\n"
               "    return [prefix[j + 1] - prefix[i] for i, j in queries]")]),
    # ---- foundations.python_for_dsa.collections_module ----
    ch("dsa.coll.window_max", "foundations.python_for_dsa.collections_module", "Maximum of every window",
       "advanced",
       "Return a list with the maximum of every window of `k` consecutive items of `nums`, from left to right. For "
       "`nums = [1, 3, -1, -3, 5, 3, 6, 7]` and `k = 3` the answer is `[3, 3, 5, 5, 6, 7]`. You may assume "
       "`1 <= k <= len(nums)`.\n\n"
       "Make it O(n), whatever `k` is: one test counts the comparisons your code makes between items (at most 3 per "
       "item), and one has 300,000 numbers and windows of 50,000.",
       "def window_max(nums, k):\n    pass",
       "from collections import deque\n"
       "\n"
       "def window_max(nums, k):\n"
       "    dq = deque()                  # indices whose values decrease from left to right\n"
       "    out = []\n"
       "    for i, x in enumerate(nums):\n"
       "        while dq and nums[dq[-1]] <= x:\n"
       "            dq.pop()              # a smaller value to the left can never be a maximum again\n"
       "        dq.append(i)\n"
       "        if dq[0] <= i - k:\n"
       "            dq.popleft()          # the front index has left the window\n"
       "        if i >= k - 1:\n"
       "            out.append(nums[dq[0]])\n"
       "    return out",
       tests=[("window_max([1, 3, -1, -3, 5, 3, 6, 7], 3)", [3, 3, 5, 5, 6, 7]), ("window_max([4], 1)", [4]),
              ("window_max([2, 2, 2], 2)", [2, 2]), ("window_max([9, 8, 7, 6], 2)", [9, 8, 7]),
              ("window_max([1, 2, 3], 3)", [3]), ("window_max([5, -1, 4, 0], 1)", [5, -1, 4, 0]),
              ("few_comparisons(3000, 1000)", True),
              ("weighted(window_max(lcg(300000, 10**6), 50000))", (250001, 956759384))],
       setup="def lcg(n, mod, seed=2024):\n"
             "    out, s = [], seed\n"
             "    for _ in range(n):\n"
             "        s = (s * 1103515245 + 12345) % 2**31\n"
             "        out.append(s % mod)\n"
             "    return out\n"
             "def weighted(vals):\n"
             "    return len(vals), sum((i + 1) * v for i, v in enumerate(vals)) % 1_000_000_007\n"
             "class _Num:\n"
             "    compares = 0\n"
             "    def __init__(self, v):\n"
             "        self.v = v\n"
             "    def _other(self, o):\n"
             "        _Num.compares += 1\n"
             "        return o.v if isinstance(o, _Num) else o\n"
             "    def __lt__(self, o): return self.v < self._other(o)\n"
             "    def __le__(self, o): return self.v <= self._other(o)\n"
             "    def __gt__(self, o): return self.v > self._other(o)\n"
             "    def __ge__(self, o): return self.v >= self._other(o)\n"
             "    def __eq__(self, o): return self.v == self._other(o)\n"
             "    __hash__ = None\n"
             "def few_comparisons(n, k):\n"
             "    plain = lcg(n, 10**6)\n"
             "    nums = [_Num(v) for v in plain]\n"
             "    _Num.compares = 0\n"
             "    got = window_max(nums, k)\n"
             "    compares = _Num.compares\n"
             "    expected = [max(plain[i:i + k]) for i in range(n - k + 1)]\n"
             "    return compares <= 3 * n and [g.v for g in got] == expected\n",
       hints=["`max(nums[i:i + k])` for every window is O(k) per window: O(nk) in total.",
              "Keep a deque of indices of candidates for the maximum, with their values in decreasing order.",
              "Before adding index i, pop smaller values from the right; pop the front when it falls out of the "
              "window. The front is then the maximum."],
       explanation="A value that has a larger value to its right inside the window can never be the maximum of "
                   "this or any later window, so it can be dropped. The deque keeps the remaining candidates in "
                   "decreasing order: its front is the current maximum. Each index is appended once and popped at "
                   "most once, from one end or the other, so the total work is O(n) no matter how large k is. A "
                   "list would make `pop(0)` O(k); `deque.popleft()` is O(1).",
       wrong=[("max over every slice, O(nk)",
               "def window_max(nums, k):\n"
               "    return [max(nums[i:i + k]) for i in range(len(nums) - k + 1)]"),
              ("list window with pop(0) and max, O(nk)",
               "def window_max(nums, k):\n"
               "    out = []\n"
               "    window = []\n"
               "    for i, x in enumerate(nums):\n"
               "        window.append(x)\n"
               "        if len(window) > k:\n"
               "            window.pop(0)\n"
               "        if i >= k - 1:\n"
               "            out.append(max(window))\n"
               "    return out")]),
    ch("dsa.coll.group_anagrams", "foundations.python_for_dsa.collections_module", "Group anagrams",
       "intermediate",
       "Group the strings in `words` so that each group holds words made of exactly the same letters with the same "
       "counts. Return a list of groups. Order the groups by their first word's position in `words`, and keep the "
       "words in each group in input order. "
       "`[\"eat\", \"tea\", \"tan\", \"ate\", \"nat\", \"bat\"]` gives "
       "`[[\"eat\", \"tea\", \"ate\"], [\"tan\", \"nat\"], [\"bat\"]]`.\n\n"
       "One test groups 200,000 words into about 12,000 groups.",
       "def group_anagrams(words):\n    pass",
       "from collections import defaultdict\n"
       "\n"
       "def group_anagrams(words):\n"
       "    groups = defaultdict(list)\n"
       "    for w in words:\n"
       "        groups[\"\".join(sorted(w))].append(w)   # anagrams share their sorted letters\n"
       "    return list(groups.values())             # dicts keep insertion order",
       tests=[('group_anagrams(["eat", "tea", "tan", "ate", "nat", "bat"])',
               [["eat", "tea", "ate"], ["tan", "nat"], ["bat"]]),
              ("group_anagrams([])", []), ('group_anagrams([""])', [[""]]), ('group_anagrams(["a"])', [["a"]]),
              ('group_anagrams(["aab", "abb", "bab", "aba"])', [["aab", "aba"], ["abb", "bab"]]),
              ('group_anagrams(["ab", "ba", "abc", "bca", "cab", "b"])', [["ab", "ba"], ["abc", "bca", "cab"], ["b"]]),
              ('group_anagrams(["x", "x"])', [["x", "x"]]),
              ("shape(group_anagrams(big_words(200000)))", (12112, 928323406, 5209472))],
       setup="def big_words(n):\n"
             "    out, s = [], 2024\n"
             "    for _ in range(n):\n"
             "        s = (s * 1103515245 + 12345) % 2**31\n"
             "        v, w = s % 3000000, ''\n"
             "        for _ in range(6):\n"
             "            w += 'abcdefghijkl'[v % 12]\n"
             "            v //= 12\n"
             "        out.append(w)\n"
             "    return out\n"
             "def shape(groups):\n"
             "    return (len(groups), sum((i + 1) * len(g) for i, g in enumerate(groups)) % 1_000_000_007,\n"
             "            sum(len(g) ** 2 for g in groups))\n",
       hints=["Two words are anagrams exactly when their sorted letters are equal.",
              "Use that sorted form as a dictionary key, so each word finds its group in O(1) on average.",
              "`collections.defaultdict(list)` lets you write `groups[key].append(w)` without checking for the key."],
       explanation="Comparing each word with every existing group is O(n * groups). Mapping each word to a key "
                   "that all its anagrams share, here its letters sorted and joined, puts every word straight into "
                   "its group with one dictionary lookup. For words of length at most L that is O(n L log L) in "
                   "total. A `frozenset` of letters is not a valid key: it forgets how many times each letter "
                   "appears, so 'aab' and 'abb' would collide. A tuple of 26 letter counts also works and is "
                   "O(n L).",
       wrong=[("compares each word with every group, O(n * groups)",
               "def group_anagrams(words):\n"
               "    groups = []\n"
               "    for w in words:\n"
               "        for g in groups:\n"
               "            if sorted(g[0]) == sorted(w):\n"
               "                g.append(w)\n"
               "                break\n"
               "        else:\n"
               "            groups.append([w])\n"
               "    return groups", "timeout"),
              ("keys groups by frozenset, so letter counts are ignored",
               "def group_anagrams(words):\n"
               "    groups = {}\n"
               "    for w in words:\n"
               "        groups.setdefault(frozenset(w), []).append(w)\n"
               "    return list(groups.values())")]),
    ch("dsa.coll.top_k_words", "foundations.python_for_dsa.collections_module", "The k most frequent words",
       "intermediate",
       "Return the `k` most frequent words in `words`, most frequent first. Break ties in alphabetical order. If "
       "there are fewer than `k` distinct words, return all of them. For "
       "`[\"i\", \"love\", \"leetcode\", \"i\", \"love\", \"coding\"]` and `k = 2` the answer is "
       "`[\"i\", \"love\"]`.\n\n"
       "One test has 300,000 words with 20,000 distinct ones, and one counts how many times your code compares two "
       "words for equality (at most 4 per word).",
       "def top_k_words(words, k):\n    pass",
       "from collections import Counter\n"
       "\n"
       "def top_k_words(words, k):\n"
       "    counts = Counter(words)                                  # one pass\n"
       "    ranked = sorted(counts, key=lambda w: (-counts[w], w))   # most frequent first, then alphabetical\n"
       "    return ranked[:k]",
       tests=[('top_k_words(["i", "love", "leetcode", "i", "love", "coding"], 2)', ["i", "love"]),
              ('top_k_words("the day is sunny the the the sunny is is".split(), 4)',
               ["the", "is", "sunny", "day"]),
              ('top_k_words(["b", "a", "c"], 2)', ["a", "b"]), ("top_k_words([], 3)", []),
              ('top_k_words(["x"], 5)', ["x"]), ('top_k_words(["b", "b", "a", "a", "c"], 3)', ["a", "b", "c"]),
              ("few_comparisons(3000, 300, 10)", True),
              ("top_k_words(big_text(300000, 20000), 10)",
               ["w10033", "w6253", "w7214", "w12585", "w17886", "w6660", "w7432", "w11878", "w16236", "w3049"])],
       setup="def big_text(n, distinct):\n"
             "    out, s = [], 2024\n"
             "    for _ in range(n):\n"
             "        s = (s * 1103515245 + 12345) % 2**31\n"
             "        out.append(f'w{s % distinct}')\n"
             "    return out\n"
             "class _Word(str):\n"
             "    compares = 0\n"
             "    def __eq__(self, other):\n"
             "        _Word.compares += 1\n"
             "        return str.__eq__(self, other)\n"
             "    __hash__ = str.__hash__\n"
             "def few_comparisons(n, distinct, k):\n"
             "    plain = big_text(n, distinct)\n"
             "    words = [_Word(w) for w in plain]\n"
             "    _Word.compares = 0\n"
             "    got = top_k_words(words, k)\n"
             "    compares = _Word.compares\n"
             "    counts = {}\n"
             "    for w in plain:\n"
             "        counts[w] = counts.get(w, 0) + 1\n"
             "    expected = sorted(counts, key=lambda w: (-counts[w], w))[:k]\n"
             "    return compares <= 4 * n and [str(w) for w in got] == expected\n",
       hints=["`words.count(w)` for each distinct word reads the whole list every time.",
              "`collections.Counter` counts every word in one pass.",
              "`most_common` breaks ties by first appearance, not alphabetically, so sort with the key "
              "`(-count, word)` yourself."],
       explanation="Counting with `words.count` once per distinct word costs O(n) each, so O(n * d) for d distinct "
                   "words. A Counter counts everything in one O(n) pass. Sorting the d distinct words by "
                   "`(-count, word)` puts higher counts first and breaks ties alphabetically, in O(d log d). "
                   "`Counter.most_common(k)` is shorter, but it orders equal counts by first appearance, which "
                   "breaks the tie rule. For very large d and small k, `heapq.nsmallest(k, counts, key=...)` "
                   "brings the sort down to O(d log k).",
       wrong=[("words.count inside the sort key, O(n * distinct)",
               "def top_k_words(words, k):\n"
               "    ranked = sorted(set(words), key=lambda w: (-words.count(w), w))\n"
               "    return ranked[:k]"),
              ("most_common breaks ties by first appearance, not alphabetically",
               "from collections import Counter\n"
               "\n"
               "def top_k_words(words, k):\n"
               "    return [w for w, _ in Counter(words).most_common(k)]")]),
    # ---- foundations.python_for_dsa.heapq_bisect ----
    ch("dsa.heap.kth_largest", "foundations.python_for_dsa.heapq_bisect", "k-th largest in a stream",
       "intermediate",
       "Write a class `KthLargest`. `KthLargest(k, nums)` starts with the numbers in `nums`. Each call `add(val)` "
       "adds one number and returns the k-th largest number seen so far (counting repeats). For `k = 3` and "
       "`nums = [4, 5, 8, 2]`, adding 3, 5, 10, 9 and 4 returns 4, 5, 5, 8 and 8. Every `add` call is made when at "
       "least k numbers have been seen.\n\n"
       "Make `add` O(log k) and keep only O(k) numbers: one test makes 200,000 calls, and another checks that "
       "memory stays small when k is 10.",
       "class KthLargest:\n"
       "    def __init__(self, k, nums):\n"
       "        pass\n"
       "\n"
       "    def add(self, val):\n"
       "        pass",
       "import heapq\n"
       "\n"
       "class KthLargest:\n"
       "    def __init__(self, k, nums):\n"
       "        self.k = k\n"
       "        self.heap = []            # the k largest values so far; heap[0] is the smallest of them\n"
       "        for x in nums:\n"
       "            self.add(x)\n"
       "\n"
       "    def add(self, val):\n"
       "        if len(self.heap) < self.k:\n"
       "            heapq.heappush(self.heap, val)\n"
       "        elif val > self.heap[0]:\n"
       "            heapq.heapreplace(self.heap, val)   # pop the smallest and push val in one step\n"
       "        return self.heap[0]",
       tests=[("run_stream(3, [4, 5, 8, 2], [3, 5, 10, 9, 4])", [4, 5, 5, 8, 8]),
              ("run_stream(1, [], [-1, 1, -2, -4, 3])", [-1, 1, 1, 1, 3]),
              ("run_stream(2, [0], [-1, 1, -2, -4, 3])", [-1, 0, 0, 0, 1]),
              ("run_stream(2, [7, 7, 7], [7, 1])", [7, 7]),
              ("weighted(run_stream(1000, lcg(1000, 10**9, 1), lcg(200000, 10**9, 2)))", (200000, 399504822)),
              ("small_memory(10, 200000)", True)],
       setup="import tracemalloc as _tm\n"
             "def lcg(n, mod, seed):\n"
             "    out, s = [], seed\n"
             "    for _ in range(n):\n"
             "        s = (s * 1103515245 + 12345) % 2**31\n"
             "        out.append(s % mod)\n"
             "    return out\n"
             "def run_stream(k, start, adds):\n"
             "    obj = KthLargest(k, start)\n"
             "    return [obj.add(x) for x in adds]\n"
             "def weighted(vals):\n"
             "    return len(vals), sum((i + 1) * v for i, v in enumerate(vals)) % 1_000_000_007\n"
             "def small_memory(k, n):\n"
             "    values = lcg(n, 10**9, 3)\n"
             "    _tm.start()\n"
             "    obj = KthLargest(k, values[:k])\n"
             "    for i in range(k, n):\n"
             "        obj.add(values[i])\n"
             "    peak = _tm.get_traced_memory()[1]\n"
             "    _tm.stop()\n"
             "    return peak < 100_000\n",
       hints=["Sorting all the numbers on every `add` is O(n log n) per call, and keeping them all is O(n) memory.",
              "You only ever need the k largest numbers. Which of those k is the answer?",
              "Keep them in a min-heap of size k: `heap[0]` is the k-th largest. A new value smaller than `heap[0]` "
              "changes nothing; a larger one replaces it with `heapq.heapreplace`."],
       explanation="The k-th largest of everything seen is the smallest of the k largest. A min-heap holding the k "
                   "largest values keeps that number at `heap[0]`. A new value no larger than `heap[0]` cannot enter "
                   "the top k, so it is ignored in O(1); a larger one replaces the root in O(log k). The heap never "
                   "holds more than k values, so memory is O(k). Keeping a sorted list with `bisect.insort` gives the "
                   "right answers but costs O(n) per insertion and O(n) memory.",
       wrong=[("sorts every value on each add",
               "class KthLargest:\n"
               "    def __init__(self, k, nums):\n"
               "        self.k = k\n"
               "        self.nums = list(nums)\n"
               "    def add(self, val):\n"
               "        self.nums.append(val)\n"
               "        return sorted(self.nums, reverse=True)[self.k - 1]", "timeout"),
              ("keeps every value in a sorted list with insort",
               "import bisect\n"
               "class KthLargest:\n"
               "    def __init__(self, k, nums):\n"
               "        self.k = k\n"
               "        self.nums = sorted(nums)\n"
               "    def add(self, val):\n"
               "        bisect.insort(self.nums, val)\n"
               "        return self.nums[-self.k]")]),
    ch("dsa.heap.min_rooms", "foundations.python_for_dsa.heapq_bisect", "Fewest meeting rooms",
       "intermediate",
       "Each meeting is a pair `(start, end)` with `start < end`. A meeting that ends at time t frees its room for "
       "a meeting that starts at time t. Return the smallest number of rooms that can hold all the meetings. "
       "`[(0, 30), (5, 10), (15, 20)]` needs 2 rooms.\n\n"
       "Make it O(n log n): one test has 200,000 meetings.",
       "def min_rooms(meetings):\n    pass",
       "import heapq\n"
       "\n"
       "def min_rooms(meetings):\n"
       "    ends = []                                # end times of the meetings in progress\n"
       "    for start, end in sorted(meetings):\n"
       "        if ends and ends[0] <= start:\n"
       "            heapq.heapreplace(ends, end)     # reuse the room that frees up first\n"
       "        else:\n"
       "            heapq.heappush(ends, end)        # every room is busy: open another\n"
       "    return len(ends)",
       tests=[("min_rooms([(0, 30), (5, 10), (15, 20)])", 2), ("min_rooms([(7, 10), (2, 4)])", 1),
              ("min_rooms([])", 0), ("min_rooms([(1, 5), (5, 10)])", 1),
              ("min_rooms([(1, 10), (2, 9), (3, 8), (4, 7)])", 4), ("min_rooms([(1, 2), (1, 2), (1, 2)])", 3),
              ("min_rooms([(5, 8), (1, 3), (2, 6), (8, 9), (3, 5)])", 2),
              ("min_rooms(big_meetings(200000))", 579)],
       setup="def _lcg(n, mod, seed):\n"
             "    out, s = [], seed\n"
             "    for _ in range(n):\n"
             "        s = (s * 1103515245 + 12345) % 2**31\n"
             "        out.append(s % mod)\n"
             "    return out\n"
             "def big_meetings(n):\n"
             "    starts, lengths = _lcg(n, 10**6, 5), _lcg(n, 5000, 6)\n"
             "    return [(s, s + 1 + d) for s, d in zip(starts, lengths)]\n",
       hints=["Process the meetings in order of start time.",
              "Keep the end times of the meetings that are running in a min-heap. The root is the room that "
              "frees up first.",
              "If the root ends at or before the new start, reuse that room (`heapreplace`); otherwise push a new "
              "end time. The heap's size at the end is the answer."],
       explanation="After sorting by start, each meeting needs a room that has become free by its start time. "
                   "The room that frees up earliest is the best one to try, and a min-heap of end times gives it "
                   "in O(1) and updates in O(log n). The heap only grows when every room is busy, so its final "
                   "size is the largest number of overlapping meetings. Sorting dominates: O(n log n). Counting "
                   "overlaps at every start time is O(n^2). Note the `<=`: a meeting ending at 5 frees its room for "
                   "one starting at 5.",
       wrong=[("counts overlaps for every start, O(n^2)",
               "def min_rooms(meetings):\n"
               "    best = 0\n"
               "    for s, _ in meetings:\n"
               "        best = max(best, sum(1 for a, b in meetings if a <= s < b))\n"
               "    return best", "timeout"),
              ("frees a room only when it ended strictly before the start",
               "import heapq\n"
               "def min_rooms(meetings):\n"
               "    ends = []\n"
               "    for start, end in sorted(meetings):\n"
               "        if ends and ends[0] < start:\n"
               "            heapq.heapreplace(ends, end)\n"
               "        else:\n"
               "            heapq.heappush(ends, end)\n"
               "    return len(ends)")]),
    ch("dsa.bisect.count_in_range", "foundations.python_for_dsa.heapq_bisect", "Count values in a range",
       "beginner",
       "`sorted_nums` is a list sorted in ascending order. For each query `(lo, hi)` with `lo <= hi`, count the "
       "values `x` with `lo <= x <= hi`. Return the counts in query order. For `[1, 3, 3, 5, 8, 13]` the query "
       "`(3, 5)` gives 3.\n\n"
       "Answer each query in O(log n): one test has 200,000 values and 200,000 queries.",
       "def count_in_range(sorted_nums, queries):\n    pass",
       "import bisect\n"
       "\n"
       "def count_in_range(sorted_nums, queries):\n"
       "    # bisect_right(hi) counts values <= hi; bisect_left(lo) counts values < lo.\n"
       "    return [bisect.bisect_right(sorted_nums, hi) - bisect.bisect_left(sorted_nums, lo)\n"
       "            for lo, hi in queries]",
       tests=[("count_in_range([1, 3, 3, 5, 8, 13], [(3, 5), (0, 100), (4, 4), (6, 7), (13, 13), (-5, 0)])",
               [3, 6, 0, 0, 1, 0]),
              ("count_in_range([], [(1, 2)])", [0]), ("count_in_range([2, 2, 2], [(2, 2), (1, 3), (3, 4)])", [3, 3, 0]),
              ("count_in_range([5], [])", []),
              ("weighted(count_in_range(big_sorted(200000), big_queries(200000)))", (200000, 894518382))],
       setup="def _lcg(n, mod, seed):\n"
             "    out, s = [], seed\n"
             "    for _ in range(n):\n"
             "        s = (s * 1103515245 + 12345) % 2**31\n"
             "        out.append(s % mod)\n"
             "    return out\n"
             "def big_sorted(n):\n"
             "    return sorted(_lcg(n, 10**6, 8))\n"
             "def big_queries(q):\n"
             "    a, b = _lcg(q, 10**6, 9), _lcg(q, 20000, 10)\n"
             "    return [(x, x + d) for x, d in zip(a, b)]\n"
             "def weighted(vals):\n"
             "    return len(vals), sum((i + 1) * v for i, v in enumerate(vals)) % 1_000_000_007\n",
       hints=["Scanning the list for each query is O(n) per query.",
              "`bisect_left(a, x)` is the number of values less than x; `bisect_right(a, x)` the number at most x.",
              "The count in [lo, hi] is `bisect_right(a, hi) - bisect_left(a, lo)`."],
       explanation="Because the list is sorted, the values in [lo, hi] form one contiguous block. `bisect_left` "
                   "finds where the block starts (the first value at least lo) and `bisect_right` where it ends "
                   "(just after the last value at most hi), each in O(log n). Their difference is the count. Using "
                   "`bisect_left` for hi would miss values equal to hi.",
       wrong=[("scans the whole list for each query",
               "def count_in_range(sorted_nums, queries):\n"
               "    return [sum(1 for x in sorted_nums if lo <= x <= hi) for lo, hi in queries]", "timeout"),
              ("bisect_left for hi, so values equal to hi are missed",
               "import bisect\n"
               "def count_in_range(sorted_nums, queries):\n"
               "    return [bisect.bisect_left(sorted_nums, hi) - bisect.bisect_left(sorted_nums, lo) for lo, hi in queries]")]),
    # ---- Measuring Performance ----
    ch("dsa.bench.measure", "foundations.python_for_dsa.benchmarking", "A fair timing harness",
       "beginner",
       "Write `measure(fn, make_input, repeat, clock)`, which returns the **shortest** time `fn` took over `repeat` "
       "runs. `clock()` returns the current time, like `time.perf_counter`. Each run must:\n\n"
       "1. build a fresh input with `data = make_input()` **before** starting the clock (so building the input is not "
       "timed, and an `fn` that changes its input, such as an in-place sort, gets unsorted data every time);\n"
       "2. read `clock()`, call `fn(data)`, then read `clock()` again.\n\n"
       "Do not call `clock()` at any other time. The tests use a fake clock, so the answers are exact.",
       "def measure(fn, make_input, repeat, clock):\n    pass",
       "def measure(fn, make_input, repeat, clock):\n"
       "    best = float('inf')\n"
       "    for _ in range(repeat):\n"
       "        data = make_input()          # not timed, and fresh for every run\n"
       "        start = clock()\n"
       "        fn(data)\n"
       "        best = min(best, clock() - start)\n"
       "    return best",
       tests=[("run_noisy()", 5), ("run_sorter(3)", 10), ("run_sorter(1)", 10), ("counts(4)", (4, 8, 4)),
              ("counts(1)", (4, 2, 1))],
       setup="class _Clock:\n"
             "    def __init__(self):\n"
             "        self.now, self.calls = 0, 0\n"
             "    def __call__(self):\n"
             "        self.calls += 1\n"
             "        return self.now\n"
             "def run_noisy():\n"
             "    clk, costs = _Clock(), iter([7, 5, 9])\n"
             "    def fn(data):\n"
             "        clk.now += next(costs)\n"
             "    def make():\n"
             "        clk.now += 1000\n"
             "        return [1]\n"
             "    return measure(fn, make, 3, clk)\n"
             "def run_sorter(repeat):\n"
             "    clk = _Clock()\n"
             "    def fn(data):\n"
             "        clk.now += 1 if data == sorted(data) else 10\n"
             "        data.sort()\n"
             "    def make():\n"
             "        clk.now += 1000\n"
             "        return [3, 1, 2]\n"
             "    return measure(fn, make, repeat, clk)\n"
             "def counts(repeat):\n"
             "    clk, made = _Clock(), []\n"
             "    def fn(data):\n"
             "        clk.now += 4\n"
             "    def make():\n"
             "        made.append(1)\n"
             "        return []\n"
             "    best = measure(fn, make, repeat, clk)\n"
             "    return best, clk.calls, len(made)\n",
       hints=["Keep the best time so far, starting from `float('inf')`, and update it with `min` after each run.",
              "Call `make_input()` inside the loop, before the first `clock()` of that run.",
              "Report the minimum, not the mean: noise only ever makes a run slower."],
       explanation="Each run builds its input first, outside the timed region, so the input's cost never leaks into "
                   "the result, and an `fn` that sorts in place sees unsorted data every time. Building the input "
                   "once outside the loop would let later runs sort an already-sorted list and report 1 instead of "
                   "10. The minimum is the right summary because interruptions and cache misses only add time: the "
                   "fastest run is the one closest to the code's true cost.",
       wrong=[("times make_input as well as fn",
               "def measure(fn, make_input, repeat, clock):\n"
               "    best = float('inf')\n"
               "    for _ in range(repeat):\n"
               "        start = clock(); data = make_input(); fn(data); best = min(best, clock() - start)\n"
               "    return best"),
              ("returns the mean instead of the minimum",
               "def measure(fn, make_input, repeat, clock):\n"
               "    total = 0\n"
               "    for _ in range(repeat):\n"
               "        data = make_input(); start = clock(); fn(data); total += clock() - start\n"
               "    return total / repeat"),
              ("reuses one input for every run",
               "def measure(fn, make_input, repeat, clock):\n"
               "    data = make_input()\n"
               "    best = float('inf')\n"
               "    for _ in range(repeat):\n"
               "        start = clock(); fn(data); best = min(best, clock() - start)\n"
               "    return best"),
              ("times all runs together and divides",
               "def measure(fn, make_input, repeat, clock):\n"
               "    datas = [make_input() for _ in range(repeat)]\n"
               "    start = clock()\n"
               "    for d in datas:\n"
               "        fn(d)\n"
               "    return (clock() - start) / repeat")]),
    ch("dsa.bench.summary", "foundations.python_for_dsa.benchmarking", "Summarise timing samples",
       "beginner",
       "`samples` is a non-empty list of timings. Return a tuple `(best, median, slow)`:\n\n"
       "- `best` is the smallest sample;\n"
       "- `median` is the middle sample after sorting, or the mean of the two middle samples when the count is even;\n"
       "- `slow` is how many samples are **more than** 1.5 times the median (likely interrupted runs).\n\n"
       "Raise `ValueError` for an empty list, and do not change the caller's list. For `[4, 1, 3, 2]` the answer is "
       "`(1, 2.5, 1)`. One test has 300,000 samples, so aim for O(n log n).",
       "def summarise(samples):\n    pass",
       "def summarise(samples):\n"
       "    if not samples:\n"
       "        raise ValueError('no samples')\n"
       "    s = sorted(samples)                  # a sorted copy: the caller's list is untouched\n"
       "    n, mid = len(s), len(s) // 2\n"
       "    median = s[mid] if n % 2 else (s[mid - 1] + s[mid]) / 2\n"
       "    limit = 1.5 * median\n"
       "    return s[0], median, sum(1 for x in s if x > limit)",
       tests=[("summarise([5])", (5, 5, 0)), ("summarise([3, 1, 2])", (1, 2, 0)), ("summarise([4, 1, 3, 2])", (1, 2.5, 1)),
              ("summarise([10, 10, 10, 40])", (10, 10.0, 1)), ("summarise([2, 2, 3, 100, 101])", (2, 3, 2)), ("summarise([10, 20, 10, 100, 10])", (10, 10, 2)),
              ("unchanged()", [3, 1, 2]), ("raises_on_empty()", "ValueError"),
              ("summarise(big_samples(300000))", (1000, 1101.0, 5921)),
              ("summarise(big_samples(300001))", (1000, 1101, 5921))],
       setup="def unchanged():\n"
             "    data = [3, 1, 2]\n"
             "    summarise(data)\n"
             "    return data\n"
             "def raises_on_empty():\n"
             "    try:\n"
             "        summarise([])\n"
             "    except ValueError:\n"
             "        return 'ValueError'\n"
             "    return 'no error'\n"
             "def _lcg(n, mod, seed):\n"
             "    out, s = [], seed\n"
             "    for _ in range(n):\n"
             "        s = (s * 1103515245 + 12345) % 2**31\n"
             "        out.append(s % mod)\n"
             "    return out\n"
             "def big_samples(n):\n"
             "    base, spikes = _lcg(n, 200, 11), _lcg(n, 50, 12)\n"
             "    return [1000 + b + (4000 if k == 0 else 0) for b, k in zip(base, spikes)]\n",
       hints=["`sorted(samples)` returns a new list; `samples.sort()` changes the caller's list.",
              "With n items sorted, the middle index is `n // 2`. For even n, average items `n // 2 - 1` and `n // 2`.",
              "Compute `1.5 * median` once, then count in one pass."],
       explanation="Sorting a copy costs O(n log n) and gives the best (first item) and the median (middle item, or "
                   "the mean of the two middle items) directly. One more pass counts the slow samples. The median is "
                   "used as the yardstick because, unlike the mean, a few huge interrupted runs barely move it. "
                   "Finding the median by repeatedly removing the smallest item is O(n^2) and times out on 300,000 "
                   "samples.",
       wrong=[("sorts the caller's list in place",
               "def summarise(samples):\n"
               "    if not samples:\n"
               "        raise ValueError\n"
               "    samples.sort(); s = samples\n"
               "    n = len(s); mid = n // 2\n"
               "    med = s[mid] if n % 2 else (s[mid-1] + s[mid]) / 2\n"
               "    return s[0], med, sum(1 for x in s if x > 1.5 * med)"),
              ("counts slow samples against the mean, not the median",
               "import statistics\n"
               "def summarise(samples):\n"
               "    if not samples:\n"
               "        raise ValueError\n"
               "    m = statistics.mean(samples)\n"
               "    return min(samples), statistics.median(samples), sum(1 for x in samples if x > 1.5 * m)"),
              ("selection-style sort, O(n^2)",
               "def summarise(samples):\n"
               "    if not samples:\n"
               "        raise ValueError\n"
               "    rest = list(samples); order = []\n"
               "    while rest:\n"
               "        m = min(rest); rest.remove(m); order.append(m)\n"
               "    n = len(order); mid = n // 2\n"
               "    med = order[mid] if n % 2 else (order[mid-1] + order[mid]) / 2\n"
               "    return order[0], med, sum(1 for x in order if x > 1.5 * med)", "timeout"),
              ("takes the upper middle as the median for even lengths",
               "def summarise(samples):\n"
               "    if not samples:\n"
               "        raise ValueError\n"
               "    s = sorted(samples); med = s[len(s) // 2]\n"
               "    return s[0], med, sum(1 for x in s if x > 1.5 * med)")]),
    ch("dsa.bench.growth_exponent", "foundations.python_for_dsa.benchmarking", "Fit a growth exponent",
       "intermediate",
       "If a cost grows like \\( c \\cdot n^k \\), then \\( \\log(\\mathrm{cost}) = \\log c + k \\log n \\): a straight line "
       "with slope \\( k \\) on a log-log plot. Write `growth_exponent(sizes, values)`, which returns the **least-squares "
       "slope** of `log(value)` against `log(size)` over all the points:\n\n"
       "$$k = \\frac{\\sum (x_i - \\bar{x})(y_i - \\bar{y})}{\\sum (x_i - \\bar{x})^2}, \\quad x_i = \\log n_i, \\; y_i = \\log v_i$$\n\n"
       "Use every point, not just the first and last. Raise `ValueError` if the lists differ in length, hold fewer "
       "than two points, contain a size or value that is not positive, or if all sizes are equal. The points may come "
       "in any order.",
       "def growth_exponent(sizes, values):\n    pass",
       "import math\n"
       "\n"
       "def growth_exponent(sizes, values):\n"
       "    if len(sizes) != len(values) or len(sizes) < 2:\n"
       "        raise ValueError('need at least two (size, value) pairs')\n"
       "    if min(sizes) <= 0 or min(values) <= 0:\n"
       "        raise ValueError('sizes and values must be positive')\n"
       "    xs = [math.log(n) for n in sizes]\n"
       "    ys = [math.log(v) for v in values]\n"
       "    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)\n"
       "    sxx = sum((x - mx) ** 2 for x in xs)\n"
       "    if sxx == 0:\n"
       "        raise ValueError('sizes must not all be equal')\n"
       "    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx",
       tests=[("growth_exponent([1000, 2000, 4000, 8000, 16000], [n * n for n in [1000, 2000, 4000, 8000, 16000]])",
               2.0, "approx"),
              ("growth_exponent([1000, 2000, 4000, 8000, 16000], [3 * n + 100 for n in [1000, 2000, 4000, 8000, 16000]])",
               0.9893545545433408, "approx"),
              ("growth_exponent([1000, 2000, 4000, 8000], [1.0, 2.2, 3.9, 8.4])", 1.0037138583899146, "approx"),
              ("growth_exponent([8000, 1000, 4000, 2000], [8.4, 1.0, 3.9, 2.2])", 1.0037138583899146, "approx"),
              ("growth_exponent([100, 200, 400, 800, 1600], [0.011, 0.043, 0.18, 0.69, 2.9])", 2.0088998929493433,
               "approx"),
              ("growth_exponent([10, 100], [5, 5])", 0.0, "approx"),
              ("error_for([5], [1])", "ValueError"), ("error_for([1, 2], [1])", "ValueError"),
              ("error_for([1, 2], [0, 3])", "ValueError"), ("error_for([4, 4, 4], [1, 2, 3])", "ValueError")],
       setup="def error_for(sizes, values):\n"
             "    try:\n"
             "        growth_exponent(sizes, values)\n"
             "    except ValueError:\n"
             "        return 'ValueError'\n"
             "    except Exception as e:\n"
             "        return type(e).__name__\n"
             "    return 'no error'\n",
       hints=["Convert both lists with `math.log` first; then it is an ordinary straight-line fit.",
              "Subtract the means: slope = sum of (x - mean_x)(y - mean_y) divided by sum of (x - mean_x) squared.",
              "If every size is the same, that denominator is 0: check for it and raise `ValueError`."],
       explanation="Taking logarithms turns a power law into a straight line whose slope is the exponent. The "
                   "least-squares slope uses every measurement, so one noisy point moves the answer much less than in "
                   "a two-point estimate: on `[1.0, 2.2, 3.9, 8.4]` the endpoints alone give 1.023, while the fit gives "
                   "1.004. The fit does not care about the order of the points, and an exponent near 1 for `3n + 100` "
                   "shows the constant term fading as n grows.",
       wrong=[("uses only the first and last points, not a least-squares fit",
               "import math\n"
               "def growth_exponent(sizes, values):\n"
               "    if len(sizes) != len(values) or len(sizes) < 2 or min(sizes) <= 0 or min(values) <= 0 or len(set(sizes)) == 1:\n"
               "        raise ValueError\n"
               "    return math.log(values[-1] / values[0]) / math.log(sizes[-1] / sizes[0])"),
              ("no input checks: never raises ValueError",
               "import math\n"
               "def growth_exponent(sizes, values):\n"
               "    xs = [math.log(n) for n in sizes]; ys = [math.log(v) for v in values]\n"
               "    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)\n"
               "    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)"),
              ("sorts, then uses only the end points",
               "import math\n"
               "def growth_exponent(sizes, values):\n"
               "    if len(sizes) != len(values) or len(sizes) < 2 or min(sizes) <= 0 or min(values) <= 0 or len(set(sizes)) == 1:\n"
               "        raise ValueError\n"
               "    pts = sorted(zip(sizes, values))\n"
               "    return math.log(pts[-1][1] / pts[0][1]) / math.log(pts[-1][0] / pts[0][0])")]),
    # ---- Recursion Basics ----
    ch("dsa.recb.power", "foundations.recursion.recursion_basics", "Fast power by halving",
       "beginner",
       "Write a **recursive** function `power(x, n)` that returns x to the power n for a whole number `n >= 0`. "
       "Use only multiplication (`*`), never `**` or `pow`, so that it also works for objects such as matrices that "
       "support `*` but not `**`. `power(x, 0)` is 1.\n\n"
       "Make O(log n) calls: halve `n` at each step instead of reducing it by one. The tests count your calls and "
       "multiplications, and one test uses n = 10**18.",
       "def power(x, n):\n    pass",
       "def power(x, n):\n"
       "    if n == 0:\n"
       "        return 1\n"
       "    half = power(x, n // 2)      # one call on half the exponent\n"
       "    result = half * half\n"
       "    if n % 2:                    # odd n needs one more factor of x\n"
       "        result = result * x\n"
       "    return result",
       tests=[("power(3, 4)", 81), ("power(-2, 5)", -32), ("power(7, 0)", 1), ("power(0, 0)", 1),
              ("power(2, 64)", 18446744073709551616), ("power(3, 100000) % 1_000_000_007", 916902199),
              ("calls_ok(500)", True), ("calls_ok(10**18)", True), ("mults_ok(1000)", True),
              ("mults_ok(2**40 - 1)", True)],
       setup="_user_power = power\n"
             "_calls = [0]\n"
             "def power(x, n):\n"
             "    _calls[0] += 1\n"
             "    return _user_power(x, n)\n"
             "def calls_ok(n):\n"
             "    _calls[0] = 0\n"
             "    power(1, n)\n"
             "    return _calls[0] <= n.bit_length() + 2\n"
             "class _Mod:\n"
             "    \"\"\"Supports * but not **, and counts multiplications.\"\"\"\n"
             "    count = 0\n"
             "    def __init__(self, v):\n"
             "        self.v = v\n"
             "    def __mul__(self, other):\n"
             "        _Mod.count += 1\n"
             "        w = other.v if isinstance(other, _Mod) else other\n"
             "        return _Mod(self.v * w % 1_000_000_007)\n"
             "    __rmul__ = __mul__\n"
             "def mults_ok(n):\n"
             "    _Mod.count = 0\n"
             "    r = power(_Mod(3), n)\n"
             "    value = r.v if isinstance(r, _Mod) else r\n"
             "    return value == pow(3, n, 1_000_000_007) and _Mod.count <= 2 * n.bit_length() + 1\n",
       hints=["The base case is n == 0, which returns 1.",
              "x^n = (x^(n//2))^2 when n is even, and (x^(n//2))^2 * x when n is odd.",
              "Store the result of the recursive call in a variable and square it; calling `power(x, n // 2)` twice "
              "makes the calls grow linearly again."],
       explanation="Each call halves n, so after about log2(n) calls n reaches 0: 61 calls for n = 10**18. Each call "
                   "does one squaring, plus one more multiplication when n is odd, so the total is at most "
                   "2 * bitlength(n). Reducing n by one per call needs n calls and fails at once with RecursionError. "
                   "Calling `power(x, n // 2) * power(x, n // 2)` is correct but doubles the calls at every level, "
                   "between 2n and 4n calls in total, which loses the whole benefit.",
       wrong=[("multiplies n times, O(n) calls",
               "def power(x, n):\n"
               "    if n == 0:\n"
               "        return 1\n"
               "    return x * power(x, n - 1)"),
              ("uses the built-in ** operator",
               "def power(x, n):\n"
               "    if n == 0:\n"
               "        return 1\n"
               "    half = power(x, n // 2)\n"
               "    return half ** 2 * (x if n % 2 else 1)"),
              ("calls itself twice for the half power",
               "def power(x, n):\n"
               "    if n == 0:\n"
               "        return 1\n"
               "    if n % 2:\n"
               "        return x * power(x, n // 2) * power(x, n // 2)\n"
               "    return power(x, n // 2) * power(x, n // 2)"),
              ("no base case for n = 0",
               "def power(x, n):\n"
               "    if n == 1:\n"
               "        return x\n"
               "    half = power(x, n // 2)\n"
               "    return half * half * x if n % 2 else half * half")]),
    ch("dsa.recb.flatten", "foundations.recursion.recursion_basics", "Flatten a nested list",
       "beginner",
       "Write `flatten(items)`, which takes a list whose items are values or further lists (nested to any depth) "
       "and returns one flat list of the values in order. Only lists are opened: strings, tuples and other values "
       "are kept as single items. For `[1, [2, [3, 4], []], 'ab', (5, 6)]` the answer is "
       "`[1, 2, 3, 4, 'ab', (5, 6)]`.\n\n"
       "Make it O(total number of values): one test has 1,000,000 values, and one is nested 500 levels deep.",
       "def flatten(items):\n    pass",
       "def flatten(items):\n"
       "    out = []\n"
       "    def walk(lst):\n"
       "        for item in lst:\n"
       "            if isinstance(item, list):\n"
       "                walk(item)            # recursive case: a nested list\n"
       "            else:\n"
       "                out.append(item)      # base case: a plain value\n"
       "    walk(items)\n"
       "    return out",
       tests=[("flatten([1, [2, [3, 4], []], 'ab', (5, 6)])", [1, 2, 3, 4, "ab", (5, 6)]), ("flatten([])", []),
              ("flatten([[], [[]], [[[]]]])", []), ("flatten([[1], 2, [[3]]])", [1, 2, 3]),
              ("flatten(['xyz', ['', 'q']])", ["xyz", "", "q"]), ("unchanged()", [1, [2, [3]]]),
              ("deep_shape(500)", (501, [0, 1, 2], [499, 500])),
              ("checksum(flatten(wide(1000000)))", (1000000, 999666690))],
       setup="def unchanged():\n"
             "    data = [1, [2, [3]]]\n"
             "    flatten(data)\n"
             "    return data\n"
             "def deep_shape(d):\n"
             "    x = [d]\n"
             "    for i in range(d - 1, -1, -1):\n"
             "        x = [i, x]\n"
             "    f = flatten(x)\n"
             "    return len(f), f[:3], f[-2:]\n"
             "def wide(n):\n"
             "    return [[i, [i + 1]] for i in range(0, n, 2)]\n"
             "def checksum(vals):\n"
             "    return len(vals), sum((i + 1) * v for i, v in enumerate(vals)) % 1_000_000_007\n",
       hints=["Test each item with `isinstance(item, list)`: a list is the recursive case, anything else the base case.",
              "Building the answer with `out = out + flatten(item)` copies `out` every time, which is O(n^2).",
              "Append into one shared output list, or use `out.extend(...)`, which adds to the list in place."],
       explanation="The structure is defined recursively (a list of values or lists), so the code follows it: a "
                   "value is appended, a list is walked by a recursive call. Each value is appended once and each "
                   "list is walked once, so the work is linear. Rebuilding the output with `+` copies everything "
                   "collected so far at every step and times out on 200,000 values. Checking `isinstance(item, "
                   "list)` rather than 'is it iterable' keeps strings whole; iterating a one-letter string gives the "
                   "same string back and would recurse forever.",
       wrong=[("builds new lists with out + ..., O(n^2) copying",
               "def flatten(items):\n"
               "    out = []\n"
               "    for item in items:\n"
               "        if isinstance(item, list):\n"
               "            out = out + flatten(item)\n"
               "        else:\n"
               "            out = out + [item]\n"
               "    return out", "timeout"),
              ("also flattens tuples and strings",
               "def flatten(items):\n"
               "    out = []\n"
               "    for item in items:\n"
               "        if isinstance(item, (list, tuple, str)) and not (isinstance(item, str) and len(item) <= 1):\n"
               "            out.extend(flatten(list(item)))\n"
               "        else:\n"
               "            out.append(item)\n"
               "    return out"),
              ("flattens the caller's list in place",
               "def flatten(items):\n"
               "    i = 0\n"
               "    while i < len(items):\n"
               "        if isinstance(items[i], list):\n"
               "            items[i:i+1] = items[i]\n"
               "        else:\n"
               "            i += 1\n"
               "    return items")]),
    ch("dsa.recb.palindrome", "foundations.recursion.recursion_basics", "Palindrome without slicing",
       "intermediate",
       "Write `is_palindrome(s)`, which returns True if `s` reads the same forwards and backwards, **ignoring case "
       "and every character that is not a letter or a digit** (use `str.isalnum`). "
       "`'A man, a plan, a canal: Panama'` is a palindrome; `'race a car'` is not. The empty string is a "
       "palindrome.\n\n"
       "Solve it with recursion on two indices, not on slices: `s[1:-1]` copies the string at every level, which "
       "uses O(n^2) memory in total. A test measures peak memory on an 1800-character string.",
       "def is_palindrome(s):\n    pass",
       "def is_palindrome(s):\n"
       "    def check(lo, hi):\n"
       "        while lo < hi and not s[lo].isalnum():\n"
       "            lo += 1\n"
       "        while lo < hi and not s[hi].isalnum():\n"
       "            hi -= 1\n"
       "        if lo >= hi:                       # base case: nothing left to compare\n"
       "            return True\n"
       "        if s[lo].lower() != s[hi].lower():\n"
       "            return False\n"
       "        return check(lo + 1, hi - 1)       # the same question on the inner part\n"
       "    return check(0, len(s) - 1)",
       tests=[("is_palindrome('A man, a plan, a canal: Panama')", True), ("is_palindrome('race a car')", False),
              ("is_palindrome('')", True), ("is_palindrome('.,')", True), ("is_palindrome(\"No 'x' in Nixon\")", True),
              ("is_palindrome('ab')", False), ("is_palindrome('0P')", False), ("is_palindrome('Aa')", True),
              ("small_memory(True)", True), ("small_memory(False)", True)],
       setup="import tracemalloc as _tm\n"
             "def small_memory(make_palindrome):\n"
             "    s = 'ab' * 450 + ('ba' if make_palindrome else 'bb') + 'ba' * 449\n"
             "    _tm.start()\n"
             "    result = is_palindrome(s)\n"
             "    peak = _tm.get_traced_memory()[1]\n"
             "    _tm.stop()\n"
             "    return result == make_palindrome and peak < 300_000\n",
       hints=["Recurse on a pair of indices `lo` and `hi`, starting at 0 and len(s) - 1.",
              "Skip characters that fail `isalnum()` with a small while loop before comparing, so skipping does not "
              "add recursion depth.",
              "Compare `s[lo].lower()` with `s[hi].lower()`; the base case is `lo >= hi`."],
       explanation="Each call compares the outermost remaining pair and then asks the same question about the inside, "
                   "which is the recursive case; the base case is an empty or one-character middle. Passing indices "
                   "keeps one copy of the string, so the extra memory is just the n/2 stack frames. Recursing on "
                   "`s[1:-1]` builds a new string at every level: about n^2/4 characters in total, roughly 0.8 MB for "
                   "1800 characters, against a few tens of kilobytes for the index version.",
       wrong=[("slices the string at each step, O(n^2) memory",
               "def is_palindrome(s):\n"
               "    s = ''.join(c.lower() for c in s if c.isalnum())\n"
               "    def go(t):\n"
               "        if len(t) < 2:\n"
               "            return True\n"
               "        return t[0] == t[-1] and go(t[1:-1])\n"
               "    return go(s)"),
              ("compares letters without ignoring case",
               "def is_palindrome(s, i=0, j=None):\n"
               "    if j is None:\n"
               "        j = len(s) - 1\n"
               "    while i < j and not s[i].isalnum():\n"
               "        i += 1\n"
               "    while i < j and not s[j].isalnum():\n"
               "        j -= 1\n"
               "    if i >= j:\n"
               "        return True\n"
               "    return s[i] == s[j] and is_palindrome(s, i + 1, j - 1)"),
              ("does not skip punctuation and spaces",
               "def is_palindrome(s, i=0, j=None):\n"
               "    if j is None:\n"
               "        j = len(s) - 1\n"
               "    if i >= j:\n"
               "        return True\n"
               "    return s[i].lower() == s[j].lower() and is_palindrome(s, i + 1, j - 1)")]),
    ch("dsa.recp.subsets", "foundations.recursion.recursion_patterns", "All subsets",
       "beginner",
       "Write a recursive function `subsets(items)` that returns a list of every subset of the list `items`, each "
       "subset as a list. Keep the items of each subset in their original order; the subsets themselves may come in "
       "any order. Treat items at different positions as different, even if they are equal, so `[1, 1]` has 4 "
       "subsets. Do not change `items`.",
       "def subsets(items):\n    pass",
       "def subsets(items):\n"
       "    if not items:\n"
       "        return [[]]                      # the empty list has one subset: itself\n"
       "    rest = subsets(items[1:])            # subsets without the first item\n"
       "    return rest + [[items[0]] + s for s in rest]   # ... and the same with it",
       tests=[("canon(subsets([1, 2, 3]))",
               [(), (1,), (1, 2), (1, 2, 3), (1, 3), (2,), (2, 3), (3,)]),
              ("canon(subsets([]))", [()]),
              ("canon(subsets(['a']))", [(), ('a',)]),
              ("canon(subsets([1, 1]))", [(), (1,), (1,), (1, 1)]),
              ("in_order(subsets([3, 1, 2]))", True),
              ("unchanged()", [4, 5, 6]),
              ("all_distinct(subsets(list(range(12))))", (4096, 4096)),
              ("len(subsets(list(range(17))))", 131072)],
       setup="def canon(result):\n"
             "    return sorted(tuple(s) for s in result)\n"
             "def in_order(result):\n"
             "    pos = {3: 0, 1: 1, 2: 2}\n"
             "    return all([pos[x] for x in s] == sorted(pos[x] for x in s) for s in result) and len(result) == 8\n"
             "def unchanged():\n"
             "    data = [4, 5, 6]\n"
             "    subsets(data)\n"
             "    return data\n"
             "def all_distinct(result):\n"
             "    return len(result), len({tuple(s) for s in result})\n",
       hints=["The only subset of an empty list is the empty list, so return `[[]]`, not `[]`.",
              "Every subset either leaves out the first item or includes it. Both kinds come from the subsets of "
              "the rest of the list.",
              "Build a new list for each subset (`[items[0]] + s`); appending to `s` would change a list that "
              "another subset is using."],
       explanation="Each item doubles the number of subsets, so n items give 2^n of them; 17 items give 131,072. "
                   "The recursion goes n + 1 calls deep and does work proportional to the output, about n * 2^n "
                   "item copies. Returning `[]` for the base case loses every subset, and appending the first item "
                   "to the shared lists of `rest` corrupts the subsets that leave it out.",
       wrong=[("returns [] for the empty list, so every result is empty",
               "def subsets(items):\n"
               "    if not items:\n"
               "        return []\n"
               "    rest = subsets(items[1:])\n"
               "    return rest + [[items[0]] + s for s in rest]"),
              ("inserts into shared lists, so subsets change each other",
               "def subsets(items):\n"
               "    if not items:\n"
               "        return [[]]\n"
               "    rest = subsets(items[1:])\n"
               "    with_first = []\n"
               "    for s in rest:\n"
               "        s.insert(0, items[0])\n"
               "        with_first.append(s)\n"
               "    return rest + with_first"),
              ("removes duplicate subsets when the input has repeated values",
               "def subsets(items):\n"
               "    if not items:\n"
               "        return [[]]\n"
               "    rest = subsets(items[1:])\n"
               "    out = []\n"
               "    for s in rest + [[items[0]] + s for s in rest]:\n"
               "        if s not in out:\n"
               "            out.append(s)\n"
               "    return out"),
              ("sorts the input, changing the required order",
               "def subsets(items):\n"
               "    items = sorted(items)\n"
               "    if not items:\n"
               "        return [[]]\n"
               "    rest = subsets(items[1:])\n"
               "    return rest + [[items[0]] + s for s in rest]"),
              ("pops from the caller's list",
               "def subsets(items):\n"
               "    if not items:\n"
               "        return [[]]\n"
               "    first = items.pop(0)\n"
               "    rest = subsets(items)\n"
               "    return rest + [[first] + s for s in rest]")]),
    ch("dsa.recp.climb_ways", "foundations.recursion.recursion_patterns", "Ways to climb stairs",
       "intermediate",
       "You climb a staircase of `n` steps, taking 1, 2 or 3 steps at a time. Write `ways(n)` that returns the "
       "number of different sequences of moves that reach exactly step n. `ways(0)` is 1 (the empty sequence).\n\n"
       "The plain recursion `ways(n - 1) + ways(n - 2) + ways(n - 3)` is correct but makes an exponential number "
       "of calls. Remember each answer so that `ways(400)` returns quickly.",
       "def ways(n):\n    pass",
       "def ways(n, memo=None):\n"
       "    if memo is None:\n"
       "        memo = {}\n"
       "    if n < 0:\n"
       "        return 0                         # overshot the top: not a valid sequence\n"
       "    if n == 0:\n"
       "        return 1                         # reached the top exactly\n"
       "    if n not in memo:\n"
       "        memo[n] = ways(n - 1, memo) + ways(n - 2, memo) + ways(n - 3, memo)\n"
       "    return memo[n]",
       tests=[("ways(0)", 1), ("ways(1)", 1), ("ways(2)", 2), ("ways(3)", 4), ("ways(4)", 7),
              ("ways(10)", 274), ("ways(30)", 53798080), ("ways(60)", 4680045560037375),
              ("ways(400) % 1_000_000_007", 905963329),
              ("[ways(5), ways(5)]", [13, 13])],
       hints=["Look at the last move: it was 1, 2 or 3 steps, from step n - 1, n - 2 or n - 3.",
              "Return 0 for a negative n and 1 for n == 0.",
              "Store each result in a dictionary passed down the calls, or use `functools.lru_cache`."],
       explanation="The last move splits the sequences into three groups, so ways(n) = ways(n - 1) + ways(n - 2) + "
                   "ways(n - 3). Without memoisation the calls grow by about 1.84 per step and ways(60) never "
                   "finishes. With it, each value from 0 to n is computed once, so the cost is O(n) additions and "
                   "the recursion is about n calls deep. A memo created as a default argument (`memo={}`) also "
                   "works here, because the answers never change, but it is shared between calls and kept forever.",
       wrong=[("plain recursion without a memo, exponential time",
               "def ways(n):\n"
               "    if n < 0:\n"
               "        return 0\n"
               "    if n == 0:\n"
               "        return 1\n"
               "    return ways(n - 1) + ways(n - 2) + ways(n - 3)", "timeout"),
              ("only steps of 1 and 2",
               "from functools import lru_cache\n"
               "@lru_cache(maxsize=None)\n"
               "def ways(n):\n"
               "    if n < 0:\n"
               "        return 0\n"
               "    if n == 0:\n"
               "        return 1\n"
               "    return ways(n - 1) + ways(n - 2)"),
              ("returns 0 ways for n = 0",
               "from functools import lru_cache\n"
               "@lru_cache(maxsize=None)\n"
               "def ways(n):\n"
               "    if n < 0:\n"
               "        return 0\n"
               "    if n <= 1:\n"
               "        return n\n"
               "    return ways(n - 1) + ways(n - 2) + ways(n - 3)")]),
    ch("dsa.recp.evaluate", "foundations.recursion.recursion_patterns", "Evaluate an expression",
       "intermediate",
       "Write `evaluate(text)` for arithmetic expressions made of non-negative whole numbers, `+`, `-`, `*`, "
       "parentheses and spaces. `*` binds tighter than `+` and `-`, and operators of the same level work from left "
       "to right, so `2 - 3 - 4` is -5. Do not use `eval`.\n\n"
       "Use **mutual recursion** that follows the grammar: an expression is terms joined by `+` or `-`, a term is "
       "factors joined by `*`, and a factor is a number or an expression in parentheses.",
       "def evaluate(text):\n    pass",
       "def evaluate(text):\n"
       "    for ch in \"()+-*\":\n"
       "        text = text.replace(ch, f\" {ch} \")\n"
       "    tokens = text.split()\n"
       "    pos = 0\n"
       "\n"
       "    def expr():\n"
       "        nonlocal pos\n"
       "        value = term()\n"
       "        while pos < len(tokens) and tokens[pos] in (\"+\", \"-\"):\n"
       "            op = tokens[pos]\n"
       "            pos += 1\n"
       "            right = term()\n"
       "            value = value + right if op == \"+\" else value - right\n"
       "        return value\n"
       "\n"
       "    def term():\n"
       "        nonlocal pos\n"
       "        value = factor()\n"
       "        while pos < len(tokens) and tokens[pos] == \"*\":\n"
       "            pos += 1\n"
       "            value *= factor()\n"
       "        return value\n"
       "\n"
       "    def factor():\n"
       "        nonlocal pos\n"
       "        token = tokens[pos]\n"
       "        pos += 1\n"
       "        if token == \"(\":\n"
       "            value = expr()\n"
       "            pos += 1                     # skip the closing parenthesis\n"
       "            return value\n"
       "        return int(token)\n"
       "\n"
       "    return expr()",
       tests=[("evaluate('2 * (3 + 4) + 5')", 19), ("evaluate('2 - 3 - 4')", -5),
              ("evaluate('2*3+4*5')", 26), ("evaluate('10 - (2 - 3)')", 11), ("evaluate('((7))')", 7),
              ("evaluate('  42 ')", 42), ("evaluate('0')", 0), ("evaluate('100-20-30-40')", 10),
              ("evaluate('2 * 3 * 4 - 5 * 2')", 14), ("evaluate('(1+2)*(3+4)*(5-6)')", -21),
              ("evaluate('(' * 200 + '1' + ')' * 200)", 1),
              ("evaluate(' + '.join(['3 * 2'] * 2000))", 12000)],
       setup="import builtins as _builtins\n"
             "_user_evaluate = evaluate\n"
             "def _no_eval(*args, **kwargs):\n"
             "    raise RuntimeError('eval is not allowed in this exercise')\n"
             "def evaluate(text):\n"
             "    real = _builtins.eval\n"
             "    _builtins.eval = _no_eval\n"
             "    try:\n"
             "        return _user_evaluate(text)\n"
             "    finally:\n"
             "        _builtins.eval = real\n",
       hints=["Split the text into tokens first: numbers, operators and parentheses.",
              "Write three functions, expr, term and factor, that share a position in the token list. factor calls "
              "expr when it sees '('.",
              "Use a loop inside expr and term for repeated operators. Recursing on the right-hand side "
              "(`term() - expr()`) makes subtraction work from right to left."],
       explanation="Each grammar rule becomes one function, and the functions call each other: expr calls term, "
                   "term calls factor, and factor calls expr for a parenthesised part. Precedence comes from the "
                   "nesting: a `*` is handled deeper, inside term, so it is applied first. Left-to-right order "
                   "comes from the loops. Each token is read once, so the cost is O(length), and the recursion is "
                   "as deep as the parentheses are nested.",
       wrong=[("calls eval",
               "def evaluate(text):\n"
               "    return eval(text)"),
              ("treats - as right associative, so 8 - 3 - 2 = 7",
               "def evaluate(text):\n"
               '    for ch in "()+-*":\n'
               '        text = text.replace(ch, f" {ch} ")\n'
               "    tokens = text.split()\n"
               "    pos = 0\n"
               "    def expr():\n"
               "        nonlocal pos\n"
               "        value = term()\n"
               '        if pos < len(tokens) and tokens[pos] in ("+", "-"):\n'
               "            op = tokens[pos]; pos += 1\n"
               "            right = expr()\n"
               '            return value + right if op == "+" else value - right\n'
               "        return value\n"
               "    def term():\n"
               "        nonlocal pos\n"
               "        value = factor()\n"
               '        while pos < len(tokens) and tokens[pos] == "*":\n'
               "            pos += 1\n"
               "            value *= factor()\n"
               "        return value\n"
               "    def factor():\n"
               "        nonlocal pos\n"
               "        t = tokens[pos]; pos += 1\n"
               '        if t == "(":\n'
               "            v = expr(); pos += 1; return v\n"
               "        return int(t)\n"
               "    return expr()"),
              ("no precedence: evaluates * left to right with + and -",
               "def evaluate(text):\n"
               '    for ch in "()+-*":\n'
               '        text = text.replace(ch, f" {ch} ")\n'
               "    tokens = text.split()\n"
               "    pos = 0\n"
               "    def expr():\n"
               "        nonlocal pos\n"
               "        value = factor()\n"
               '        while pos < len(tokens) and tokens[pos] in ("+", "-", "*"):\n'
               "            op = tokens[pos]; pos += 1\n"
               "            r = factor()\n"
               '            value = value + r if op == "+" else value - r if op == "-" else value * r\n'
               "        return value\n"
               "    def factor():\n"
               "        nonlocal pos\n"
               "        t = tokens[pos]; pos += 1\n"
               '        if t == "(":\n'
               "            v = expr(); pos += 1; return v\n"
               "        return int(t)\n"
               "    return expr()"),
              ("reads one character at a time, so multi-digit numbers break",
               "def evaluate(text):\n"
               "    tokens = [c for c in text if not c.isspace()]\n"
               "    pos = 0\n"
               "    def expr():\n"
               "        nonlocal pos\n"
               "        value = term()\n"
               '        while pos < len(tokens) and tokens[pos] in ("+", "-"):\n'
               "            op = tokens[pos]; pos += 1\n"
               "            r = term()\n"
               '            value = value + r if op == "+" else value - r\n'
               "        return value\n"
               "    def term():\n"
               "        nonlocal pos\n"
               "        value = factor()\n"
               '        while pos < len(tokens) and tokens[pos] == "*":\n'
               "            pos += 1\n"
               "            value *= factor()\n"
               "        return value\n"
               "    def factor():\n"
               "        nonlocal pos\n"
               "        t = tokens[pos]; pos += 1\n"
               '        if t == "(":\n'
               "            v = expr(); pos += 1; return v\n"
               "        return int(t)\n"
               "    return expr()")]),
    ch("dsa.recl.flatten_deep", "foundations.recursion.recursion_limits", "Flatten without recursion",
       "intermediate",
       "Write `flatten(items)` that returns the values of a nested list in order, opening only lists (strings and "
       "tuples stay as single values). This time the nesting can be 100,000 levels deep, far past Python's "
       "recursion limit, so use a loop with an explicit stack instead of recursion. Do not change `items`, and do "
       "not raise the recursion limit.",
       "def flatten(items):\n    pass",
       "def flatten(items):\n"
       "    out = []\n"
       "    stack = [iter(items)]                # one iterator per list we are inside\n"
       "    while stack:\n"
       "        for x in stack[-1]:\n"
       "            if isinstance(x, list):\n"
       "                stack.append(iter(x))    # go inside; resume this list later\n"
       "                break\n"
       "            out.append(x)\n"
       "        else:\n"
       "            stack.pop()                  # this list is finished\n"
       "    return out",
       tests=[("flatten([1, [2, [3, 4], []], 'ab', (5, 6)])", [1, 2, 3, 4, 'ab', (5, 6)]),
              ("flatten([])", []), ("flatten([[], [[]], [[], [[]]]])", []),
              ("flatten([[1, 2], [3, [4, 5]], 6])", [1, 2, 3, 4, 5, 6]),
              ("unchanged()", [1, [2, [3]]]),
              ("summary(flatten(deep(100000)))", (100000, 99999, 0)),
              ("summary(flatten(deep_left(100000)))", (100000, 99999, 0)),
              ("summary(flatten([[i, [i + 1]] for i in range(0, 300000, 2)]))", (300000, 0, 299999))],
       setup="import sys as _sys\n"
             "_sys.setrecursionlimit(1000)\n"
             "def _blocked(limit):\n"
             "    raise RuntimeError('raising the recursion limit is not allowed in this exercise')\n"
             "_sys.setrecursionlimit = _blocked\n"
             "def deep(n):\n"
             "    item = []\n"
             "    for i in range(n):\n"
             "        item = [i, item]\n"
             "    return item\n"
             "def deep_left(n):\n"
             "    item = []\n"
             "    for i in range(n - 1, -1, -1):\n"
             "        item = [item, i]\n"
             "    return item\n"
             "def summary(values):\n"
             "    return len(values), values[0], values[-1]\n"
             "def unchanged():\n"
             "    data = [1, [2, [3]]]\n"
             "    flatten(data)\n"
             "    return data\n",
       hints=["Keep a stack of the lists you are inside, and a position in each (an iterator does both).",
              "When you meet a list, push it and continue from its first item; when a list runs out, pop it and "
              "carry on with the list below.",
              "A stack of plain items also works if you push a list's items in reverse order, so that the first "
              "item is popped first."],
       explanation="The call stack of the recursive version becomes a list of iterators: each iterator remembers "
                   "how far through its list we are, exactly what a stack frame remembered. Every value and every "
                   "list is pushed and popped once, so the time is O(total items) and the extra memory is "
                   "O(nesting depth). The recursive version fails at a few hundred levels, and pushing items "
                   "without reversing them returns the values in the wrong order.",
       wrong=[("recursive, fails at 100,000 levels",
               "def flatten(items):\n"
               "    out = []\n"
               "    for x in items:\n"
               "        if isinstance(x, list):\n"
               "            out.extend(flatten(x))\n"
               "        else:\n"
               "            out.append(x)\n"
               "    return out"),
              ("raises the recursion limit inside the function",
               "import sys\n"
               "def flatten(items):\n"
               "    sys.setrecursionlimit(10 ** 6)\n"
               "    out = []\n"
               "    for x in items:\n"
               "        if isinstance(x, list):\n"
               "            out.extend(flatten(x))\n"
               "        else:\n"
               "            out.append(x)\n"
               "    return out"),
              ("raises the recursion limit at import time",
               "import sys\n"
               "sys.setrecursionlimit(10 ** 6)\n"
               "def flatten(items):\n"
               "    out = []\n"
               "    for x in items:\n"
               "        if isinstance(x, list):\n"
               "            out.extend(flatten(x))\n"
               "        else:\n"
               "            out.append(x)\n"
               "    return out"),
              ("stack without reversing, so the order comes out backwards",
               "def flatten(items):\n"
               "    out, stack = [], list(items)\n"
               "    while stack:\n"
               "        x = stack.pop()\n"
               "        if isinstance(x, list):\n"
               "            stack.extend(x)\n"
               "        else:\n"
               "            out.append(x)\n"
               "    return out"),
              ("pops from the front of the caller's lists, destroying the input",
               "def flatten(items):\n"
               "    out, stack = [], [items]\n"
               "    while stack:\n"
               "        x = stack[-1]\n"
               "        if not x:\n"
               "            stack.pop(); continue\n"
               "        first = x.pop(0)\n"
               "        if isinstance(first, list):\n"
               "            stack.append(first)\n"
               "        else:\n"
               "            out.append(first)\n"
               "    return out")]),
    ch("dsa.recl.height", "foundations.recursion.recursion_limits", "Height of a deep tree",
       "intermediate",
       "A binary tree is `None` (empty) or a tuple `(value, left, right)` whose `left` and `right` are trees. Write "
       "`height(tree)`, the number of nodes on the longest path from the root down to a leaf: 0 for an empty tree, "
       "1 for a single node.\n\n"
       "Some test trees are one long path of 100,000 nodes, so do not use recursion and do not raise the recursion "
       "limit: keep your own stack of (node, depth) pairs, or process the tree level by level.",
       "def height(tree):\n    pass",
       "def height(tree):\n"
       "    best = 0\n"
       "    stack = [(tree, 1)]                  # each node with its depth\n"
       "    while stack:\n"
       "        node, depth = stack.pop()\n"
       "        if node is not None:\n"
       "            best = max(best, depth)\n"
       "            _, left, right = node\n"
       "            stack.append((left, depth + 1))\n"
       "            stack.append((right, depth + 1))\n"
       "    return best",
       tests=[("height(None)", 0), ("height(('a', None, None))", 1),
              ("height(('A', ('B', ('D', None, None), ('E', None, None)), ('C', None, ('F', None, None))))", 3),
              ("height(full(10))", 10), ("height(path(100000, 'left'))", 100000),
              ("height(path(100000, 'right'))", 100000), ("height(path(60000, 'zigzag'))", 60000),
              ("height((1, path(5, 'left'), path(40000, 'right')))", 40001)],
       setup="import sys as _sys\n"
             "_sys.setrecursionlimit(1000)\n"
             "def _blocked(limit):\n"
             "    raise RuntimeError('raising the recursion limit is not allowed in this exercise')\n"
             "_sys.setrecursionlimit = _blocked\n"
             "def full(levels):\n"
             "    tree = None\n"
             "    for k in range(levels):\n"
             "        tree = (k, tree, tree)\n"
             "    return tree\n"
             "def path(n, shape):\n"
             "    tree = None\n"
             "    for k in range(n):\n"
             "        go_left = shape == 'left' or (shape == 'zigzag' and k % 2 == 0)\n"
             "        tree = (k, tree, None) if go_left else (k, None, tree)\n"
             "    return tree\n",
       hints=["Push the root with depth 1. When you pop a node, its children get its depth plus one.",
              "Remember the largest depth of any real node you pop; skip `None` children.",
              "A queue processed one level at a time also works: count the levels until the queue is empty."],
       explanation="The recursive one-liner `1 + max(height(left), height(right))` is correct, but on a path of "
                   "100,000 nodes it needs 100,000 nested calls and raises RecursionError. Carrying the depth with "
                   "each node on an explicit stack visits every node once, O(n) time, and the stack holds at most "
                   "about one entry per level plus the waiting siblings. Counting edges instead of nodes gives an "
                   "answer one too small.",
       wrong=[("recursive, fails on a 50,000-node path",
               "def height(tree):\n"
               "    if tree is None:\n"
               "        return 0\n"
               "    return 1 + max(height(tree[1]), height(tree[2]))"),
              ("counts edges instead of nodes",
               "def height(tree):\n"
               "    if tree is None:\n"
               "        return 0\n"
               "    best, stack = 0, [(tree, 0)]\n"
               "    while stack:\n"
               "        node, d = stack.pop()\n"
               "        if node is not None:\n"
               "            best = max(best, d)\n"
               "            stack.append((node[1], d + 1)); stack.append((node[2], d + 1))\n"
               "    return best"),
              ("follows one child only",
               "def height(tree):\n"
               "    n = 0\n"
               "    while tree is not None:\n"
               "        n += 1\n"
               "        tree = tree[1] if tree[1] is not None else tree[2]\n"
               "    return n")]),
    ch("dsa.recl.postorder", "foundations.recursion.recursion_limits", "Post-order without recursion",
       "advanced",
       "Using the same trees (`None` or `(value, left, right)`), write `postorder(tree)` that returns the list of "
       "values in **post-order**: the left subtree, then the right subtree, then the node itself. Do it with a loop "
       "and an explicit stack (the tests include paths of 50,000 nodes), without raising the recursion limit.\n\n"
       "This is harder than pre-order, because the node's own value comes *after* the work on its children.",
       "def postorder(tree):\n    pass",
       "def postorder(tree):\n"
       "    out = []\n"
       "    stack = [(tree, False)]              # (node, children already handled?)\n"
       "    while stack:\n"
       "        node, children_done = stack.pop()\n"
       "        if node is None:\n"
       "            continue\n"
       "        value, left, right = node\n"
       "        if children_done:\n"
       "            out.append(value)            # the work that came after the recursive calls\n"
       "        else:\n"
       "            stack.append((node, True))   # come back to this node after its children\n"
       "            stack.append((right, False))\n"
       "            stack.append((left, False))  # pushed last, so handled first\n"
       "    return out",
       tests=[("postorder(None)", []), ("postorder(('x', None, None))", ['x']),
              ("postorder(('A', ('B', ('D', None, None), ('E', None, None)), ('C', None, ('F', None, None))))",
               ['D', 'E', 'B', 'F', 'C', 'A']),
              ("matches_reference(12)", True),
              ("ends(postorder(path(50000, 'left')))", (50000, 0, 49999)),
              ("ends(postorder(path(50000, 'right')))", (50000, 0, 49999)),
              ("ends(postorder(path(50000, 'zigzag')))", (50000, 0, 49999)),
              ("postorder(('r', path(3, 'right'), path(2, 'left')))", [0, 1, 2, 0, 1, 'r'])],
       setup="import sys as _sys\n"
             "_sys.setrecursionlimit(1000)\n"
             "def _blocked(limit):\n"
             "    raise RuntimeError('raising the recursion limit is not allowed in this exercise')\n"
             "_sys.setrecursionlimit = _blocked\n"
             "_counter = [0]\n"
             "def full(levels):\n"
             "    if levels == 0:\n"
             "        return None\n"
             "    left, right = full(levels - 1), full(levels - 1)\n"
             "    _counter[0] += 1\n"
             "    return (_counter[0], left, right)\n"
             "def reference(node):\n"
             "    if node is None:\n"
             "        return []\n"
             "    return reference(node[1]) + reference(node[2]) + [node[0]]\n"
             "def matches_reference(levels):\n"
             "    tree = full(levels)\n"
             "    return postorder(tree) == reference(tree)\n"
             "def path(n, shape):\n"
             "    tree = None\n"
             "    for k in range(n):\n"
             "        go_left = shape == 'left' or (shape == 'zigzag' and k % 2 == 0)\n"
             "        tree = (k, tree, None) if go_left else (k, None, tree)\n"
             "    return tree\n"
             "def ends(values):\n"
             "    return len(values), values[0], values[-1]\n",
       hints=["Push each node twice: once to expand it, and once, marked as done, to output its value.",
              "When you expand a node, push (node, True) first, then the right child, then the left child, so the "
              "left subtree comes off the stack first.",
              "Another way: collect values in the order node, right, left with a plain stack, then reverse the list."],
       explanation="A recursive call that has more work to do after its children return is simulated by pushing "
                   "the node back with a flag before pushing the children. Each node is pushed twice and popped "
                   "twice, so the time is O(n). Outputting a value the first time a node is popped gives pre-order "
                   "instead, and pushing the left child before the right one swaps the subtrees.",
       wrong=[("returns preorder",
               "def postorder(tree):\n"
               "    out, stack = [], [tree]\n"
               "    while stack:\n"
               "        node = stack.pop()\n"
               "        if node is not None:\n"
               "            out.append(node[0]); stack.append(node[2]); stack.append(node[1])\n"
               "    return out"),
              ("pushes the children in the wrong order (right before left)",
               "def postorder(tree):\n"
               "    out, stack = [], [(tree, False)]\n"
               "    while stack:\n"
               "        node, done = stack.pop()\n"
               "        if node is None:\n"
               "            continue\n"
               "        if done:\n"
               "            out.append(node[0])\n"
               "        else:\n"
               "            stack.append((node, True)); stack.append((node[1], False)); stack.append((node[2], False))\n"
               "    return out"),
              ("recursive, fails on a 50,000-node path",
               "def postorder(tree):\n"
               "    if tree is None:\n"
               "        return []\n"
               "    return postorder(tree[1]) + postorder(tree[2]) + [tree[0]]")]),
    # ---- GCD, LCM and Primes ----
    ch("dsa.nt.gcd", "foundations.math_for_dsa.number_theory", "Euclid's algorithm", "beginner",
       "Write `gcd(a, b)` for whole numbers `a, b >= 0`: the largest number that divides both. By "
       "convention `gcd(a, 0)` is `a`, and `gcd(0, 0)` is 0. Do not use `math.gcd`.\n\n"
       "Use Euclid's algorithm. One test counts the `%`, `//` and `-` operations your code does on the "
       "numbers: at most 5 per decimal digit of the smaller number, plus 2. Another test uses numbers with "
       "20 digits.",
       "def gcd(a, b):\n"
       "    pass",
       "def gcd(a, b):\n"
       "    while b:\n"
       "        a, b = b, a % b      # gcd(a, b) = gcd(b, a mod b)\n"
       "    return a",
       tests=[("gcd(48, 18)", 6),
              ("gcd(18, 48)", 6),
              ("gcd(17, 13)", 1),
              ("gcd(0, 5)", 5),
              ("gcd(5, 0)", 5),
              ("gcd(0, 0)", 0),
              ("gcd(7, 7)", 7),
              ("few_steps(1346269, 832040)", True),
              ("few_steps(10**6, 3)", True),
              ("few_steps(10**12, 10**12 - 1)", True),
              ("gcd(1, 10**9)", 1),
              ("gcd(10**18, 10**9)", 1000000000),
              ("gcd(2**64, 6**20)", 1048576),
              ("gcd(12345678901234567890, 98765432109876543210)", 900000000090)],
       setup="class _Num(int):\n"
             '    """An int that counts %, //, divmod and - so a test can check how much work your code did."""\n'
             "    ops = 0\n"
             "    def _count(self, v):\n"
             "        _Num.ops += 1\n"
             "        return _Num(v)\n"
             "    def __mod__(self, o): return self._count(int.__mod__(self, o))\n"
             "    def __rmod__(self, o): return self._count(int.__rmod__(self, o))\n"
             "    def __floordiv__(self, o): return self._count(int.__floordiv__(self, o))\n"
             "    def __rfloordiv__(self, o): return self._count(int.__rfloordiv__(self, o))\n"
             "    def __sub__(self, o): return self._count(int.__sub__(self, o))\n"
             "    def __rsub__(self, o): return self._count(int.__rsub__(self, o))\n"
             "    def __divmod__(self, o):\n"
             "        q, r = int.__divmod__(self, o)\n"
             "        _Num.ops += 1\n"
             "        return _Num(q), _Num(r)\n"
             "    def __rdivmod__(self, o):\n"
             "        q, r = int.__rdivmod__(self, o)\n"
             "        _Num.ops += 1\n"
             "        return _Num(q), _Num(r)\n"
             "\n"
             "import math as _math\n"
             "_user_gcd = gcd\n"
             "def _no_gcd(*args):\n"
             '    raise RuntimeError("math.gcd is not allowed in this exercise")\n'
             "def gcd(a, b):\n"
             "    real = _math.gcd\n"
             "    _math.gcd = _no_gcd\n"
             "    try:\n"
             "        return _user_gcd(a, b)\n"
             "    finally:\n"
             "        _math.gcd = real\n"
             "def few_steps(a, b):\n"
             "    _Num.ops = 0\n"
             "    got = gcd(_Num(a), _Num(b))\n"
             "    limit = 5 * len(str(min(a, b))) + 2\n"
             "    return got == _math.gcd(a, b) and _Num.ops <= limit",
       hints=["Any number that divides both `a` and `b` also divides `a - b`, and so `a % b`.",
              "Replace the pair `(a, b)` with `(b, a % b)` until `b` is 0. Then `a` is the answer.",
              "Subtracting the smaller number again and again is correct but can take millions of steps: "
              "`gcd(10**6, 3)` needs 333,335 subtractions."],
       explanation="Every common divisor of `a` and `b` also divides `a % b = a - qb`, and the other way "
                   "round, so `gcd(a, b) = gcd(b, a % b)`. The remainder is smaller than `b`, and at least "
                   "every two steps the larger number is halved, so the loop runs O(log min(a, b)) times. "
                   "Lame's theorem gives the exact bound: at most 5 steps per decimal digit of the smaller "
                   "number, reached by consecutive Fibonacci numbers.",
       wrong=[("subtracts the smaller number from the larger, O(a / b) steps",
               "def gcd(a, b):\n"
               "    if a == 0 or b == 0:\n"
               "        return a + b\n"
               "    while a != b:\n"
               "        if a > b:\n"
               "            a = a - b\n"
               "        else:\n"
               "            b = b - a\n"
               "    return a"),
              ("tries every candidate down from min(a, b)",
               "def gcd(a, b):\n"
               "    if a == 0 or b == 0:\n"
               "        return a + b\n"
               "    for d in range(min(a, b), 0, -1):\n"
               "        if a % d == 0 and b % d == 0:\n"
               "            return d"),
              ("returns b at the end, which is always 0",
               "def gcd(a, b):\n"
               "    while b:\n"
               "        a, b = b, a % b\n"
               "    return b"),
              ("loops on a % b, so gcd(5, 0) divides by zero",
               "def gcd(a, b):\n"
               "    while a % b:\n"
               "        a, b = b, a % b\n"
               "    return b")]),
    ch("dsa.nt.prime_counts", "foundations.math_for_dsa.number_theory", "Count primes for many queries", "intermediate",
       "Given a list `queries` of whole numbers between 0 and 1,000,000, return a list with the number of "
       "primes less than or equal to each query, in order. For `[10, 2, 1]` the answer is `[4, 1, 0]`: the "
       "primes up to 10 are 2, 3, 5 and 7.\n\n"
       "One test has 100,000 queries. Do the expensive work once: build a Sieve of Eratosthenes up to the "
       "largest query, then answer each query from a table.",
       "def prime_counts(queries):\n"
       "    pass",
       "def prime_counts(queries):\n"
       "    if not queries:\n"
       "        return []\n"
       "    n = max(queries)\n"
       "    is_prime = [True] * (n + 1)\n"
       "    is_prime[0] = False\n"
       "    if n >= 1:\n"
       "        is_prime[1] = False\n"
       "    p = 2\n"
       "    while p * p <= n:\n"
       "        if is_prime[p]:\n"
       "            for m in range(p * p, n + 1, p):\n"
       "                is_prime[m] = False\n"
       "        p += 1\n"
       "    count = [0] * (n + 1)          # count[k] = number of primes <= k\n"
       "    running = 0\n"
       "    for k in range(n + 1):\n"
       "        running += is_prime[k]\n"
       "        count[k] = running\n"
       "    return [count[q] for q in queries]",
       tests=[("prime_counts([10, 2, 1])", [4, 1, 0]),
              ("prime_counts([0, 1, 2, 3, 4, 5])", [0, 0, 1, 2, 2, 3]),
              ("prime_counts([])", []),
              ("prime_counts([49, 50, 97, 100])", [15, 15, 25, 25]),
              ("prime_counts([1000, 7919, 7920])", [168, 1000, 1000]),
              ("prime_counts([10**6])", [78498]),
              ("checksum(prime_counts(many_queries(100000)))", (100000, 628909410))],
       setup="def many_queries(q):\n"
             "    return [(i * 7919) % 1_000_001 for i in range(q)]\n"
             "def checksum(counts):\n"
             "    return len(counts), sum((k + 1) * v for k, v in enumerate(counts)) % 1_000_000_007",
       hints=["Counting primes separately for each query repeats almost all of the work 100,000 times.",
              "Sieve once up to `max(queries)`. Cross out the multiples of each prime p, starting at p * p.",
              "Turn the sieve into a running count: `count[k]` is the number of primes up to k. Each query "
              "is then one list lookup."],
       explanation="The sieve up to n costs O(n log log n), and the running count costs O(n). After that "
                   "each query is O(1), so the total is O(n log log n + q). Sieving or trial-dividing again "
                   "for every query costs at least O(n) per query: about 10^11 steps for this test. "
                   "Starting each prime's crossing out at p * p is safe because smaller multiples of p have "
                   "a smaller prime factor and are already crossed out.",
       wrong=[("sieves again for every query",
               "def prime_counts(queries):\n"
               "    out = []\n"
               "    for q in queries:\n"
               "        is_prime = [True] * (q + 1)\n"
               "        is_prime[0] = False\n"
               "        if q >= 1:\n"
               "            is_prime[1] = False\n"
               "        p = 2\n"
               "        while p * p <= q:\n"
               "            if is_prime[p]:\n"
               "                for m in range(p * p, q + 1, p):\n"
               "                    is_prime[m] = False\n"
               "            p += 1\n"
               "        out.append(sum(is_prime))\n"
               "    return out", "timeout"),
              ("counts primes below the query, not up to it",
               "def prime_counts(queries):\n"
               "    if not queries:\n"
               "        return []\n"
               "    n = max(queries)\n"
               "    is_prime = [True] * (n + 1)\n"
               "    is_prime[0] = False\n"
               "    if n >= 1:\n"
               "        is_prime[1] = False\n"
               "    p = 2\n"
               "    while p * p <= n:\n"
               "        if is_prime[p]:\n"
               "            for m in range(p * p, n + 1, p):\n"
               "                is_prime[m] = False\n"
               "        p += 1\n"
               "    count = [0] * (n + 1)\n"
               "    running = 0\n"
               "    for k in range(n + 1):\n"
               "        count[k] = running\n"
               "        running += is_prime[k]\n"
               "    return [count[q] for q in queries]"),
              ("stops the sieve at p * p < n, so it misses squares such as 4 and 49",
               "def prime_counts(queries):\n"
               "    if not queries:\n"
               "        return []\n"
               "    n = max(queries)\n"
               "    is_prime = [True] * (n + 1)\n"
               "    is_prime[0] = False\n"
               "    if n >= 1:\n"
               "        is_prime[1] = False\n"
               "    p = 2\n"
               "    while p * p < n:\n"
               "        if is_prime[p]:\n"
               "            for m in range(p * p, n, p):\n"
               "                is_prime[m] = False\n"
               "        p += 1\n"
               "    count = [0] * (n + 1)\n"
               "    running = 0\n"
               "    for k in range(n + 1):\n"
               "        running += is_prime[k]\n"
               "        count[k] = running\n"
               "    return [count[q] for q in queries]"),
              ("counts 1 as a prime",
               "def prime_counts(queries):\n"
               "    if not queries:\n"
               "        return []\n"
               "    n = max(queries)\n"
               "    is_prime = [True] * (n + 1)\n"
               "    is_prime[0] = False\n"
               "    p = 2\n"
               "    while p * p <= n:\n"
               "        if is_prime[p]:\n"
               "            for m in range(p * p, n + 1, p):\n"
               "                is_prime[m] = False\n"
               "        p += 1\n"
               "    count = [0] * (n + 1)\n"
               "    running = 0\n"
               "    for k in range(n + 1):\n"
               "        running += is_prime[k]\n"
               "        count[k] = running\n"
               "    return [count[q] for q in queries]")]),
    ch("dsa.nt.factorise", "foundations.math_for_dsa.number_theory", "Prime factorisation", "beginner",
       "Return the prime factors of the whole number `n >= 1` as a list in increasing order, each repeated "
       "as often as it divides `n`. For `360` the answer is `[2, 2, 2, 3, 3, 5]`, and for `1` it is `[]`.\n\n"
       "Use trial division, and only try divisors up to the square root of what is left. One test counts "
       "the `%`, `//` and `divmod` operations on `n` for the prime 1,000,003: at most 2 per whole number up "
       "to its square root, plus 10. Another factorises a 12-digit number.",
       "def factorise(n):\n"
       "    pass",
       "def factorise(n):\n"
       "    factors = []\n"
       "    d = 2\n"
       "    while d * d <= n:\n"
       "        while n % d == 0:\n"
       "            factors.append(d)\n"
       "            n //= d\n"
       "        d += 1\n"
       "    if n > 1:                 # no factor up to its square root: what is left is prime\n"
       "        factors.append(n)\n"
       "    return factors",
       tests=[("factorise(1)", []),
              ("factorise(2)", [2]),
              ("factorise(12)", [2, 2, 3]),
              ("factorise(360)", [2, 2, 2, 3, 3, 5]),
              ("factorise(97)", [97]),
              ("factorise(49)", [7, 7]),
              ("factorise(2**20)", [2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2]),
              ("factorise(3 * 5 * 7 * 11 * 13 * 17)", [3, 5, 7, 11, 13, 17]),
              ("few_divisions(1_000_003)", True),
              ("factorise(600851475143)", [71, 839, 1471, 6857]),
              ("factorise(999983 * 1000003)", [999983, 1000003]),
              ("factorise(2**31 - 1)", [2147483647])],
       setup="class _Num(int):\n"
             '    """An int that counts %, //, divmod and - so a test can check how much work your code did."""\n'
             "    ops = 0\n"
             "    def _count(self, v):\n"
             "        _Num.ops += 1\n"
             "        return _Num(v)\n"
             "    def __mod__(self, o): return self._count(int.__mod__(self, o))\n"
             "    def __rmod__(self, o): return self._count(int.__rmod__(self, o))\n"
             "    def __floordiv__(self, o): return self._count(int.__floordiv__(self, o))\n"
             "    def __rfloordiv__(self, o): return self._count(int.__rfloordiv__(self, o))\n"
             "    def __sub__(self, o): return self._count(int.__sub__(self, o))\n"
             "    def __rsub__(self, o): return self._count(int.__rsub__(self, o))\n"
             "    def __divmod__(self, o):\n"
             "        q, r = int.__divmod__(self, o)\n"
             "        _Num.ops += 1\n"
             "        return _Num(q), _Num(r)\n"
             "    def __rdivmod__(self, o):\n"
             "        q, r = int.__rdivmod__(self, o)\n"
             "        _Num.ops += 1\n"
             "        return _Num(q), _Num(r)\n"
             "\n"
             "import math as _math\n"
             "def few_divisions(n):\n"
             "    _Num.ops = 0\n"
             "    got = factorise(_Num(n))\n"
             "    return got == [n] and _Num.ops <= 2 * _math.isqrt(n) + 10",
       hints=["Divide out each factor as many times as it goes before moving on, so 12 gives 2, 2 and then "
              "3.",
              "Stop when `d * d > n`: a number with no factor up to its square root is prime.",
              "When the loop ends, whatever is left above 1 is the last prime factor. Forgetting it loses 7 "
              "from 14."],
       explanation="Trying d = 2, 3, 4, ... and dividing out each factor as often as it goes leaves only "
                   "prime factors, because by the time d reaches a composite number its prime factors have "
                   "already been divided out. If n has no factor up to its square root, it is prime, so the "
                   "loop stops at d * d > n and the leftover is added. That is O(sqrt(n)) divisions in the "
                   "worst case: about 1,000 for 1,000,003, where trying every d up to n would take a "
                   "million.",
       wrong=[("forgets the prime that is left after the loop",
               "def factorise(n):\n"
               "    factors = []\n"
               "    d = 2\n"
               "    while d * d <= n:\n"
               "        while n % d == 0:\n"
               "            factors.append(d)\n"
               "            n //= d\n"
               "        d += 1\n"
               "    return factors"),
              ("divides each factor out only once",
               "def factorise(n):\n"
               "    factors = []\n"
               "    d = 2\n"
               "    while d * d <= n:\n"
               "        if n % d == 0:\n"
               "            factors.append(d)\n"
               "            n //= d\n"
               "        d += 1\n"
               "    if n > 1:\n"
               "        factors.append(n)\n"
               "    return factors"),
              ("tries every d up to n, a million divisions for a prime near a million",
               "def factorise(n):\n"
               "    factors = []\n"
               "    d = 2\n"
               "    while d <= n:\n"
               "        while n % d == 0:\n"
               "            factors.append(d)\n"
               "            n //= d\n"
               "        d += 1\n"
               "    return factors"),
              ("stops at d * d < n, so 49 comes out as [49]",
               "def factorise(n):\n"
               "    factors = []\n"
               "    d = 2\n"
               "    while d * d < n:\n"
               "        while n % d == 0:\n"
               "            factors.append(d)\n"
               "            n //= d\n"
               "        d += 1\n"
               "    if n > 1:\n"
               "        factors.append(n)\n"
               "    return factors")]),
    # ---- Modular Arithmetic ----
    ch("dsa.mod.power_mod", "foundations.math_for_dsa.modular_arithmetic", "Fast modular power", "beginner",
       "Write `power_mod(a, n, m)` that returns `a` to the power `n`, modulo `m`, for whole numbers `a >= "
       "0`, `n >= 0` and `m >= 1`. Treat `0` to the power `0` as 1, so `power_mod(0, 0, 5)` is 1, and "
       "remember that every number is 0 modulo 1. Do not use `pow` or `**`.\n\n"
       "Use repeated squaring. One test counts the multiplications and `%` operations on `a` and `m`: at "
       "most 4 per bit of `n`, plus 9. Another uses an exponent of 10^18.",
       "def power_mod(a, n, m):\n"
       "    pass",
       "def power_mod(a, n, m):\n"
       "    result = 1 % m              # 1 % m is 0 when m is 1\n"
       "    base = a % m\n"
       "    while n > 0:\n"
       "        if n % 2 == 1:          # this binary digit of n is 1\n"
       "            result = result * base % m\n"
       "        base = base * base % m  # a, a^2, a^4, a^8, ... modulo m\n"
       "        n //= 2\n"
       "    return result",
       tests=[("power_mod(2, 10, 1000)", 24),
              ("power_mod(3, 0, 7)", 1),
              ("power_mod(5, 0, 1)", 0),
              ("power_mod(0, 0, 5)", 1),
              ("power_mod(0, 5, 7)", 0),
              ("power_mod(10**20, 3, 97)", 47),
              ("power_mod(4, 13, 497)", 445),
              ("few_mults(3, 100_003, 10**9 + 7)", True),
              ("few_mults(12345, 2**40 - 1, 998244353)", True),
              ("power_mod(7, 10**18, 10**9 + 7)", 259616729),
              ("power_mod(123456789, 987654321, 1_000_000_007)", 652541198),
              ("power_mod(2, 10**100, 10**9 + 9)", 95895988)],
       setup="import builtins as _builtins\n"
             "class _Num(int):\n"
             '    """An int that counts * and %, so a test can check how much work your code did."""\n'
             "    ops = 0\n"
             "    def _count(self, v):\n"
             "        _Num.ops += 1\n"
             "        return _Num(v)\n"
             "    def __mul__(self, o): return self._count(int.__mul__(self, o))\n"
             "    def __rmul__(self, o): return self._count(int.__rmul__(self, o))\n"
             "    def __mod__(self, o): return self._count(int.__mod__(self, o))\n"
             "    def __rmod__(self, o): return self._count(int.__rmod__(self, o))\n"
             '    def __pow__(self, *args): raise RuntimeError("use repeated squaring, not ** or pow")\n'
             '    def __rpow__(self, *args): raise RuntimeError("use repeated squaring, not ** or pow")\n'
             "_user_power_mod = power_mod\n"
             "def _no_pow(*args):\n"
             '    raise RuntimeError("pow is not allowed in this exercise")\n'
             "def power_mod(a, n, m):\n"
             "    real = _builtins.pow\n"
             "    _builtins.pow = _no_pow\n"
             "    try:\n"
             "        return _user_power_mod(a, n, m)\n"
             "    finally:\n"
             "        _builtins.pow = real\n"
             "def few_mults(a, n, m):\n"
             "    _Num.ops = 0\n"
             "    got = power_mod(_Num(a), n, _Num(m))\n"
             "    return got == pow(a, n, m) and _Num.ops <= 4 * n.bit_length() + 9",
       hints=["Multiplying by `a` n times is n steps: a billion steps for n = 10^9.",
              "Square the base each step (a, a^2, a^4, ...) and multiply it into the result when the "
              "matching binary digit of n is 1.",
              "Take `% m` after every multiplication so the numbers never grow beyond m squared. Start the "
              "result at `1 % m`, not 1."],
       explanation="Writing n in binary, a^n is the product of a^(2^i) over the 1 digits of n. Squaring the "
                   "base once per digit and multiplying it in when the digit is 1 takes at most 2 "
                   "multiplications per binary digit, so O(log n) in total: about 120 for n = 10^18 instead "
                   "of 10^18. Reducing modulo m after each multiplication keeps every number below m "
                   "squared. Python's built-in `pow(a, n, m)` does the same thing.",
       wrong=[("multiplies by a, n times",
               "def power_mod(a, n, m):\n"
               "    result = 1 % m\n"
               "    for _ in range(n):\n"
               "        result = result * a % m\n"
               "    return result"),
              ("starts the result at 1, so power_mod(5, 0, 1) returns 1",
               "def power_mod(a, n, m):\n"
               "    result = 1\n"
               "    base = a % m\n"
               "    while n > 0:\n"
               "        if n % 2 == 1:\n"
               "            result = result * base % m\n"
               "        base = base * base % m\n"
               "        n //= 2\n"
               "    return result"),
              ("calls itself twice on n // 2, so it makes about 2n calls",
               "def power_mod(a, n, m):\n"
               "    if n == 0:\n"
               "        return 1 % m\n"
               "    result = power_mod(a, n // 2, m) * power_mod(a, n // 2, m) % m\n"
               "    if n % 2 == 1:\n"
               "        result = result * a % m\n"
               "    return result"),
              ("uses ** and reduces only at the end",
               "def power_mod(a, n, m):\n"
               "    return a ** n % m")]),
    ch("dsa.mod.inverse", "foundations.math_for_dsa.modular_arithmetic", "Modular inverse", "intermediate",
       "Write `mod_inverse(a, m)` for whole numbers `a >= 0` and `m >= 2`. Return the `x` with `0 <= x < m` "
       "and `a * x % m == 1`, or `-1` if there is none. `m` need not be prime: 3 has the inverse 7 modulo "
       "10, and 2 has no inverse modulo 4. Do not use `pow`.\n\n"
       "Use the extended Euclidean algorithm. One test counts the `%`, `//` and `divmod` operations on `a` "
       "and `m`: at most 10 per decimal digit of `m`, plus 10.",
       "def mod_inverse(a, m):\n"
       "    pass",
       "def mod_inverse(a, m):\n"
       "    # keep old_r = old_x * a (mod m) and r = x * a (mod m) while running Euclid on (a, m)\n"
       "    old_r, r = a % m, m\n"
       "    old_x, x = 1, 0\n"
       "    while r:\n"
       "        q = old_r // r\n"
       "        old_r, r = r, old_r - q * r\n"
       "        old_x, x = x, old_x - q * x\n"
       "    if old_r != 1:              # gcd(a, m) is not 1: no inverse\n"
       "        return -1\n"
       "    return old_x % m",
       tests=[("mod_inverse(3, 7)", 5),
              ("mod_inverse(3, 10)", 7),
              ("mod_inverse(2, 4)", -1),
              ("mod_inverse(17, 3120)", 2753),
              ("mod_inverse(1, 2)", 1),
              ("mod_inverse(0, 5)", -1),
              ("mod_inverse(10, 7)", 5),
              ("mod_inverse(6, 9)", -1),
              ("mod_inverse(7, 7)", -1),
              ("few_ops(2, 1_000_003)", True),
              ("few_ops(123456789, 10**12 + 39)", True),
              ("mod_inverse(10**18 + 3, 10**18 + 9)", 166666666666666668),
              ("mod_inverse(2**61 - 2, 2**61 - 1)", 2305843009213693950)],
       setup="import builtins as _builtins, math as _math\n"
             "class _Num(int):\n"
             '    """An int that counts %, // and divmod, so a test can check how much work your code did."""\n'
             "    ops = 0\n"
             "    def _count(self, v):\n"
             "        _Num.ops += 1\n"
             "        return _Num(v)\n"
             "    def __mod__(self, o): return self._count(int.__mod__(self, o))\n"
             "    def __rmod__(self, o): return self._count(int.__rmod__(self, o))\n"
             "    def __floordiv__(self, o): return self._count(int.__floordiv__(self, o))\n"
             "    def __rfloordiv__(self, o): return self._count(int.__rfloordiv__(self, o))\n"
             "    def __divmod__(self, o):\n"
             "        _Num.ops += 1\n"
             "        q, r = int.__divmod__(self, o)\n"
             "        return _Num(q), _Num(r)\n"
             "    def __rdivmod__(self, o):\n"
             "        _Num.ops += 1\n"
             "        q, r = int.__rdivmod__(self, o)\n"
             "        return _Num(q), _Num(r)\n"
             "    def __sub__(self, o): return _Num(int.__sub__(self, o))\n"
             "    def __rsub__(self, o): return _Num(int.__rsub__(self, o))\n"
             "    def __mul__(self, o): return _Num(int.__mul__(self, o))\n"
             "    def __rmul__(self, o): return _Num(int.__rmul__(self, o))\n"
             "_user_mod_inverse = mod_inverse\n"
             "def _no_pow(*args):\n"
             '    raise RuntimeError("pow is not allowed in this exercise")\n'
             "def mod_inverse(a, m):\n"
             "    real = _builtins.pow\n"
             "    _builtins.pow = _no_pow\n"
             "    try:\n"
             "        return _user_mod_inverse(a, m)\n"
             "    finally:\n"
             "        _builtins.pow = real\n"
             "def few_ops(a, m):\n"
             "    _Num.ops = 0\n"
             "    got = mod_inverse(_Num(a), _Num(m))\n"
             "    good = (got == -1) if _math.gcd(a, m) != 1 else (0 <= got < m and a * got % m == 1)\n"
             "    return good and _Num.ops <= 10 * len(str(m)) + 10",
       hints=["Trying every x from 1 to m - 1 works, but for m near 10^12 that is a trillion tries.",
              "The extended Euclidean algorithm finds x and y with a*x + m*y = gcd(a, m). If the gcd is 1, "
              "then a*x is 1 modulo m.",
              "Fermat's a^(m-2) only works when m is prime. Here m can be 10, so use the extended "
              "algorithm, and finish with `x % m` because x can be negative."],
       explanation="Euclid's algorithm on (a, m) can carry along, for each remainder r, a number x with r "
                   "equal to x * a modulo m. When the remainder reaches gcd(a, m), its x is the answer if "
                   "the gcd is 1; otherwise a*x is always a multiple of the gcd plus a multiple of m, so it "
                   "can never be 1 and there is no inverse. The loop runs O(log m) times, like Euclid. The "
                   "x it finds can be negative, so the answer is `x % m`.",
       wrong=[("tries every x from 1 to m - 1",
               "def mod_inverse(a, m):\n"
               "    for x in range(1, m):\n"
               "        if a * x % m == 1:\n"
               "            return x\n"
               "    return -1"),
              ("uses Fermat's a^(m-2), which needs a prime m",
               "def mod_inverse(a, m):\n"
               "    result, base, n = 1 % m, a % m, m - 2\n"
               "    while n > 0:\n"
               "        if n % 2 == 1:\n"
               "            result = result * base % m\n"
               "        base = base * base % m\n"
               "        n //= 2\n"
               "    return result if a * result % m == 1 else -1"),
              ("returns the coefficient without % m, so it can be negative",
               "def mod_inverse(a, m):\n"
               "    old_r, r = a % m, m\n"
               "    old_x, x = 1, 0\n"
               "    while r:\n"
               "        q = old_r // r\n"
               "        old_r, r = r, old_r - q * r\n"
               "        old_x, x = x, old_x - q * x\n"
               "    if old_r != 1:\n"
               "        return -1\n"
               "    return old_x"),
              ("never checks the gcd, so 2 gets an inverse modulo 4",
               "def mod_inverse(a, m):\n"
               "    old_r, r = a % m, m\n"
               "    old_x, x = 1, 0\n"
               "    while r:\n"
               "        q = old_r // r\n"
               "        old_r, r = r, old_r - q * r\n"
               "        old_x, x = x, old_x - q * x\n"
               "    return old_x % m")]),
    ch("dsa.mod.pairs_divisible", "foundations.math_for_dsa.modular_arithmetic", "Pairs with a sum divisible by k", "intermediate",
       "Return how many pairs of positions `i < j` in the list `nums` have `nums[i] + nums[j]` divisible by "
       "`k`, for `k >= 1`. The numbers can be negative. For `nums = [1, 2, 3, 4, 5]` and `k = 3` the answer "
       "is 4: 1 + 2, 1 + 5, 2 + 4 and 4 + 5.\n\n"
       "Make it O(n + k): one test counts the additions and `%` operations on the numbers (at most 3 per "
       "number), and one has 200,000 numbers.",
       "def count_pairs(nums, k):\n"
       "    pass",
       "def count_pairs(nums, k):\n"
       "    seen = [0] * k              # seen[r] = how many earlier numbers have remainder r\n"
       "    pairs = 0\n"
       "    for x in nums:\n"
       "        r = x % k               # Python's % is never negative for k > 0\n"
       "        pairs += seen[(k - r) % k]\n"
       "        seen[r] += 1\n"
       "    return pairs",
       tests=[("count_pairs([1, 2, 3, 4, 5], 3)", 4),
              ("count_pairs([], 5)", 0),
              ("count_pairs([7], 7)", 0),
              ("count_pairs([3, 3, 3], 3)", 3),
              ("count_pairs([2, 2, 2, 2], 4)", 6),
              ("count_pairs([-1, 1, 4, -4, 6], 5)", 6),
              ("count_pairs([5, 10, 15], 1)", 3),
              ("count_pairs([1, 3, 5, 7], 2)", 6),
              ("count_pairs([-7, -3, 10, 0], 10)", 2),
              ("count_pairs([-1, 4], 5)", 0),
              ("few_ops(1000, 7)", True),
              ("count_pairs(big_nums(200000), 1000)", 19999845),
              ("count_pairs(big_nums(200000), 2)", 9999900025)],
       setup="class _Num(int):\n"
             '    """An int that counts + and %, so a test can check how much work your code did."""\n'
             "    ops = 0\n"
             "    def _count(self, v):\n"
             "        _Num.ops += 1\n"
             "        return _Num(v)\n"
             "    def __add__(self, o): return self._count(int.__add__(self, o))\n"
             "    def __radd__(self, o): return self._count(int.__radd__(self, o))\n"
             "    def __mod__(self, o): return self._count(int.__mod__(self, o))\n"
             "    def __rmod__(self, o): return self._count(int.__rmod__(self, o))\n"
             "def big_nums(n):\n"
             "    return [(i * 7919) % 20001 - 10000 for i in range(n)]\n"
             "def few_ops(n, k):\n"
             "    plain = big_nums(n)\n"
             "    expected = sum(1 for i in range(n) for j in range(i + 1, n) if (plain[i] + plain[j]) % k == 0)\n"
             "    _Num.ops = 0\n"
             "    got = count_pairs([_Num(x) for x in plain], k)\n"
             "    return got == expected and _Num.ops <= 3 * n",
       hints=["Checking every pair is n(n - 1)/2 sums: 20 billion for 200,000 numbers.",
              "Only the remainders modulo k matter. A number with remainder r pairs with numbers whose "
              "remainder is (k - r) % k.",
              "Walk the list once, keeping a count of the remainders seen so far. Each number adds the "
              "count of its partner remainder, then records its own."],
       explanation="Whether `a + b` is divisible by `k` depends only on `a % k` and `b % k`: the remainders "
                   "must add up to 0 or k. Counting the remainders seen so far and, for each new number, "
                   "adding the count of the partner remainder `(k - r) % k` counts every pair once, with "
                   "the later number doing the counting. That is O(n + k) time and O(k) memory. Python's "
                   "`%` gives a remainder between 0 and k - 1 even for negative numbers, so -1 has "
                   "remainder 4 modulo 5 and pairs with 1.",
       wrong=[("checks every pair, O(n^2)",
               "def count_pairs(nums, k):\n"
               "    n = len(nums)\n"
               "    return sum(1 for i in range(n) for j in range(i + 1, n) if (nums[i] + nums[j]) % k == 0)"),
              ("pairs each remainder with itself as c * c, counting a number with itself",
               "def count_pairs(nums, k):\n"
               "    counts = [0] * k\n"
               "    for x in nums:\n"
               "        counts[x % k] += 1\n"
               "    pairs = 0\n"
               "    for r in range(k):\n"
               "        s = (k - r) % k\n"
               "        if r < s:\n"
               "            pairs += counts[r] * counts[s]\n"
               "        elif r == s:\n"
               "            pairs += counts[r] * counts[r]\n"
               "    return pairs"),
              ("uses abs(x) % k, which gives the wrong remainder for negatives",
               "def count_pairs(nums, k):\n"
               "    seen = [0] * k\n"
               "    pairs = 0\n"
               "    for x in nums:\n"
               "        r = abs(x) % k\n"
               "        pairs += seen[(k - r) % k]\n"
               "        seen[r] += 1\n"
               "    return pairs"),
              ("looks up seen[k - r], which is out of range when r is 0",
               "def count_pairs(nums, k):\n"
               "    seen = [0] * (k + 1)\n"
               "    pairs = 0\n"
               "    for x in nums:\n"
               "        r = x % k\n"
               "        pairs += seen[k - r]\n"
               "        seen[r] += 1\n"
               "    return pairs")]),
    # ---- Bit Manipulation ----
    ch("dsa.bits.single_number", "foundations.math_for_dsa.bit_manipulation", "The value without a partner", "beginner",
       "Every value in the non-empty list `nums` appears exactly twice, except one value that appears once. "
       "Return that value. For `[4, 1, 2, 1, 2]` the answer is 4. The values can be negative.\n\n"
       "Use O(1) extra memory and do not change the list: one test measures the memory your function "
       "allocates for 200,000 numbers and allows less than one byte per number.",
       "def single_number(nums):\n"
       "    pass",
       "def single_number(nums):\n"
       "    acc = 0\n"
       "    for x in nums:\n"
       "        acc ^= x            # x ^ x = 0 and x ^ 0 = x, so every pair cancels\n"
       "    return acc",
       tests=[("single_number([4, 1, 2, 1, 2])", 4),
              ("single_number([7])", 7),
              ("single_number([0, 5, 5])", 0),
              ("single_number([-3, 9, 9])", -3),
              ("single_number([2, -1, 2, -1, -8])", -8),
              ("single_number([10**18, 3, 3])", 1000000000000000000),
              ("single_number(paired(200000, 123456))", 123456),
              ("small_memory(200000, -987654)", True),
              ("unchanged([3, 1, 3, 2, 1])", True)],
       setup="import tracemalloc as _tm\n"
             "def paired(n, odd):\n"
             "    half = [(i * 7919) % 1_000_003 - 500_000 for i in range(n // 2)]\n"
             "    out = half + [odd] + half[::-1]\n"
             "    return out\n"
             "def small_memory(n, odd):\n"
             "    nums = paired(n, odd)\n"
             "    _tm.start()\n"
             "    got = single_number(nums)\n"
             "    peak = _tm.get_traced_memory()[1]\n"
             "    _tm.stop()\n"
             "    return got == odd and peak < n\n"
             "def unchanged(nums):\n"
             "    before = list(nums)\n"
             "    single_number(nums)\n"
             "    return nums == before",
       hints=["A set or a Counter works but holds up to n / 2 values at once.",
              "Think about `^`: `x ^ x` is 0 and `x ^ 0` is x, and the order of the operations does not "
              "matter.",
              "XOR all the values together. Every pair cancels, and only the unpaired value is left."],
       explanation="XOR is associative and commutative, every value XORed with itself is 0, and 0 is the "
                   "identity. So XORing the whole list leaves exactly the value without a partner, whatever "
                   "the order. That is O(n) time and O(1) extra memory. Python integers behave as if they "
                   "had infinitely many sign bits, so negative values work too. A set, a Counter or a "
                   "sorted copy all need O(n) extra memory.",
       wrong=[("keeps a set of unmatched values, O(n) memory",
               "def single_number(nums):\n"
               "    seen = set()\n"
               "    for x in nums:\n"
               "        if x in seen:\n"
               "            seen.remove(x)\n"
               "        else:\n"
               "            seen.add(x)\n"
               "    return seen.pop()"),
              ("sorts a copy and looks for the unpaired value",
               "def single_number(nums):\n"
               "    s = sorted(nums)\n"
               "    for i in range(0, len(s) - 1, 2):\n"
               "        if s[i] != s[i + 1]:\n"
               "            return s[i]\n"
               "    return s[-1]"),
              ("sorts the list in place, which changes the caller's list",
               "def single_number(nums):\n"
               "    nums.sort()\n"
               "    for i in range(0, len(nums) - 1, 2):\n"
               "        if nums[i] != nums[i + 1]:\n"
               "            return nums[i]\n"
               "    return nums[-1]"),
              ("ORs the values together instead of XOR",
               "def single_number(nums):\n"
               "    acc = 0\n"
               "    for x in nums:\n"
               "        acc |= x\n"
               "    return acc")]),
    ch("dsa.bits.hamming_total", "foundations.math_for_dsa.bit_manipulation", "Total Hamming distance", "intermediate",
       "The Hamming distance between two numbers is the number of bit positions where they differ. Given a "
       "list of whole numbers `nums`, each between 0 and 2^20, return the sum of the Hamming distances over "
       "all pairs `i < j`. For `[4, 14, 2]` (binary 0100, 1110 and 0010) the answer is 2 + 2 + 2 = 6.\n\n"
       "Work bit position by bit position, not pair by pair: one test counts the `^`, `&` and `>>` "
       "operations on the numbers (at most 4 per number per bit position, plus 20), and one has 100,000 "
       "numbers.",
       "def hamming_total(nums):\n"
       "    pass",
       "def hamming_total(nums):\n"
       "    total = 0\n"
       "    n = len(nums)\n"
       "    for b in range(21):                     # values are at most 2^20\n"
       "        ones = sum((x >> b) & 1 for x in nums)\n"
       "        total += ones * (n - ones)          # each 1 differs from each 0 at this position\n"
       "    return total",
       tests=[("hamming_total([4, 14, 2])", 6),
              ("hamming_total([])", 0),
              ("hamming_total([5])", 0),
              ("hamming_total([0, 0, 0])", 0),
              ("hamming_total([0, 1])", 1),
              ("hamming_total([1, 2, 4, 8])", 12),
              ("hamming_total([2**20, 0])", 1),
              ("hamming_total([7, 7, 0, 0])", 12),
              ("few_ops(600)", True),
              ("hamming_total(big_nums(100000))", 49999999883)],
       setup="class _Num(int):\n"
             '    """An int that counts ^, & and >>, so a test can check how much work your code did."""\n'
             "    ops = 0\n"
             "    def _count(self, v):\n"
             "        _Num.ops += 1\n"
             "        return _Num(v)\n"
             "    def __xor__(self, o): return self._count(int.__xor__(self, o))\n"
             "    def __rxor__(self, o): return self._count(int.__rxor__(self, o))\n"
             "    def __and__(self, o): return self._count(int.__and__(self, o))\n"
             "    def __rand__(self, o): return self._count(int.__rand__(self, o))\n"
             "    def __rshift__(self, o): return self._count(int.__rshift__(self, o))\n"
             "    def __rrshift__(self, o): return self._count(int.__rrshift__(self, o))\n"
             "def big_nums(n):\n"
             "    return [(i * 2654435761) % (2**20 + 1) for i in range(n)]\n"
             "def few_ops(n):\n"
             "    plain = big_nums(n)\n"
             '    expected = sum(bin(plain[i] ^ plain[j]).count("1") for i in range(n) for j in range(i + 1, n))\n'
             "    _Num.ops = 0\n"
             "    got = hamming_total([_Num(x) for x in plain])\n"
             "    return got == expected and _Num.ops <= 4 * 21 * n + 20",
       hints=["Comparing every pair is n(n - 1)/2 XORs: about 5 billion for 100,000 numbers.",
              "Look at one bit position at a time. If k numbers have a 1 there and n - k have a 0, how many "
              "pairs differ at that position?",
              "Each 1 differs from each 0, so a position adds k * (n - k). Add this up over the 21 "
              "positions."],
       explanation="The total over pairs of the number of differing positions is the same as the total over "
                   "positions of the number of pairs that differ there. At one position with k ones and n - "
                   "k zeros, exactly k * (n - k) pairs differ. That needs one pass over the numbers per bit "
                   "position: O(21 n) instead of O(n^2) pairs.",
       wrong=[("compares every pair, O(n^2)",
               "def hamming_total(nums):\n"
               "    total = 0\n"
               "    for i in range(len(nums)):\n"
               "        for j in range(i + 1, len(nums)):\n"
               '            total += bin(nums[i] ^ nums[j]).count("1")\n'
               "    return total"),
              ("checks only positions 0 to 19, missing 2^20",
               "def hamming_total(nums):\n"
               "    total = 0\n"
               "    n = len(nums)\n"
               "    for b in range(20):\n"
               "        ones = sum((x >> b) & 1 for x in nums)\n"
               "        total += ones * (n - ones)\n"
               "    return total"),
              ("counts ordered pairs, so every distance is added twice",
               "def hamming_total(nums):\n"
               "    total = 0\n"
               "    n = len(nums)\n"
               "    for b in range(21):\n"
               "        ones = sum((x >> b) & 1 for x in nums)\n"
               "        total += 2 * ones * (n - ones)\n"
               "    return total"),
              ("adds ones * ones instead of ones * zeros",
               "def hamming_total(nums):\n"
               "    total = 0\n"
               "    n = len(nums)\n"
               "    for b in range(21):\n"
               "        ones = sum((x >> b) & 1 for x in nums)\n"
               "        total += ones * (ones - 1) // 2\n"
               "    return total")]),
    ch("dsa.bits.subset_sums", "foundations.math_for_dsa.bit_manipulation", "Count subsets with a given sum", "intermediate",
       "Given a list `nums` of at most 20 integers and a `target`, return how many subsets (choices of "
       "positions, including the empty one) have a sum equal to `target`. For `nums = [1, 2, 3]` and "
       "`target = 3` the answer is 2: {1, 2} and {3}.\n\n"
       "Make about one addition per subset: one test counts the additions on the numbers and allows at most "
       "2 per subset, plus 20. Build each subset's sum from a smaller subset you have already summed, for "
       "example the subset without its lowest item.",
       "def count_subsets(nums, target):\n"
       "    pass",
       "def count_subsets(nums, target):\n"
       "    n = len(nums)\n"
       "    sums = [0] * (1 << n)          # sums[mask] = sum of the items whose bit is set in mask\n"
       "    count = 1 if target == 0 else 0\n"
       "    for mask in range(1, 1 << n):\n"
       "        low = mask & -mask         # lowest set bit of mask\n"
       "        sums[mask] = sums[mask ^ low] + nums[low.bit_length() - 1]\n"
       "        if sums[mask] == target:\n"
       "            count += 1\n"
       "    return count",
       tests=[("count_subsets([1, 2, 3], 3)", 2),
              ("count_subsets([], 0)", 1),
              ("count_subsets([], 5)", 0),
              ("count_subsets([5], 5)", 1),
              ("count_subsets([0, 0], 0)", 4),
              ("count_subsets([2, -2, 4], 0)", 2),
              ("count_subsets([1, 1, 1, 1], 2)", 6),
              ("count_subsets([3, 34, 4, 12, 5, 2], 9)", 2),
              ("few_adds(14)", True),
              ("count_subsets(list(range(1, 21)), 105)", 15272),
              ("count_subsets([(i * 37) % 101 - 50 for i in range(20)], 0)", 444)],
       setup="class _Num(int):\n"
             '    """An int that counts +, so a test can check how much work your code did."""\n'
             "    adds = 0\n"
             "    def __add__(self, o):\n"
             "        _Num.adds += 1\n"
             "        return _Num(int.__add__(self, o))\n"
             "    def __radd__(self, o):\n"
             "        _Num.adds += 1\n"
             "        return _Num(int.__radd__(self, o))\n"
             "def few_adds(n):\n"
             "    plain = [(i * 13) % 17 + 1 for i in range(n)]\n"
             "    target = sum(plain) // 2\n"
             "    expected = 0\n"
             "    for mask in range(1 << n):\n"
             "        if sum(plain[i] for i in range(n) if mask >> i & 1) == target:\n"
             "            expected += 1\n"
             "    _Num.adds = 0\n"
             "    got = count_subsets([_Num(x) for x in plain], target)\n"
             "    return got == expected and _Num.adds <= 2 * (1 << n) + 20",
       hints=["Bit i of a number `mask` from 0 to 2^n - 1 can say whether item i is in the subset.",
              "Summing each subset from scratch costs up to n additions per subset: about 10 million for n "
              "= 20.",
              "`low = mask & -mask` is the lowest set bit. The sum for `mask` is the sum for `mask ^ low` "
              "plus one item. Recursion that chooses take or skip for each item also makes one addition per "
              "subset."],
       explanation="There are 2^n subsets, so any method that looks at each one is at least O(2^n). Summing "
                   "each subset separately adds up to n numbers, O(n 2^n) in total. Reusing the sum of the "
                   "same subset without its lowest item makes exactly one addition per non-empty subset, "
                   "O(2^n) time and memory. A recursive take-or-skip search also makes one addition per "
                   "subset with O(n) memory. Remember the empty subset: it counts when the target is 0.",
       wrong=[("adds up each subset from scratch, O(n 2^n) additions",
               "def count_subsets(nums, target):\n"
               "    n = len(nums)\n"
               "    count = 0\n"
               "    for mask in range(1 << n):\n"
               "        total = 0\n"
               "        for i in range(n):\n"
               "            if mask >> i & 1:\n"
               "                total = total + nums[i]\n"
               "        if total == target:\n"
               "            count += 1\n"
               "    return count"),
              ("forgets the empty subset",
               "def count_subsets(nums, target):\n"
               "    n = len(nums)\n"
               "    sums = [0] * (1 << n)\n"
               "    count = 0\n"
               "    for mask in range(1, 1 << n):\n"
               "        low = mask & -mask\n"
               "        sums[mask] = sums[mask ^ low] + nums[low.bit_length() - 1]\n"
               "        if sums[mask] == target:\n"
               "            count += 1\n"
               "    return count"),
              ("counts distinct sums of values, not choices of positions",
               "def count_subsets(nums, target):\n"
               "    n = len(nums)\n"
               "    seen = set()\n"
               "    for mask in range(1 << n):\n"
               "        chosen = tuple(sorted(nums[i] for i in range(n) if mask >> i & 1))\n"
               "        if sum(chosen) == target:\n"
               "            seen.add(chosen)\n"
               "    return len(seen)"),
              ("uses the wrong item index: bit_length instead of bit_length - 1",
               "def count_subsets(nums, target):\n"
               "    n = len(nums)\n"
               "    nums = nums + [0]\n"
               "    sums = [0] * (1 << n)\n"
               "    count = 1 if target == 0 else 0\n"
               "    for mask in range(1, 1 << n):\n"
               "        low = mask & -mask\n"
               "        sums[mask] = sums[mask ^ low] + nums[low.bit_length()]\n"
               "        if sums[mask] == target:\n"
               "            count += 1\n"
               "    return count")]),
    # ---- Counting and Combinatorics ----
    ch("dsa.comb.arrangements", "foundations.math_for_dsa.combinatorics", "Distinct arrangements of a word", "beginner",
       "Return the number of different strings you can make by reordering all the letters of `word`. Upper "
       'and lower case count as different letters. For `"AABB"` the answer is 6: AABB, ABAB, ABBA, BAAB, '
       "BABA and BBAA. The empty word has one arrangement, itself.\n\n"
       "Count, do not list: a word can have 40 letters, and `itertools.permutations` is blocked while your "
       "function runs. The answer must be an exact integer.",
       "def arrangements(word):\n"
       "    pass",
       "from collections import Counter\n"
       "from math import factorial\n"
       "\n"
       "def arrangements(word):\n"
       "    result = factorial(len(word))\n"
       "    for count in Counter(word).values():\n"
       "        result //= factorial(count)     # swapping equal letters gives the same string\n"
       "    return result",
       tests=[("arrangements('AABB')", 6),
              ("arrangements('')", 1),
              ("arrangements('A')", 1),
              ("arrangements('ABC')", 6),
              ("arrangements('aA')", 2),
              ("arrangements('ZZZZZZZZZZ')", 1),
              ("arrangements('MISSISSIPPI')", 34650),
              ("arrangements('BANANA')", 60),
              ("arrangements('ABCDEFGHIJKLMNOPQRSTUVWXYZ')", 403291461126605635584000000),
              ("arrangements('AAAAAAAAAABBBBBBBBBBCCCCCCCCCCDDDDDDDDDD')", 4705360871073570227520)],
       setup="import itertools as _itertools\n"
             "_real_perms = _itertools.permutations\n"
             "_user_arrangements = arrangements\n"
             "def _no_perms(*args, **kwargs):\n"
             '    raise RuntimeError("itertools.permutations is blocked here: count the arrangements, do not list them")\n'
             "def arrangements(word):\n"
             "    swapped = [name for name, value in list(globals().items()) if value is _real_perms]\n"
             "    _itertools.permutations = _no_perms\n"
             "    for name in swapped:\n"
             "        globals()[name] = _no_perms\n"
             "    try:\n"
             "        return _user_arrangements(word)\n"
             "    finally:\n"
             "        _itertools.permutations = _real_perms\n"
             "        for name in swapped:\n"
             "            globals()[name] = _real_perms",
       hints=["Start from n! orderings of n letters, as if every letter were different.",
              "If a letter appears c times, swapping those copies gives the same string, so each string was "
              "counted c! times.",
              "Divide n! by c! for each letter's count c. Use `//`, not `/`, so the answer stays an exact "
              "integer."],
       explanation="Labelling the copies of each letter makes all n letters different, with n! orderings. "
                   "Each distinct string corresponds to c! labelled orderings for every letter that appears "
                   "c times, because those copies can be permuted among themselves. So the answer is the "
                   "multinomial coefficient n! / (c1! c2! ...). Dividing with `//` is exact because the "
                   "true result is an integer; `/` gives a float, which loses digits once the answer passes "
                   "about 2^53.",
       wrong=[("returns n!, counting equal letters as different",
               "from math import factorial\n"
               "\n"
               "def arrangements(word):\n"
               "    return factorial(len(word))"),
              ("divides with /, so the answer becomes a float",
               "from collections import Counter\n"
               "from math import factorial\n"
               "\n"
               "def arrangements(word):\n"
               "    result = factorial(len(word))\n"
               "    for count in Counter(word).values():\n"
               "        result = result / factorial(count)\n"
               "    return result"),
              ("divides by each count instead of its factorial",
               "from collections import Counter\n"
               "from math import factorial\n"
               "\n"
               "def arrangements(word):\n"
               "    result = factorial(len(word))\n"
               "    for count in Counter(word).values():\n"
               "        result //= count\n"
               "    return result"),
              ("lists every ordering and keeps the distinct ones",
               "from itertools import permutations\n"
               "\n"
               "def arrangements(word):\n"
               "    return len(set(permutations(word)))")]),
    ch("dsa.comb.binomials", "foundations.math_for_dsa.combinatorics", "Many binomials modulo a prime", "intermediate",
       "Given a list of queries `(n, k)` with `0 <= n, k <= 10**6`, return a list with C(n, k) modulo "
       "`10**9 + 7` for each query, in order. C(n, k) is 0 when `k > n`. For `[(5, 2), (4, 4), (3, 5)]` the "
       "answer is `[10, 1, 0]`.\n\n"
       "One test has 100,000 queries with n up to 10**6, so prepare once and answer each query in O(1) or "
       "O(log p). `math.comb` and `math.factorial` are blocked while your function runs.",
       "def binomials(queries):\n"
       "    pass",
       "MOD = 10**9 + 7\n"
       "\n"
       "def binomials(queries):\n"
       "    if not queries:\n"
       "        return []\n"
       "    top = max(n for n, _ in queries)\n"
       "    fact = [1] * (top + 1)\n"
       "    for i in range(1, top + 1):\n"
       "        fact[i] = fact[i - 1] * i % MOD\n"
       "    inv_fact = [1] * (top + 1)\n"
       "    inv_fact[top] = pow(fact[top], MOD - 2, MOD)    # Fermat: MOD is prime\n"
       "    for i in range(top, 0, -1):\n"
       "        inv_fact[i - 1] = inv_fact[i] * i % MOD\n"
       "    out = []\n"
       "    for n, k in queries:\n"
       "        if k > n:\n"
       "            out.append(0)\n"
       "        else:\n"
       "            out.append(fact[n] * inv_fact[k] % MOD * inv_fact[n - k] % MOD)\n"
       "    return out",
       tests=[("binomials([(5, 2), (4, 4), (3, 5)])", [10, 1, 0]),
              ("binomials([])", []),
              ("binomials([(0, 0)])", [1]),
              ("binomials([(10, 0), (10, 10), (10, 1)])", [1, 1, 10]),
              ("binomials([(60, 30)])", [737009364]),
              ("binomials([(0, 1), (1, 2)])", [0, 0]),
              ("binomials([(1000, 300)]) == [_math.comb(1000, 300) % (10**9 + 7)]", True),
              ("binomials([(10**6, 5 * 10**5)])", [996692777]),
              ("checksum(binomials(big_queries(100000)))", 398772967)],
       setup="import math as _math\n"
             "_user_binomials = binomials\n"
             "def _blocked(*args, **kwargs):\n"
             '    raise RuntimeError("math.comb and math.factorial are blocked in this exercise")\n'
             "def binomials(queries):\n"
             "    real = (_math.comb, _math.factorial)\n"
             "    swapped = {name: value for name, value in list(globals().items()) if value is real[0] or value is real[1]}\n"
             "    _math.comb = _math.factorial = _blocked\n"
             "    for name in swapped:\n"
             "        globals()[name] = _blocked\n"
             "    try:\n"
             "        return _user_binomials(queries)\n"
             "    finally:\n"
             "        _math.comb, _math.factorial = real\n"
             "        globals().update(swapped)\n"
             "def big_queries(q):\n"
             "    out, x = [], 12345\n"
             "    for _ in range(q):\n"
             "        x = (x * 1103515245 + 12345) % 2**31\n"
             "        n = x % (10**6 + 1)\n"
             "        x = (x * 1103515245 + 12345) % 2**31\n"
             "        out.append((n, x % (n + 2)))\n"
             "    return out\n"
             "def checksum(values):\n"
             "    return sum((i + 1) * v for i, v in enumerate(values)) % (10**9 + 7)",
       hints=["C(n, k) = n! / (k! (n - k)!). Modulo a prime, divide by multiplying by an inverse.",
              "Computing three factorials for every query costs O(n) per query: about 10^11 steps for the "
              "big test.",
              "Build fact[i] = i! mod p once, up to the largest n. Then inv_fact[top] = pow(fact[top], p - "
              "2, p), and inv_fact[i - 1] = inv_fact[i] * i."],
       explanation="Modulo the prime p = 10^9 + 7, division by a means multiplying by a^(p-2) mod p "
                   "(Fermat). One pass builds every factorial up to the largest n, one `pow` gives the "
                   "inverse of the last factorial, and a pass downwards gives every inverse factorial, "
                   "because 1/(i - 1)! = i / i!. After that O(N) preparation each query is three table "
                   "look-ups and two multiplications. Integer division of the reduced factorials is wrong: "
                   "the remainders are not divisible the way the true factorials are.",
       wrong=[("computes the three factorials for every query",
               "MOD = 10**9 + 7\n"
               "\n"
               "def fact_mod(n):\n"
               "    r = 1\n"
               "    for i in range(2, n + 1):\n"
               "        r = r * i % MOD\n"
               "    return r\n"
               "\n"
               "def binomials(queries):\n"
               "    out = []\n"
               "    for n, k in queries:\n"
               "        if k > n:\n"
               "            out.append(0)\n"
               "        else:\n"
               "            d = fact_mod(k) * fact_mod(n - k) % MOD\n"
               "            out.append(fact_mod(n) * pow(d, MOD - 2, MOD) % MOD)\n"
               "    return out", "timeout"),
              ("divides the reduced factorials with //",
               "MOD = 10**9 + 7\n"
               "\n"
               "def binomials(queries):\n"
               "    if not queries:\n"
               "        return []\n"
               "    top = max(n for n, _ in queries)\n"
               "    fact = [1] * (top + 1)\n"
               "    for i in range(1, top + 1):\n"
               "        fact[i] = fact[i - 1] * i % MOD\n"
               "    return [0 if k > n else fact[n] // (fact[k] * fact[n - k]) % MOD for n, k in queries]"),
              ("forgets that C(n, k) is 0 when k > n",
               "MOD = 10**9 + 7\n"
               "\n"
               "def binomials(queries):\n"
               "    if not queries:\n"
               "        return []\n"
               "    top = max(n for n, _ in queries)\n"
               "    fact = [1] * (top + 1)\n"
               "    for i in range(1, top + 1):\n"
               "        fact[i] = fact[i - 1] * i % MOD\n"
               "    inv_fact = [pow(f, MOD - 2, MOD) for f in fact]\n"
               "    return [fact[n] * inv_fact[k % (top + 1)] % MOD * inv_fact[n - k] % MOD for n, k in queries]"),
              ("uses math.comb, which this exercise blocks",
               "import math\n"
               "\n"
               "def binomials(queries):\n"
               "    return [math.comb(n, k) % (10**9 + 7) for n, k in queries]")]),
    ch("dsa.comb.count_divisible", "foundations.math_for_dsa.combinatorics", "Divisible by any of them", "intermediate",
       "Return how many numbers from 1 to `n` are divisible by at least one number in `divisors`. `n` can "
       "be up to 10**18, and `divisors` holds at most 15 different positive integers, which need not be "
       "prime. For `n = 1000` and `divisors = [2, 3, 5]` the answer is 734.\n\n"
       "Use inclusion-exclusion: a loop over 1 to n cannot finish for n = 10**18. Watch out for divisors "
       "that share a factor, such as 4 and 6.",
       "def count_divisible(n, divisors):\n"
       "    pass",
       "from math import gcd\n"
       "\n"
       "def count_divisible(n, divisors):\n"
       "    total = 0\n"
       "    m = len(divisors)\n"
       "    for mask in range(1, 1 << m):\n"
       "        l, size = 1, 0\n"
       "        for i in range(m):\n"
       "            if mask >> i & 1:\n"
       "                l = l // gcd(l, divisors[i]) * divisors[i]   # multiples of all chosen = multiples of their lcm\n"
       "                size += 1\n"
       "                if l > n:\n"
       "                    break\n"
       "        if l <= n:\n"
       "            total += n // l if size % 2 else -(n // l)      # odd-sized groups add, even-sized subtract\n"
       "    return total",
       tests=[("count_divisible(1000, [2, 3, 5])", 734),
              ("count_divisible(10, [])", 0),
              ("count_divisible(10, [1])", 10),
              ("count_divisible(0, [2])", 0),
              ("count_divisible(100, [4, 6])", 33),
              ("count_divisible(100, [2, 4])", 50),
              ("count_divisible(30, [7])", 4),
              ("count_divisible(1000, [6, 10, 15])", 266),
              ("count_divisible(10**6, [2, 3, 5, 7, 11, 13])", 808192),
              ("count_divisible(10**18, [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47])", 861295907364149673),
              ("count_divisible(10**18, [10**17, 3 * 10**17, 999999999989, 4, 6])", 333333333334000000),
              ("count_divisible(10**18, [12, 18, 30, 45, 75, 100, 2**40, 3**25, 999983, 1000003, 7, 14, 21, 28, 35])", 266668133343770453)],
       hints=["Adding n // d for each divisor counts a number divisible by two of them twice.",
              "Inclusion-exclusion: add the counts for single divisors, subtract those for pairs, add those "
              "for triples, and so on: one term per non-empty subset.",
              "A number is divisible by both 4 and 6 when it is divisible by lcm(4, 6) = 12, not by 24. Use "
              "lcm(a, b) = a // gcd(a, b) * b."],
       explanation="Let A_d be the multiples of d up to n, with |A_d| = n // d. The union of the A_d has "
                   "size equal to the sum over non-empty subsets S of (-1)^(|S|+1) * n // lcm(S), because a "
                   "number in exactly j of the sets is counted C(j, 1) - C(j, 2) + ... = 1 time. With at "
                   "most 15 divisors that is 32,767 subsets, whatever n is. Multiples of every number in S "
                   "are the multiples of their least common multiple, which equals their product only when "
                   "they share no factor. Stopping once the lcm passes n skips terms that add 0.",
       wrong=[("checks every number from 1 to n",
               "def count_divisible(n, divisors):\n"
               "    return sum(1 for x in range(1, n + 1) if any(x % d == 0 for d in divisors))", "timeout"),
              ("uses the product of the divisors instead of their lcm",
               "def count_divisible(n, divisors):\n"
               "    total = 0\n"
               "    m = len(divisors)\n"
               "    for mask in range(1, 1 << m):\n"
               "        p, size = 1, 0\n"
               "        for i in range(m):\n"
               "            if mask >> i & 1:\n"
               "                p *= divisors[i]\n"
               "                size += 1\n"
               "        total += n // p if size % 2 else -(n // p)\n"
               "    return total"),
              ("adds n // d for each divisor and nothing else",
               "def count_divisible(n, divisors):\n"
               "    return sum(n // d for d in divisors)"),
              ("adds every term, forgetting to subtract the even-sized groups",
               "from math import lcm\n"
               "\n"
               "def count_divisible(n, divisors):\n"
               "    total = 0\n"
               "    m = len(divisors)\n"
               "    for mask in range(1, 1 << m):\n"
               "        chosen = [divisors[i] for i in range(m) if mask >> i & 1]\n"
               "        total += n // lcm(*chosen)\n"
               "    return total")]),
    # ---- Arrays ----
    ch("dsa.arr.merge_into", "linear_structures.arrays_strings.arrays", "Merge into the spare space", "beginner",
       "The list `a` has length `m + len(b)`. Its first `m` values are sorted, and the rest are spare slots "
       "(they hold 0). The list `b` is sorted. Merge `b` into `a` **in place**, so that `a` holds all the "
       "values in sorted order, and return nothing.\n\n"
       "For `a = [1, 4, 7, 0, 0]`, `m = 3` and `b = [2, 9]`, `a` becomes `[1, 2, 4, 7, 9]`.\n\n"
       "Do not build a new list: one test measures the memory your function allocates for 200,000 values "
       "and allows less than one byte per value.",
       "def merge_into(a, m, b):\n"
       "    pass",
       "def merge_into(a, m, b):\n"
       "    i, j = m - 1, len(b) - 1\n"
       "    for w in range(m + len(b) - 1, -1, -1):    # fill a from the back, where the spare slots are\n"
       "        if j < 0:\n"
       "            break                              # the rest of a is already in place\n"
       "        if i >= 0 and a[i] > b[j]:\n"
       "            a[w] = a[i]\n"
       "            i -= 1\n"
       "        else:\n"
       "            a[w] = b[j]\n"
       "            j -= 1",
       tests=[("merged([1, 4, 7, 0, 0], 3, [2, 9])", [1, 2, 4, 7, 9]),
              ("merged([0, 0, 0], 0, [1, 2, 3])", [1, 2, 3]),
              ("merged([1, 2, 3], 3, [])", [1, 2, 3]),
              ("merged([5, 6, 0, 0], 2, [1, 2])", [1, 2, 5, 6]),
              ("merged([1, 2, 0, 0], 2, [3, 4])", [1, 2, 3, 4]),
              ("merged([2, 2, 0, 0], 2, [2, 2])", [2, 2, 2, 2]),
              ("merged([-5, 3, 0, 0, 0], 2, [-7, 0, 10])", [-7, -5, 0, 3, 10]),
              ("returns_none([1, 0], 1, [2])", True),
              ("small_memory(100000)", True),
              ("big_check(300000)", True)],
       setup="import tracemalloc as _tm\n"
             "def merged(a, m, b):\n"
             "    merge_into(a, m, b)\n"
             "    return a\n"
             "def returns_none(a, m, b):\n"
             "    return merge_into(a, m, b) is None\n"
             "def _halves(n):\n"
             "    xs = list(range(0, 2 * n, 2))\n"
             "    ys = list(range(1, 2 * n, 2))\n"
             "    return xs + [0] * n, ys\n"
             "def small_memory(n):\n"
             "    _tm.start()                 # start before building the input, so values your code frees are counted too\n"
             "    a, b = _halves(n)\n"
             "    before = _tm.get_traced_memory()[0]\n"
             "    _tm.reset_peak()\n"
             "    merge_into(a, n, b)\n"
             "    peak = _tm.get_traced_memory()[1] - before\n"
             "    _tm.stop()\n"
             "    return a == list(range(2 * n)) and peak < 2 * n\n"
             "def big_check(n):\n"
             "    a, b = _halves(n)\n"
             "    keep = a\n"
             "    merge_into(a, n, b)\n"
             "    return keep is a and a == list(range(2 * n))",
       hints=["Merging from the front would overwrite values of `a` you still need.",
              "The spare slots are at the back. Which value belongs in the very last slot?",
              "Walk three indices backwards: the last real value of a, the last value of b, and the slot to "
              "write. When b is used up, you can stop."],
       explanation="The largest remaining value always belongs in the last unfilled slot, and that slot is "
                   "either spare or already copied, so writing from the back never overwrites a value still "
                   "needed. Each value is written at most once: O(m + n) time and O(1) extra memory. When "
                   "`b` runs out, the remaining values of `a` are already in place. Building `sorted(a[:m] "
                   "+ b)` is correct but makes new lists of size m + n.",
       wrong=[("builds a sorted copy and copies it back",
               "def merge_into(a, m, b):\n"
               "    a[:] = sorted(a[:m] + b)"),
              ("merges from the front, overwriting values still needed",
               "def merge_into(a, m, b):\n"
               "    i = j = 0\n"
               "    for w in range(m + len(b)):\n"
               "        if j >= len(b) or (i < m and a[i] <= b[j]):\n"
               "            a[w] = a[i]\n"
               "            i += 1\n"
               "        else:\n"
               "            a[w] = b[j]\n"
               "            j += 1"),
              ("stops when a runs out and forgets the rest of b",
               "def merge_into(a, m, b):\n"
               "    i, j, w = m - 1, len(b) - 1, m + len(b) - 1\n"
               "    while i >= 0 and j >= 0:\n"
               "        if a[i] > b[j]:\n"
               "            a[w] = a[i]\n"
               "            i -= 1\n"
               "        else:\n"
               "            a[w] = b[j]\n"
               "            j -= 1\n"
               "        w -= 1"),
              ("rebinds a to a new list, so the caller's list does not change",
               "def merge_into(a, m, b):\n"
               "    a = sorted(a[:m] + b)")]),
    ch("dsa.arr.product_except_self", "linear_structures.arrays_strings.arrays", "Product of all the others", "intermediate",
       "Return a list `out` where `out[i]` is the product of every value in `nums` except `nums[i]`. The "
       "values are integers and can be zero or negative. For `[1, 2, 3, 4]` the answer is `[24, 12, 8, 6]`, "
       "and for `[2, 3, 0, 4]` it is `[0, 0, 24, 0]`.\n\n"
       "Do not divide, and make at most 3 multiplications per value: one test counts them.",
       "def product_except_self(nums):\n"
       "    pass",
       "def product_except_self(nums):\n"
       "    n = len(nums)\n"
       "    out = [1] * n\n"
       "    left = 1\n"
       "    for i in range(n):                 # out[i] = product of nums[0..i-1]\n"
       "        out[i] = left\n"
       "        left *= nums[i]\n"
       "    right = 1\n"
       "    for i in range(n - 1, -1, -1):     # times the product of nums[i+1..n-1]\n"
       "        out[i] *= right\n"
       "        right *= nums[i]\n"
       "    return out",
       tests=[("product_except_self([1, 2, 3, 4])", [24, 12, 8, 6]),
              ("product_except_self([2, 3, 0, 4])", [0, 0, 24, 0]),
              ("product_except_self([0, 0, 5])", [0, 0, 0]),
              ("product_except_self([7])", [1]),
              ("product_except_self([])", []),
              ("product_except_self([-1, 2, -3])", [-6, 3, -2]),
              ("product_except_self([5, 0])", [0, 5]),
              ("few_mults(2000)", True),
              ("product_except_self(ones(10))", [3, 6, 6, -6, 6, 6, -6, 6, 6, 2]),
              ("checksum(product_except_self(ones(200000)))", 200192009)],
       setup="class _Num(int):\n"
             '    """An int that counts multiplications, so a test can check how much work your code did."""\n'
             "    mults = 0\n"
             "    def __mul__(self, o):\n"
             "        _Num.mults += 1\n"
             "        return _Num(int.__mul__(self, o))\n"
             "    def __rmul__(self, o):\n"
             "        _Num.mults += 1\n"
             "        return _Num(int.__rmul__(self, o))\n"
             "    def __truediv__(self, o):\n"
             '        raise RuntimeError("division is not allowed in this exercise")\n'
             "    __rtruediv__ = __floordiv__ = __rfloordiv__ = __truediv__\n"
             "def ones(n):\n"
             '    """1 and -1, with a 2 at the start and a 3 at the end, so the products stay small."""\n'
             "    return [2 if i == 0 else 3 if i == n - 1 else -1 if i % 3 == 0 else 1 for i in range(n)]\n"
             "def few_mults(n):\n"
             "    plain = ones(n)\n"
             "    total = 1\n"
             "    for v in plain:\n"
             "        total *= v\n"
             "    expected = [total // v for v in plain]\n"
             "    _Num.mults = 0\n"
             "    got = product_except_self([_Num(v) for v in plain])\n"
             "    return got == expected and _Num.mults <= 3 * n\n"
             "def checksum(values):\n"
             "    return sum((i % 1000 + 1) * v for i, v in enumerate(values))",
       hints=["Multiplying all the others for each position is n - 1 multiplications per value: O(n^2).",
              "Dividing the total product by nums[i] breaks when a value is 0.",
              "out[i] = (product of everything left of i) * (product of everything right of i). One pass "
              "from the left and one from the right give both."],
       explanation="Each answer splits into a prefix product and a suffix product. A pass from the left "
                   "stores the prefix product in `out[i]` while updating it, and a pass from the right "
                   "multiplies in the suffix product. That is about 3 multiplications per value and O(1) "
                   "memory besides the output. Dividing the total by `nums[i]` fails for zeros: with one "
                   "zero, every other answer is 0 and the zero's own answer is the product of the rest.",
       wrong=[("multiplies all the others for every position, O(n^2)",
               "def product_except_self(nums):\n"
               "    out = []\n"
               "    for i in range(len(nums)):\n"
               "        p = 1\n"
               "        for j in range(len(nums)):\n"
               "            if j != i:\n"
               "                p *= nums[j]\n"
               "        out.append(p)\n"
               "    return out"),
              ("divides the total product by each value",
               "def product_except_self(nums):\n"
               "    total = 1\n"
               "    for v in nums:\n"
               "        total *= v\n"
               "    return [total // v if v else 0 for v in nums]"),
              ("uses only the product of the values to the left",
               "def product_except_self(nums):\n"
               "    out, left = [], 1\n"
               "    for v in nums:\n"
               "        out.append(left)\n"
               "        left *= v\n"
               "    return out"),
              ("starts the right-hand pass one place too early, so it multiplies in nums[i] itself",
               "def product_except_self(nums):\n"
               "    n = len(nums)\n"
               "    out = [1] * n\n"
               "    left = 1\n"
               "    for i in range(n):\n"
               "        out[i] = left\n"
               "        left *= nums[i]\n"
               "    right = 1\n"
               "    for i in range(n - 1, -1, -1):\n"
               "        right *= nums[i]\n"
               "        out[i] *= right\n"
               "    return out")]),
    ch("dsa.arr.first_missing_positive", "linear_structures.arrays_strings.arrays", "Smallest missing positive", "advanced",
       "Return the smallest positive integer that is not in the list `nums`. The list can hold duplicates, "
       "zeros, negative numbers and numbers larger than its length. For `[3, 4, -1, 1]` the answer is 2, "
       "and for `[1, 2, 0]` it is 3.\n\n"
       "You may rearrange `nums`. Use O(n) time and O(1) extra memory: one test measures the memory your "
       "function allocates for 200,000 numbers (less than one byte per number), and one counts how many "
       "values your code reads with `nums[i]` or scans with `in`, `index` or `count` (at most 20 per "
       "number).",
       "def first_missing_positive(nums):\n"
       "    pass",
       "def first_missing_positive(nums):\n"
       "    n = len(nums)\n"
       "    for i in range(n):\n"
       "        # Put each value v in 1..n at index v - 1, swapping until this slot holds a value that cannot move.\n"
       "        while 1 <= nums[i] <= n and nums[nums[i] - 1] != nums[i]:\n"
       "            v = nums[i]\n"
       "            nums[i], nums[v - 1] = nums[v - 1], v\n"
       "    for i in range(n):\n"
       "        if nums[i] != i + 1:\n"
       "            return i + 1\n"
       "    return n + 1",
       tests=[("first_missing_positive([1, 2, 0])", 3),
              ("first_missing_positive([3, 4, -1, 1])", 2),
              ("first_missing_positive([7, 8, 9, 11, 12])", 1),
              ("first_missing_positive([])", 1),
              ("first_missing_positive([1])", 2),
              ("first_missing_positive([1, 1])", 2),
              ("first_missing_positive([2, 2, 2, 1])", 3),
              ("first_missing_positive([2, 1, 4, 3, 6, 5])", 7),
              ("first_missing_positive([0, -3, 10**9])", 1),
              ("few_reads(3000)", True),
              ("small_memory(200000)", True),
              ("first_missing_positive(shuffled(300000, 123457))", 123457)],
       setup="import tracemalloc as _tm\n"
             "class _Watched(list):\n"
             '    """A list that counts single reads and whole-list scans, so a test can check how much work your code did."""\n'
             "    reads = 0\n"
             "    def __getitem__(self, i):\n"
             "        _Watched.reads += 1 if isinstance(i, int) else len(self)\n"
             "        return list.__getitem__(self, i)\n"
             "    def __contains__(self, x):\n"
             "        _Watched.reads += len(self)\n"
             "        return list.__contains__(self, x)\n"
             "    def index(self, *args):\n"
             "        _Watched.reads += len(self)\n"
             "        return list.index(self, *args)\n"
             "    def count(self, x):\n"
             "        _Watched.reads += len(self)\n"
             "        return list.count(self, x)\n"
             "def shuffled(n, missing):\n"
             '    """1..n without `missing`, plus a duplicate and two out-of-range values, in a scrambled order."""\n'
             "    vals = [v for v in range(1, n + 1) if v != missing] + [7, -4, n + 9]\n"
             "    out, x = vals[:], 99991\n"
             "    for i in range(len(out) - 1, 0, -1):\n"
             "        x = (x * 1103515245 + 12345) % 2**31\n"
             "        j = x % (i + 1)\n"
             "        out[i], out[j] = out[j], out[i]\n"
             "    return out\n"
             "def few_reads(n):\n"
             "    vals = shuffled(n, n // 3)\n"
             "    _Watched.reads = 0\n"
             "    got = first_missing_positive(_Watched(vals))\n"
             "    return got == n // 3 and _Watched.reads <= 20 * len(vals)\n"
             "def small_memory(n):\n"
             "    _tm.start()                 # start before building the input, so values your code frees are counted too\n"
             "    vals = shuffled(n, n - 5)\n"
             "    before = _tm.get_traced_memory()[0]\n"
             "    _tm.reset_peak()\n"
             "    got = first_missing_positive(vals)\n"
             "    peak = _tm.get_traced_memory()[1] - before\n"
             "    _tm.stop()\n"
             "    return got == n - 5 and peak < n",
       hints=["The answer is always between 1 and n + 1, so values outside 1..n never matter.",
              "A set of the values would solve it in O(n) time, but with O(n) memory. Can the list itself "
              "act as the set?",
              "Swap each value v in 1..n into index v - 1. Then the first index i with nums[i] != i + 1 "
              "gives the answer. Stop swapping when the target slot already holds v, or duplicates loop "
              "forever."],
       explanation="Only the values 1 to n can matter, because n values can fill at most 1..n. Treat index "
                   "v - 1 as the home of value v and swap each value home. Every swap puts one value into "
                   "its final place, so there are at most n swaps in total, and the check `nums[v - 1] != "
                   "v` stops duplicates from swapping forever. A final scan finds the first index without "
                   "its value. That is O(n) time and O(1) extra memory. A set or a sorted copy works but "
                   "allocates O(n) memory, and testing `k in nums` for k = 1, 2, ... is O(n^2).",
       wrong=[("collects the values in a set",
               "def first_missing_positive(nums):\n"
               "    seen = set(nums)\n"
               "    k = 1\n"
               "    while k in seen:\n"
               "        k += 1\n"
               "    return k"),
              ("tests k in nums for k = 1, 2, 3, ...",
               "def first_missing_positive(nums):\n"
               "    k = 1\n"
               "    while k in nums:\n"
               "        k += 1\n"
               "    return k"),
              ("swaps without checking for a duplicate, so it can loop forever",
               "def first_missing_positive(nums):\n"
               "    n = len(nums)\n"
               "    for i in range(n):\n"
               "        while 1 <= nums[i] <= n and nums[i] != i + 1:\n"
               "            v = nums[i]\n"
               "            nums[i], nums[v - 1] = nums[v - 1], v\n"
               "    for i in range(n):\n"
               "        if nums[i] != i + 1:\n"
               "            return i + 1\n"
               "    return n + 1", "timeout"),
              ("returns n instead of n + 1 when 1..n are all present",
               "def first_missing_positive(nums):\n"
               "    n = len(nums)\n"
               "    for i in range(n):\n"
               "        while 1 <= nums[i] <= n and nums[nums[i] - 1] != nums[i]:\n"
               "            v = nums[i]\n"
               "            nums[i], nums[v - 1] = nums[v - 1], v\n"
               "    for i in range(n):\n"
               "        if nums[i] != i + 1:\n"
               "            return i + 1\n"
               "    return max(n, 1)")]),
    # ---- Strings ----
    ch("dsa.str.reverse_words", "linear_structures.arrays_strings.strings", "Reverse the words", "beginner",
       "Return the words of `s` in reverse order, joined by single spaces. A word is a run of characters "
       "that are not spaces. `s` may have spaces at the start, at the end and several between words; none "
       "of them appear in the answer.\n\n"
       'For `" the sky is blue "` the answer is `"blue is sky the"`.',
       "def reverse_words(s):\n"
       "    pass",
       "def reverse_words(s):\n"
       '    return " ".join(reversed(s.split()))    # split() with no argument drops every run of spaces',
       tests=[('reverse_words("the sky is blue")', 'blue is sky the'),
              ('reverse_words("  hello world  ")', 'world hello'),
              ('reverse_words("a good   example")', 'example good a'),
              ('reverse_words("one")', 'one'),
              ('reverse_words("   ")', ''),
              ('reverse_words("")', ''),
              ('reverse_words("  Bob    Loves  Alice   ")', 'Alice Loves Bob'),
              ('reverse_words("ab cd")', 'cd ab'),
              ('len(reverse_words("word " * 100000))', 499999)],
       hints=["Split the text into words, reverse the list, and join it back.",
              "`s.split(' ')` keeps an empty string for every extra space. What does `s.split()` with no "
              "argument do?"],
       explanation="`str.split()` with no argument splits on runs of whitespace and ignores whitespace at "
                   "both ends, so it returns exactly the words. Reversing the list and joining with one "
                   "space builds the answer in O(n). Reversing the whole string with `s[::-1]` would "
                   "reverse the letters inside each word too.",
       wrong=[("splits on single spaces, keeping the empty strings",
               "def reverse_words(s):\n"
               '    return " ".join(reversed(s.split(" ")))'),
              ("reverses the characters instead of the words",
               "def reverse_words(s):\n"
               '    return " ".join(s[::-1].split())'),
              ("strips the ends but keeps the extra spaces between words",
               "def reverse_words(s):\n"
               '    return " ".join(reversed(s.strip().split(" ")))')]),
    ch("dsa.str.compress", "linear_structures.arrays_strings.strings", "Run-length encoding", "beginner",
       "Compress `s` by replacing each run of the same character with the character and the length of the "
       'run. `"aaabccdddd"` becomes `"a3b1c2d4"`. If the compressed text is not shorter than `s`, return '
       "`s` unchanged.\n\n"
       'A run can be longer than 9, so `"a" * 12` becomes `"a12"`. Build the result with a list and `join`, '
       "not with `+=` in a loop.",
       "def compress(s):\n"
       "    pass",
       "def compress(s):\n"
       "    parts, i = [], 0\n"
       "    while i < len(s):\n"
       "        j = i\n"
       "        while j < len(s) and s[j] == s[i]:\n"
       "            j += 1                     # s[i:j] is one run\n"
       "        parts.append(s[i] + str(j - i))\n"
       "        i = j\n"
       '    out = "".join(parts)\n'
       "    return out if len(out) < len(s) else s",
       tests=[('compress("aaabccdddd")', 'a3b1c2d4'),
              ('compress("abc")', 'abc'),
              ('compress("")', ''),
              ('compress("aabb")', 'aabb'),
              ('compress("aaab")', 'aaab'),
              ('compress("a" * 12)', 'a12'),
              ('compress("aabbaaa")', 'a2b2a3'),
              ('compress("zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz")', 'z36'),
              ('compress("AAaa")', 'AAaa'),
              ('len(compress("ab" * 50000 + "c" * 200000))', 200007)],
       hints=["Walk the string and find where each run ends: the first index whose character differs.",
              "Remember the last run: it ends at the end of the string, not at a change of character.",
              "Compare the lengths at the end, and return s when the compressed text is not shorter."],
       explanation="Two indices mark each run: `i` at its start and `j` just past its end. Each character "
                   "is looked at a constant number of times, so the loop is O(n), and collecting the parts "
                   "in a list and joining once avoids copying the growing result on every step. A count of "
                   "the whole string, such as `s.count(c)`, is wrong because a character can come back "
                   'later in a separate run, as in `"aabbaaa"`.',
       wrong=[("counts each character in the whole string, merging separate runs",
               "def compress(s):\n"
               "    parts, i = [], 0\n"
               "    while i < len(s):\n"
               "        parts.append(s[i] + str(s.count(s[i])))\n"
               "        j = i\n"
               "        while j < len(s) and s[j] == s[i]:\n"
               "            j += 1\n"
               "        i = j\n"
               '    out = "".join(parts)\n'
               "    return out if len(out) < len(s) else s"),
              ("forgets to add the last run",
               "def compress(s):\n"
               "    parts, run = [], 1\n"
               "    for k in range(1, len(s)):\n"
               "        if s[k] == s[k - 1]:\n"
               "            run += 1\n"
               "        else:\n"
               "            parts.append(s[k - 1] + str(run))\n"
               "            run = 1\n"
               '    out = "".join(parts)\n'
               "    return out if len(out) < len(s) else s"),
              ("always returns the compressed text, even when it is longer",
               "def compress(s):\n"
               "    parts, i = [], 0\n"
               "    while i < len(s):\n"
               "        j = i\n"
               "        while j < len(s) and s[j] == s[i]:\n"
               "            j += 1\n"
               "        parts.append(s[i] + str(j - i))\n"
               "        i = j\n"
               '    return "".join(parts)'),
              ("caps each run at 9, writing only the last digit of longer runs",
               "def compress(s):\n"
               "    parts, i = [], 0\n"
               "    while i < len(s):\n"
               "        j = i\n"
               "        while j < len(s) and s[j] == s[i]:\n"
               "            j += 1\n"
               "        parts.append(s[i] + str((j - i) % 10))\n"
               "        i = j\n"
               '    out = "".join(parts)\n'
               "    return out if len(out) < len(s) else s")]),
    ch("dsa.str.first_unique", "linear_structures.arrays_strings.strings", "First character that appears once", "intermediate",
       "Return the index of the first character in `s` that appears exactly once in `s`, or -1 if there is "
       'none. For `"loveleetcode"` the answer is 2 (the `v`), and for `"aabb"` it is -1.\n\n'
       "Use O(n) time. One test counts the characters your code scans with `s.count`, `s.find`, `s.index`, "
       "`in` on the string or slicing, and allows at most 4 per character.",
       "def first_unique(s):\n"
       "    pass",
       "from collections import Counter\n"
       "\n"
       "def first_unique(s):\n"
       "    counts = Counter(s)            # one pass to count every character\n"
       "    for i, ch in enumerate(s):     # a second pass finds the first one counted once\n"
       "        if counts[ch] == 1:\n"
       "            return i\n"
       "    return -1",
       tests=[('first_unique("leetcode")', 0),
              ('first_unique("loveleetcode")', 2),
              ('first_unique("aabb")', -1),
              ('first_unique("")', -1),
              ('first_unique("z")', 0),
              ('first_unique("abcabd")', 2),
              ('first_unique("aA")', 0),
              ('first_unique("xxyzz")', 2),
              ("few_scans(20000)", True),
              ("first_unique(big(300000))", 300000)],
       setup="class _Watched(str):\n"
             '    """A string that counts the characters scanned by count, find, index, in and slicing."""\n'
             "    scanned = 0\n"
             "    def _add(self):\n"
             "        _Watched.scanned += len(self)\n"
             "    def count(self, *a):\n"
             "        self._add(); return str.count(self, *a)\n"
             "    def find(self, *a):\n"
             "        self._add(); return str.find(self, *a)\n"
             "    def rfind(self, *a):\n"
             "        self._add(); return str.rfind(self, *a)\n"
             "    def index(self, *a):\n"
             "        self._add(); return str.index(self, *a)\n"
             "    def rindex(self, *a):\n"
             "        self._add(); return str.rindex(self, *a)\n"
             "    def __contains__(self, x):\n"
             "        self._add(); return str.__contains__(self, x)\n"
             "    def __getitem__(self, k):\n"
             "        if isinstance(k, slice):\n"
             "            self._add()\n"
             "        return str.__getitem__(self, k)\n"
             "def big(n):\n"
             '    """n characters where every letter repeats, except one \'Z\' near the end."""\n'
             '    letters = "abcdefghijklmnopqrstuvwxy"\n'
             '    body = "".join(letters[(i * 7) % 25] for i in range(n))\n'
             '    return body + "Z" + body[:50]\n'
             "def few_scans(n):\n"
             "    s = big(n)\n"
             "    _Watched.scanned = 0\n"
             "    got = first_unique(_Watched(s))\n"
             "    return got == n and _Watched.scanned <= 4 * len(s)",
       hints=["Calling s.count(ch) for each character is O(n) per call, so O(n^2) in all.",
              "Count every character once first, with a dict or collections.Counter.",
              "Then walk s again from the start and return the first index whose character was counted "
              "once."],
       explanation="Two passes: the first counts each character with a `Counter` (O(n)), the second returns "
                   "the first index whose count is 1 (O(n)). The counts take O(k) memory for k distinct "
                   "characters. Calling `s.count(ch)` or testing `ch in s[i + 1:]` inside the loop rescans "
                   "the string for every character, which is O(n^2).",
       wrong=[("calls s.count for every character, O(n^2)",
               "def first_unique(s):\n"
               "    for i, ch in enumerate(s):\n"
               "        if s.count(ch) == 1:\n"
               "            return i\n"
               "    return -1"),
              ("checks only the characters after i, not those before",
               "def first_unique(s):\n"
               "    for i, ch in enumerate(s):\n"
               "        if ch not in s[i + 1:]:\n"
               "            return i\n"
               "    return -1"),
              ("returns the character instead of its index",
               "from collections import Counter\n"
               "\n"
               "def first_unique(s):\n"
               "    counts = Counter(s)\n"
               "    for ch in s:\n"
               "        if counts[ch] == 1:\n"
               "            return ch\n"
               "    return -1"),
              ("returns the first character that differs from its neighbours",
               "def first_unique(s):\n"
               "    for i, ch in enumerate(s):\n"
               "        if (i == 0 or s[i - 1] != ch) and (i == len(s) - 1 or s[i + 1] != ch):\n"
               "            return i\n"
               "    return -1")]),
    # ---- Two Pointers ----
    ch("dsa.tp.pair_sum_sorted", "linear_structures.arrays_strings.two_pointers", "Pair sum in a sorted list", "beginner",
       "`nums` is sorted in increasing order with no repeated values. Return a tuple `(i, j)` with `i < j` "
       "and `nums[i] + nums[j] == target`, or `None` if there is no such pair. If several pairs work, "
       "return the one with the smallest `i`.\n\n"
       "For `nums = [1, 3, 4, 6, 9]` and `target = 10`, the answer is `(0, 4)` (1 + 9; 4 + 6 also works, "
       "but its `i` is larger).\n\n"
       "One test counts the values your code reads from `nums` and allows at most 3 per value.",
       "def pair_sum_sorted(nums, target):\n"
       "    pass",
       "def pair_sum_sorted(nums, target):\n"
       "    lo, hi = 0, len(nums) - 1\n"
       "    while lo < hi:\n"
       "        s = nums[lo] + nums[hi]\n"
       "        if s == target:\n"
       "            return (lo, hi)\n"
       "        if s < target:\n"
       "            lo += 1        # nums[hi] is the largest value left, so nums[lo] is in no pair\n"
       "        else:\n"
       "            hi -= 1        # nums[lo] is the smallest value left, so nums[hi] is in no pair\n"
       "    return None",
       tests=[("pair_sum_sorted([1, 3, 4, 6, 9], 10)", (0, 4)),
              ("pair_sum_sorted([2, 7, 11, 15], 9)", (0, 1)),
              ("pair_sum_sorted([1, 2, 3], 7)", None),
              ("pair_sum_sorted([], 1)", None),
              ("pair_sum_sorted([5], 10)", None),
              ("pair_sum_sorted([1, 3, 5], 6)", (0, 2)),
              ("pair_sum_sorted([-5, -2, 0, 3, 8], 1)", (1, 3)),
              ("pair_sum_sorted([1, 2], 3)", (0, 1)),
              ("pair_sum_sorted([1, 3, 5], 10)", None),
              ("few_reads(3000)", True),
              ("pair_sum_sorted(list(range(0, 600000, 2)), 599996)", (0, 299998))],
       setup="class _Watched(list):\n"
             '    """A list that counts the values your code reads, so a test can check how much work it did."""\n'
             "    reads = 0\n"
             "    def __getitem__(self, i):\n"
             "        _Watched.reads += 1 if isinstance(i, int) else len(range(*i.indices(len(self))))\n"
             "        return list.__getitem__(self, i)\n"
             "    def __iter__(self):\n"
             "        for i in range(len(self)):\n"
             "            yield self[i]\n"
             "    def __contains__(self, x):\n"
             "        _Watched.reads += len(self)\n"
             "        return list.__contains__(self, x)\n"
             "    def index(self, *args):\n"
             "        _Watched.reads += len(self)\n"
             "        return list.index(self, *args)\n"
             "    def count(self, x):\n"
             "        _Watched.reads += len(self)\n"
             "        return list.count(self, x)\n"
             "\n"
             "def few_reads(n):\n"
             "    nums = list(range(0, 3 * n, 3))                # no pair sums to 1, so every pointer move happens\n"
             "    _Watched.reads = 0\n"
             "    none = pair_sum_sorted(_Watched(nums), 1) is None\n"
             "    reads_none = _Watched.reads\n"
             "    _Watched.reads = 0\n"
             "    found = pair_sum_sorted(_Watched(nums), nums[-1] + nums[-2]) == (n - 2, n - 1)\n"
             "    return none and found and reads_none <= 3 * n and _Watched.reads <= 3 * n",
       hints=["Checking every pair is n(n-1)/2 sums. In a sorted list, what does a sum that is too small "
              "tell you?",
              "Start with one index at each end. If the sum is too small, which index can never be part of "
              "a pair?",
              "Stop when the indices meet: a value cannot be paired with itself."],
       explanation="With `lo` at the smallest and `hi` at the largest value left, a sum below the target "
                   "means `nums[lo]` is too small even with the largest partner, so no pair uses it: move "
                   "`lo` right. A sum above the target rules out `nums[hi]` the same way. Each step "
                   "discards one value, so the loop runs at most n - 1 times: O(n) time, O(1) memory. "
                   "Because `lo` only moves past values that are in no pair, the first pair found has the "
                   "smallest `i`.",
       wrong=[("checks every pair, O(n^2)",
               "def pair_sum_sorted(nums, target):\n"
               "    for i in range(len(nums)):\n"
               "        for j in range(i + 1, len(nums)):\n"
               "            if nums[i] + nums[j] == target:\n"
               "                return (i, j)\n"
               "    return None"),
              ("binary searches for each partner, O(n log n)",
               "from bisect import bisect_left\n"
               "\n"
               "def pair_sum_sorted(nums, target):\n"
               "    for i in range(len(nums)):\n"
               "        j = bisect_left(nums, target - nums[i], i + 1)\n"
               "        if j < len(nums) and nums[j] == target - nums[i]:\n"
               "            return (i, j)\n"
               "    return None"),
              ("lets the pointers meet, pairing a value with itself",
               "def pair_sum_sorted(nums, target):\n"
               "    lo, hi = 0, len(nums) - 1\n"
               "    while lo <= hi:\n"
               "        s = nums[lo] + nums[hi]\n"
               "        if s == target:\n"
               "            return (lo, hi)\n"
               "        if s < target:\n"
               "            lo += 1\n"
               "        else:\n"
               "            hi -= 1\n"
               "    return None"),
              ("moves both pointers after every miss",
               "def pair_sum_sorted(nums, target):\n"
               "    lo, hi = 0, len(nums) - 1\n"
               "    while lo < hi:\n"
               "        if nums[lo] + nums[hi] == target:\n"
               "            return (lo, hi)\n"
               "        lo += 1\n"
               "        hi -= 1\n"
               "    return None")]),
    ch("dsa.tp.max_water", "linear_structures.arrays_strings.two_pointers", "Container with the most water", "intermediate",
       "`heights[i]` is the height of a vertical line at position `i`. Two lines and the ground form a "
       "container that holds `(j - i) * min(heights[i], heights[j])` units of water. Return the most water "
       "any two lines can hold, or 0 if there are fewer than two lines.\n\n"
       "For `[1, 8, 6, 2, 5, 4, 8, 3, 7]` the answer is 49: the lines at 1 and 8 have heights 8 and 7 and "
       "are 7 apart.\n\n"
       "One test counts the heights your code reads and allows at most 3 per line.",
       "def max_water(heights):\n"
       "    pass",
       "def max_water(heights):\n"
       "    lo, hi, best = 0, len(heights) - 1, 0\n"
       "    while lo < hi:\n"
       "        a, b = heights[lo], heights[hi]\n"
       "        best = max(best, (hi - lo) * min(a, b))\n"
       "        if a < b:\n"
       "            lo += 1        # the shorter line limits every container it is in, and they only get narrower\n"
       "        else:\n"
       "            hi -= 1\n"
       "    return best",
       tests=[("max_water([1, 8, 6, 2, 5, 4, 8, 3, 7])", 49),
              ("max_water([1, 1])", 1),
              ("max_water([4, 3, 2, 1, 4])", 16),
              ("max_water([1, 2, 1])", 2),
              ("max_water([5])", 0),
              ("max_water([])", 0),
              ("max_water([2, 3, 10, 5, 7, 8, 9])", 36),
              ("max_water([1, 2, 4, 3])", 4),
              ("max_water([0, 0, 0])", 0),
              ("few_reads(3000)", True),
              ("max_water(peaks(300000))", 53232858)],
       setup="class _Watched(list):\n"
             '    """A list that counts the values your code reads, so a test can check how much work it did."""\n'
             "    reads = 0\n"
             "    def __getitem__(self, i):\n"
             "        _Watched.reads += 1 if isinstance(i, int) else len(range(*i.indices(len(self))))\n"
             "        return list.__getitem__(self, i)\n"
             "    def __iter__(self):\n"
             "        for i in range(len(self)):\n"
             "            yield self[i]\n"
             "    def __contains__(self, x):\n"
             "        _Watched.reads += len(self)\n"
             "        return list.__contains__(self, x)\n"
             "    def index(self, *args):\n"
             "        _Watched.reads += len(self)\n"
             "        return list.index(self, *args)\n"
             "    def count(self, x):\n"
             "        _Watched.reads += len(self)\n"
             "        return list.count(self, x)\n"
             "\n"
             "def peaks(n):\n"
             '    """Heights that rise and fall unevenly, with the best pair far from the ends."""\n'
             "    return [(i * 37) % 101 + (i % 7) * 13 for i in range(n)]\n"
             "def few_reads(n):\n"
             "    h = peaks(n)\n"
             "    best = 0\n"
             "    lo, hi = 0, n - 1\n"
             "    while lo < hi:                                 # the expected answer, computed by the same method\n"
             "        best = max(best, (hi - lo) * min(h[lo], h[hi]))\n"
             "        if h[lo] < h[hi]:\n"
             "            lo += 1\n"
             "        else:\n"
             "            hi -= 1\n"
             "    _Watched.reads = 0\n"
             "    got = max_water(_Watched(h))\n"
             "    return got == best and _Watched.reads <= 3 * n",
       hints=["Every pair is n(n-1)/2 containers. Start with the widest one, the two ends.",
              "Moving the taller line inwards can never help: the width shrinks and the shorter line still "
              "limits the height. Which line should move?",
              "Move the shorter line, and stop when the two indices meet."],
       explanation="Start with the widest container. Its water is limited by the shorter line. Any other "
                   "container that uses that shorter line is narrower and no taller, so it holds less: the "
                   "shorter line can be discarded. Moving it inwards is the only move that might find a "
                   "taller partner. Each step discards one line, so the scan is O(n). On equal heights "
                   "either line can move, because neither can do better with a narrower partner.",
       wrong=[("tries every pair, O(n^2)",
               "def max_water(heights):\n"
               "    best = 0\n"
               "    for i in range(len(heights)):\n"
               "        for j in range(i + 1, len(heights)):\n"
               "            best = max(best, (j - i) * min(heights[i], heights[j]))\n"
               "    return best"),
              ("moves the taller line instead of the shorter one",
               "def max_water(heights):\n"
               "    lo, hi, best = 0, len(heights) - 1, 0\n"
               "    while lo < hi:\n"
               "        best = max(best, (hi - lo) * min(heights[lo], heights[hi]))\n"
               "        if heights[lo] > heights[hi]:\n"
               "            lo += 1\n"
               "        else:\n"
               "            hi -= 1\n"
               "    return best"),
              ("uses the taller line for the height",
               "def max_water(heights):\n"
               "    lo, hi, best = 0, len(heights) - 1, 0\n"
               "    while lo < hi:\n"
               "        best = max(best, (hi - lo) * max(heights[lo], heights[hi]))\n"
               "        if heights[lo] < heights[hi]:\n"
               "            lo += 1\n"
               "        else:\n"
               "            hi -= 1\n"
               "    return best"),
              ("counts the lines instead of the gap between them, j - i + 1",
               "def max_water(heights):\n"
               "    lo, hi, best = 0, len(heights) - 1, 0\n"
               "    while lo < hi:\n"
               "        best = max(best, (hi - lo + 1) * min(heights[lo], heights[hi]))\n"
               "        if heights[lo] < heights[hi]:\n"
               "            lo += 1\n"
               "        else:\n"
               "            hi -= 1\n"
               "    return best")]),
    ch("dsa.tp.three_sum", "linear_structures.arrays_strings.two_pointers", "Three values that sum to zero", "advanced",
       "Return every distinct triplet of values from `nums` that sums to 0, each triplet as a sorted list "
       "`[a, b, c]`, and the triplets in sorted order. Each value of `nums` can be used once per triplet, "
       "and no triplet may appear twice, even if the values appear several times in `nums`.\n\n"
       "For `[-1, 0, 1, 2, -1, -4]` the answer is `[[-1, -1, 2], [-1, 0, 1]]`.\n\n"
       "Use O(n^2) time: one test counts the additions and subtractions your code does on the values for "
       "300 numbers and allows at most 3 * n * n.",
       "def three_sum(nums):\n"
       "    pass",
       "def three_sum(nums):\n"
       "    a = sorted(nums)\n"
       "    out = []\n"
       "    for i in range(len(a) - 2):\n"
       "        if i > 0 and a[i] == a[i - 1]:\n"
       "            continue                         # the same first value would repeat its triplets\n"
       "        lo, hi = i + 1, len(a) - 1\n"
       "        while lo < hi:\n"
       "            s = a[i] + a[lo] + a[hi]\n"
       "            if s < 0:\n"
       "                lo += 1\n"
       "            elif s > 0:\n"
       "                hi -= 1\n"
       "            else:\n"
       "                out.append([a[i], a[lo], a[hi]])\n"
       "                lo += 1\n"
       "                while lo < hi and a[lo] == a[lo - 1]:\n"
       "                    lo += 1                  # skip copies of the middle value\n"
       "                hi -= 1\n"
       "    return out",
       tests=[("three_sum([-1, 0, 1, 2, -1, -4])", [[-1, -1, 2], [-1, 0, 1]]),
              ("three_sum([0, 0, 0, 0])", [[0, 0, 0]]),
              ("three_sum([0, 1, 1])", []),
              ("three_sum([])", []),
              ("three_sum([1, -1])", []),
              ("three_sum([-2, 0, 1, 1, 2])", [[-2, 0, 2], [-2, 1, 1]]),
              ("three_sum([3, -2, 1, 0, -1, 2, -3])", [[-3, 0, 3], [-3, 1, 2], [-2, -1, 3], [-2, 0, 2], [-1, 0, 1]]),
              ("three_sum([-4, -1, -1, 0, 1, 2, 2])", [[-4, 2, 2], [-1, -1, 2], [-1, 0, 1]]),
              ("three_sum([5, 5, -10, -10, 20, 0])", [[-10, -10, 20], [-10, 5, 5]]),
              ("few_ops(300)", True),
              ("len(three_sum(spread(1500)))", 123793)],
       setup="class _Num(int):\n"
             '    """An int that counts additions and subtractions, so a test can check how much work your code did."""\n'
             "    ops = 0\n"
             "    def __add__(self, o):\n"
             "        _Num.ops += 1\n"
             "        return _Num(int.__add__(self, o))\n"
             "    def __radd__(self, o):\n"
             "        _Num.ops += 1\n"
             "        return _Num(int.__radd__(self, o))\n"
             "    def __sub__(self, o):\n"
             "        _Num.ops += 1\n"
             "        return _Num(int.__sub__(self, o))\n"
             "    def __rsub__(self, o):\n"
             "        _Num.ops += 1\n"
             "        return _Num(int.__rsub__(self, o))\n"
             "    def __neg__(self):\n"
             "        return _Num(-int(self))\n"
             "def spread(n):\n"
             '    """n values between -n and n with some repeats, in a scrambled order."""\n'
             "    return [((i * 7919) % (2 * n + 1)) - n + (i % 3 == 0) * ((i * 31) % 5 - 2) for i in range(n)]\n"
             "def few_ops(n):\n"
             "    vals = spread(n)\n"
             "    _Num.ops = 0\n"
             "    got = three_sum([_Num(v) for v in vals])\n"
             "    ops = _Num.ops\n"
             "    want = sorted({tuple(sorted(t)) for t in _ref(vals)})\n"
             "    return [tuple(t) for t in got] == want and ops <= 3 * n * n\n"
             "def _ref(vals):\n"
             "    a = sorted(vals)\n"
             "    seen = set()\n"
             "    where = {}\n"
             "    for k, v in enumerate(a):\n"
             "        where.setdefault(v, []).append(k)\n"
             "    for i in range(len(a)):\n"
             "        for j in range(i + 1, len(a)):\n"
             "            need = -(a[i] + a[j])\n"
             "            for k in where.get(need, ()):\n"
             "                if k > j:\n"
             "                    seen.add((a[i], a[j], need))\n"
             "                    break\n"
             "    return seen",
       hints=["Three nested loops are O(n^3). Sort the list first.",
              "Fix the first value a[i], then find pairs summing to -a[i] in the rest with two pointers.",
              "To avoid repeated triplets, skip a first value equal to the previous one, and after a match "
              "move lo past every copy of a[lo]."],
       explanation="Sorting costs O(n log n). For each first value `a[i]`, the pair search on `a[i+1:]` is "
                   "the sorted pair-sum problem with target `-a[i]`, solved in O(n) with two pointers, so "
                   "the whole search is O(n^2). Duplicates are skipped at two places: a first value equal "
                   "to the previous first value would produce the same triplets, and after a match the "
                   "middle value is moved past its copies. Because the list is sorted and `i`, `lo` and "
                   "`hi` only produce increasing triplets in order, the output is already sorted.",
       wrong=[("tries every triplet and removes repeats with a set, O(n^3)",
               "from itertools import combinations\n"
               "\n"
               "def three_sum(nums):\n"
               "    found = {tuple(sorted(t)) for t in combinations(nums, 3) if t[0] + t[1] + t[2] == 0}\n"
               "    return [list(t) for t in sorted(found)]"),
              ("does not skip repeated values, so triplets appear twice",
               "def three_sum(nums):\n"
               "    a = sorted(nums)\n"
               "    out = []\n"
               "    for i in range(len(a) - 2):\n"
               "        lo, hi = i + 1, len(a) - 1\n"
               "        while lo < hi:\n"
               "            s = a[i] + a[lo] + a[hi]\n"
               "            if s < 0:\n"
               "                lo += 1\n"
               "            elif s > 0:\n"
               "                hi -= 1\n"
               "            else:\n"
               "                out.append([a[i], a[lo], a[hi]])\n"
               "                lo += 1\n"
               "                hi -= 1\n"
               "    return out"),
              ("skips a first value equal to the next one, losing triplets like [-1, -1, 2]",
               "def three_sum(nums):\n"
               "    a = sorted(nums)\n"
               "    out = []\n"
               "    for i in range(len(a) - 2):\n"
               "        if a[i] == a[i + 1]:\n"
               "            continue\n"
               "        lo, hi = i + 1, len(a) - 1\n"
               "        while lo < hi:\n"
               "            s = a[i] + a[lo] + a[hi]\n"
               "            if s < 0:\n"
               "                lo += 1\n"
               "            elif s > 0:\n"
               "                hi -= 1\n"
               "            else:\n"
               "                out.append([a[i], a[lo], a[hi]])\n"
               "                lo += 1\n"
               "                while lo < hi and a[lo] == a[lo - 1]:\n"
               "                    lo += 1\n"
               "                hi -= 1\n"
               "    return out"),
              ("stops the pair search at the first match for each first value",
               "def three_sum(nums):\n"
               "    a = sorted(nums)\n"
               "    out = []\n"
               "    for i in range(len(a) - 2):\n"
               "        if i > 0 and a[i] == a[i - 1]:\n"
               "            continue\n"
               "        lo, hi = i + 1, len(a) - 1\n"
               "        while lo < hi:\n"
               "            s = a[i] + a[lo] + a[hi]\n"
               "            if s < 0:\n"
               "                lo += 1\n"
               "            elif s > 0:\n"
               "                hi -= 1\n"
               "            else:\n"
               "                out.append([a[i], a[lo], a[hi]])\n"
               "                break\n"
               "    return out")]),
    # ---- Sliding Window ----
    ch("dsa.sw.shortest_at_least", "linear_structures.arrays_strings.sliding_window", "Shortest run reaching a sum", "intermediate",
       "All values in `nums` are positive. Return the length of the shortest run of consecutive values "
       "whose sum is at least `target`, or 0 if no run reaches it.\n\n"
       "For `nums = [2, 3, 1, 2, 4, 3]` and `target = 7` the answer is 2 (the run `[4, 3]`).\n\n"
       "One test counts the values your code reads from `nums` and allows at most 3 per value.",
       "def shortest_at_least(nums, target):\n"
       "    pass",
       "def shortest_at_least(nums, target):\n"
       "    left, s, best = 0, 0, 0\n"
       "    for right in range(len(nums)):\n"
       "        s += nums[right]\n"
       "        while s >= target:                       # the window is valid: record it, then shrink\n"
       "            if best == 0 or right - left + 1 < best:\n"
       "                best = right - left + 1\n"
       "            s -= nums[left]\n"
       "            left += 1\n"
       "    return best",
       tests=[("shortest_at_least([2, 3, 1, 2, 4, 3], 7)", 2),
              ("shortest_at_least([1, 4, 4], 4)", 1),
              ("shortest_at_least([1, 1, 1, 1, 1], 11)", 0),
              ("shortest_at_least([], 3)", 0),
              ("shortest_at_least([5], 5)", 1),
              ("shortest_at_least([1, 2, 3, 4, 5], 15)", 5),
              ("shortest_at_least([1, 2, 3, 4, 5], 11)", 3),
              ("shortest_at_least([10, 1, 1, 1, 10], 12)", 3),
              ("shortest_at_least([3, 1, 1, 1, 1, 9], 10)", 2),
              ("few_reads(5000)", True),
              ("shortest_at_least(ramp(300000), 2000000)", 285715)],
       setup="class _Watched(list):\n"
             '    """A list that counts the values your code reads, so a test can check how much work it did."""\n'
             "    reads = 0\n"
             "    def __getitem__(self, i):\n"
             "        _Watched.reads += 1 if isinstance(i, int) else len(range(*i.indices(len(self))))\n"
             "        return list.__getitem__(self, i)\n"
             "    def __iter__(self):\n"
             "        for i in range(len(self)):\n"
             "            yield self[i]\n"
             "\n"
             "def ramp(n):\n"
             "    return [1 + (i * 7) % 13 for i in range(n)]\n"
             "def few_reads(n):\n"
             "    nums = ramp(n)\n"
             "    _Watched.reads = 0\n"
             "    got = shortest_at_least(_Watched(nums), 400)\n"
             "    best, left, s = 0, 0, 0                         # the expected answer, by the same method on a plain list\n"
             "    for right in range(n):\n"
             "        s += nums[right]\n"
             "        while s >= 400:\n"
             "            best = right - left + 1 if best == 0 else min(best, right - left + 1)\n"
             "            s -= nums[left]\n"
             "            left += 1\n"
             "    return got == best and _Watched.reads <= 3 * n",
       hints=["Trying every start and end is O(n^2). Keep a window [left, right] and its sum instead.",
              "Grow the window on the right. While its sum is at least the target, record its length and "
              "drop the leftmost value.",
              "Shrink with `while`, not `if`: one new value can let several old ones go."],
       explanation="Because every value is positive, adding a value on the right only increases the sum and "
                   "removing one on the left only decreases it. So once a window reaches the target, the "
                   "only way to find a shorter valid window ending at the same place is to drop values from "
                   "the left, and a left value dropped once is never needed again for a later `right`. Each "
                   "index enters and leaves the window at most once: O(n) time and O(1) memory.",
       wrong=[("tries every start, O(n^2)",
               "def shortest_at_least(nums, target):\n"
               "    best = 0\n"
               "    for i in range(len(nums)):\n"
               "        s = 0\n"
               "        for j in range(i, len(nums)):\n"
               "            s += nums[j]\n"
               "            if s >= target:\n"
               "                if best == 0 or j - i + 1 < best:\n"
               "                    best = j - i + 1\n"
               "                break\n"
               "    return best"),
              ("shrinks with if instead of while, dropping at most one value per step",
               "def shortest_at_least(nums, target):\n"
               "    left, s, best = 0, 0, 0\n"
               "    for right in range(len(nums)):\n"
               "        s += nums[right]\n"
               "        if s >= target:\n"
               "            if best == 0 or right - left + 1 < best:\n"
               "                best = right - left + 1\n"
               "            s -= nums[left]\n"
               "            left += 1\n"
               "    return best"),
              ("returns infinity when no run reaches the target",
               "def shortest_at_least(nums, target):\n"
               '    left, s, best = 0, 0, float("inf")\n'
               "    for right in range(len(nums)):\n"
               "        s += nums[right]\n"
               "        while s >= target:\n"
               "            best = min(best, right - left + 1)\n"
               "            s -= nums[left]\n"
               "            left += 1\n"
               "    return best"),
              ("measures the window one too short, right - left",
               "def shortest_at_least(nums, target):\n"
               "    left, s, best = 0, 0, 0\n"
               "    for right in range(len(nums)):\n"
               "        s += nums[right]\n"
               "        while s >= target:\n"
               "            if best == 0 or right - left < best:\n"
               "                best = right - left\n"
               "            s -= nums[left]\n"
               "            left += 1\n"
               "    return best")]),
    ch("dsa.sw.longest_unique", "linear_structures.arrays_strings.sliding_window", "Longest run without a repeat", "intermediate",
       "Return the length of the longest run of consecutive characters in `s` in which no character appears "
       'twice. For `"abcabcbb"` the answer is 3 (`"abc"`), and for `"pwwkew"` it is 3 (`"wke"`).\n\n'
       "`s` can contain any characters, not only letters. One test counts the characters your code reads "
       "(by index, slicing, `in`, `find`, `index` or `count` on the string) and allows at most 3 per "
       "character.",
       "def longest_unique(s):\n"
       "    pass",
       "def longest_unique(s):\n"
       "    last, left, best = {}, 0, 0\n"
       "    for right in range(len(s)):\n"
       "        ch = s[right]\n"
       "        if ch in last and last[ch] >= left:\n"
       "            left = last[ch] + 1                  # jump past the earlier copy of ch\n"
       "        last[ch] = right\n"
       "        best = max(best, right - left + 1)\n"
       "    return best",
       tests=[('longest_unique("abcabcbb")', 3),
              ('longest_unique("bbbbb")', 1),
              ('longest_unique("pwwkew")', 3),
              ('longest_unique("")', 0),
              ('longest_unique("abba")', 2),
              ('longest_unique("dvdf")', 3),
              ('longest_unique(" ")', 1),
              ('longest_unique("tmmzuxt")', 5),
              ('longest_unique("a1!a1!b")', 4),
              ("few_reads(4000)", True),
              ("longest_unique(wide(300000))", 3000)],
       setup="class _WStr(str):\n"
             '    """A string that counts the characters your code reads, so a test can check how much work it did."""\n'
             "    reads = 0\n"
             "    def __getitem__(self, k):\n"
             "        _WStr.reads += len(range(*k.indices(len(self)))) if isinstance(k, slice) else 1\n"
             "        return str.__getitem__(self, k)\n"
             "    def __iter__(self):\n"
             "        for i in range(len(self)):\n"
             "            yield self[i]\n"
             "    def _scan(self, name, *a):\n"
             "        _WStr.reads += len(self)\n"
             "        return getattr(str, name)(self, *a)\n"
             "    def __contains__(self, x):\n"
             '        return self._scan("__contains__", x)\n'
             "    def find(self, *a):\n"
             '        return self._scan("find", *a)\n'
             "    def index(self, *a):\n"
             '        return self._scan("index", *a)\n'
             "    def count(self, *a):\n"
             '        return self._scan("count", *a)\n'
             "\n"
             "def wide(n, k=3000):\n"
             '    """n characters drawn from k different ones, so the windows get long."""\n'
             '    return "".join(chr(0x4E00 + (i * 7919) % k) for i in range(n))\n'
             "def few_reads(n):\n"
             "    s = wide(n, 500)\n"
             "    last, left, best = {}, 0, 0                     # the expected answer, by the same method on a plain string\n"
             "    for right, ch in enumerate(s):\n"
             "        if ch in last and last[ch] >= left:\n"
             "            left = last[ch] + 1\n"
             "        last[ch] = right\n"
             "        best = max(best, right - left + 1)\n"
             "    _WStr.reads = 0\n"
             "    got = longest_unique(_WStr(s))\n"
             "    return got == best and _WStr.reads <= 3 * n",
       hints=["Checking every start and extending until a repeat can be O(n * w) for windows of length w.",
              "Keep a window with no repeats. When the new character is already inside it, move the left "
              "edge past the earlier copy.",
              "Remember where each character was last seen. Only a copy at or after `left` is inside the "
              "window."],
       explanation="The window `s[left:right + 1]` never holds a repeat. When `s[right]` was last seen at "
                   "an index inside the window, every window that contains both copies is invalid, so "
                   "`left` jumps to one past that index. The check `last[ch] >= left` matters: a copy seen "
                   "before `left` is already outside, and jumping to it would move `left` backwards (try "
                   '`"abba"`). Each character is read once: O(n) time, O(k) memory for k distinct '
                   "characters.",
       wrong=[("checks every start and extends until a repeat",
               "def longest_unique(s):\n"
               "    best = 0\n"
               "    for i in range(len(s)):\n"
               "        seen = set()\n"
               "        for j in range(i, len(s)):\n"
               "            if s[j] in seen:\n"
               "                break\n"
               "            seen.add(s[j])\n"
               "        best = max(best, len(seen))\n"
               "    return best"),
              ("jumps to the last copy even when it is already outside the window",
               "def longest_unique(s):\n"
               "    last, left, best = {}, 0, 0\n"
               "    for right in range(len(s)):\n"
               "        ch = s[right]\n"
               "        if ch in last:\n"
               "            left = last[ch] + 1\n"
               "        last[ch] = right\n"
               "        best = max(best, right - left + 1)\n"
               "    return best"),
              ("restarts the window at the repeated character",
               "def longest_unique(s):\n"
               "    seen, left, best = set(), 0, 0\n"
               "    for right in range(len(s)):\n"
               "        ch = s[right]\n"
               "        if ch in seen:\n"
               "            seen = set()\n"
               "            left = right\n"
               "        seen.add(ch)\n"
               "        best = max(best, right - left + 1)\n"
               "    return best"),
              ("tests the new character against a slice of the window",
               "def longest_unique(s):\n"
               "    left, best = 0, 0\n"
               "    for right in range(len(s)):\n"
               "        k = s[left:right].find(s[right])\n"
               "        if k >= 0:\n"
               "            left += k + 1\n"
               "        best = max(best, right - left + 1)\n"
               "    return best")]),
    ch("dsa.sw.min_window", "linear_structures.arrays_strings.sliding_window", "Smallest window covering a pattern", "advanced",
       "Return the shortest run of consecutive characters of `s` that contains every character of `t`, "
       "counting repeats: if `t` has two `a`s, the run needs at least two. If several runs are equally "
       'short, return the leftmost. Return `""` if there is none, or if `t` is empty.\n\n'
       'For `s = "ADOBECODEBANC"` and `t = "ABC"` the answer is `"BANC"`.\n\n'
       "One test counts the characters of `s` your code reads (by index, slicing, `in`, `find`, `index` or "
       "`count`) and allows at most 4 per character.",
       "def min_window(s, t):\n"
       "    pass",
       "from collections import Counter\n"
       "\n"
       "def min_window(s, t):\n"
       "    if not t:\n"
       '        return ""\n'
       "    need, missing = Counter(t), len(t)          # need[c] > 0: still missing; < 0: spare copies in the window\n"
       "    left, best_len, best_left = 0, 0, 0\n"
       "    for right in range(len(s)):\n"
       "        ch = s[right]\n"
       "        if need[ch] > 0:\n"
       "            missing -= 1\n"
       "        need[ch] -= 1\n"
       "        while missing == 0:                      # the window covers t: record it, then shrink\n"
       "            if best_len == 0 or right - left + 1 < best_len:\n"
       "                best_len, best_left = right - left + 1, left\n"
       "            gone = s[left]\n"
       "            need[gone] += 1\n"
       "            if need[gone] > 0:\n"
       "                missing += 1\n"
       "            left += 1\n"
       "    return s[best_left:best_left + best_len]",
       tests=[('min_window("ADOBECODEBANC", "ABC")', 'BANC'),
              ('min_window("a", "a")', 'a'),
              ('min_window("a", "aa")', ''),
              ('min_window("aa", "aa")', 'aa'),
              ('min_window("abc", "")', ''),
              ('min_window("", "a")', ''),
              ('min_window("ab", "b")', 'b'),
              ('min_window("bba", "ab")', 'ba'),
              ('min_window("cabwefgewcwaefgcf", "cae")', 'cwae'),
              ('min_window("abcab", "ab")', 'ab'),
              ('min_window("abcba", "ab")', 'ab'),
              ('min_window("aaflslflsldkalskaaa", "aaa")', 'aaa'),
              ("few_reads(300)", True),
              ("few_reads(20000)", True),
              ('len(min_window(long_text(300000), "zyx"))', 90001)],
       setup="class _WStr(str):\n"
             '    """A string that counts the characters your code reads, so a test can check how much work it did."""\n'
             "    reads = 0\n"
             "    def __getitem__(self, k):\n"
             "        _WStr.reads += len(range(*k.indices(len(self)))) if isinstance(k, slice) else 1\n"
             "        return str.__getitem__(self, k)\n"
             "    def __iter__(self):\n"
             "        for i in range(len(self)):\n"
             "            yield self[i]\n"
             "    def _scan(self, name, *a):\n"
             "        _WStr.reads += len(self)\n"
             "        return getattr(str, name)(self, *a)\n"
             "    def __contains__(self, x):\n"
             '        return self._scan("__contains__", x)\n'
             "    def find(self, *a):\n"
             '        return self._scan("find", *a)\n'
             "    def index(self, *a):\n"
             '        return self._scan("index", *a)\n'
             "    def count(self, *a):\n"
             '        return self._scan("count", *a)\n'
             "\n"
             "def long_text(n):\n"
             '    """Mostly the letters a to w, with x, y and z scattered far apart."""\n'
             "    body = [chr(97 + (i * 7) % 23) for i in range(n)]\n"
             '    for k, ch in ((n // 5, "x"), (n // 2, "y"), (n - n // 7, "z"), (n // 3, "z"), (2 * n // 3, "x")):\n'
             "        body[k] = ch\n"
             '    return "".join(body)\n'
             "def few_reads(n):\n"
             "    s = long_text(n)                                # the shortest cover runs from the x at n // 5 to the y at n // 2\n"
             "    _WStr.reads = 0\n"
             '    got = min_window(_WStr(s), "xyz")\n'
             "    return got == s[n // 5:n // 2 + 1] and _WStr.reads <= 4 * n",
       hints=["Checking every substring is O(n^2) substrings, each needing a check.",
              "Grow the window on the right until it covers t, then shrink it from the left while it still "
              "covers t.",
              "Keep counts of what t still needs and one number for how many characters are missing, so "
              "checking coverage is O(1)."],
       explanation="`need[c]` starts as the count of `c` in `t`. Adding a character lowers its count; when "
                   "the count was positive, one missing character was found. When `missing` reaches 0 the "
                   "window covers `t`, so it is recorded and shrunk from the left until removing a "
                   "character makes some count positive again. Both pointers only move forward, so each "
                   "character is added and removed at most once: O(n + m) time. Recording only strictly "
                   "shorter windows keeps the leftmost of equal length.",
       wrong=[("ignores repeats in t, needing each character only once",
               "from collections import Counter\n"
               "\n"
               "def min_window(s, t):\n"
               "    if not t:\n"
               '        return ""\n'
               "    need, missing = Counter(set(t)), len(set(t))\n"
               "    left, best_len, best_left = 0, 0, 0\n"
               "    for right in range(len(s)):\n"
               "        ch = s[right]\n"
               "        if need[ch] > 0:\n"
               "            missing -= 1\n"
               "        need[ch] -= 1\n"
               "        while missing == 0:\n"
               "            if best_len == 0 or right - left + 1 < best_len:\n"
               "                best_len, best_left = right - left + 1, left\n"
               "            need[s[left]] += 1\n"
               "            if need[s[left]] > 0:\n"
               "                missing += 1\n"
               "            left += 1\n"
               "    return s[best_left:best_left + best_len]"),
              ("checks every substring with a counter",
               "from collections import Counter\n"
               "\n"
               "def min_window(s, t):\n"
               "    if not t:\n"
               '        return ""\n'
               "    want = Counter(t)\n"
               '    best = ""\n'
               "    for i in range(len(s)):\n"
               "        for j in range(i + 1, len(s) + 1):\n"
               "            if (not best or j - i < len(best)) and not (want - Counter(s[i:j])):\n"
               "                best = s[i:j]\n"
               "                break\n"
               "    return best"),
              ("keeps the last of several equally short windows instead of the leftmost",
               "from collections import Counter\n"
               "\n"
               "def min_window(s, t):\n"
               "    if not t:\n"
               '        return ""\n'
               "    need, missing = Counter(t), len(t)\n"
               "    left, best_len, best_left = 0, 0, 0\n"
               "    for right in range(len(s)):\n"
               "        ch = s[right]\n"
               "        if need[ch] > 0:\n"
               "            missing -= 1\n"
               "        need[ch] -= 1\n"
               "        while missing == 0:\n"
               "            if best_len == 0 or right - left + 1 <= best_len:\n"
               "                best_len, best_left = right - left + 1, left\n"
               "            need[s[left]] += 1\n"
               "            if need[s[left]] > 0:\n"
               "                missing += 1\n"
               "            left += 1\n"
               "    return s[best_left:best_left + best_len]"),
              ("treats an empty t like any other pattern",
               "from collections import Counter\n"
               "\n"
               "def min_window(s, t):\n"
               "    need, missing = Counter(t), len(t)\n"
               "    left, best_len, best_left = 0, 0, 0\n"
               "    for right in range(len(s)):\n"
               "        ch = s[right]\n"
               "        if need[ch] > 0:\n"
               "            missing -= 1\n"
               "        need[ch] -= 1\n"
               "        while missing == 0 and left <= right:\n"
               "            if best_len == 0 or right - left + 1 < best_len:\n"
               "                best_len, best_left = right - left + 1, left\n"
               "            need[s[left]] += 1\n"
               "            if need[s[left]] > 0:\n"
               "                missing += 1\n"
               "            left += 1\n"
               "    return s[best_left:best_left + best_len]")]),
    # ---- Prefix Sums ----
    ch("dsa.ps.range_sums", "linear_structures.arrays_strings.prefix_sums", "Answer many range sums", "beginner",
       "Given a list `nums` and a list of `queries`, where each query is a pair `(left, right)` with `0 <= "
       "left <= right < len(nums)`, return a list with the sum of `nums[left..right]` (both ends included) "
       "for each query, in order.\n\n"
       "For `nums = [3, -1, 4, 1, 5]` and `queries = [(0, 2), (1, 4), (3, 3)]` the answer is `[6, 9, 1]`.\n\n"
       "One test counts the values your code reads from `nums` and allows at most 2 per value, however many "
       "queries there are.",
       "def range_sums(nums, queries):\n"
       "    pass",
       "def range_sums(nums, queries):\n"
       "    prefix = [0]                              # prefix[i] is the sum of the first i values\n"
       "    for x in nums:\n"
       "        prefix.append(prefix[-1] + x)\n"
       "    return [prefix[right + 1] - prefix[left] for left, right in queries]",
       tests=[("range_sums([3, -1, 4, 1, 5], [(0, 2), (1, 4), (3, 3)])", [6, 9, 1]),
              ("range_sums([7], [(0, 0)])", [7]),
              ("range_sums([1, 2, 3, 4], [(0, 0), (0, 3), (1, 2), (3, 3), (2, 3)])", [1, 10, 5, 4, 7]),
              ("range_sums([-2, -3, 5, 0, -1], [(0, 1), (0, 4), (2, 4), (1, 1)])", [-5, -1, 4, -3]),
              ("range_sums([4, 4, 4], [])", []),
              ("few_reads(3000, 3000)", True),
              ("big(200000, 200000)", (200000, -364, -47, -50))],
       setup="class _Watched(list):\n"
             '    """A list that counts the values your code reads, so a test can check how much work it did."""\n'
             "    reads = 0\n"
             "    def __getitem__(self, i):\n"
             "        _Watched.reads += 1 if isinstance(i, int) else len(range(*i.indices(len(self))))\n"
             "        return list.__getitem__(self, i)\n"
             "    def __iter__(self):\n"
             "        for i in range(len(self)):\n"
             "            yield self[i]\n"
             "\n"
             "def values(n):\n"
             "    return [(i * 37) % 101 - 50 for i in range(n)]\n"
             "def half_queries(n, q):\n"
             "    return [(i % (n // 2), i % (n // 2) + n // 2 - 1) for i in range(q)]\n"
             "def few_reads(n, q):\n"
             "    nums, queries = values(n), half_queries(n, q)\n"
             "    _Watched.reads = 0\n"
             "    got = range_sums(_Watched(nums), queries)\n"
             "    ok = all(got[i] == sum(nums[a:b + 1]) for i, (a, b) in enumerate(queries[:50]))\n"
             "    return ok and len(got) == q and _Watched.reads <= 2 * n\n"
             "def big(n, q):\n"
             "    got = range_sums(values(n), half_queries(n, q))\n"
             "    return len(got), sum(got), got[0], got[-1]",
       hints=["Summing each range directly costs O(n) per query. Do the adding once, before the queries.",
              "Build `prefix` with `prefix[0] = 0` and `prefix[i + 1] = prefix[i] + nums[i]`.",
              "The sum of `nums[left..right]` is `prefix[right + 1] - prefix[left]`."],
       explanation="`prefix[i]` holds the sum of the first `i` values, so the values from `left` to `right` "
                   "are the first `right + 1` values minus the first `left`. Building `prefix` reads each "
                   "value once, O(n), and then each query costs two lookups, O(1). The leading 0 makes a "
                   "range starting at index 0 work without a special case.",
       wrong=[("sums each range directly, O(n) per query",
               "def range_sums(nums, queries):\n"
               "    return [sum(nums[left:right + 1]) for left, right in queries]"),
              ("leaves out the right end, prefix[right] - prefix[left]",
               "def range_sums(nums, queries):\n"
               "    prefix = [0]\n"
               "    for x in nums:\n"
               "        prefix.append(prefix[-1] + x)\n"
               "    return [prefix[right] - prefix[left] for left, right in queries]"),
              ("prefix without the leading 0, so left = 0 reads prefix[-1]",
               "def range_sums(nums, queries):\n"
               "    prefix = []\n"
               "    total = 0\n"
               "    for x in nums:\n"
               "        total += x\n"
               "        prefix.append(total)\n"
               "    return [prefix[right] - prefix[left - 1] for left, right in queries]"),
              ("rebuilds the prefix array for every query",
               "def range_sums(nums, queries):\n"
               "    out = []\n"
               "    for left, right in queries:\n"
               "        prefix = [0]\n"
               "        for x in nums:\n"
               "            prefix.append(prefix[-1] + x)\n"
               "        out.append(prefix[right + 1] - prefix[left])\n"
               "    return out")]),
    ch("dsa.ps.count_sum_k", "linear_structures.arrays_strings.prefix_sums", "Count subarrays with sum k", "intermediate",
       "Return how many runs of consecutive values in `nums` (non-empty subarrays) have a sum of exactly "
       "`k`. The values may be negative, positive or zero.\n\n"
       "For `nums = [1, 1, 1]` and `k = 2` the answer is 2. For `nums = [1, -1, 1, -1]` and `k = 0` the "
       "answer is 4.\n\n"
       "One test counts the values your code reads from `nums` and allows at most 3 per value.",
       "def count_sum_k(nums, k):\n"
       "    pass",
       "def count_sum_k(nums, k):\n"
       "    seen = {0: 1}                 # how many prefixes so far have each sum; the empty prefix has sum 0\n"
       "    running = count = 0\n"
       "    for x in nums:\n"
       "        running += x\n"
       "        count += seen.get(running - k, 0)   # earlier prefixes p with running - p == k\n"
       "        seen[running] = seen.get(running, 0) + 1\n"
       "    return count",
       tests=[("count_sum_k([1, 1, 1], 2)", 2),
              ("count_sum_k([1, 2, 3], 3)", 2),
              ("count_sum_k([1, -1, 1, -1], 0)", 4),
              ("count_sum_k([3, 4, 7, 2, -3, 1, 4, 2], 7)", 4),
              ("count_sum_k([], 0)", 0),
              ("count_sum_k([5], 5)", 1),
              ("count_sum_k([0, 0, 0], 0)", 6),
              ("count_sum_k([-1, -1, 1], 0)", 1),
              ("count_sum_k([2, -1, 2], 3)", 1),
              ("count_sum_k([1, 2, 1, 2, 1], 3)", 4),
              ("few_reads(2000)", True),
              ("count_sum_k(waves(300000), 4)", 3333400000)],
       setup="class _Watched(list):\n"
             '    """A list that counts the values your code reads, so a test can check how much work it did."""\n'
             "    reads = 0\n"
             "    def __getitem__(self, i):\n"
             "        _Watched.reads += 1 if isinstance(i, int) else len(range(*i.indices(len(self))))\n"
             "        return list.__getitem__(self, i)\n"
             "    def __iter__(self):\n"
             "        for i in range(len(self)):\n"
             "            yield self[i]\n"
             "\n"
             "def waves(n):\n"
             "    return [(i * 7) % 9 - 4 for i in range(n)]\n"
             "def few_reads(n):\n"
             "    nums = waves(n)\n"
             "    _Watched.reads = 0\n"
             "    got = count_sum_k(_Watched(nums), 3)\n"
             "    seen, run, want = {0: 1}, 0, 0              # the expected count, by the same method on a plain list\n"
             "    for x in nums:\n"
             "        run += x\n"
             "        want += seen.get(run - 3, 0)\n"
             "        seen[run] = seen.get(run, 0) + 1\n"
             "    return got == want and _Watched.reads <= 3 * n",
       hints=["A subarray `nums[i..j]` has sum `P[j + 1] - P[i]`, where `P` holds prefix sums.",
              "Scan once, keeping the running sum. A subarray ending here has sum k when an earlier prefix "
              "equals `running - k`.",
              "Count earlier prefixes in a dictionary, and start it with `{0: 1}` for the empty prefix."],
       explanation="Let `running` be the sum of the values so far. A subarray ending at the current value "
                   "has sum `k` exactly when some earlier prefix sum equals `running - k`, so the "
                   'dictionary of earlier prefix counts answers "how many subarrays end here" in O(1). '
                   "Looking up before adding the current prefix keeps empty subarrays out. One pass, O(n) "
                   "time and O(n) memory. A sliding window cannot do this, because negative values make the "
                   "sum go down as the window grows.",
       wrong=[("tries every start, O(n^2)",
               "def count_sum_k(nums, k):\n"
               "    count = 0\n"
               "    for i in range(len(nums)):\n"
               "        s = 0\n"
               "        for j in range(i, len(nums)):\n"
               "            s += nums[j]\n"
               "            if s == k:\n"
               "                count += 1\n"
               "    return count"),
              ("uses a sliding window, which breaks with negative values",
               "def count_sum_k(nums, k):\n"
               "    left = s = count = 0\n"
               "    for right in range(len(nums)):\n"
               "        s += nums[right]\n"
               "        while s > k and left <= right:\n"
               "            s -= nums[left]\n"
               "            left += 1\n"
               "        if s == k and left <= right:\n"
               "            count += 1\n"
               "    return count"),
              ("forgets the empty prefix, so subarrays starting at 0 are missed",
               "def count_sum_k(nums, k):\n"
               "    seen = {}\n"
               "    running = count = 0\n"
               "    for x in nums:\n"
               "        running += x\n"
               "        count += seen.get(running - k, 0)\n"
               "        seen[running] = seen.get(running, 0) + 1\n"
               "    return count"),
              ("adds the current prefix before looking up, counting empty subarrays when k = 0",
               "def count_sum_k(nums, k):\n"
               "    seen = {0: 1}\n"
               "    running = count = 0\n"
               "    for x in nums:\n"
               "        running += x\n"
               "        seen[running] = seen.get(running, 0) + 1\n"
               "        count += seen.get(running - k, 0)\n"
               "    return count")]),
    ch("dsa.ps.apply_updates", "linear_structures.arrays_strings.prefix_sums", "Apply range updates", "intermediate",
       "Start with a list of `n` zeros. Each update `(left, right, value)` adds `value` to every position "
       "from `left` to `right`, both ends included, with `0 <= left <= right < n`. Return the list after "
       "all the updates.\n\n"
       "For `n = 5` and `updates = [(1, 3, 2), (2, 4, 3), (0, 2, -2)]` the answer is `[-2, 0, 3, 5, 3]`.\n\n"
       "One test counts how many times your code adds or subtracts an update's `value` and allows at most 3 "
       "per update, however wide the ranges are.",
       "def apply_updates(n, updates):\n"
       "    pass",
       "def apply_updates(n, updates):\n"
       "    diff = [0] * (n + 1)          # one extra slot so right + 1 never falls off the end\n"
       "    for left, right, value in updates:\n"
       "        diff[left] += value       # the value starts here...\n"
       "        diff[right + 1] -= value  # ...and stops after right\n"
       "    out, running = [], 0\n"
       "    for i in range(n):\n"
       "        running += diff[i]\n"
       "        out.append(running)\n"
       "    return out",
       tests=[("apply_updates(5, [(1, 3, 2), (2, 4, 3), (0, 2, -2)])", [-2, 0, 3, 5, 3]),
              ("apply_updates(3, [])", [0, 0, 0]),
              ("apply_updates(4, [(0, 3, 1)])", [1, 1, 1, 1]),
              ("apply_updates(4, [(3, 3, 5), (0, 0, -1)])", [-1, 0, 0, 5]),
              ("apply_updates(1, [(0, 0, 7), (0, 0, -7), (0, 0, 2)])", [2]),
              ("apply_updates(6, [(2, 5, 4), (1, 2, -3)])", [0, -3, 1, 4, 4, 4]),
              ("few_adds(2000, 500)", True),
              ("big(200000, 200000)", (200000, -500008, 0, -1, 0))],
       setup="class _Num(int):\n"
             '    """A number that counts how often it is added or subtracted."""\n'
             "    uses = 0\n"
             "    def _count(self, result):\n"
             "        _Num.uses += 1\n"
             "        return result\n"
             "    def __add__(self, other):\n"
             "        return self._count(int(self) + other)\n"
             "    def __radd__(self, other):\n"
             "        return self._count(other + int(self))\n"
             "    def __sub__(self, other):\n"
             "        return self._count(int(self) - other)\n"
             "    def __rsub__(self, other):\n"
             "        return self._count(other - int(self))\n"
             "def wide(n, count):\n"
             "    return [(i % (n // 4), n - 1 - (i * 3) % (n // 4), (i * 5) % 7 - 3) for i in range(count)]\n"
             "def few_adds(n, count):\n"
             "    plain = wide(n, count)\n"
             "    _Num.uses = 0\n"
             "    got = apply_updates(n, [(a, b, _Num(v)) for a, b, v in plain])\n"
             "    want = [0] * n\n"
             "    for a, b, v in plain:\n"
             "        for i in range(a, b + 1):\n"
             "            want[i] += v\n"
             "    return got == want and _Num.uses <= 3 * count\n"
             "def big(n, count):\n"
             "    got = apply_updates(n, wide(n, count))\n"
             "    return len(got), sum(got), got[0], got[n // 2], got[-1]",
       hints=["Adding the value to every position costs O(width) per update. Record only where each update "
              "starts and stops.",
              "Keep `diff` of length n + 1: add value at `diff[left]` and subtract it at `diff[right + 1]`.",
              "The final list is the running sum of `diff`."],
       explanation="A difference array stores how much each position changes compared with the one before "
                   "it. An update on `left..right` raises position `left` and lowers position `right + 1`, "
                   "two operations however wide the range. A running sum over `diff` then rebuilds the "
                   "values. Total O(n + u) for `u` updates, against O(n * u) for adding to every position. "
                   "The extra slot at the end means an update ending at `n - 1` needs no special case.",
       wrong=[("adds the value to every position in the range",
               "def apply_updates(n, updates):\n"
               "    out = [0] * n\n"
               "    for left, right, value in updates:\n"
               "        for i in range(left, right + 1):\n"
               "            out[i] += value\n"
               "    return out"),
              ("uses a diff list of length n, so right = n - 1 falls off the end",
               "def apply_updates(n, updates):\n"
               "    diff = [0] * n\n"
               "    for left, right, value in updates:\n"
               "        diff[left] += value\n"
               "        diff[right + 1] -= value\n"
               "    out, running = [], 0\n"
               "    for i in range(n):\n"
               "        running += diff[i]\n"
               "        out.append(running)\n"
               "    return out"),
              ("subtracts at right instead of right + 1",
               "def apply_updates(n, updates):\n"
               "    diff = [0] * (n + 1)\n"
               "    for left, right, value in updates:\n"
               "        diff[left] += value\n"
               "        diff[right] -= value\n"
               "    out, running = [], 0\n"
               "    for i in range(n):\n"
               "        running += diff[i]\n"
               "        out.append(running)\n"
               "    return out"),
              ("returns the difference array without the running sum",
               "def apply_updates(n, updates):\n"
               "    diff = [0] * (n + 1)\n"
               "    for left, right, value in updates:\n"
               "        diff[left] += value\n"
               "        diff[right + 1] -= value\n"
               "    return diff[:n]")]),
    # ---- Matrices ----
    ch("dsa.mat.spiral_order", "linear_structures.arrays_strings.matrices", "Spiral order", "intermediate",
       "Return the values of a rectangular `matrix` (a list of equal-length rows) in clockwise spiral "
       "order, starting at the top-left corner and moving right. Return `[]` for an empty matrix. Do not "
       "change `matrix`.\n\n"
       "For `[[1, 2, 3], [4, 5, 6], [7, 8, 9]]` the answer is `[1, 2, 3, 6, 9, 8, 7, 4, 5]`.",
       "def spiral_order(matrix):\n"
       "    pass",
       "def spiral_order(matrix):\n"
       "    out = []\n"
       "    if not matrix:\n"
       "        return out\n"
       "    top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1\n"
       "    while top <= bottom and left <= right:\n"
       "        for c in range(left, right + 1):            # along the top row\n"
       "            out.append(matrix[top][c])\n"
       "        top += 1\n"
       "        for r in range(top, bottom + 1):            # down the right column\n"
       "            out.append(matrix[r][right])\n"
       "        right -= 1\n"
       "        if top <= bottom:                           # back along the bottom row, if one is left\n"
       "            for c in range(right, left - 1, -1):\n"
       "                out.append(matrix[bottom][c])\n"
       "            bottom -= 1\n"
       "        if left <= right:                           # up the left column, if one is left\n"
       "            for r in range(bottom, top - 1, -1):\n"
       "                out.append(matrix[r][left])\n"
       "            left += 1\n"
       "    return out",
       tests=[("spiral_order([[1, 2, 3], [4, 5, 6], [7, 8, 9]])", [1, 2, 3, 6, 9, 8, 7, 4, 5]),
              ("spiral_order([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12]])", [1, 2, 3, 4, 8, 12, 11, 10, 9, 5, 6, 7]),
              ("spiral_order([[1, 2, 3]])", [1, 2, 3]),
              ("spiral_order([[1], [2], [3]])", [1, 2, 3]),
              ("spiral_order([[7]])", [7]),
              ("spiral_order([])", []),
              ("spiral_order([[1, 2], [3, 4], [5, 6], [7, 8]])", [1, 2, 4, 6, 8, 7, 5, 3]),
              ("spiral_order([[1, 2, 3, 4, 5], [6, 7, 8, 9, 10]])", [1, 2, 3, 4, 5, 10, 9, 8, 7, 6]),
              ("unchanged()", True),
              ("big(400, 300)", (120000, True, [0, 1, 2], [45749, 45449, 45149]))],
       setup="def grid(rows, cols):\n"
             "    return [[r * cols + c for c in range(cols)] for r in range(rows)]\n"
             "def unchanged():\n"
             "    m = grid(4, 5)\n"
             "    copy = [row[:] for row in m]\n"
             "    out = spiral_order(m)\n"
             "    return m == copy and len(out) == 20\n"
             "def big(rows, cols):\n"
             "    out = spiral_order(grid(rows, cols))\n"
             "    return len(out), sorted(out) == list(range(rows * cols)), out[:3], out[-3:]",
       hints=["Keep four boundaries: top, bottom, left and right. Walk one side, then move that boundary "
              "inwards.",
              "After walking the top row and the right column, a single row or column may be all that is "
              "left.",
              "Check `top <= bottom` before walking the bottom row and `left <= right` before walking up "
              "the left column, or the last row or column is added twice."],
       explanation="Each lap walks the outer ring: the top row left to right, the right column downwards, "
                   "the bottom row right to left and the left column upwards, moving each boundary inwards "
                   "after its side is done. The two checks inside the loop stop the walk from going back "
                   "over a single remaining row or column. Every cell is added once: O(rows x cols) time, "
                   "and no extra memory beyond the answer.",
       wrong=[("no checks before the bottom row and left column, so a lone row is added twice",
               "def spiral_order(matrix):\n"
               "    out = []\n"
               "    if not matrix:\n"
               "        return out\n"
               "    top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1\n"
               "    while top <= bottom and left <= right:\n"
               "        for c in range(left, right + 1):\n"
               "            out.append(matrix[top][c])\n"
               "        top += 1\n"
               "        for r in range(top, bottom + 1):\n"
               "            out.append(matrix[r][right])\n"
               "        right -= 1\n"
               "        for c in range(right, left - 1, -1):\n"
               "            out.append(matrix[bottom][c])\n"
               "        bottom -= 1\n"
               "        for r in range(bottom, top - 1, -1):\n"
               "            out.append(matrix[r][left])\n"
               "        left += 1\n"
               "    return out"),
              ("goes down first, which is anticlockwise",
               "def spiral_order(matrix):\n"
               "    out = []\n"
               "    if not matrix:\n"
               "        return out\n"
               "    top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1\n"
               "    while top <= bottom and left <= right:\n"
               "        for r in range(top, bottom + 1):\n"
               "            out.append(matrix[r][left])\n"
               "        left += 1\n"
               "        for c in range(left, right + 1):\n"
               "            out.append(matrix[bottom][c])\n"
               "        bottom -= 1\n"
               "        if left <= right:\n"
               "            for r in range(bottom, top - 1, -1):\n"
               "                out.append(matrix[r][right])\n"
               "            right -= 1\n"
               "        if top <= bottom:\n"
               "            for c in range(right, left - 1, -1):\n"
               "                out.append(matrix[top][c])\n"
               "            top += 1\n"
               "    return out"),
              ("reads matrix[0] before checking for an empty matrix",
               "def spiral_order(matrix):\n"
               "    out = []\n"
               "    top, bottom, left, right = 0, len(matrix) - 1, 0, len(matrix[0]) - 1\n"
               "    while top <= bottom and left <= right:\n"
               "        for c in range(left, right + 1):\n"
               "            out.append(matrix[top][c])\n"
               "        top += 1\n"
               "        for r in range(top, bottom + 1):\n"
               "            out.append(matrix[r][right])\n"
               "        right -= 1\n"
               "        if top <= bottom:\n"
               "            for c in range(right, left - 1, -1):\n"
               "                out.append(matrix[bottom][c])\n"
               "            bottom -= 1\n"
               "        if left <= right:\n"
               "            for r in range(bottom, top - 1, -1):\n"
               "                out.append(matrix[r][left])\n"
               "            left += 1\n"
               "    return out"),
              ("pops rows off the caller's matrix",
               "def spiral_order(matrix):\n"
               "    out = []\n"
               "    while matrix:\n"
               "        out += matrix.pop(0)\n"
               "        matrix[:] = [list(row) for row in zip(*matrix)][::-1]\n"
               "    return out")]),
    ch("dsa.mat.rotate", "linear_structures.arrays_strings.matrices", "Rotate a square matrix in place", "intermediate",
       "Rotate the square `matrix` (n rows of n values) 90 degrees clockwise **in place**: change the lists "
       "you were given and return nothing.\n\n"
       "`[[1, 2, 3], [4, 5, 6], [7, 8, 9]]` becomes `[[7, 4, 1], [8, 5, 2], [9, 6, 3]]`.\n\n"
       "One test measures the memory your function uses for a 300 by 300 matrix and allows less than a "
       "quarter of what a new matrix would need.",
       "def rotate(matrix):\n"
       "    pass",
       "def rotate(matrix):\n"
       "    n = len(matrix)\n"
       "    for r in range(n):                      # transpose: swap across the main diagonal\n"
       "        for c in range(r + 1, n):           # c > r, so each pair is swapped once\n"
       "            matrix[r][c], matrix[c][r] = matrix[c][r], matrix[r][c]\n"
       "    for row in matrix:                      # then mirror each row\n"
       "        row.reverse()",
       tests=[("rotated([[1, 2, 3], [4, 5, 6], [7, 8, 9]])", [[7, 4, 1], [8, 5, 2], [9, 6, 3]]),
              ("rotated([[1, 2], [3, 4]])", [[3, 1], [4, 2]]),
              ("rotated([[5]])", [[5]]),
              ("rotated([])", []),
              ("rotated([[1, 2, 3, 4], [5, 6, 7, 8], [9, 10, 11, 12], [13, 14, 15, 16]])", [[13, 9, 5, 1], [14, 10, 6, 2], [15, 11, 7, 3], [16, 12, 8, 4]]),
              ("four_turns(6)", True),
              ("small_memory(300)", True)],
       setup="import tracemalloc\n"
             "def square(n):\n"
             "    return [[r * n + c for c in range(n)] for r in range(n)]\n"
             "def rotated(m):\n"
             "    result = rotate(m)\n"
             '    return m if result is None else ("returned a value instead of changing the matrix", m)\n'
             "def four_turns(n):\n"
             "    m = square(n)\n"
             "    for _ in range(4):\n"
             "        rotate(m)\n"
             "    return m == square(n)\n"
             "def small_memory(n):\n"
             "    tracemalloc.start()\n"
             "    m = square(n)\n"
             "    before = tracemalloc.get_traced_memory()[0]\n"
             "    tracemalloc.reset_peak()\n"
             "    rotate(m)\n"
             "    peak = tracemalloc.get_traced_memory()[1]\n"
             "    tracemalloc.stop()\n"
             "    new_matrix = n * (56 + 8 * n)             # bytes for n new row lists, roughly\n"
             "    ok = m[0][:3] == [(n - 1) * n, (n - 2) * n, (n - 3) * n] and m[-1][-1] == n - 1\n"
             "    return ok and peak - before < new_matrix // 4",
       hints=["A clockwise turn sends row r to column n - 1 - r. Two simpler in-place steps combine to give "
              "it.",
              "Transpose the matrix in place (swap matrix[r][c] with matrix[c][r] for c > r), then reverse "
              "each row.",
              "Only swap above the diagonal; swapping every pair twice puts the values back."],
       explanation="Transposing swaps rows with columns, and reversing each row then mirrors left and "
                   "right; together they move the value at (r, c) to (c, n - 1 - r), which is a clockwise "
                   "turn. Both steps swap values inside the existing lists, so the extra memory is O(1), "
                   "and every cell is touched a constant number of times: O(n^2). Rotating anticlockwise is "
                   "the same two steps in the other order.",
       wrong=[("builds a new matrix and only rebinds the local name",
               "def rotate(matrix):\n"
               "    n = len(matrix)\n"
               "    matrix = [[matrix[n - 1 - c][r] for c in range(n)] for r in range(n)]"),
              ("builds a new matrix and copies it back",
               "def rotate(matrix):\n"
               "    matrix[:] = [list(row) for row in zip(*matrix[::-1])]"),
              ("swaps every pair twice, so the transpose undoes itself",
               "def rotate(matrix):\n"
               "    n = len(matrix)\n"
               "    for r in range(n):\n"
               "        for c in range(n):\n"
               "            matrix[r][c], matrix[c][r] = matrix[c][r], matrix[r][c]\n"
               "    for row in matrix:\n"
               "        row.reverse()"),
              ("reverses the rows first, which turns anticlockwise",
               "def rotate(matrix):\n"
               "    n = len(matrix)\n"
               "    for row in matrix:\n"
               "        row.reverse()\n"
               "    for r in range(n):\n"
               "        for c in range(r + 1, n):\n"
               "            matrix[r][c], matrix[c][r] = matrix[c][r], matrix[r][c]")]),
    ch("dsa.mat.search_sorted", "linear_structures.arrays_strings.matrices", "Search a sorted matrix", "intermediate",
       "Every row of `matrix` is sorted in ascending order from left to right, and every column is sorted "
       "in ascending order from top to bottom. Return `True` if `target` is in the matrix and `False` "
       "otherwise. The matrix may be empty.\n\n"
       "In `[[1, 4, 7], [2, 5, 8], [3, 6, 9]]`, 5 is present and 10 is not.\n\n"
       "One test counts the values your code reads and allows at most 3 per row plus 3 per column.",
       "def search_sorted(matrix, target):\n"
       "    pass",
       "def search_sorted(matrix, target):\n"
       "    if not matrix or not matrix[0]:\n"
       "        return False\n"
       "    r, c = 0, len(matrix[0]) - 1            # start at the top-right corner\n"
       "    while r < len(matrix) and c >= 0:\n"
       "        value = matrix[r][c]\n"
       "        if value == target:\n"
       "            return True\n"
       "        if value > target:\n"
       "            c -= 1                          # the rest of this column is even larger\n"
       "        else:\n"
       "            r += 1                          # the rest of this row is even smaller\n"
       "    return False",
       tests=[("search_sorted([[1, 4, 7], [2, 5, 8], [3, 6, 9]], 5)", True),
              ("search_sorted([[1, 4, 7], [2, 5, 8], [3, 6, 9]], 10)", False),
              ("search_sorted([[1, 4, 7, 11, 15], [2, 5, 8, 12, 19], [3, 6, 9, 16, 22], [10, 13, 14, 17, 24]], 13)", True),
              ("search_sorted([[1, 4, 7, 11, 15], [2, 5, 8, 12, 19], [3, 6, 9, 16, 22], [10, 13, 14, 17, 24]], 20)", False),
              ("search_sorted([[1, 4, 7, 11, 15], [2, 5, 8, 12, 19], [3, 6, 9, 16, 22], [10, 13, 14, 17, 24]], 10)", True),
              ("search_sorted([[1, 3, 5]], 3)", True),
              ("search_sorted([[1], [3], [5]], 4)", False),
              ("search_sorted([], 1)", False),
              ("search_sorted([[]], 1)", False),
              ("search_sorted([[2]], 2)", True),
              ("search_sorted([[2]], 1)", False),
              ("few_reads(300, 301)", True),
              ("few_reads(300, 2)", True),
              ("few_reads(300, 1200)", True)],
       setup="class _Watched(list):\n"
             '    """A row that counts the values your code reads, so a test can check how much work it did."""\n'
             "    reads = 0\n"
             "    def __getitem__(self, i):\n"
             "        _Watched.reads += 1 if isinstance(i, int) else len(range(*i.indices(len(self))))\n"
             "        return list.__getitem__(self, i)\n"
             "    def __iter__(self):\n"
             "        for i in range(len(self)):\n"
             "            yield self[i]\n"
             "    def __contains__(self, x):\n"
             "        _Watched.reads += len(self)\n"
             "        return list.__contains__(self, x)\n"
             "    def index(self, *a):\n"
             "        _Watched.reads += len(self)\n"
             "        return list.index(self, *a)\n"
             "    def count(self, x):\n"
             "        _Watched.reads += len(self)\n"
             "        return list.count(self, x)\n"
             "\n"
             "def stairs(n):\n"
             "    return [_Watched([2 * (r + 2 * c) for c in range(n)]) for r in range(n)]\n"
             "def few_reads(n, target):\n"
             "    m = stairs(n)\n"
             "    _Watched.reads = 0\n"
             "    got = search_sorted(m, target)\n"
             "    want = target % 2 == 0 and 0 <= target <= 2 * (3 * n - 3)\n"
             "    return got == want and _Watched.reads <= 3 * (n + n)",
       hints=["Start in a corner where one direction makes values larger and the other makes them smaller.",
              "At the top-right corner, a value that is too large rules out its whole column, and a value "
              "that is too small rules out its whole row.",
              "Each step removes a row or a column, so there are at most rows + columns steps."],
       explanation="At the top-right cell, everything below is larger and everything to the left is "
                   "smaller. If the value is too large, the target cannot be anywhere in that column, so "
                   "move left; if it is too small, it cannot be in that row, so move down. Each step "
                   "discards a whole row or column, giving O(rows + cols) time and O(1) memory. Binary "
                   "searching each row is O(rows log cols), and reading every cell is O(rows x cols).",
       wrong=[("checks every cell",
               "def search_sorted(matrix, target):\n"
               "    for row in matrix:\n"
               "        for x in row:\n"
               "            if x == target:\n"
               "                return True\n"
               "    return False"),
              ("binary searches every row",
               "def search_sorted(matrix, target):\n"
               "    for row in matrix:\n"
               "        lo, hi = 0, len(row) - 1\n"
               "        while lo <= hi:\n"
               "            mid = (lo + hi) // 2\n"
               "            if row[mid] == target:\n"
               "                return True\n"
               "            if row[mid] < target:\n"
               "                lo = mid + 1\n"
               "            else:\n"
               "                hi = mid - 1\n"
               "    return False"),
              ("treats the matrix as one sorted list and binary searches it",
               "def search_sorted(matrix, target):\n"
               "    if not matrix or not matrix[0]:\n"
               "        return False\n"
               "    cols = len(matrix[0])\n"
               "    lo, hi = 0, len(matrix) * cols - 1\n"
               "    while lo <= hi:\n"
               "        mid = (lo + hi) // 2\n"
               "        value = matrix[mid // cols][mid % cols]\n"
               "        if value == target:\n"
               "            return True\n"
               "        if value < target:\n"
               "            lo = mid + 1\n"
               "        else:\n"
               "            hi = mid - 1\n"
               "    return False"),
              ("stops before the first column, c > 0",
               "def search_sorted(matrix, target):\n"
               "    if not matrix or not matrix[0]:\n"
               "        return False\n"
               "    r, c = 0, len(matrix[0]) - 1\n"
               "    while r < len(matrix) and c > 0:\n"
               "        value = matrix[r][c]\n"
               "        if value == target:\n"
               "            return True\n"
               "        if value > target:\n"
               "            c -= 1\n"
               "        else:\n"
               "            r += 1\n"
               "    return False"),
              ("starts at the top-left, where both directions grow",
               "def search_sorted(matrix, target):\n"
               "    if not matrix or not matrix[0]:\n"
               "        return False\n"
               "    r, c = 0, 0\n"
               "    while r < len(matrix) and c < len(matrix[0]):\n"
               "        value = matrix[r][c]\n"
               "        if value == target:\n"
               "            return True\n"
               "        if c + 1 < len(matrix[0]) and matrix[r][c + 1] <= target:\n"
               "            c += 1\n"
               "        else:\n"
               "            r += 1\n"
               "    return False")]),
    # ---- Hash Tables ----
    ch("dsa.hash.chained_map", "linear_structures.hashing.hash_tables", "Build a hash map", "intermediate",
       "Write a class `HashMap` that stores key-value pairs using separate chaining, **without using `dict` "
       "or `set`**:\n\n"
       "- `put(key, value)` adds the pair, or replaces the value if the key is already there. - `get(key, "
       "default=None)` returns the value for `key`, or `default`. - `remove(key)` deletes the key and "
       "returns `True`, or returns `False` if it was not there. - `len(m)` returns the number of keys.\n\n"
       "Use `hash(key)` to choose a bucket. Keep the table large enough that buckets stay short: one test "
       "inserts 3,000 keys and allows at most 3 key comparisons per lookup on average.",
       "class HashMap:\n"
       "    def put(self, key, value):\n"
       "        pass\n"
       "\n"
       "    def get(self, key, default=None):\n"
       "        pass\n"
       "\n"
       "    def remove(self, key):\n"
       "        pass\n"
       "\n"
       "    def __len__(self):\n"
       "        return 0",
       "class HashMap:\n"
       "    def __init__(self):\n"
       "        self.buckets = [[] for _ in range(8)]\n"
       "        self.size = 0\n"
       "\n"
       "    def _bucket(self, key):\n"
       "        return self.buckets[hash(key) % len(self.buckets)]\n"
       "\n"
       "    def put(self, key, value):\n"
       "        bucket = self._bucket(key)\n"
       "        for i, (k, _) in enumerate(bucket):\n"
       "            if k == key:\n"
       "                bucket[i] = (key, value)        # replace, do not add a second copy\n"
       "                return\n"
       "        bucket.append((key, value))\n"
       "        self.size += 1\n"
       "        if self.size > 0.75 * len(self.buckets):\n"
       "            self._grow()\n"
       "\n"
       "    def get(self, key, default=None):\n"
       "        for k, v in self._bucket(key):\n"
       "            if k == key:\n"
       "                return v\n"
       "        return default\n"
       "\n"
       "    def remove(self, key):\n"
       "        bucket = self._bucket(key)\n"
       "        for i, (k, _) in enumerate(bucket):\n"
       "            if k == key:\n"
       "                bucket.pop(i)\n"
       "                self.size -= 1\n"
       "                return True\n"
       "        return False\n"
       "\n"
       "    def __len__(self):\n"
       "        return self.size\n"
       "\n"
       "    def _grow(self):\n"
       "        old = self.buckets\n"
       "        self.buckets = [[] for _ in range(2 * len(old))]\n"
       "        for bucket in old:                       # every key moves, because the bucket count changed\n"
       "            for k, v in bucket:\n"
       "                self.buckets[hash(k) % len(self.buckets)].append((k, v))",
       tests=[("basic()", [50, 130, 210, 20, None, 4]),
              ("replace()", (2, 2)),
              ("removing()", ([True, False, True, False], None, None, -4, 18)),
              ("mixed_keys()", ('tuple', 'text', 'int', 'negative', 4)),
              ("missing_default()", (None, 0, False, 0)),
              ("no_builtin_maps()", True),
              ("few_checks(3000)", True),
              ("big(100000)", (50000, 9999800001, None, 166666500))],
       setup="def _uses_builtin_map(obj, depth=0):\n"
             '    """True if obj holds a dict or set in its attributes, or in lists and tuples inside them."""\n'
             "    if depth > 3:\n"
             "        return False\n"
             "    if isinstance(obj, (dict, set, frozenset)):\n"
             "        return True\n"
             "    if isinstance(obj, (list, tuple)):\n"
             "        return any(_uses_builtin_map(x, depth + 1) for x in obj[:64])\n"
             '    if depth == 0 and hasattr(obj, "__dict__"):\n'
             "        return any(_uses_builtin_map(v, depth + 1) for v in vars(obj).values())\n"
             "    return False\n"
             "class _Key:\n"
             '    """A key that counts how often it is compared with ==."""\n'
             "    checks = 0\n"
             "    def __init__(self, v):\n"
             "        self.v = v\n"
             "    def __hash__(self):\n"
             "        return hash(self.v)\n"
             "    def __eq__(self, other):\n"
             "        _Key.checks += 1\n"
             "        return isinstance(other, _Key) and self.v == other.v\n"
             "\n"
             "def basic():\n"
             "    m = HashMap()\n"
             "    for k in [5, 13, 21, 2]:\n"
             "        m.put(k, k * 10)\n"
             "    return [m.get(5), m.get(13), m.get(21), m.get(2), m.get(7), len(m)]\n"
             "def replace():\n"
             "    m = HashMap()\n"
             '    m.put("a", 1)\n'
             '    m.put("a", 2)\n'
             '    m.put("b", 3)\n'
             '    return m.get("a"), len(m)\n'
             "def removing():\n"
             "    m = HashMap()\n"
             "    for k in range(20):\n"
             "        m.put(k, -k)\n"
             "    gone = [m.remove(k) for k in (3, 3, 19, 50)]\n"
             "    return gone, m.get(3), m.get(19), m.get(4), len(m)\n"
             "def mixed_keys():\n"
             "    m = HashMap()\n"
             '    m.put((1, 2), "tuple")\n'
             '    m.put("12", "text")\n'
             '    m.put(12, "int")\n'
             '    m.put(-12, "negative")\n'
             '    return m.get((1, 2)), m.get("12"), m.get(12), m.get(-12), len(m)\n'
             "def missing_default():\n"
             "    m = HashMap()\n"
             '    return m.get("x"), m.get("x", 0), m.remove("x"), len(m)\n'
             "def no_builtin_maps():\n"
             "    m = HashMap()\n"
             "    for k in range(100):\n"
             "        m.put(k, k)\n"
             "    return not _uses_builtin_map(m)\n"
             "def few_checks(n):\n"
             "    m = HashMap()\n"
             "    keys = [_Key(i * 7919) for i in range(n)]\n"
             "    for k in keys:\n"
             "        m.put(k, k.v)\n"
             "    _Key.checks = 0\n"
             "    ok = all(m.get(k) == k.v for k in keys)\n"
             "    return ok and _Key.checks <= 3 * n\n"
             "def big(n):\n"
             "    m = HashMap()\n"
             "    for i in range(n):\n"
             "        m.put(i, i * i)\n"
             "    for i in range(0, n, 2):\n"
             "        m.remove(i)\n"
             "    return len(m), m.get(n - 1), m.get(n - 2), sum(m.get(i, 0) for i in range(0, 1000))",
       hints=["Start with a list of empty lists, the buckets. A key goes in bucket `hash(key) % "
              "len(buckets)`.",
              "In `put`, look through the key's bucket first, so an existing key has its value replaced.",
              "When the number of keys passes about 0.75 times the number of buckets, double the buckets "
              "and put every pair into its new bucket."],
       explanation="Each key lives in the bucket chosen by its hash, so a lookup only compares it with the "
                   "keys in that one bucket. Doubling the bucket list whenever the load factor passes 0.75 "
                   "keeps the average bucket length below 1, so `put`, `get` and `remove` cost O(1) on "
                   "average. Resizing touches every pair, but because the table doubles, the total work "
                   "over n inserts is O(n), O(1) amortised per insert. Every pair must be moved on a "
                   "resize, because `hash(key) % capacity` changes when the capacity does.",
       wrong=[("never grows, so 8 buckets hold 3,000 keys",
               "class HashMap:\n"
               "    def __init__(self):\n"
               "        self.buckets = [[] for _ in range(8)]\n"
               "        self.size = 0\n"
               "    def _bucket(self, key):\n"
               "        return self.buckets[hash(key) % len(self.buckets)]\n"
               "    def put(self, key, value):\n"
               "        bucket = self._bucket(key)\n"
               "        for i, (k, _) in enumerate(bucket):\n"
               "            if k == key:\n"
               "                bucket[i] = (key, value)\n"
               "                return\n"
               "        bucket.append((key, value))\n"
               "        self.size += 1\n"
               "    def get(self, key, default=None):\n"
               "        for k, v in self._bucket(key):\n"
               "            if k == key:\n"
               "                return v\n"
               "        return default\n"
               "    def remove(self, key):\n"
               "        bucket = self._bucket(key)\n"
               "        for i, (k, _) in enumerate(bucket):\n"
               "            if k == key:\n"
               "                bucket.pop(i)\n"
               "                self.size -= 1\n"
               "                return True\n"
               "        return False\n"
               "    def __len__(self):\n"
               "        return self.size"),
              ("appends without checking for the key, so put adds duplicates",
               "class HashMap:\n"
               "    def __init__(self):\n"
               "        self.buckets = [[] for _ in range(1024)]\n"
               "        self.size = 0\n"
               "    def put(self, key, value):\n"
               "        self.buckets[hash(key) % 1024].append((key, value))\n"
               "        self.size += 1\n"
               "    def get(self, key, default=None):\n"
               "        for k, v in self.buckets[hash(key) % 1024]:\n"
               "            if k == key:\n"
               "                return v\n"
               "        return default\n"
               "    def remove(self, key):\n"
               "        bucket = self.buckets[hash(key) % 1024]\n"
               "        for i, (k, _) in enumerate(bucket):\n"
               "            if k == key:\n"
               "                bucket.pop(i)\n"
               "                self.size -= 1\n"
               "                return True\n"
               "        return False\n"
               "    def __len__(self):\n"
               "        return self.size"),
              ("grows the bucket list but leaves the pairs in their old buckets",
               "class HashMap:\n"
               "    def __init__(self):\n"
               "        self.buckets = [[] for _ in range(8)]\n"
               "        self.size = 0\n"
               "    def _bucket(self, key):\n"
               "        return self.buckets[hash(key) % len(self.buckets)]\n"
               "    def put(self, key, value):\n"
               "        bucket = self._bucket(key)\n"
               "        for i, (k, _) in enumerate(bucket):\n"
               "            if k == key:\n"
               "                bucket[i] = (key, value)\n"
               "                return\n"
               "        bucket.append((key, value))\n"
               "        self.size += 1\n"
               "        if self.size > 0.75 * len(self.buckets):\n"
               "            self.buckets += [[] for _ in range(len(self.buckets))]\n"
               "    def get(self, key, default=None):\n"
               "        for k, v in self._bucket(key):\n"
               "            if k == key:\n"
               "                return v\n"
               "        return default\n"
               "    def remove(self, key):\n"
               "        bucket = self._bucket(key)\n"
               "        for i, (k, _) in enumerate(bucket):\n"
               "            if k == key:\n"
               "                bucket.pop(i)\n"
               "                self.size -= 1\n"
               "                return True\n"
               "        return False\n"
               "    def __len__(self):\n"
               "        return self.size"),
              ("uses a dict inside",
               "class HashMap:\n"
               "    def __init__(self):\n"
               "        self.data = {}\n"
               "    def put(self, key, value):\n"
               "        self.data[key] = value\n"
               "    def get(self, key, default=None):\n"
               "        return self.data.get(key, default)\n"
               "    def remove(self, key):\n"
               "        return self.data.pop(key, None) is not None or False\n"
               "    def __len__(self):\n"
               "        return len(self.data)"),
              ("keeps one list of pairs and searches it",
               "class HashMap:\n"
               "    def __init__(self):\n"
               "        self.pairs = []\n"
               "    def put(self, key, value):\n"
               "        for i, (k, _) in enumerate(self.pairs):\n"
               "            if k == key:\n"
               "                self.pairs[i] = (key, value)\n"
               "                return\n"
               "        self.pairs.append((key, value))\n"
               "    def get(self, key, default=None):\n"
               "        for k, v in self.pairs:\n"
               "            if k == key:\n"
               "                return v\n"
               "        return default\n"
               "    def remove(self, key):\n"
               "        for i, (k, _) in enumerate(self.pairs):\n"
               "            if k == key:\n"
               "                self.pairs.pop(i)\n"
               "                return True\n"
               "        return False\n"
               "    def __len__(self):\n"
               "        return len(self.pairs)")]),
    ch("dsa.hash.probe_ops", "linear_structures.hashing.hash_tables", "Linear probing with deletions", "intermediate",
       "Simulate an open-addressing hash table of integer keys with `capacity` slots and **linear "
       "probing**: key `k` starts at slot `k % capacity` and, if that slot is taken by another key, tries "
       "the next slot, wrapping round to slot 0 after the last. The table never holds more than `capacity - "
       "1` keys.\n\n"
       '`ops` is a list of `("put", k)`, `("remove", k)` and `("get", k)`. A put of a key already in the '
       'table changes nothing. Return a list with one `True` or `False` for each `"get"`: whether the key '
       "is in the table at that moment.\n\n"
       "Removing a key must not hide the keys that probed past its slot. For example, with capacity 8, "
       'after putting 10, 18 and 26 (all start at slot 2) and removing 18, `("get", 26)` is still `True`.',
       "def probe_ops(capacity, ops):\n"
       "    pass",
       "def probe_ops(capacity, ops):\n"
       '    EMPTY, DELETED = None, "deleted"           # a deleted slot keeps a tombstone\n'
       "    slots = [EMPTY] * capacity\n"
       "\n"
       "    def find(k):\n"
       '        """Slot holding k, or -1. Skips tombstones, stops at an empty slot."""\n'
       "        i = k % capacity\n"
       "        for _ in range(capacity):\n"
       "            if slots[i] is EMPTY:\n"
       "                return -1\n"
       "            if slots[i] == k:\n"
       "                return i\n"
       "            i = (i + 1) % capacity\n"
       "        return -1\n"
       "\n"
       "    out = []\n"
       "    for op, k in ops:\n"
       '        if op == "get":\n'
       "            out.append(find(k) != -1)\n"
       '        elif op == "remove":\n'
       "            i = find(k)\n"
       "            if i != -1:\n"
       "                slots[i] = DELETED\n"
       "        elif find(k) == -1:                    # put a new key in the first free or deleted slot\n"
       "            i = k % capacity\n"
       "            while slots[i] is not EMPTY and slots[i] != DELETED:\n"
       "                i = (i + 1) % capacity\n"
       "            slots[i] = k\n"
       "    return out",
       tests=[("probe_ops(8, [('put', 10), ('put', 18), ('put', 26), ('remove', 18), ('get', 26), ('get', 18)])", [True, False]),
              ("probe_ops(8, [('put', 7), ('put', 15), ('get', 15), ('get', 23)])", [True, False]),
              ("probe_ops(5, [('put', 1), ('put', 6), ('remove', 1), ('put', 6), ('remove', 6), ('get', 6)])", [False]),
              ("probe_ops(5, [('get', 3), ('put', 3), ('get', 3), ('remove', 3), ('get', 3), ('put', 3), ('get', 3)])", [False, True, False, True]),
              ("probe_ops(4, [('put', 0), ('put', 4), ('put', 8), ('remove', 4), ('put', 12), ('get', 8), ('get', 12), ('get', 4)])", [True, True, False]),
              ("probe_ops(7, [('put', 6), ('put', 13), ('put', 20), ('remove', 6), ('remove', 13), ('get', 20)])", [True]),
              ("probe_ops(3, [('remove', 9), ('get', 9)])", [False]),
              ("churn(101, 3000)", (1722, 1278))],
       setup="def churn(capacity, steps):\n"
             "    ops, x, live = [], 7, []\n"
             "    for _ in range(steps):\n"
             "        x = (x * 1103515245 + 12345) % 2 ** 31\n"
             "        k = x % (5 * capacity)\n"
             "        if len(live) < capacity // 2 and x % 3:\n"
             '            ops.append(("put", k))\n'
             "            if k not in live:\n"
             "                live.append(k)\n"
             "        elif live:\n"
             "            gone = live.pop(x % len(live))\n"
             '            ops.append(("remove", gone))\n'
             '        ops.append(("get", k))\n'
             "    got = probe_ops(capacity, ops)\n"
             "    return got.count(True), got.count(False)",
       hints=["Use a list of slots. A key starts at `k % capacity` and moves one slot to the right, "
              "wrapping round, until it finds itself or an empty slot.",
              "Do not empty a slot on removal: mark it as deleted. A search keeps going past deleted slots "
              "but stops at an empty one.",
              "Before a put, search for the key all the way to an empty slot, so a key past a tombstone is "
              "not added twice. Then store it in the first deleted or empty slot."],
       explanation="With linear probing, a key may sit several slots after its home slot because others got "
                   "there first. Emptying a removed slot would make a search stop early and miss those "
                   "later keys, so removal leaves a tombstone: searches step over it, and puts may reuse "
                   "it. A put must still search to the first empty slot before reusing a tombstone, or a "
                   "key that already lives further along gets a second copy, and removing one copy would "
                   "leave the other visible. Each operation costs O(1) on average while the table stays "
                   "well under full; tombstones count towards how full it is, which is why real tables "
                   "rebuild when there are many.",
       wrong=[("empties the slot on removal",
               "def probe_ops(capacity, ops):\n"
               "    slots = [None] * capacity\n"
               "    def find(k):\n"
               "        i = k % capacity\n"
               "        for _ in range(capacity):\n"
               "            if slots[i] is None:\n"
               "                return -1\n"
               "            if slots[i] == k:\n"
               "                return i\n"
               "            i = (i + 1) % capacity\n"
               "        return -1\n"
               "    out = []\n"
               "    for op, k in ops:\n"
               '        if op == "get":\n'
               "            out.append(find(k) != -1)\n"
               '        elif op == "remove":\n'
               "            i = find(k)\n"
               "            if i != -1:\n"
               "                slots[i] = None\n"
               "        elif find(k) == -1:\n"
               "            i = k % capacity\n"
               "            while slots[i] is not None:\n"
               "                i = (i + 1) % capacity\n"
               "            slots[i] = k\n"
               "    return out"),
              ("reuses the first tombstone without checking further along, so keys are stored twice",
               "def probe_ops(capacity, ops):\n"
               "    slots = [None] * capacity\n"
               "    def find(k):\n"
               "        i = k % capacity\n"
               "        for _ in range(capacity):\n"
               "            if slots[i] is None:\n"
               "                return -1\n"
               "            if slots[i] == k:\n"
               "                return i\n"
               "            i = (i + 1) % capacity\n"
               "        return -1\n"
               "    out = []\n"
               "    for op, k in ops:\n"
               '        if op == "get":\n'
               "            out.append(find(k) != -1)\n"
               '        elif op == "remove":\n'
               "            i = find(k)\n"
               "            if i != -1:\n"
               '                slots[i] = "deleted"\n'
               "        else:\n"
               "            i = k % capacity\n"
               '            while slots[i] is not None and slots[i] != "deleted" and slots[i] != k:\n'
               "                i = (i + 1) % capacity\n"
               "            slots[i] = k\n"
               "    return out"),
              ("does not wrap round past the last slot",
               "def probe_ops(capacity, ops):\n"
               "    slots = [None] * capacity\n"
               "    def find(k):\n"
               "        i = k % capacity\n"
               "        while i < capacity:\n"
               "            if slots[i] is None:\n"
               "                return -1\n"
               "            if slots[i] == k:\n"
               "                return i\n"
               "            i += 1\n"
               "        return -1\n"
               "    out = []\n"
               "    for op, k in ops:\n"
               '        if op == "get":\n'
               "            out.append(find(k) != -1)\n"
               '        elif op == "remove":\n'
               "            i = find(k)\n"
               "            if i != -1:\n"
               '                slots[i] = "deleted"\n'
               "        elif find(k) == -1:\n"
               "            i = k % capacity\n"
               '            while i < capacity and slots[i] is not None and slots[i] != "deleted":\n'
               "                i += 1\n"
               "            if i < capacity:\n"
               "                slots[i] = k\n"
               "    return out"),
              ("stops searching at a tombstone",
               "def probe_ops(capacity, ops):\n"
               "    slots = [None] * capacity\n"
               "    def find(k):\n"
               "        i = k % capacity\n"
               "        for _ in range(capacity):\n"
               '            if slots[i] is None or slots[i] == "deleted":\n'
               "                return -1\n"
               "            if slots[i] == k:\n"
               "                return i\n"
               "            i = (i + 1) % capacity\n"
               "        return -1\n"
               "    out = []\n"
               "    for op, k in ops:\n"
               '        if op == "get":\n'
               "            out.append(find(k) != -1)\n"
               '        elif op == "remove":\n'
               "            i = find(k)\n"
               "            if i != -1:\n"
               '                slots[i] = "deleted"\n'
               "        elif find(k) == -1:\n"
               "            i = k % capacity\n"
               '            while slots[i] is not None and slots[i] != "deleted":\n'
               "                i = (i + 1) % capacity\n"
               "            slots[i] = k\n"
               "    return out")]),
    ch("dsa.hash.make_hashable", "linear_structures.hashing.hash_tables", "Make a value usable as a key", "intermediate",
       "Lists, dicts and sets cannot be dictionary keys because they can change. Write "
       "`make_hashable(value)` that turns a value built from ints, strings, lists, tuples, dicts and sets "
       "(nested to any depth) into a hashable value, so that:\n\n"
       "- two values that are equal (`==`) give equal results, and - two values that are not equal give "
       "results that are not equal.\n\n"
       "Turn lists and tuples into tuples, sets into frozensets and dicts into frozensets of `(key, value)` "
       "pairs, converting the insides too. Ints and strings stay as they are. Dict keys are already "
       "hashable.\n\n"
       'So `make_hashable([1, [2, 3]])` is `(1, (2, 3))`, and `{"a": 1, "b": 2}` and `{"b": 2, "a": 1}` '
       "give equal results.",
       "def make_hashable(value):\n"
       "    pass",
       "def make_hashable(value):\n"
       "    if isinstance(value, (list, tuple)):\n"
       "        return tuple(make_hashable(v) for v in value)\n"
       "    if isinstance(value, (set, frozenset)):\n"
       "        return frozenset(make_hashable(v) for v in value)\n"
       "    if isinstance(value, dict):                 # order must not matter, so use a frozenset of pairs\n"
       "        return frozenset((k, make_hashable(v)) for k, v in value.items())\n"
       "    return value",
       tests=[("make_hashable([1, [2, 3]])", (1, (2, 3))),
              ("make_hashable((4, [5]))", (4, (5,))),
              ("make_hashable('text')", 'text'),
              ("make_hashable(7)", 7),
              ("same({'a': 1, 'b': 2}, {'b': 2, 'a': 1})", True),
              ("same({1, 9, 17}, {17, 9, 1})", True),
              ("same([1, 2], [2, 1])", False),
              ("same({'k': [1, {2, 10}]}, {'k': [1, {10, 2}]})", True),
              ("same({'k': [1, 2]}, {'k': [1, 3]})", False),
              ("same([[], [[]]], [[[]], []])", False),
              ("usable([{'x': [1, 2]}, {3, 4}, ('a', ['b'])])", [0, 1, 2]),
              ("count_distinct([[1, 2], [1, 2], {'a': 1}, {'a': 1}, {'a': 2}, [2, 1], set(), []])", 6),
              ("deep(100)", True)],
       setup="def same(a, b):\n"
             "    ha, hb = make_hashable(a), make_hashable(b)\n"
             "    hash(ha), hash(hb)\n"
             "    return ha == hb\n"
             "def usable(values):\n"
             "    d = {make_hashable(v): i for i, v in enumerate(values)}\n"
             "    return [d[make_hashable(v)] for v in values]\n"
             "def count_distinct(values):\n"
             "    return len({make_hashable(v) for v in values})\n"
             "def deep(n):\n"
             "    v = 0\n"
             "    for i in range(n):\n"
             '        v = [i, v] if i % 2 else {"level": v}\n'
             "    h = make_hashable(v)\n"
             "    return isinstance(hash(h), int) and h == make_hashable(v)",
       hints=["Write it recursively: convert each item inside a list, set or dict, then build the immutable "
              "version.",
              "A dict's insertion order must not change the result, so a tuple of its items is not enough.",
              "Use `frozenset((k, make_hashable(v)) for k, v in d.items())` for a dict."],
       explanation="A hash table needs a key's hash to stay the same while the key is stored, so mutable "
                   "containers are refused. Converting each container to its immutable counterpart, inside "
                   "out, gives a value that hashes and compares by content. Order is kept for lists and "
                   "tuples, where it matters to equality, and dropped for sets and dicts, where it does "
                   "not: a frozenset compares by members, whatever order they were added in. The work is "
                   "O(size of the value). The recursion depth equals the nesting depth, so a value nested "
                   "deeper than the recursion limit would need an explicit stack.",
       wrong=[("converts only the outer level",
               "def make_hashable(value):\n"
               "    if isinstance(value, (list, tuple)):\n"
               "        return tuple(value)\n"
               "    if isinstance(value, (set, frozenset)):\n"
               "        return frozenset(value)\n"
               "    if isinstance(value, dict):\n"
               "        return frozenset(value.items())\n"
               "    return value"),
              ("turns dicts into tuples of items, so insertion order matters",
               "def make_hashable(value):\n"
               "    if isinstance(value, (list, tuple)):\n"
               "        return tuple(make_hashable(v) for v in value)\n"
               "    if isinstance(value, (set, frozenset)):\n"
               "        return frozenset(make_hashable(v) for v in value)\n"
               "    if isinstance(value, dict):\n"
               "        return tuple((k, make_hashable(v)) for k, v in value.items())\n"
               "    return value"),
              ("sorts lists, so [1, 2] and [2, 1] look the same",
               "def make_hashable(value):\n"
               "    if isinstance(value, (list, tuple)):\n"
               "        return tuple(sorted(make_hashable(v) for v in value))\n"
               "    if isinstance(value, (set, frozenset)):\n"
               "        return frozenset(make_hashable(v) for v in value)\n"
               "    if isinstance(value, dict):\n"
               "        return frozenset((k, make_hashable(v)) for k, v in value.items())\n"
               "    return value"),
              ("uses repr, so equal sets can give different strings",
               "def make_hashable(value):\n"
               "    return repr(value)"),
              ("turns sets into tuples in iteration order",
               "def make_hashable(value):\n"
               "    if isinstance(value, (list, tuple, set, frozenset)):\n"
               "        return tuple(make_hashable(v) for v in value)\n"
               "    if isinstance(value, dict):\n"
               "        return frozenset((k, make_hashable(v)) for k, v in value.items())\n"
               "    return value")]),
    # ---- Hash Map Patterns ----
    ch("dsa.hmap.two_sum", "linear_structures.hashing.hash_map_patterns", "Two sum with indices", "beginner",
       "Return a pair of indices `(i, j)` with `i < j` and `nums[i] + nums[j] == target`, or `None` if "
       "there is no such pair. If several pairs work, choose the smallest `j`, and for that `j` the "
       "smallest `i`.\n\n"
       "For `nums = [2, 7, 11, 15]` and `target = 9` the answer is `(0, 1)`.\n\n"
       "One test counts the values your code reads from `nums` and allows at most 2 per value.",
       "def two_sum(nums, target):\n"
       "    pass",
       "def two_sum(nums, target):\n"
       "    first = {}                            # value -> first index where it appeared\n"
       "    for j, x in enumerate(nums):\n"
       "        if target - x in first:           # look before storing x, so x is never paired with itself\n"
       "            return (first[target - x], j)\n"
       "        if x not in first:\n"
       "            first[x] = j\n"
       "    return None",
       tests=[("two_sum([2, 7, 11, 15], 9)", (0, 1)),
              ("two_sum([3, 2, 4], 6)", (1, 2)),
              ("two_sum([3, 3], 6)", (0, 1)),
              ("two_sum([3], 6)", None),
              ("two_sum([], 1)", None),
              ("two_sum([3, 1, 3, 5], 8)", (0, 3)),
              ("two_sum([2, 3, 1, 4], 5)", (0, 1)),
              ("two_sum([-4, 10, 7, -1, 0], -5)", (0, 3)),
              ("two_sum([1, 2, 3], 100)", None),
              ("few_reads(2000)", True),
              ("big(200000)", (100000, 199999))],
       setup="class _Watched(list):\n"
             '    """A list that counts the values your code reads, so a test can check how much work it did."""\n'
             "    reads = 0\n"
             "    def __getitem__(self, i):\n"
             "        _Watched.reads += 1 if isinstance(i, int) else len(range(*i.indices(len(self))))\n"
             "        return list.__getitem__(self, i)\n"
             "    def __iter__(self):\n"
             "        for i in range(len(self)):\n"
             "            yield self[i]\n"
             "\n"
             "def late_pair(n):\n"
             "    nums = [2 * i for i in range(n - 1)] + [1]          # only the last value is odd\n"
             "    return nums, 1 + 2 * (n // 2)\n"
             "def few_reads(n):\n"
             "    nums, target = late_pair(n)\n"
             "    _Watched.reads = 0\n"
             "    got = two_sum(_Watched(nums), target)\n"
             "    return got == (n // 2, n - 1) and _Watched.reads <= 2 * n\n"
             "def big(n):\n"
             "    nums, target = late_pair(n)\n"
             "    return two_sum(nums, target)",
       hints=["For each value x, the value you need is `target - x`. Have you seen it already?",
              "Keep a dictionary from each value to the first index where it appeared.",
              "Check the dictionary before you store the current value, so a value is never paired with "
              "itself."],
       explanation="Scanning left to right, the first `j` that has a partner is the smallest `j` with an "
                   "answer. The dictionary maps each earlier value to its first index, so the partner found "
                   "is the smallest `i` for that `j`. Each value costs one dictionary lookup and at most "
                   "one store, O(1) on average, so the whole scan is O(n) instead of the O(n^2) of trying "
                   "every pair. Looking up before storing stops a single value from being used twice.",
       wrong=[("tries every pair, O(n^2)",
               "def two_sum(nums, target):\n"
               "    for j in range(len(nums)):\n"
               "        for i in range(j):\n"
               "            if nums[i] + nums[j] == target:\n"
               "                return (i, j)\n"
               "    return None"),
              ("stores the last index of each value, not the first",
               "def two_sum(nums, target):\n"
               "    last = {}\n"
               "    for j, x in enumerate(nums):\n"
               "        if target - x in last:\n"
               "            return (last[target - x], j)\n"
               "        last[x] = j\n"
               "    return None"),
              ("stores x before looking, so x can pair with itself",
               "def two_sum(nums, target):\n"
               "    first = {}\n"
               "    for j, x in enumerate(nums):\n"
               "        if x not in first:\n"
               "            first[x] = j\n"
               "        if target - x in first:\n"
               "            return (first[target - x], j)\n"
               "    return None"),
              ("sorts and uses two pointers, so it finds a different pair",
               "def two_sum(nums, target):\n"
               "    order = sorted(range(len(nums)), key=lambda i: nums[i])\n"
               "    lo, hi = 0, len(order) - 1\n"
               "    while lo < hi:\n"
               "        s = nums[order[lo]] + nums[order[hi]]\n"
               "        if s == target:\n"
               "            return tuple(sorted((order[lo], order[hi])))\n"
               "        if s < target:\n"
               "            lo += 1\n"
               "        else:\n"
               "            hi -= 1\n"
               "    return None")]),
    ch("dsa.hmap.count_pairs_diff", "linear_structures.hashing.hash_map_patterns", "Count pairs with a difference", "intermediate",
       "Return the number of index pairs `(i, j)` with `i < j` and `abs(nums[i] - nums[j]) == k`, where `k "
       ">= 0`. Equal values at different indices count as different pairs.\n\n"
       "For `nums = [1, 5, 3, 4, 2]` and `k = 2` the answer is 3 (the pairs of values 1 and 3, 5 and 3, 4 "
       "and 2). For `nums = [1, 1, 1]` and `k = 0` it is 3.\n\n"
       "One test counts the values your code reads from `nums` and allows at most 2 per value.",
       "def count_pairs_diff(nums, k):\n"
       "    pass",
       "from collections import Counter\n"
       "\n"
       "def count_pairs_diff(nums, k):\n"
       "    count = Counter(nums)                 # value -> how many times it appears\n"
       "    if k == 0:\n"
       "        return sum(m * (m - 1) // 2 for m in count.values())\n"
       "    return sum(m * count[x + k] for x, m in count.items() if x + k in count)",
       tests=[("count_pairs_diff([1, 5, 3, 4, 2], 2)", 3),
              ("count_pairs_diff([1, 1, 1], 0)", 3),
              ("count_pairs_diff([1, 1, 3, 3], 2)", 4),
              ("count_pairs_diff([1, 2, 3, 4, 5], 1)", 4),
              ("count_pairs_diff([1, 1, 3], 2)", 2),
              ("count_pairs_diff([7], 0)", 0),
              ("count_pairs_diff([], 3)", 0),
              ("count_pairs_diff([-2, 0, 2, 4, 0], 2)", 5),
              ("count_pairs_diff([5, 5, 5, 5], 0)", 6),
              ("count_pairs_diff([1, 2, 3], 10)", 0),
              ("few_reads(1500)", True),
              ("big(200000)", (19900000, 39800000, 40000))],
       setup="class _Watched(list):\n"
             '    """A list that counts the values your code reads, so a test can check how much work it did."""\n'
             "    reads = 0\n"
             "    def __getitem__(self, i):\n"
             "        _Watched.reads += 1 if isinstance(i, int) else len(range(*i.indices(len(self))))\n"
             "        return list.__getitem__(self, i)\n"
             "    def __iter__(self):\n"
             "        for i in range(len(self)):\n"
             "            yield self[i]\n"
             "\n"
             "def values(n):\n"
             "    return [(i * 7919) % 1000 for i in range(n)]\n"
             "def few_reads(n):\n"
             "    nums = values(n)\n"
             "    _Watched.reads = 0\n"
             "    got = count_pairs_diff(_Watched(nums), 3)\n"
             "    from collections import Counter\n"
             "    c = Counter(nums)\n"
             "    want = sum(m * c[x + 3] for x, m in c.items())\n"
             "    return got == want and _Watched.reads <= 2 * n\n"
             "def big(n):\n"
             "    nums = values(n)\n"
             "    return count_pairs_diff(nums, 0), count_pairs_diff(nums, 5), count_pairs_diff(nums, 999)",
       hints=["Count how many times each value appears first.",
              "For k > 0, every copy of x pairs with every copy of x + k. Look only upwards, so each pair "
              "counts once.",
              "For k = 0, a value that appears m times gives m * (m - 1) / 2 pairs."],
       explanation="After counting, a pair with difference `k > 0` is one copy of some value `x` and one "
                   "copy of `x + k`, so there are `count[x] * count[x + k]` of them. Looking only at `x + "
                   "k`, never `x - k`, counts each pair once. For `k = 0` both values are the same, and `m` "
                   "copies make `m * (m - 1) / 2` pairs. Counting is one pass and the sum is one pass over "
                   "the distinct values, O(n) on average.",
       wrong=[("checks every pair, O(n^2)",
               "def count_pairs_diff(nums, k):\n"
               "    n = len(nums)\n"
               "    return sum(1 for i in range(n) for j in range(i + 1, n) if abs(nums[i] - nums[j]) == k)"),
              ("looks both up and down, so every pair counts twice",
               "from collections import Counter\n"
               "\n"
               "def count_pairs_diff(nums, k):\n"
               "    count = Counter(nums)\n"
               "    if k == 0:\n"
               "        return sum(m * (m - 1) // 2 for m in count.values())\n"
               "    return sum(m * (count[x + k] + count[x - k]) for x, m in count.items())"),
              ("pairs each value with itself when k = 0, m * m",
               "from collections import Counter\n"
               "\n"
               "def count_pairs_diff(nums, k):\n"
               "    count = Counter(nums)\n"
               "    if k == 0:\n"
               "        return sum(m * m for m in count.values())\n"
               "    return sum(m * count[x + k] for x, m in count.items() if x + k in count)"),
              ("counts distinct values, so repeats are lost",
               "def count_pairs_diff(nums, k):\n"
               "    values = set(nums)\n"
               "    if k == 0:\n"
               "        return len(nums) - len(values)\n"
               "    return sum(1 for x in values if x + k in values)")]),
    ch("dsa.hmap.longest_balanced", "linear_structures.hashing.hash_map_patterns", "Longest run with equal 0s and 1s", "intermediate",
       "`bits` is a list of 0s and 1s. Return the length of the longest run of consecutive values that "
       "holds as many 0s as 1s, or 0 if there is none.\n\n"
       "For `bits = [0, 1, 1, 0, 1, 1, 1, 0]` the answer is 4 (for example the run `[0, 1, 1, 0]`).\n\n"
       "One test counts the values your code reads from `bits` and allows at most 2 per value.",
       "def longest_balanced(bits):\n"
       "    pass",
       "def longest_balanced(bits):\n"
       '    first = {0: -1}               # balance -> first index where it was reached; -1 is "before the list"\n'
       "    balance = best = 0\n"
       "    for i, b in enumerate(bits):\n"
       "        balance += 1 if b == 1 else -1\n"
       "        if balance in first:\n"
       "            best = max(best, i - first[balance])\n"
       "        else:\n"
       "            first[balance] = i\n"
       "    return best",
       tests=[("longest_balanced([0, 1, 1, 0, 1, 1, 1, 0])", 4),
              ("longest_balanced([0, 1])", 2),
              ("longest_balanced([1, 1, 1])", 0),
              ("longest_balanced([])", 0),
              ("longest_balanced([0, 0, 1, 0, 1, 1, 0, 1])", 8),
              ("longest_balanced([0, 1, 1, 1, 1, 0])", 2),
              ("longest_balanced([1, 0, 1, 1, 1, 0, 0])", 6),
              ("longest_balanced([1, 1, 0, 1, 1, 0, 0, 0, 1])", 8),
              ("few_reads(3000)", True),
              ("big(200000)", (187742, 200000, 0))],
       setup="class _Watched(list):\n"
             '    """A list that counts the values your code reads, so a test can check how much work it did."""\n'
             "    reads = 0\n"
             "    def __getitem__(self, i):\n"
             "        _Watched.reads += 1 if isinstance(i, int) else len(range(*i.indices(len(self))))\n"
             "        return list.__getitem__(self, i)\n"
             "    def __iter__(self):\n"
             "        for i in range(len(self)):\n"
             "            yield self[i]\n"
             "\n"
             "def pattern(n):\n"
             "    out, x = [], 12345\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2 ** 31     # a fixed pseudo-random sequence\n"
             "        out.append((x >> 16) & 1)\n"
             "    return out\n"
             "def few_reads(n):\n"
             "    bits = pattern(n)\n"
             "    _Watched.reads = 0\n"
             "    got = longest_balanced(_Watched(bits))\n"
             "    first, bal, want = {0: -1}, 0, 0\n"
             "    for i, b in enumerate(bits):\n"
             "        bal += 1 if b else -1\n"
             "        if bal in first:\n"
             "            want = max(want, i - first[bal])\n"
             "        else:\n"
             "            first[bal] = i\n"
             "    return got == want and _Watched.reads <= 2 * n\n"
             "def big(n):\n"
             "    return longest_balanced(pattern(n)), longest_balanced([1, 0] * (n // 2)), longest_balanced([1] * n)",
       hints=["Count +1 for each 1 and -1 for each 0. A run is balanced when this running balance is the "
              "same at both of its ends.",
              "To make the run as long as possible, pair each index with the first index that reached the "
              "same balance.",
              "Start the dictionary with balance 0 at index -1, so runs that begin at index 0 are found."],
       explanation="The running balance (+1 per 1, -1 per 0) after index `i` minus the balance after index "
                   "`j` is the number of 1s minus 0s in `bits[j+1..i]`, so the run is balanced exactly when "
                   "the two balances are equal. Storing only the first index of each balance gives the "
                   "longest run ending at each `i`. The entry `{0: -1}` stands for the empty prefix. One "
                   "pass with O(1) average dictionary work per value gives O(n) time.",
       wrong=[("tries every start, O(n^2)",
               "def longest_balanced(bits):\n"
               "    best = 0\n"
               "    for i in range(len(bits)):\n"
               "        bal = 0\n"
               "        for j in range(i, len(bits)):\n"
               "            bal += 1 if bits[j] == 1 else -1\n"
               "            if bal == 0:\n"
               "                best = max(best, j - i + 1)\n"
               "    return best"),
              ("overwrites with the last index, so runs come out short",
               "def longest_balanced(bits):\n"
               "    seen = {0: -1}\n"
               "    balance = best = 0\n"
               "    for i, b in enumerate(bits):\n"
               "        balance += 1 if b == 1 else -1\n"
               "        if balance in seen:\n"
               "            best = max(best, i - seen[balance])\n"
               "        seen[balance] = i\n"
               "    return best"),
              ("starts with an empty dictionary, missing runs from index 0",
               "def longest_balanced(bits):\n"
               "    first = {}\n"
               "    balance = best = 0\n"
               "    for i, b in enumerate(bits):\n"
               "        balance += 1 if b == 1 else -1\n"
               "        if balance in first:\n"
               "            best = max(best, i - first[balance])\n"
               "        else:\n"
               "            first[balance] = i\n"
               "    return best"),
              ("counts the whole list, 2 * min(zeros, ones)",
               "def longest_balanced(bits):\n"
               "    ones = sum(bits)\n"
               "    return 2 * min(ones, len(bits) - ones)")]),
    # ---- Sets and Membership Tests ----
    ch("dsa.set.diff_lists", "linear_structures.hashing.sets_membership", "What was added and removed", "beginner",
       "Given two lists `old` and `new`, return a pair `(added, removed)`:\n\n"
       "- `added` is the sorted list of distinct values that are in `new` but not in `old`; - `removed` is "
       "the sorted list of distinct values that are in `old` but not in `new`.\n\n"
       "For `old = [3, 1, 2, 2]` and `new = [2, 4, 4, 5]` the answer is `([4, 5], [1, 3])`.\n\n"
       "One test counts the values your code reads from the two lists and allows at most 2 per value.",
       "def diff_lists(old, new):\n"
       "    pass",
       "def diff_lists(old, new):\n"
       "    a, b = set(old), set(new)                  # one pass over each list\n"
       "    return sorted(b - a), sorted(a - b)",
       tests=[("diff_lists([3, 1, 2, 2], [2, 4, 4, 5])", ([4, 5], [1, 3])),
              ("diff_lists([], [1, 1])", ([1], [])),
              ("diff_lists([1, 2], [])", ([], [1, 2])),
              ("diff_lists([1, 2, 3], [3, 2, 1])", ([], [])),
              ("diff_lists(['b', 'a'], ['c', 'a'])", (['c'], ['b'])),
              ("diff_lists([5, 5, 5], [5, 6, 6])", ([6], [])),
              ("few_reads(3000)", True),
              ("big(200000)", (33333, 66666, [3, 9, 15], [2, 4, 8]))],
       setup="class _Watched(list):\n"
             '    """A list that counts the values your code reads, so a test can check how much work it did."""\n'
             "    reads = 0\n"
             "    def __getitem__(self, i):\n"
             "        _Watched.reads += 1 if isinstance(i, int) else len(range(*i.indices(len(self))))\n"
             "        return list.__getitem__(self, i)\n"
             "    def __iter__(self):\n"
             "        for i in range(len(self)):\n"
             "            yield self[i]\n"
             "    def __contains__(self, x):\n"
             "        for i in range(len(self)):\n"
             "            _Watched.reads += 1\n"
             "            v = list.__getitem__(self, i)\n"
             "            if v is x or v == x:\n"
             "                return True\n"
             "        return False\n"
             "\n"
             "def few_reads(n):\n"
             "    old = [i * 3 % n for i in range(n)]\n"
             "    new = [i * 5 % n + n // 2 for i in range(n)]\n"
             "    _Watched.reads = 0\n"
             "    added, removed = diff_lists(_Watched(old), _Watched(new))\n"
             "    ok = added == sorted(set(new) - set(old)) and removed == sorted(set(old) - set(new))\n"
             "    return ok and _Watched.reads <= 2 * (len(old) + len(new))\n"
             "def big(n):\n"
             "    added, removed = diff_lists(list(range(0, n, 2)), list(range(0, n, 3)))\n"
             "    return len(added), len(removed), added[:3], removed[:3]",
       hints=["Turn each list into a set; membership in a set is O(1) on average.",
              "Set difference `b - a` gives the values of `b` that are not in `a`.",
              "A set has no order, so sort the results."],
       explanation="Building the two sets reads each value once and removes duplicates. The differences `b "
                   "- a` and `a - b` then cost O(len(b)) and O(len(a)) average time, because each value is "
                   "checked with one hash lookup. The whole job is O(n + m) plus the sorting of the "
                   "answers, instead of the O(n * m) of checking each value with `in` on a list.",
       wrong=[("checks each value with `in` on the other list",
               "def diff_lists(old, new):\n"
               "    added = sorted({x for x in new if x not in old})\n"
               "    removed = sorted({x for x in old if x not in new})\n"
               "    return added, removed"),
              ("swaps added and removed",
               "def diff_lists(old, new):\n"
               "    a, b = set(old), set(new)\n"
               "    return sorted(a - b), sorted(b - a)"),
              ("uses the symmetric difference for both",
               "def diff_lists(old, new):\n"
               "    both = sorted(set(old) ^ set(new))\n"
               "    return both, both"),
              ("keeps repeated values",
               "def diff_lists(old, new):\n"
               "    a, b = set(old), set(new)\n"
               "    return sorted(x for x in new if x not in a), sorted(x for x in old if x not in b)")]),
    ch("dsa.set.common_elements", "linear_structures.hashing.sets_membership", "Values in every list", "beginner",
       "`lists` is a non-empty list of lists. Return the sorted list of distinct values that appear in "
       "**every** list.\n\n"
       "For `lists = [[3, 1, 2, 2], [2, 3, 5], [7, 2, 3, 3]]` the answer is `[2, 3]`.\n\n"
       "One test counts the values your code reads from the inner lists and allows at most 2 per value.",
       "def common_elements(lists):\n"
       "    pass",
       "def common_elements(lists):\n"
       "    common = set(lists[0])\n"
       "    for other in lists[1:]:\n"
       "        common &= set(other)                   # keep only values also in this list\n"
       "    return sorted(common)",
       tests=[("common_elements([[3, 1, 2, 2], [2, 3, 5], [7, 2, 3, 3]])", [2, 3]),
              ("common_elements([[1, 2, 2]])", [1, 2]),
              ("common_elements([[1, 1], [2]])", []),
              ("common_elements([[1, 1], [1]])", [1]),
              ("common_elements([[1, 2], [2, 3], [3, 4]])", []),
              ("common_elements([[5, 4], [], [4]])", []),
              ("common_elements([['x', 'y'], ['y', 'x', 'z'], ['y']])", ['y']),
              ("few_reads(1500, 4)", True),
              ("big(100000, 5)", (2620, [0, 40, 60, 120], 199980))],
       setup="class _Watched(list):\n"
             '    """A list that counts the values your code reads, so a test can check how much work it did."""\n'
             "    reads = 0\n"
             "    def __getitem__(self, i):\n"
             "        _Watched.reads += 1 if isinstance(i, int) else len(range(*i.indices(len(self))))\n"
             "        return list.__getitem__(self, i)\n"
             "    def __iter__(self):\n"
             "        for i in range(len(self)):\n"
             "            yield self[i]\n"
             "    def __contains__(self, x):\n"
             "        for i in range(len(self)):\n"
             "            _Watched.reads += 1\n"
             "            v = list.__getitem__(self, i)\n"
             "            if v is x or v == x:\n"
             "                return True\n"
             "        return False\n"
             "\n"
             "def make(n, k):\n"
             "    return [[(i * (j + 3)) % (2 * n) for i in range(n)] for j in range(k)]\n"
             "def few_reads(n, k):\n"
             "    lists = make(n, k)\n"
             "    watched = [_Watched(x) for x in lists]\n"
             "    _Watched.reads = 0\n"
             "    got = common_elements(watched)\n"
             "    want = set(lists[0])\n"
             "    for x in lists[1:]:\n"
             "        want &= set(x)\n"
             "    return got == sorted(want) and _Watched.reads <= 2 * n * k\n"
             "def big(n, k):\n"
             "    got = common_elements(make(n, k))\n"
             "    return len(got), got[:4], got[-1]",
       hints=["Start with the set of values in the first list.",
              "Intersect it with each other list's set: `common &= set(other)`.",
              "Sets remove repeated values for you; sort at the end."],
       explanation="The running set holds the values seen in every list so far. Intersecting with each next "
                   "list's set keeps exactly the values that list also has. Building each set reads each "
                   "value once, and each intersection costs O(size of the smaller set) on average, so the "
                   "total is O(total length) plus the final sort. Using sets also means a value repeated "
                   "inside one list cannot be mistaken for a value that appears in two lists.",
       wrong=[("checks values of the first list with `in` on every other list",
               "def common_elements(lists):\n"
               "    return sorted({x for x in lists[0] if all(x in other for other in lists[1:])})"),
              ("counts values across all lists, so repeats inside one list count twice",
               "from collections import Counter\n"
               "\n"
               "def common_elements(lists):\n"
               "    count = Counter(x for lst in lists for x in lst)\n"
               "    return sorted(x for x, c in count.items() if c == len(lists))"),
              ("intersects only the first two lists",
               "def common_elements(lists):\n"
               "    if len(lists) == 1:\n"
               "        return sorted(set(lists[0]))\n"
               "    return sorted(set(lists[0]) & set(lists[1]))"),
              ("keeps repeated values from the first list",
               "def common_elements(lists):\n"
               "    sets = [set(x) for x in lists]\n"
               "    return sorted(x for x in lists[0] if all(x in s for s in sets))")]),
    ch("dsa.set.longest_consecutive", "linear_structures.hashing.sets_membership", "Longest run of consecutive numbers", "intermediate",
       "Return the length of the longest run of consecutive integers that all appear in `nums`, in any "
       "order. Repeated values count once.\n\n"
       "For `nums = [100, 4, 200, 1, 3, 2]` the answer is 4 (the run 1, 2, 3, 4).\n\n"
       "One test counts the equality checks your code makes on the values and allows at most 4 per value, "
       "so checking membership in a list, or walking up from every value, is too slow.",
       "def longest_consecutive(nums):\n"
       "    pass",
       "def longest_consecutive(nums):\n"
       "    present = set(nums)\n"
       "    best = 0\n"
       "    for x in present:\n"
       "        if x - 1 not in present:           # only walk up from the start of a run\n"
       "            y = x\n"
       "            while y + 1 in present:\n"
       "                y += 1\n"
       "            best = max(best, y - x + 1)\n"
       "    return best",
       tests=[("longest_consecutive([100, 4, 200, 1, 3, 2])", 4),
              ("longest_consecutive([0, 3, 7, 2, 5, 8, 4, 6, 0, 1])", 9),
              ("longest_consecutive([9, 9, 9])", 1),
              ("longest_consecutive([])", 0),
              ("longest_consecutive([1, 2, 2, 3])", 3),
              ("longest_consecutive([-3, -1, -2, 5, 6])", 3),
              ("longest_consecutive([10, 30, 20])", 1),
              ("few_checks(2000)", True),
              ("big(200000)", 100000)],
       setup="class _Eq(int):\n"
             '    """An int that counts how often it is compared with ==."""\n'
             "    checks = 0\n"
             "    def __eq__(self, other):\n"
             "        _Eq.checks += 1\n"
             "        return int(self) == int(other)\n"
             "    def __ne__(self, other):\n"
             "        return not self.__eq__(other)\n"
             "    __hash__ = int.__hash__\n"
             "def few_checks(n):\n"
             "    nums = [_Eq(x) for x in range(n, 0, -1)]          # one long run, given backwards\n"
             "    _Eq.checks = 0\n"
             "    got = longest_consecutive(nums)\n"
             "    return got == n and _Eq.checks <= 4 * n\n"
             "def big(n):\n"
             "    nums = [(i * 7919) % (n // 2) for i in range(n)] + [10 ** 9 + i for i in range(1000)]\n"
             "    return longest_consecutive(nums)",
       hints=["Put the numbers in a set so each membership test is O(1) on average.",
              "A run starts at x only if x - 1 is not in the set. Walk up from starts only.",
              "Each number is then visited by at most one walk, so the total work is O(n)."],
       explanation="After building the set, a value `x` starts a run exactly when `x - 1` is missing. "
                   "Walking up from each start visits every value of its run once, and values that are not "
                   "starts never begin a walk, so every value is visited a constant number of times: O(n) "
                   "average time. Walking up from every value instead costs O(n^2) on a long run, and "
                   "checking membership in a list costs O(n) per check.",
       wrong=[("checks membership in the list, O(n) per check",
               "def longest_consecutive(nums):\n"
               "    best = 0\n"
               "    for x in set(nums):\n"
               "        if x - 1 not in nums:\n"
               "            y = x\n"
               "            while y + 1 in nums:\n"
               "                y += 1\n"
               "            best = max(best, y - x + 1)\n"
               "    return best"),
              ("walks up from every value, O(n^2) on a long run",
               "def longest_consecutive(nums):\n"
               "    present = set(nums)\n"
               "    best = 0\n"
               "    for x in present:\n"
               "        y = x\n"
               "        while y + 1 in present:\n"
               "            y += 1\n"
               "        best = max(best, y - x + 1)\n"
               "    return best"),
              ("sorts but resets the run at a repeated value",
               "def longest_consecutive(nums):\n"
               "    if not nums:\n"
               "        return 0\n"
               "    s = sorted(nums)\n"
               "    best = run = 1\n"
               "    for a, b in zip(s, s[1:]):\n"
               "        run = run + 1 if b == a + 1 else 1\n"
               "        best = max(best, run)\n"
               "    return best"),
              ("returns the number of distinct values",
               "def longest_consecutive(nums):\n"
               "    return len(set(nums))")]),
    # ---- Singly Linked Lists ----
    ch("dsa.ll.remove_all", "linear_structures.linked_lists.singly_linked", "Remove every node with a value", "beginner",
       "`head` is the first node of a singly linked list of `ListNode`s (each has `.val` and `.next`), or "
       "`None` for an empty list. Remove every node whose value equals `val` and return the head of the "
       "result.\n\n"
       "For `1 -> 2 -> 6 -> 3 -> 6` and `val = 6` the result is `1 -> 2 -> 3`.\n\n"
       "Change the links of the existing nodes: do not create new nodes. One test counts how many times "
       "your code reads `.next` and allows at most 4 per node, and one list has 200,000 nodes.",
       "def remove_all(head, val):\n"
       "    pass",
       "def remove_all(head, val):\n"
       "    dummy = ListNode(0, head)              # a node before the head, so removing the head is not a special case\n"
       "    prev = dummy\n"
       "    while prev.next is not None:\n"
       "        if prev.next.val == val:\n"
       "            prev.next = prev.next.next     # unlink it; prev stays, because the new next may match too\n"
       "        else:\n"
       "            prev = prev.next\n"
       "    return dummy.next",
       tests=[("values_of(remove_all(build([1, 2, 6, 3, 6]), 6))", [1, 2, 3]),
              ("values_of(remove_all(build([7, 7, 7, 1]), 7))", [1]),
              ("values_of(remove_all(build([7, 7, 7]), 7))", []),
              ("values_of(remove_all(build([]), 1))", []),
              ("values_of(remove_all(build([1, 2, 3]), 4))", [1, 2, 3]),
              ("values_of(remove_all(build([1, 5, 5, 2, 5]), 5))", [1, 2]),
              ("same_nodes()", True),
              ("few_steps(3000)", True),
              ("big(200000)", (160000, [1, 2, 3, 4, 1], 400000))],
       setup="class ListNode:\n"
             '    """A singly linked list node. Reading .next is counted, so a test can check how far your code walks."""\n'
             "    steps = 0\n"
             '    __slots__ = ("val", "_next")\n'
             "    def __init__(self, val=0, next=None):\n"
             "        self.val = val\n"
             "        self._next = next\n"
             "    @property\n"
             "    def next(self):\n"
             "        ListNode.steps += 1\n"
             "        return self._next\n"
             "    @next.setter\n"
             "    def next(self, node):\n"
             "        self._next = node\n"
             "def build(values):\n"
             "    head = None\n"
             "    for v in reversed(list(values)):\n"
             "        head = ListNode(v, head)\n"
             "    return head\n"
             "def nodes_of(head):\n"
             "    out = []\n"
             "    while head is not None:\n"
             "        out.append(head)\n"
             "        head = head._next\n"
             "    return out\n"
             "def values_of(head):\n"
             "    return [node.val for node in nodes_of(head)]\n"
             "\n"
             "def same_nodes():\n"
             "    head = build([4, 9, 4, 8, 4, 7])\n"
             "    keep = [node for node in nodes_of(head) if node.val != 4]\n"
             "    got = nodes_of(remove_all(head, 4))\n"
             "    return len(got) == len(keep) and all(a is b for a, b in zip(got, keep))\n"
             "def few_steps(n):\n"
             "    head = build([i % 3 for i in range(n)])\n"
             "    ListNode.steps = 0\n"
             "    got = values_of(remove_all(head, 1))\n"
             "    return got == [i % 3 for i in range(n) if i % 3 != 1] and ListNode.steps <= 4 * n\n"
             "def big(n):\n"
             "    got = values_of(remove_all(build([i % 5 for i in range(n)]), 0))\n"
             "    return len(got), got[:5], sum(got)",
       hints=["Removing a node means making the node before it point past it.",
              "Put a dummy node in front of the head. Then every real node, the head included, has a node "
              "before it.",
              "After you unlink a node, do not move forward: the next node may need removing too."],
       explanation="A dummy node in front of the head means every node has a predecessor, so removing the "
                   "head is the same as removing any other node, and the answer is `dummy.next`. When "
                   "`prev.next` matches, `prev.next` is set to the node after it and `prev` stays put, so "
                   "runs of matching values are all removed. Each node is looked at once: O(n) time and "
                   "O(1) extra space. A recursive version is shorter, but it uses one stack frame per node "
                   "and fails on the 200,000-node list.",
       wrong=[("forgets that the head itself may match",
               "def remove_all(head, val):\n"
               "    if head is None:\n"
               "        return None\n"
               "    cur = head\n"
               "    while cur.next is not None:\n"
               "        if cur.next.val == val:\n"
               "            cur.next = cur.next.next\n"
               "        else:\n"
               "            cur = cur.next\n"
               "    return head"),
              ("moves forward after removing, so it misses a match right after",
               "def remove_all(head, val):\n"
               "    dummy = ListNode(0, head)\n"
               "    prev = dummy\n"
               "    while prev is not None and prev.next is not None:\n"
               "        if prev.next.val == val:\n"
               "            prev.next = prev.next.next\n"
               "        prev = prev.next\n"
               "    return dummy.next"),
              ("builds a new list instead of relinking the nodes",
               "def remove_all(head, val):\n"
               "    kept = []\n"
               "    while head is not None:\n"
               "        if head.val != val:\n"
               "            kept.append(head.val)\n"
               "        head = head.next\n"
               "    new = None\n"
               "    for v in reversed(kept):\n"
               "        new = ListNode(v, new)\n"
               "    return new"),
              ("recursive, one stack frame per node",
               "def remove_all(head, val):\n"
               "    if head is None:\n"
               "        return None\n"
               "    head.next = remove_all(head.next, val)\n"
               "    return head.next if head.val == val else head")]),
    ch("dsa.ll.insert_sorted", "linear_structures.linked_lists.singly_linked", "Insert into a sorted list", "beginner",
       "`head` is the first node of a linked list of `ListNode`s whose values are in ascending order, or "
       "`None`. Insert a new node holding `val` so the list stays in order, and return the head. If some "
       "values equal `val`, put the new node **after** them.\n\n"
       "For `1 -> 3 -> 4` and `val = 2` the result is `1 -> 2 -> 3 -> 4`.\n\n"
       "Create exactly one new node and keep the others. One test inserts near the front of a 3,000-node "
       "list and counts how many times your code reads `.next`, so stop walking once you have found the "
       "place.",
       "def insert_sorted(head, val):\n"
       "    pass",
       "def insert_sorted(head, val):\n"
       "    dummy = ListNode(0, head)\n"
       "    prev = dummy\n"
       "    while prev.next is not None and prev.next.val <= val:   # <= keeps equal values in front of the new one\n"
       "        prev = prev.next\n"
       "    prev.next = ListNode(val, prev.next)\n"
       "    return dummy.next",
       tests=[("values_of(insert_sorted(build([1, 3, 4]), 2))", [1, 2, 3, 4]),
              ("values_of(insert_sorted(build([]), 5))", [5]),
              ("values_of(insert_sorted(build([5]), 1))", [1, 5]),
              ("values_of(insert_sorted(build([1, 2]), 9))", [1, 2, 9]),
              ("values_of(insert_sorted(build([2, 2]), 2))", [2, 2, 2]),
              ("values_of(insert_sorted(build([-3, 0, 8]), -1))", [-3, -1, 0, 8]),
              ("after_equals()", [3]),
              ("one_new_node()", (5, 4, [10, 20, 30, 40])),
              ("few_steps(3000)", True),
              ("big(200000)", (200001, [199999, 200005]))],
       setup="class ListNode:\n"
             '    """A singly linked list node. Reading .next is counted, so a test can check how far your code walks."""\n'
             "    steps = 0\n"
             '    __slots__ = ("val", "_next")\n'
             "    def __init__(self, val=0, next=None):\n"
             "        self.val = val\n"
             "        self._next = next\n"
             "    @property\n"
             "    def next(self):\n"
             "        ListNode.steps += 1\n"
             "        return self._next\n"
             "    @next.setter\n"
             "    def next(self, node):\n"
             "        self._next = node\n"
             "def build(values):\n"
             "    head = None\n"
             "    for v in reversed(list(values)):\n"
             "        head = ListNode(v, head)\n"
             "    return head\n"
             "def nodes_of(head):\n"
             "    out = []\n"
             "    while head is not None:\n"
             "        out.append(head)\n"
             "        head = head._next\n"
             "    return out\n"
             "def values_of(head):\n"
             "    return [node.val for node in nodes_of(head)]\n"
             "\n"
             "def after_equals():\n"
             "    head = build([1, 2, 2, 3])\n"
             "    old = nodes_of(head)\n"
             "    got = nodes_of(insert_sorted(head, 2))\n"
             "    new = [i for i, node in enumerate(got) if not any(node is o for o in old)]\n"
             "    return new\n"
             "def one_new_node():\n"
             "    head = build([10, 20, 30, 40])\n"
             "    old = nodes_of(head)\n"
             "    got = nodes_of(insert_sorted(head, 25))\n"
             "    kept = [node for node in got if any(node is o for o in old)]\n"
             "    return len(got), len(kept), [node.val for node in kept]\n"
             "def few_steps(n):\n"
             "    head = build(range(0, 2 * n, 2))\n"
             "    ListNode.steps = 0\n"
             "    got = insert_sorted(head, 5)\n"
             "    steps = ListNode.steps\n"
             "    return values_of(got)[:5] == [0, 2, 4, 5, 6] and len(nodes_of(got)) == n + 1 and steps <= 20\n"
             "def big(n):\n"
             "    got = values_of(insert_sorted(build(range(n)), n + 5))\n"
             "    return len(got), got[-2:]",
       hints=["Find the last node whose value is at most `val`; the new node goes right after it.",
              "If the new value is smaller than the head's, the new node becomes the head. A dummy node in "
              "front of the head handles that case like the others.",
              "Use `<=`, not `<`, when you skip forward, so equal values stay in front of the new node."],
       explanation="Walking from a dummy node, `prev` stops at the last node with a value at most `val` (or "
                   "at the dummy if there is none), and the new node is linked in after it with two pointer "
                   "changes. Comparing with `<=` places the new node after any equal values. The walk stops "
                   "at the insertion point, so inserting near the front is quick: O(k) time for an "
                   "insertion after k nodes, O(n) in the worst case, and O(1) extra space.",
       wrong=[("never inserts before the head",
               "def insert_sorted(head, val):\n"
               "    if head is None:\n"
               "        return ListNode(val)\n"
               "    cur = head\n"
               "    while cur.next is not None and cur.next.val <= val:\n"
               "        cur = cur.next\n"
               "    cur.next = ListNode(val, cur.next)\n"
               "    return head"),
              ("uses < and so puts the new node before equal values",
               "def insert_sorted(head, val):\n"
               "    dummy = ListNode(0, head)\n"
               "    prev = dummy\n"
               "    while prev.next is not None and prev.next.val < val:\n"
               "        prev = prev.next\n"
               "    prev.next = ListNode(val, prev.next)\n"
               "    return dummy.next"),
              ("drops the value when it is larger than every node",
               "def insert_sorted(head, val):\n"
               "    dummy = ListNode(0, head)\n"
               "    prev = dummy\n"
               "    while prev.next is not None:\n"
               "        if prev.next.val > val:\n"
               "            prev.next = ListNode(val, prev.next)\n"
               "            break\n"
               "        prev = prev.next\n"
               "    else:\n"
               "        if head is None:\n"
               "            return ListNode(val)\n"
               "    return dummy.next"),
              ("rebuilds the whole list from sorted values",
               "def insert_sorted(head, val):\n"
               "    values = []\n"
               "    while head is not None:\n"
               "        values.append(head.val)\n"
               "        head = head.next\n"
               "    new = None\n"
               "    for v in reversed(sorted(values + [val])):\n"
               "        new = ListNode(v, new)\n"
               "    return new")]),
    ch("dsa.ll.linked_list_class", "linear_structures.linked_lists.singly_linked", "Build a linked list class", "intermediate",
       "Write a class `MyLinkedList` that stores values in a singly linked list of `ListNode`s (do not use "
       "a Python list to hold the values). Indices start at 0.\n\n"
       "- `get(i)` returns the value at index `i`, or -1 if `i` is not a valid index. - `add_at_head(v)` "
       "and `add_at_tail(v)` add a value at the front or the end. - `add_at_index(i, v)` inserts `v` before "
       "index `i`. If `i` equals the length, it appends; if `i` is larger, it does nothing. - "
       "`delete_at_index(i)` removes the value at index `i` if `i` is valid. - `len(lst)` returns the "
       "number of values.\n\n"
       "One test appends 3,000 values and allows at most 2 reads of `.next` per append, so keep a pointer "
       "to the last node. Another calls `len` 1,500 times and allows almost no walking, so keep a count.",
       "class MyLinkedList:\n"
       "    def get(self, i):\n"
       "        pass\n"
       "\n"
       "    def add_at_head(self, v):\n"
       "        pass\n"
       "\n"
       "    def add_at_tail(self, v):\n"
       "        pass\n"
       "\n"
       "    def add_at_index(self, i, v):\n"
       "        pass\n"
       "\n"
       "    def delete_at_index(self, i):\n"
       "        pass\n"
       "\n"
       "    def __len__(self):\n"
       "        return 0",
       "class MyLinkedList:\n"
       "    def __init__(self):\n"
       "        self.dummy = ListNode(0)        # the real list starts at dummy.next\n"
       "        self.tail = self.dummy          # the last node, so appending does not walk\n"
       "        self.size = 0\n"
       "\n"
       "    def _before(self, i):\n"
       '        """The node just before index i (the dummy for i = 0)."""\n'
       "        node = self.dummy\n"
       "        for _ in range(i):\n"
       "            node = node.next\n"
       "        return node\n"
       "\n"
       "    def get(self, i):\n"
       "        if not 0 <= i < self.size:\n"
       "            return -1\n"
       "        return self._before(i).next.val\n"
       "\n"
       "    def add_at_head(self, v):\n"
       "        self.add_at_index(0, v)\n"
       "\n"
       "    def add_at_tail(self, v):\n"
       "        self.tail.next = ListNode(v)\n"
       "        self.tail = self.tail.next\n"
       "        self.size += 1\n"
       "\n"
       "    def add_at_index(self, i, v):\n"
       "        if not 0 <= i <= self.size:\n"
       "            return\n"
       "        if i == self.size:\n"
       "            self.add_at_tail(v)\n"
       "            return\n"
       "        prev = self._before(i)\n"
       "        prev.next = ListNode(v, prev.next)\n"
       "        self.size += 1\n"
       "\n"
       "    def delete_at_index(self, i):\n"
       "        if not 0 <= i < self.size:\n"
       "            return\n"
       "        prev = self._before(i)\n"
       "        if prev.next is self.tail:      # removing the last node moves the tail back\n"
       "            self.tail = prev\n"
       "        prev.next = prev.next.next\n"
       "        self.size -= 1\n"
       "\n"
       "    def __len__(self):\n"
       "        return self.size",
       tests=[("script([('add_at_head', 1), ('add_at_tail', 3), ('add_at_index', 1, 2), ('get', 1), ('delete_at_index', 1), ('get', 1), ('len',)])", ([2, 3, 2], [1, 3])),
              ("script([('get', 0), ('delete_at_index', 0), ('add_at_index', 1, 5), ('len',)])", ([-1, 0], [])),
              ("script([('add_at_tail', 1), ('add_at_tail', 2), ('delete_at_index', 1), ('add_at_tail', 3)])", ([], [1, 3])),
              ("script([('add_at_index', 0, 7), ('add_at_index', 1, 8), ('add_at_index', 3, 9), ('get', 2), ('get', -1), ('len',)])", ([-1, -1, 2], [7, 8])),
              ("script([('add_at_head', 4), ('delete_at_index', 0), ('add_at_tail', 6), ('add_at_head', 5), ('get', 0), ('get', 1)])", ([5, 6], [5, 6])),
              ("script([('add_at_tail', 1), ('add_at_tail', 2), ('add_at_tail', 3), ('delete_at_index', 0), ('delete_at_index', 1), ('add_at_tail', 4), ('len',)])", ([2], [2, 4])),
              ("fast_tail(3000)", True),
              ("fast_len(1500)", True),
              ("big(100000)", (100001, -1, 100000, 99989))],
       setup="class ListNode:\n"
             '    """A singly linked list node. Reading .next is counted, so a test can check how far your code walks."""\n'
             "    steps = 0\n"
             '    __slots__ = ("val", "_next")\n'
             "    def __init__(self, val=0, next=None):\n"
             "        self.val = val\n"
             "        self._next = next\n"
             "    @property\n"
             "    def next(self):\n"
             "        ListNode.steps += 1\n"
             "        return self._next\n"
             "    @next.setter\n"
             "    def next(self, node):\n"
             "        self._next = node\n"
             "def build(values):\n"
             "    head = None\n"
             "    for v in reversed(list(values)):\n"
             "        head = ListNode(v, head)\n"
             "    return head\n"
             "def nodes_of(head):\n"
             "    out = []\n"
             "    while head is not None:\n"
             "        out.append(head)\n"
             "        head = head._next\n"
             "    return out\n"
             "def values_of(head):\n"
             "    return [node.val for node in nodes_of(head)]\n"
             "\n"
             "def contents(lst):\n"
             "    return [lst.get(i) for i in range(len(lst))]\n"
             "def script(ops):\n"
             "    lst = MyLinkedList()\n"
             "    results = []\n"
             "    for op, *args in ops:\n"
             '        if op == "len":\n'
             "            results.append(len(lst))\n"
             "        else:\n"
             "            r = getattr(lst, op)(*args)\n"
             '            if op == "get":\n'
             "                results.append(r)\n"
             "    return results, contents(lst)\n"
             "def fast_tail(n):\n"
             "    lst = MyLinkedList()\n"
             "    ListNode.steps = 0\n"
             "    for i in range(n):\n"
             "        lst.add_at_tail(i)\n"
             "    steps = ListNode.steps\n"
             "    return len(lst) == n and lst.get(n - 1) == n - 1 and steps <= 2 * n\n"
             "def fast_len(n):\n"
             "    lst = MyLinkedList()\n"
             "    for i in range(n):\n"
             "        lst.add_at_tail(i)\n"
             "    ListNode.steps = 0\n"
             "    total = sum(len(lst) for _ in range(n))\n"
             "    return total == n * n and ListNode.steps <= n\n"
             "def big(n):\n"
             "    lst = MyLinkedList()\n"
             "    for i in range(n):\n"
             "        lst.add_at_tail(i)\n"
             "    for _ in range(10):\n"
             "        lst.add_at_head(-1)\n"
             "        lst.delete_at_index(len(lst) - 1)\n"
             "    lst.add_at_tail(n)\n"
             "    return len(lst), lst.get(0), lst.get(len(lst) - 1), lst.get(len(lst) - 2)",
       hints=["Keep a dummy node before the first real node, a pointer to the last node, and a count of the "
              "values.",
              "Write one helper that walks to the node just before index i; `get`, `add_at_index` and "
              "`delete_at_index` all use it.",
              "When you delete the last node, move the tail pointer back to the node before it."],
       explanation="The dummy node gives every position, including index 0, a node before it, so inserting "
                   "and deleting use one helper and no special cases. The tail pointer makes `add_at_tail` "
                   "O(1), and the count makes `len` O(1) and lets `get` reject a bad index without walking. "
                   "`get`, `add_at_index` and `delete_at_index` walk to position `i`, O(i). The subtle case "
                   "is deleting the last node: the tail must move back, or the next append would link after "
                   "a node that is no longer in the list.",
       wrong=[("no tail pointer, so every append walks the whole list",
               "class MyLinkedList:\n"
               "    def __init__(self):\n"
               "        self.dummy = ListNode(0)\n"
               "        self.size = 0\n"
               "    def _before(self, i):\n"
               "        node = self.dummy\n"
               "        for _ in range(i):\n"
               "            node = node.next\n"
               "        return node\n"
               "    def get(self, i):\n"
               "        return self._before(i).next.val if 0 <= i < self.size else -1\n"
               "    def add_at_head(self, v):\n"
               "        self.add_at_index(0, v)\n"
               "    def add_at_tail(self, v):\n"
               "        self.add_at_index(self.size, v)\n"
               "    def add_at_index(self, i, v):\n"
               "        if 0 <= i <= self.size:\n"
               "            prev = self._before(i)\n"
               "            prev.next = ListNode(v, prev.next)\n"
               "            self.size += 1\n"
               "    def delete_at_index(self, i):\n"
               "        if 0 <= i < self.size:\n"
               "            prev = self._before(i)\n"
               "            prev.next = prev.next.next\n"
               "            self.size -= 1\n"
               "    def __len__(self):\n"
               "        return self.size"),
              ("keeps the old tail after deleting the last node",
               "class MyLinkedList:\n"
               "    def __init__(self):\n"
               "        self.dummy = ListNode(0)\n"
               "        self.tail = self.dummy\n"
               "        self.size = 0\n"
               "    def _before(self, i):\n"
               "        node = self.dummy\n"
               "        for _ in range(i):\n"
               "            node = node.next\n"
               "        return node\n"
               "    def get(self, i):\n"
               "        return self._before(i).next.val if 0 <= i < self.size else -1\n"
               "    def add_at_head(self, v):\n"
               "        self.add_at_index(0, v)\n"
               "    def add_at_tail(self, v):\n"
               "        self.tail.next = ListNode(v)\n"
               "        self.tail = self.tail.next\n"
               "        self.size += 1\n"
               "    def add_at_index(self, i, v):\n"
               "        if i == self.size:\n"
               "            self.add_at_tail(v)\n"
               "        elif 0 <= i < self.size:\n"
               "            prev = self._before(i)\n"
               "            prev.next = ListNode(v, prev.next)\n"
               "            self.size += 1\n"
               "    def delete_at_index(self, i):\n"
               "        if 0 <= i < self.size:\n"
               "            prev = self._before(i)\n"
               "            prev.next = prev.next.next\n"
               "            self.size -= 1\n"
               "    def __len__(self):\n"
               "        return self.size"),
              ("counts the nodes on every len call",
               "class MyLinkedList:\n"
               "    def __init__(self):\n"
               "        self.dummy = ListNode(0)\n"
               "        self.tail = self.dummy\n"
               "    def _before(self, i):\n"
               "        node = self.dummy\n"
               "        for _ in range(i):\n"
               "            node = node.next\n"
               "        return node\n"
               "    def __len__(self):\n"
               "        n, node = 0, self.dummy.next\n"
               "        while node is not None:\n"
               "            n += 1\n"
               "            node = node.next\n"
               "        return n\n"
               "    def get(self, i):\n"
               "        return self._before(i).next.val if 0 <= i < len(self) else -1\n"
               "    def add_at_head(self, v):\n"
               "        self.add_at_index(0, v)\n"
               "    def add_at_tail(self, v):\n"
               "        self.tail.next = ListNode(v)\n"
               "        self.tail = self.tail.next\n"
               "    def add_at_index(self, i, v):\n"
               "        size = len(self)\n"
               "        if i == size:\n"
               "            self.add_at_tail(v)\n"
               "        elif 0 <= i < size:\n"
               "            prev = self._before(i)\n"
               "            prev.next = ListNode(v, prev.next)\n"
               "    def delete_at_index(self, i):\n"
               "        if 0 <= i < len(self):\n"
               "            prev = self._before(i)\n"
               "            if prev.next is self.tail:\n"
               "                self.tail = prev\n"
               "            prev.next = prev.next.next"),
              ("ignores add_at_index when i equals the length",
               "class MyLinkedList:\n"
               "    def __init__(self):\n"
               "        self.dummy = ListNode(0)\n"
               "        self.tail = self.dummy\n"
               "        self.size = 0\n"
               "    def _before(self, i):\n"
               "        node = self.dummy\n"
               "        for _ in range(i):\n"
               "            node = node.next\n"
               "        return node\n"
               "    def get(self, i):\n"
               "        return self._before(i).next.val if 0 <= i < self.size else -1\n"
               "    def add_at_head(self, v):\n"
               "        if self.size == 0:\n"
               "            self.add_at_tail(v)\n"
               "        else:\n"
               "            self.add_at_index(0, v)\n"
               "    def add_at_tail(self, v):\n"
               "        self.tail.next = ListNode(v)\n"
               "        self.tail = self.tail.next\n"
               "        self.size += 1\n"
               "    def add_at_index(self, i, v):\n"
               "        if 0 <= i < self.size:\n"
               "            prev = self._before(i)\n"
               "            prev.next = ListNode(v, prev.next)\n"
               "            self.size += 1\n"
               "    def delete_at_index(self, i):\n"
               "        if 0 <= i < self.size:\n"
               "            prev = self._before(i)\n"
               "            if prev.next is self.tail:\n"
               "                self.tail = prev\n"
               "            prev.next = prev.next.next\n"
               "            self.size -= 1\n"
               "    def __len__(self):\n"
               "        return self.size")]),
    # ---- Doubly and Circular Linked Lists ----
    ch("dsa.dll.lru_cache", "linear_structures.linked_lists.doubly_linked", "LRU cache", "intermediate",
       "Write a class `LRUCache(capacity)` with two methods, both O(1) on average:\n\n"
       "- `get(key)` returns the value stored for `key`, or -1 if it is not there. A successful `get` "
       "counts as a use. - `put(key, value)` stores the value. Storing counts as a use, also when it "
       "replaces an existing value. If a new key would make the cache hold more than `capacity` keys, first "
       "remove the **least recently used** key.\n\n"
       "Do not use `OrderedDict` or `functools.lru_cache`: combine a dict with a doubly linked list. One "
       "test counts how often keys are compared with `==` and allows at most 4 comparisons per operation, "
       "and one runs 200,000 operations.",
       "class LRUCache:\n"
       "    def __init__(self, capacity):\n"
       "        pass\n"
       "\n"
       "    def get(self, key):\n"
       "        pass\n"
       "\n"
       "    def put(self, key, value):\n"
       "        pass",
       "class _Node:\n"
       '    __slots__ = ("key", "val", "prev", "next")\n'
       "    def __init__(self, key=None, val=None):\n"
       "        self.key, self.val = key, val\n"
       "        self.prev = self.next = None\n"
       "\n"
       "class LRUCache:\n"
       "    def __init__(self, capacity):\n"
       "        self.capacity = capacity\n"
       "        self.nodes = {}                        # key -> node\n"
       "        self.head = _Node()                    # sentinel: head.next is the least recently used\n"
       "        self.tail = _Node()                    # sentinel: tail.prev is the most recently used\n"
       "        self.head.next, self.tail.prev = self.tail, self.head\n"
       "\n"
       "    def _unlink(self, node):\n"
       "        node.prev.next, node.next.prev = node.next, node.prev\n"
       "\n"
       "    def _push_back(self, node):                # mark as most recently used\n"
       "        node.prev, node.next = self.tail.prev, self.tail\n"
       "        self.tail.prev.next = node\n"
       "        self.tail.prev = node\n"
       "\n"
       "    def get(self, key):\n"
       "        node = self.nodes.get(key)\n"
       "        if node is None:\n"
       "            return -1\n"
       "        self._unlink(node)\n"
       "        self._push_back(node)\n"
       "        return node.val\n"
       "\n"
       "    def put(self, key, value):\n"
       "        node = self.nodes.get(key)\n"
       "        if node is not None:                   # replace and refresh, nothing is evicted\n"
       "            node.val = value\n"
       "            self._unlink(node)\n"
       "            self._push_back(node)\n"
       "            return\n"
       "        if len(self.nodes) == self.capacity:\n"
       "            oldest = self.head.next\n"
       "            self._unlink(oldest)\n"
       "            del self.nodes[oldest.key]\n"
       "        node = _Node(key, value)\n"
       "        self.nodes[key] = node\n"
       "        self._push_back(node)",
       tests=[("run(2, [('put', 1, 1), ('put', 2, 2), ('get', 1), ('put', 3, 3), ('get', 2), ('put', 4, 4), ('get', 1), ('get', 3), ('get', 4)])", [1, -1, -1, 3, 4]),
              ("run(1, [('put', 1, 10), ('get', 1), ('put', 2, 20), ('get', 1), ('get', 2)])", [10, -1, 20]),
              ("run(2, [('put', 1, 1), ('put', 2, 2), ('put', 1, 100), ('put', 3, 3), ('get', 1), ('get', 2), ('get', 3)])", [100, -1, 3]),
              ("run(2, [('put', 1, 1), ('put', 2, 2), ('put', 2, 20), ('get', 1), ('get', 2)])", [1, 20]),
              ("run(3, [('get', 7), ('put', 7, 70), ('get', 7)])", [-1, 70]),
              ("matches(5, 2000, 12, 99)", True),
              ("few_checks(4000)", True),
              ("big(200000)", (66678, 44381, 2225272510))],
       setup="class _Eq(int):\n"
             '    """An int that counts how often it is compared with ==."""\n'
             "    checks = 0\n"
             "    def __eq__(self, other):\n"
             "        _Eq.checks += 1\n"
             "        return int(self) == int(other)\n"
             "    def __ne__(self, other):\n"
             "        return not self.__eq__(other)\n"
             "    __hash__ = int.__hash__\n"
             "def run(capacity, ops):\n"
             "    cache = LRUCache(capacity)\n"
             "    out = []\n"
             "    for op in ops:\n"
             '        if op[0] == "put":\n'
             "            cache.put(op[1], op[2])\n"
             "        else:\n"
             "            out.append(cache.get(op[1]))\n"
             "    return out\n"
             "def lcg_ops(n, keys, seed=12345):\n"
             "    ops, x = [], seed\n"
             "    for i in range(n):\n"
             "        x = (1103515245 * x + 12345) % 2 ** 31\n"
             "        key = (x >> 8) % keys\n"
             '        ops.append(("put", key, i) if (x >> 4) % 3 else ("get", key))\n'
             "    return ops\n"
             "def reference(capacity, ops):\n"
             "    from collections import OrderedDict\n"
             "    data, out = OrderedDict(), []\n"
             "    for op in ops:\n"
             '        if op[0] == "put":\n'
             "            if op[1] in data:\n"
             "                data.move_to_end(op[1])\n"
             "            elif len(data) == capacity:\n"
             "                data.popitem(last=False)\n"
             "            data[op[1]] = op[2]\n"
             "        else:\n"
             "            if op[1] in data:\n"
             "                data.move_to_end(op[1])\n"
             "                out.append(data[op[1]])\n"
             "            else:\n"
             "                out.append(-1)\n"
             "    return out\n"
             "def matches(capacity, n, keys, seed):\n"
             "    ops = lcg_ops(n, keys, seed)\n"
             "    return run(capacity, ops) == reference(capacity, ops)\n"
             "def few_checks(n):\n"
             "    ops = [(op[0], _Eq(op[1])) + op[2:] for op in lcg_ops(n, 100, 777)]\n"
             "    _Eq.checks = 0\n"
             "    got = run(50, ops)\n"
             "    return got == reference(50, lcg_ops(n, 100, 777)) and _Eq.checks <= 4 * n\n"
             "def big(n):\n"
             "    got = run(1000, lcg_ops(n, 3000, 4242))\n"
             "    return len(got), sum(1 for v in got if v == -1), sum(got)",
       hints=["The dict maps each key to its node, so you can find a node in O(1).",
              "Keep the nodes in a doubly linked list in order of use, so moving a node to the most recent "
              "end is O(1).",
              "Store the key inside each node too: when you evict the oldest node you need its key to "
              "delete it from the dict.",
              "Two sentinel nodes, one at each end, remove the empty and single-node special cases."],
       explanation='The dict answers "where is this key?" in O(1) and the doubly linked list keeps the keys '
                   "in order of use. A use unlinks the node (its neighbours point at each other) and links "
                   "it at the most recent end, a fixed number of pointer changes. Eviction removes the node "
                   "after the head sentinel, and the key stored in that node deletes it from the dict. "
                   "Updating an existing key must refresh it and must not evict anything. A Python list for "
                   "the order would make every use O(capacity), because `list.remove` compares the key with "
                   "the items in front of it; the counting test catches that.",
       wrong=[("keeps the order in a Python list",
               "class LRUCache:\n"
               "    def __init__(self, capacity):\n"
               "        self.capacity, self.data, self.order = capacity, {}, []\n"
               "    def get(self, key):\n"
               "        if key not in self.data:\n"
               "            return -1\n"
               "        self.order.remove(key)\n"
               "        self.order.append(key)\n"
               "        return self.data[key]\n"
               "    def put(self, key, value):\n"
               "        if key in self.data:\n"
               "            self.order.remove(key)\n"
               "        elif len(self.data) == self.capacity:\n"
               "            del self.data[self.order.pop(0)]\n"
               "        self.data[key] = value\n"
               "        self.order.append(key)"),
              ("get does not count as a use",
               "class LRUCache:\n"
               "    def __init__(self, capacity):\n"
               "        self.capacity, self.data = capacity, {}\n"
               "    def get(self, key):\n"
               "        return self.data.get(key, -1)\n"
               "    def put(self, key, value):\n"
               "        if key in self.data:\n"
               "            del self.data[key]\n"
               "        elif len(self.data) == self.capacity:\n"
               "            del self.data[next(iter(self.data))]\n"
               "        self.data[key] = value"),
              ("replacing a value does not refresh it",
               "class LRUCache:\n"
               "    def __init__(self, capacity):\n"
               "        self.capacity, self.data = capacity, {}\n"
               "    def get(self, key):\n"
               "        if key not in self.data:\n"
               "            return -1\n"
               "        value = self.data.pop(key)\n"
               "        self.data[key] = value\n"
               "        return value\n"
               "    def put(self, key, value):\n"
               "        if key in self.data:\n"
               "            self.data[key] = value\n"
               "            return\n"
               "        if len(self.data) == self.capacity:\n"
               "            del self.data[next(iter(self.data))]\n"
               "        self.data[key] = value"),
              ("evicts when the cache is full even if the key is already there",
               "class LRUCache:\n"
               "    def __init__(self, capacity):\n"
               "        self.capacity, self.data = capacity, {}\n"
               "    def get(self, key):\n"
               "        if key not in self.data:\n"
               "            return -1\n"
               "        value = self.data.pop(key)\n"
               "        self.data[key] = value\n"
               "        return value\n"
               "    def put(self, key, value):\n"
               "        if len(self.data) == self.capacity:\n"
               "            del self.data[next(iter(self.data))]\n"
               "        self.data.pop(key, None)\n"
               "        self.data[key] = value"),
              ("evicts the most recently used key",
               "class LRUCache:\n"
               "    def __init__(self, capacity):\n"
               "        self.capacity, self.data = capacity, {}\n"
               "    def get(self, key):\n"
               "        if key not in self.data:\n"
               "            return -1\n"
               "        value = self.data.pop(key)\n"
               "        self.data[key] = value\n"
               "        return value\n"
               "    def put(self, key, value):\n"
               "        if key in self.data:\n"
               "            del self.data[key]\n"
               "        elif len(self.data) == self.capacity:\n"
               "            self.data.popitem()\n"
               "        self.data[key] = value")]),
    ch("dsa.dll.browser_history", "linear_structures.linked_lists.doubly_linked", "Browser history", "beginner",
       "Write a class `BrowserHistory(homepage)` for one browser tab:\n\n"
       "- `visit(url)` opens `url` from the current page and **clears all forward history**. - "
       "`back(steps)` moves back up to `steps` pages (never past the homepage) and returns the current url. "
       "- `forward(steps)` moves forward up to `steps` pages (never past the newest page) and returns the "
       "current url.\n\n"
       "The pages form a doubly linked list: each page knows the page before and after it.",
       "class BrowserHistory:\n"
       "    def __init__(self, homepage):\n"
       "        pass\n"
       "\n"
       "    def visit(self, url):\n"
       "        pass\n"
       "\n"
       "    def back(self, steps):\n"
       "        pass\n"
       "\n"
       "    def forward(self, steps):\n"
       "        pass",
       "class _Page:\n"
       '    __slots__ = ("url", "prev", "next")\n'
       "    def __init__(self, url, prev=None):\n"
       "        self.url, self.prev, self.next = url, prev, None\n"
       "\n"
       "class BrowserHistory:\n"
       "    def __init__(self, homepage):\n"
       "        self.cur = _Page(homepage)\n"
       "\n"
       "    def visit(self, url):\n"
       "        page = _Page(url, self.cur)\n"
       "        self.cur.next = page                   # replaces the old forward pages, which become unreachable\n"
       "        self.cur = page\n"
       "\n"
       "    def back(self, steps):\n"
       "        while steps > 0 and self.cur.prev is not None:\n"
       "            self.cur = self.cur.prev\n"
       "            steps -= 1\n"
       "        return self.cur.url\n"
       "\n"
       "    def forward(self, steps):\n"
       "        while steps > 0 and self.cur.next is not None:\n"
       "            self.cur = self.cur.next\n"
       "            steps -= 1\n"
       "        return self.cur.url",
       tests=[("script('a.com', [('visit', 'b.com'), ('visit', 'c.com'), ('visit', 'd.com'), ('back', 1), ('back', 1), ('forward', 1), ('visit', 'e.com'), ('forward', 2), ('back', 2), ('back', 7)])", ['c.com', 'b.com', 'c.com', 'e.com', 'b.com', 'a.com']),
              ("script('home', [('back', 3), ('forward', 3)])", ['home', 'home']),
              ("script('home', [('visit', 'x'), ('back', 1), ('visit', 'y'), ('forward', 1), ('back', 1), ('forward', 5)])", ['home', 'y', 'home', 'y']),
              ("script('p0', [('visit', 'p1'), ('visit', 'p2'), ('back', 2), ('forward', 1), ('forward', 1), ('forward', 1)])", ['p0', 'p1', 'p2', 'p2']),
              ("script('h', [('visit', 'h'), ('visit', 'h'), ('back', 1), ('back', 1), ('back', 1)])", ['h', 'h', 'h']),
              ("big(100000)", ('p49999', 'new', 'p0', 'new'))],
       setup="def script(home, ops):\n"
             "    b = BrowserHistory(home)\n"
             "    out = []\n"
             "    for op, arg in ops:\n"
             "        r = getattr(b, op)(arg)\n"
             '        if op != "visit":\n'
             "            out.append(r)\n"
             "    return out\n"
             "def big(n):\n"
             '    b = BrowserHistory("p0")\n'
             "    for i in range(1, n):\n"
             '        b.visit("p%d" % i)\n'
             "    first = b.back(n // 2)\n"
             '    b.visit("new")\n'
             "    return first, b.forward(10), b.back(10 ** 9), b.forward(10 ** 9)",
       hints=["Keep a pointer to the current page. Each page has `prev` and `next`.",
              "`visit` links the new page as the current page's `next`, which drops whatever was there "
              "before.",
              "`back` and `forward` stop early when there is no page in that direction."],
       explanation="Each page node points to the page before and after it, and the class keeps only the "
                   "current page. `back` and `forward` follow `prev` or `next` until they run out of steps "
                   "or pages, so they cost O(steps). `visit` sets `cur.next` to the new page, which cuts "
                   "off all the old forward pages in one assignment, and they are freed once nothing refers "
                   "to them. A list with an index works too, as long as `visit` truncates the list after "
                   "the current position.",
       wrong=[("visit keeps the old forward pages",
               "class BrowserHistory:\n"
               "    def __init__(self, homepage):\n"
               "        self.pages, self.i = [homepage], 0\n"
               "    def visit(self, url):\n"
               "        self.i += 1\n"
               "        self.pages.insert(self.i, url)\n"
               "    def back(self, steps):\n"
               "        self.i = max(0, self.i - steps)\n"
               "        return self.pages[self.i]\n"
               "    def forward(self, steps):\n"
               "        self.i = min(len(self.pages) - 1, self.i + steps)\n"
               "        return self.pages[self.i]"),
              ("forward can move past the newest page left over before a visit",
               "class BrowserHistory:\n"
               "    def __init__(self, homepage):\n"
               "        self.pages, self.i = [homepage], 0\n"
               "    def visit(self, url):\n"
               "        self.i += 1\n"
               "        if self.i < len(self.pages):\n"
               "            self.pages[self.i] = url\n"
               "        else:\n"
               "            self.pages.append(url)\n"
               "    def back(self, steps):\n"
               "        self.i = max(0, self.i - steps)\n"
               "        return self.pages[self.i]\n"
               "    def forward(self, steps):\n"
               "        self.i = min(len(self.pages) - 1, self.i + steps)\n"
               "        return self.pages[self.i]"),
              ("back can move before the homepage",
               "class BrowserHistory:\n"
               "    def __init__(self, homepage):\n"
               "        self.pages, self.i = [homepage], 0\n"
               "    def visit(self, url):\n"
               "        del self.pages[self.i + 1:]\n"
               "        self.pages.append(url)\n"
               "        self.i += 1\n"
               "    def back(self, steps):\n"
               "        self.i -= steps\n"
               "        return self.pages[self.i]\n"
               "    def forward(self, steps):\n"
               "        self.i = min(len(self.pages) - 1, self.i + steps)\n"
               "        return self.pages[self.i]")]),
    ch("dsa.dll.josephus", "linear_structures.linked_lists.doubly_linked", "Josephus circle", "intermediate",
       "People numbered 1 to `n` stand in a circle. Starting from person 1, count `k` people round the "
       "circle; the `k`-th person leaves. Counting starts again from the next person, and so on until "
       "everyone has left. Return the list of people in the order they leave.\n\n"
       "For `n = 7, k = 3` the answer is `[3, 6, 2, 7, 5, 1, 4]`.\n\n"
       "Model the circle as a circular linked list, so that removing a person is O(1). One test has "
       "2,000,000 people and `k = 2`, so removing from the middle of a Python list (O(n) each time) is far "
       "too slow.",
       "def josephus(n, k):\n"
       "    pass",
       "def josephus(n, k):\n"
       "    # A circular linked list stored in an array: nxt[i] is the person after person i (0-based).\n"
       "    nxt = [(i + 1) % n for i in range(n)]\n"
       "    prev = n - 1                           # the person before person 0, so counting starts at person 0\n"
       "    order = []\n"
       "    for _ in range(n):\n"
       "        for _ in range(k - 1):             # skip k - 1 people\n"
       "            prev = nxt[prev]\n"
       "        gone = nxt[prev]\n"
       "        order.append(gone + 1)\n"
       "        nxt[prev] = nxt[gone]              # unlink: O(1)\n"
       "    return order",
       tests=[("josephus(7, 3)", [3, 6, 2, 7, 5, 1, 4]),
              ("josephus(1, 5)", [1]),
              ("josephus(5, 1)", [1, 2, 3, 4, 5]),
              ("josephus(10, 2)", [2, 4, 6, 8, 10, 3, 7, 1, 9, 5]),
              ("josephus(6, 7)", [1, 3, 6, 2, 4, 5]),
              ("josephus(2, 2)", [2, 1]),
              ("survivor_check(41, 3)", True),
              ("big(2000000, 2)", (2000000, [2, 4, 6, 8, 10], 1902849))],
       setup="def survivor_check(n, k):\n"
             "    order = josephus(n, k)\n"
             "    j = 0\n"
             "    for m in range(2, n + 1):\n"
             "        j = (j + k) % m\n"
             "    return order[-1] == j + 1 and sorted(order) == list(range(1, n + 1))\n"
             "def big(n, k):\n"
             "    order = josephus(n, k)\n"
             "    return len(order), order[:5], order[-1]",
       hints=["Keep, for each person, who stands next in the circle. A list `nxt` of size n can hold these "
              "links.",
              "Keep a pointer to the person **before** the next one to leave, so you can unlink them.",
              "To remove person `g` after `p`, set `nxt[p] = nxt[g]`. Each round costs k - 1 steps plus one "
              "unlink."],
       explanation="The circle is a circular singly linked list. The array `nxt` stores the links by index, "
                   "which uses far less memory than node objects for 2,000,000 people but is the same "
                   "structure. Each round walks `k - 1` links and unlinks one person in O(1), so the whole "
                   "run costs O(nk). Removing from a Python list with `pop(i)` shifts every later item, "
                   "O(n) per removal and O(n^2) in total. `collections.deque` with `rotate` is another "
                   "O(nk) answer. The survivor alone also follows from the recurrence J(1) = 0, J(m) = (J(m "
                   "- 1) + k) mod m.",
       wrong=[("counts k + 1 people instead of k",
               "def josephus(n, k):\n"
               "    nxt = [(i + 1) % n for i in range(n)]\n"
               "    prev, order = n - 1, []\n"
               "    for _ in range(n):\n"
               "        for _ in range(k):\n"
               "            prev = nxt[prev]\n"
               "        gone = nxt[prev]\n"
               "        order.append(gone + 1)\n"
               "        nxt[prev] = nxt[gone]\n"
               "    return order"),
              ("starts counting again from the person who left",
               "def josephus(n, k):\n"
               "    people, i, order = list(range(1, n + 1)), 0, []\n"
               "    while people:\n"
               "        i = (i + k - 1) % len(people)\n"
               "        order.append(people.pop(i))\n"
               "        i = (i - 1) % len(people) if people else 0\n"
               "    return order"),
              ("pops from a Python list, O(n) per removal",
               "def josephus(n, k):\n"
               "    people, i, order = list(range(1, n + 1)), 0, []\n"
               "    while people:\n"
               "        i = (i + k - 1) % len(people)\n"
               "        order.append(people.pop(i))\n"
               "    return order", "timeout")]),
    # ---- Fast and Slow Pointers ----
    ch("dsa.fs.kth_from_end", "linear_structures.linked_lists.fast_slow_pointers", "K-th node from the end", "beginner",
       "Return the `k`-th node from the end of a singly linked list of `ListNode`s (`k = 1` is the last "
       "node), or `None` if the list has fewer than `k` nodes. `k` is at least 1.\n\n"
       "For `10 -> 20 -> 30 -> 40 -> 50` and `k = 2` the answer is the node holding 40.\n\n"
       "Use O(1) extra space: one test measures the memory your function allocates on a 100,000-node list "
       "and allows under 20,000 bytes, so do not copy the nodes into a Python list.",
       "def kth_from_end(head, k):\n"
       "    pass",
       "def kth_from_end(head, k):\n"
       "    lead = trail = head\n"
       "    for _ in range(k):                 # put lead k nodes ahead of trail\n"
       "        if lead is None:\n"
       "            return None                # fewer than k nodes\n"
       "        lead = lead.next\n"
       "    while lead is not None:            # when lead falls off the end, trail is k nodes from it\n"
       "        lead = lead.next\n"
       "        trail = trail.next\n"
       "    return trail",
       tests=[("val_of(kth_from_end(build([10, 20, 30, 40, 50]), 2))", 40),
              ("val_of(kth_from_end(build([10, 20, 30, 40, 50]), 1))", 50),
              ("val_of(kth_from_end(build([10, 20, 30, 40, 50]), 5))", 10),
              ("val_of(kth_from_end(build([10, 20, 30, 40, 50]), 6))", None),
              ("val_of(kth_from_end(build([7]), 1))", 7),
              ("val_of(kth_from_end(None, 1))", None),
              ("same_node()", True),
              ("extra_bytes(kth_from_end, BIG, 777) < 20000", True),
              ("val_of(kth_from_end(BIG, 1)), val_of(kth_from_end(BIG, 100000)), val_of(kth_from_end(BIG, 100001))", (99999, 0, None))],
       setup="class ListNode:\n"
             '    __slots__ = ("val", "next")\n'
             "    def __init__(self, val=0, next=None):\n"
             "        self.val = val\n"
             "        self.next = next\n"
             "def build(values):\n"
             "    head = None\n"
             "    for v in reversed(list(values)):\n"
             "        head = ListNode(v, head)\n"
             "    return head\n"
             "def with_cycle(mu, lam):\n"
             "    nodes = [ListNode(i) for i in range(mu + lam)]\n"
             "    for a, b in zip(nodes, nodes[1:]):\n"
             "        a.next = b\n"
             "    if nodes:\n"
             "        nodes[-1].next = nodes[mu]\n"
             "    return nodes[0] if nodes else None\n"
             "def val_of(node):\n"
             "    return None if node is None else node.val\n"
             "def extra_bytes(fn, *args):\n"
             '    """Peak memory, in bytes, that fn(*args) allocates while it runs (the input already exists)."""\n'
             "    import tracemalloc\n"
             "    tracemalloc.start()\n"
             "    fn(*args)\n"
             "    peak = tracemalloc.get_traced_memory()[1]\n"
             "    tracemalloc.stop()\n"
             "    return peak\n"
             "\n"
             "BIG = build(range(100000))\n"
             "def same_node():\n"
             "    head = build([1, 2, 3, 4])\n"
             "    return kth_from_end(head, 2) is head.next.next",
       hints=["If one pointer starts k nodes ahead of another and both move one step at a time, the gap "
              "stays k.",
              "When the leading pointer runs off the end (becomes None), the trailing pointer is the k-th "
              "node from the end.",
              "If the leading pointer becomes None before it has moved k times, the list is too short."],
       explanation="Move `lead` k nodes ahead, then move both pointers together until `lead` is `None`. The "
                   "gap between them is always k nodes, so `trail` stops k nodes from the end. Each node is "
                   "passed once by each pointer: O(n) time and two references of extra space. Counting the "
                   "length first and then walking `n - k` nodes is also O(1) space and O(n) time; copying "
                   "the nodes into a list is simpler but uses O(n) memory.",
       wrong=[("returns the (k + 1)-th node from the end",
               "def kth_from_end(head, k):\n"
               "    lead = trail = head\n"
               "    for _ in range(k):\n"
               "        if lead is None:\n"
               "            return None\n"
               "        lead = lead.next\n"
               "    while lead is not None and lead.next is not None:\n"
               "        lead = lead.next\n"
               "        trail = trail.next\n"
               "    return trail"),
              ("crashes when the list has fewer than k nodes",
               "def kth_from_end(head, k):\n"
               "    lead = trail = head\n"
               "    for _ in range(k):\n"
               "        lead = lead.next\n"
               "    while lead is not None:\n"
               "        lead = lead.next\n"
               "        trail = trail.next\n"
               "    return trail"),
              ("copies the nodes into a list",
               "def kth_from_end(head, k):\n"
               "    nodes = []\n"
               "    while head is not None:\n"
               "        nodes.append(head)\n"
               "        head = head.next\n"
               "    return nodes[-k] if k <= len(nodes) else None"),
              ("returns the k-th node from the front",
               "def kth_from_end(head, k):\n"
               "    for _ in range(k - 1):\n"
               "        if head is None:\n"
               "            return None\n"
               "        head = head.next\n"
               "    return head")]),
    ch("dsa.fs.cycle_start", "linear_structures.linked_lists.fast_slow_pointers", "Where does the cycle start?", "intermediate",
       "The `next` links of a singly linked list may lead back to an earlier node, forming a cycle. Return "
       "the first node of the cycle (the node that is reached twice first when you follow `next` from the "
       "head), or `None` if the list ends in `None`.\n\n"
       "Use O(1) extra space: one test builds a list with 50,000 nodes before a cycle of 50,000 and allows "
       "your function to allocate under 20,000 bytes, so a set of visited nodes will not do. Use Floyd's "
       "fast and slow pointers.",
       "def cycle_start(head):\n"
       "    pass",
       "def cycle_start(head):\n"
       "    slow = fast = head\n"
       "    while fast is not None and fast.next is not None:\n"
       "        slow = slow.next\n"
       "        fast = fast.next.next\n"
       "        if slow is fast:               # they meet inside the cycle\n"
       "            break\n"
       "    else:\n"
       "        return None                    # fast reached the end: no cycle\n"
       "    slow = head                        # the head and the meeting point are equally far from the start\n"
       "    while slow is not fast:\n"
       "        slow = slow.next\n"
       "        fast = fast.next\n"
       "    return slow",
       tests=[("val_of(cycle_start(with_cycle(3, 4)))", 3),
              ("val_of(cycle_start(with_cycle(0, 1)))", 0),
              ("val_of(cycle_start(with_cycle(0, 6)))", 0),
              ("val_of(cycle_start(with_cycle(5, 1)))", 5),
              ("val_of(cycle_start(with_cycle(2, 9)))", 2),
              ("val_of(cycle_start(build([1, 2, 3])))", None),
              ("val_of(cycle_start(None))", None),
              ("all_small()", True),
              ("extra_bytes(cycle_start, BIG) < 20000", True),
              ("val_of(cycle_start(BIG))", 50000)],
       setup="class ListNode:\n"
             '    __slots__ = ("val", "next")\n'
             "    def __init__(self, val=0, next=None):\n"
             "        self.val = val\n"
             "        self.next = next\n"
             "def build(values):\n"
             "    head = None\n"
             "    for v in reversed(list(values)):\n"
             "        head = ListNode(v, head)\n"
             "    return head\n"
             "def with_cycle(mu, lam):\n"
             "    nodes = [ListNode(i) for i in range(mu + lam)]\n"
             "    for a, b in zip(nodes, nodes[1:]):\n"
             "        a.next = b\n"
             "    if nodes:\n"
             "        nodes[-1].next = nodes[mu]\n"
             "    return nodes[0] if nodes else None\n"
             "def val_of(node):\n"
             "    return None if node is None else node.val\n"
             "def extra_bytes(fn, *args):\n"
             '    """Peak memory, in bytes, that fn(*args) allocates while it runs (the input already exists)."""\n'
             "    import tracemalloc\n"
             "    tracemalloc.start()\n"
             "    fn(*args)\n"
             "    peak = tracemalloc.get_traced_memory()[1]\n"
             "    tracemalloc.stop()\n"
             "    return peak\n"
             "\n"
             "BIG = with_cycle(50000, 50000)\n"
             "def all_small():\n"
             "    return all(val_of(cycle_start(with_cycle(mu, lam))) == mu for mu in range(12) for lam in range(1, 12))",
       hints=["Move `slow` one node and `fast` two nodes at a time. If there is a cycle they meet inside "
              "it; if `fast` reaches `None`, there is none.",
              "After they meet, put one pointer back at the head and move both one node at a time.",
              "The node where they meet the second time is the start of the cycle. Compare nodes with `is`, "
              "not values."],
       explanation="Phase 1: with a tail of length mu and a cycle of length lam, `slow` enters the cycle "
                   "after mu steps and `fast`, gaining one node per step, catches it within lam more steps. "
                   "Phase 2: when they meet, `slow` has walked t steps and `fast` 2t, so the extra t steps "
                   "are a whole number of laps: t is a multiple of lam. A pointer from the head reaches the "
                   "cycle start after mu steps, and in mu steps the pointer at the meeting point (t steps "
                   "from the head) reaches step mu + t, which is the cycle start plus whole laps. So they "
                   "meet exactly at the start. Time O(mu + lam), extra space two references. A set of "
                   "visited nodes is simpler but stores every node.",
       wrong=[("stores visited nodes in a set",
               "def cycle_start(head):\n"
               "    seen = set()\n"
               "    while head is not None:\n"
               "        if head in seen:\n"
               "            return head\n"
               "        seen.add(head)\n"
               "        head = head.next\n"
               "    return None"),
              ("returns the meeting point instead of the start",
               "def cycle_start(head):\n"
               "    slow = fast = head\n"
               "    while fast is not None and fast.next is not None:\n"
               "        slow = slow.next\n"
               "        fast = fast.next.next\n"
               "        if slow is fast:\n"
               "            return slow\n"
               "    return None"),
              ("returns the node lambda steps from the head (lambda = the cycle length)",
               "def cycle_start(head):\n"
               "    slow = fast = head\n"
               "    while fast is not None and fast.next is not None:\n"
               "        slow = slow.next\n"
               "        fast = fast.next.next\n"
               "        if slow is fast:\n"
               "            break\n"
               "    else:\n"
               "        return None\n"
               "    length, cur = 1, slow.next\n"
               "    while cur is not slow:\n"
               "        cur = cur.next\n"
               "        length += 1\n"
               "    node = head\n"
               "    for _ in range(length):\n"
               "        node = node.next\n"
               "    return node"),
              ("assumes there is always a cycle",
               "def cycle_start(head):\n"
               "    slow = fast = head\n"
               "    while True:\n"
               "        slow = slow.next\n"
               "        fast = fast.next.next\n"
               "        if slow is fast:\n"
               "            break\n"
               "    slow = head\n"
               "    while slow is not fast:\n"
               "        slow = slow.next\n"
               "        fast = fast.next\n"
               "    return slow")]),
    ch("dsa.fs.find_duplicate", "linear_structures.linked_lists.fast_slow_pointers", "Find the repeated number", "intermediate",
       "`nums` has `n + 1` integers, each between 1 and `n`, so at least one value repeats. Exactly one "
       "value repeats (possibly more than twice). Return it without changing `nums` and with O(1) extra "
       "space.\n\n"
       "Hint of the idea: think of each index `i` as a node whose `next` is `nums[i]`, starting from index "
       "0. One test checks that `nums` is unchanged and one measures memory on a list of 200,001 values "
       "(under 20,000 bytes).",
       "def find_duplicate(nums):\n"
       "    pass",
       "def find_duplicate(nums):\n"
       "    slow = fast = 0                    # index 0 is never a value, so it is on the tail, not the cycle\n"
       "    while True:\n"
       "        slow = nums[slow]\n"
       "        fast = nums[nums[fast]]\n"
       "        if slow == fast:\n"
       "            break\n"
       "    slow = 0                           # phase 2: the cycle starts at the repeated value\n"
       "    while slow != fast:\n"
       "        slow = nums[slow]\n"
       "        fast = nums[fast]\n"
       "    return slow",
       tests=[("find_duplicate([1, 3, 4, 2, 2])", 2),
              ("find_duplicate([3, 1, 3, 4, 2])", 3),
              ("find_duplicate([1, 1])", 1),
              ("find_duplicate([2, 2, 2, 2, 2])", 2),
              ("find_duplicate([1, 4, 6, 2, 6, 3, 5])", 6),
              ("find_duplicate([2, 5, 9, 6, 9, 3, 8, 9, 7, 1])", 9),
              ("unchanged()", True),
              ("extra_bytes(find_duplicate, BIG) < 20000", True),
              ("find_duplicate(BIG)", 123457)],
       setup="class ListNode:\n"
             '    __slots__ = ("val", "next")\n'
             "    def __init__(self, val=0, next=None):\n"
             "        self.val = val\n"
             "        self.next = next\n"
             "def build(values):\n"
             "    head = None\n"
             "    for v in reversed(list(values)):\n"
             "        head = ListNode(v, head)\n"
             "    return head\n"
             "def with_cycle(mu, lam):\n"
             "    nodes = [ListNode(i) for i in range(mu + lam)]\n"
             "    for a, b in zip(nodes, nodes[1:]):\n"
             "        a.next = b\n"
             "    if nodes:\n"
             "        nodes[-1].next = nodes[mu]\n"
             "    return nodes[0] if nodes else None\n"
             "def val_of(node):\n"
             "    return None if node is None else node.val\n"
             "def extra_bytes(fn, *args):\n"
             '    """Peak memory, in bytes, that fn(*args) allocates while it runs (the input already exists)."""\n'
             "    import tracemalloc\n"
             "    tracemalloc.start()\n"
             "    fn(*args)\n"
             "    peak = tracemalloc.get_traced_memory()[1]\n"
             "    tracemalloc.stop()\n"
             "    return peak\n"
             "\n"
             "def make_big(n, dup):\n"
             "    nums = [((i * 7919) % n) + 1 for i in range(n)] + [dup]   # 1..n in a scrambled order, then one repeat\n"
             "    return nums\n"
             "BIG = make_big(200000, 123457)\n"
             "def unchanged():\n"
             "    nums = [3, 1, 3, 4, 2]\n"
             "    copy = list(nums)\n"
             "    find_duplicate(nums)\n"
             "    return nums == copy",
       hints=["Follow i -> nums[i] from index 0. Because two indices point at the repeated value, the path "
              "must enter a cycle, and the repeated value is where the cycle starts.",
              "That is exactly the cycle-start problem: use Floyd's fast and slow pointers on indices "
              "instead of nodes.",
              "Index 0 never appears as a value, so it is never part of the cycle and makes a safe starting "
              "point."],
       explanation="Each index i has one outgoing link, to nums[i]. Values are 1..n, so following links "
                   "from 0 stays in the list and must eventually repeat a node. The repeated value v is "
                   "pointed at by two different indices, so v is the node where the path first loops back: "
                   "the start of the cycle. Floyd's algorithm finds it with two integers of state and O(n) "
                   "time, without changing nums. Sorting or a set also finds it, but sorting changes the "
                   "list (or copies it) and a set uses O(n) memory.",
       wrong=[("uses a set of seen values",
               "def find_duplicate(nums):\n"
               "    seen = set()\n"
               "    for x in nums:\n"
               "        if x in seen:\n"
               "            return x\n"
               "        seen.add(x)"),
              ("sorts the list in place",
               "def find_duplicate(nums):\n"
               "    nums.sort()\n"
               "    for a, b in zip(nums, nums[1:]):\n"
               "        if a == b:\n"
               "            return a"),
              ("returns the meeting point of phase 1",
               "def find_duplicate(nums):\n"
               "    slow = fast = 0\n"
               "    while True:\n"
               "        slow = nums[slow]\n"
               "        fast = nums[nums[fast]]\n"
               "        if slow == fast:\n"
               "            return slow"),
              ("starts from index 1 instead of 0",
               "def find_duplicate(nums):\n"
               "    slow = fast = 1\n"
               "    while True:\n"
               "        slow = nums[slow]\n"
               "        fast = nums[nums[fast]]\n"
               "        if slow == fast:\n"
               "            break\n"
               "    slow = 1\n"
               "    while slow != fast:\n"
               "        slow = nums[slow]\n"
               "        fast = nums[fast]\n"
               "    return slow")]),
    # ---- Reversing and Merging Lists ----
    ch("dsa.lm.reverse_between", "linear_structures.linked_lists.list_manipulation", "Reverse part of a list", "intermediate",
       "Reverse the nodes of a singly linked list from position `left` to position `right` (counting from 1), "
       "and return the head of the list. `1 <= left <= right <= length`.\n\n"
       "For `1 -> 2 -> 3 -> 4 -> 5` with `left = 2` and `right = 4` the result is `1 -> 4 -> 3 -> 2 -> 5`.\n\n"
       "Rewire the existing nodes: do not create new nodes for the list or swap their values. Tests check "
       "that each node object ends up in the right place, count how often `next` is read (at most 3 reads per "
       "node on a 2000-node list) and measure memory on a 100,000-node list (under 20,000 bytes).",
       "def reverse_between(head, left, right):\n"
       "    pass",
       "def reverse_between(head, left, right):\n"
       "    dummy = ListNode(0, head)          # a node before the head, so left = 1 needs no special case\n"
       "    before = dummy\n"
       "    for _ in range(left - 1):          # stop on the node just before position left\n"
       "        before = before.next\n"
       "    start = before.next                # will be the last node of the reversed section\n"
       "    prev, cur = None, start\n"
       "    for _ in range(right - left + 1):  # turn round right - left + 1 arrows\n"
       "        nxt = cur.next\n"
       "        cur.next = prev\n"
       "        prev, cur = cur, nxt\n"
       "    before.next = prev                 # front part -> new first node of the section\n"
       "    start.next = cur                   # new last node of the section -> the rest\n"
       "    return dummy.next",
       tests=[("vals(reverse_between(build([1, 2, 3, 4, 5]), 2, 4))", [1, 4, 3, 2, 5]),
              ("vals(reverse_between(build([1, 2, 3, 4, 5]), 1, 5))", [5, 4, 3, 2, 1]),
              ("vals(reverse_between(build([1, 2, 3, 4, 5]), 1, 2))", [2, 1, 3, 4, 5]),
              ("vals(reverse_between(build([1, 2, 3, 4, 5]), 4, 5))", [1, 2, 3, 5, 4]),
              ("vals(reverse_between(build([1, 2, 3, 4, 5]), 3, 3))", [1, 2, 3, 4, 5]),
              ("vals(reverse_between(build([9]), 1, 1))", [9]),
              ("all_small()", True),
              ("same_nodes()", [0, 4, 3, 2, 1, 5]),
              ("few_reads(2000)", True),
              ("extra_bytes(reverse_between, BIG, 2, 99999) < 20000", True),
              ("check_big()", (100000, [0, 99998, 99997, 99996], [2, 1, 99999]))],
       setup="class ListNode:\n"
             "    \"\"\"A list node that counts how many times `next` is read (ListNode.reads).\"\"\"\n"
             "    __slots__ = (\"val\", \"_next\")\n"
             "    reads = 0\n"
             "    def __init__(self, val=0, next=None):\n"
             "        self.val = val\n"
             "        self._next = next\n"
             "    @property\n"
             "    def next(self):\n"
             "        ListNode.reads += 1\n"
             "        return self._next\n"
             "    @next.setter\n"
             "    def next(self, node):\n"
             "        self._next = node\n"
             "def build(values):\n"
             "    head = None\n"
             "    for v in reversed(list(values)):\n"
             "        head = ListNode(v, head)\n"
             "    return head\n"
             "def nodes_of(head, limit=10 ** 7):\n"
             "    \"\"\"The nodes from head, without counting reads; stops after `limit` nodes in case of a cycle.\"\"\"\n"
             "    out = []\n"
             "    while head is not None and len(out) <= limit:\n"
             "        out.append(head)\n"
             "        head = head._next\n"
             "    return out\n"
             "def vals(head, limit=10 ** 7):\n"
             "    return [n.val for n in nodes_of(head, limit)]\n"
             "def extra_bytes(fn, *args):\n"
             "    \"\"\"Peak memory, in bytes, that fn(*args) allocates while it runs (the input already exists).\"\"\"\n"
             "    import tracemalloc\n"
             "    tracemalloc.start()\n"
             "    fn(*args)\n"
             "    peak = tracemalloc.get_traced_memory()[1]\n"
             "    tracemalloc.stop()\n"
             "    return peak\n"
             "\n"
             "BIG = build(range(100000))\n"
             "def all_small():\n"
             "    for n in range(1, 9):\n"
             "        for l in range(1, n + 1):\n"
             "            for r in range(l, n + 1):\n"
             "                want = list(range(l - 1)) + list(range(r - 1, l - 2, -1)) + list(range(r, n))\n"
             "                if vals(reverse_between(build(range(n)), l, r), 20) != want:\n"
             "                    return (n, l, r)\n"
             "    return True\n"
             "def same_nodes():\n"
             "    nodes = nodes_of(build(range(6)))\n"
             "    got = nodes_of(reverse_between(nodes[0], 2, 5), 10)\n"
             "    return [nodes.index(g) if g in nodes else \"new node\" for g in got]\n"
             "def few_reads(n):\n"
             "    head = build(range(n))\n"
             "    ListNode.reads = 0\n"
             "    reverse_between(head, 3, n - 2)\n"
             "    return ListNode.reads <= 3 * n\n"
             "def check_big():\n"
             "    got = vals(BIG, 100001)\n"
             "    return len(got), got[:4], got[-3:]",
       hints=["Put a dummy node in front of the head. Then the node before position `left` always exists, "
              "even when `left` is 1.",
              "Walk to the node before position `left`, then reverse `right - left + 1` nodes with the usual "
              "three-pointer loop (save `next`, turn the arrow, step forward).",
              "After the loop, `prev` is the section's new first node and `cur` is the node after the "
              "section. Reconnect: `before.next = prev` and `start.next = cur`, where `start` was the first "
              "node you reversed."],
       explanation="The dummy node gives every position a predecessor, so reversing from position 1 uses the "
                   "same code. Walking to `before` costs left - 1 steps, reversing the section writes one "
                   "`next` per node, and two more writes reconnect the section to the nodes around it. That "
                   "is O(right) time and O(1) extra space, and every node object stays in the list. Copying "
                   "the values into a Python list and building new nodes also gives the right values, but it "
                   "uses O(n) memory and breaks every outside reference to the old nodes.",
       wrong=[("copies the values and builds new nodes",
               "def reverse_between(head, left, right):\n"
               "    values = []\n"
               "    while head is not None:\n"
               "        values.append(head.val)\n"
               "        head = head.next\n"
               "    values[left - 1:right] = values[left - 1:right][::-1]\n"
               "    new = None\n"
               "    for v in reversed(values):\n"
               "        new = ListNode(v, new)\n"
               "    return new"),
              ("swaps values instead of relinking nodes",
               "def reverse_between(head, left, right):\n"
               "    def node_at(i):\n"
               "        node = head\n"
               "        for _ in range(i - 1):\n"
               "            node = node.next\n"
               "        return node\n"
               "    while left < right:\n"
               "        a, b = node_at(left), node_at(right)\n"
               "        a.val, b.val = b.val, a.val\n"
               "        left, right = left + 1, right - 1\n"
               "    return head"),
              ("no dummy node, so left = 1 loses the new head",
               "def reverse_between(head, left, right):\n"
               "    before = None\n"
               "    cur = head\n"
               "    for _ in range(left - 1):\n"
               "        before, cur = cur, cur.next\n"
               "    start, prev = cur, None\n"
               "    for _ in range(right - left + 1):\n"
               "        nxt = cur.next\n"
               "        cur.next = prev\n"
               "        prev, cur = cur, nxt\n"
               "    if before is not None:\n"
               "        before.next = prev\n"
               "    start.next = cur\n"
               "    return head"),
              ("forgets to reconnect the end of the section",
               "def reverse_between(head, left, right):\n"
               "    dummy = ListNode(0, head)\n"
               "    before = dummy\n"
               "    for _ in range(left - 1):\n"
               "        before = before.next\n"
               "    prev, cur = None, before.next\n"
               "    for _ in range(right - left + 1):\n"
               "        nxt = cur.next\n"
               "        cur.next = prev\n"
               "        prev, cur = cur, nxt\n"
               "    before.next = prev\n"
               "    return dummy.next"),
              ("reverses one node too few",
               "def reverse_between(head, left, right):\n"
               "    dummy = ListNode(0, head)\n"
               "    before = dummy\n"
               "    for _ in range(left - 1):\n"
               "        before = before.next\n"
               "    start = before.next\n"
               "    prev, cur = None, start\n"
               "    for _ in range(right - left):\n"
               "        nxt = cur.next\n"
               "        cur.next = prev\n"
               "        prev, cur = cur, nxt\n"
               "    before.next = prev\n"
               "    start.next = cur\n"
               "    return dummy.next")]),
    ch("dsa.lm.merge_k", "linear_structures.linked_lists.list_manipulation", "Merge k sorted lists", "intermediate",
       "`lists` is a Python list of `k` heads of sorted singly linked lists (some may be `None`). Merge them "
       "into one sorted list by relinking the existing nodes, and return its head (or `None` if there are no "
       "nodes).\n\n"
       "For `[1 -> 4 -> 5, 1 -> 3 -> 4, 2 -> 6]` the result is `1 -> 1 -> 2 -> 3 -> 4 -> 4 -> 5 -> 6`.\n\n"
       "Aim for O(N log k) time for N nodes in all. One test merges 1000 lists of 10 values and allows 4 x N "
       "x 10 value comparisons, so merging the lists one after another (about N x k / 2 comparisons) is too "
       "slow. Another merges 8 lists of 25,000 values and allows under 50,000 bytes of extra memory, so do "
       "not copy all the nodes into a Python list. Values repeat, and nodes cannot be compared with `<`.",
       "def merge_k(lists):\n"
       "    pass",
       "import heapq\n"
       "\n"
       "def merge_k(lists):\n"
       "    # (value, list number, node): the list number breaks ties, so two nodes are never compared\n"
       "    heap = [(head.val, i, head) for i, head in enumerate(lists) if head is not None]\n"
       "    heapq.heapify(heap)\n"
       "    dummy = tail = ListNode()\n"
       "    while heap:\n"
       "        _, i, node = heapq.heappop(heap)\n"
       "        tail.next = node               # attach the smallest front node\n"
       "        tail = node\n"
       "        if node.next is not None:      # its successor is now the front of list i\n"
       "            heapq.heappush(heap, (node.next.val, i, node.next))\n"
       "    tail.next = None\n"
       "    return dummy.next",
       tests=[("vals(merge_k([build([1, 4, 5]), build([1, 3, 4]), build([2, 6])]))", [1, 1, 2, 3, 4, 4, 5, 6]),
              ("vals(merge_k([]))", []),
              ("vals(merge_k([None, None]))", []),
              ("vals(merge_k([None, build([3]), None]))", [3]),
              ("vals(merge_k([build([5, 5, 5]), build([5, 5]), build([1, 5, 9])]))", [1, 5, 5, 5, 5, 5, 5, 9]),
              ("vals(merge_k([build([2])] * 1))", [2]),
              ("same_nodes()", True),
              ("few_compares(200, 10)", True),
              ("few_compares(1000, 10)", True),
              ("small_memory()", True)],
       setup="class ListNode:\n"
             "    \"\"\"A list node that counts how many times `next` is read (ListNode.reads).\"\"\"\n"
             "    __slots__ = (\"val\", \"_next\")\n"
             "    reads = 0\n"
             "    def __init__(self, val=0, next=None):\n"
             "        self.val = val\n"
             "        self._next = next\n"
             "    @property\n"
             "    def next(self):\n"
             "        ListNode.reads += 1\n"
             "        return self._next\n"
             "    @next.setter\n"
             "    def next(self, node):\n"
             "        self._next = node\n"
             "def build(values):\n"
             "    head = None\n"
             "    for v in reversed(list(values)):\n"
             "        head = ListNode(v, head)\n"
             "    return head\n"
             "def nodes_of(head, limit=10 ** 7):\n"
             "    \"\"\"The nodes from head, without counting reads; stops after `limit` nodes in case of a cycle.\"\"\"\n"
             "    out = []\n"
             "    while head is not None and len(out) <= limit:\n"
             "        out.append(head)\n"
             "        head = head._next\n"
             "    return out\n"
             "def vals(head, limit=10 ** 7):\n"
             "    return [n.val for n in nodes_of(head, limit)]\n"
             "def extra_bytes(fn, *args):\n"
             "    \"\"\"Peak memory, in bytes, that fn(*args) allocates while it runs (the input already exists).\"\"\"\n"
             "    import tracemalloc\n"
             "    tracemalloc.start()\n"
             "    fn(*args)\n"
             "    peak = tracemalloc.get_traced_memory()[1]\n"
             "    tracemalloc.stop()\n"
             "    return peak\n"
             "class Num(int):\n"
             "    \"\"\"An int that counts order comparisons (Num.compares).\"\"\"\n"
             "    compares = 0\n"
             "    def __lt__(self, other):\n"
             "        Num.compares += 1\n"
             "        return int.__lt__(self, other)\n"
             "    def __le__(self, other):\n"
             "        Num.compares += 1\n"
             "        return int.__le__(self, other)\n"
             "    def __gt__(self, other):\n"
             "        Num.compares += 1\n"
             "        return int.__gt__(self, other)\n"
             "    def __ge__(self, other):\n"
             "        Num.compares += 1\n"
             "        return int.__ge__(self, other)\n"
             "    __hash__ = int.__hash__\n"
             "def lcg_lists(k, length, seed):\n"
             "    \"\"\"k sorted lists of Num from a fixed linear congruential generator, with many repeated values.\"\"\"\n"
             "    x, heads = seed, []\n"
             "    for _ in range(k):\n"
             "        vs = []\n"
             "        for _ in range(length):\n"
             "            x = (1103515245 * x + 12345) % 2 ** 31\n"
             "            vs.append(x % 1000)\n"
             "        heads.append(build([Num(v) for v in sorted(vs)]))\n"
             "    return heads\n"
             "\n"
             "def same_nodes():\n"
             "    heads = lcg_lists(5, 6, 7)\n"
             "    before = {id(n) for h in heads for n in nodes_of(h)}\n"
             "    got = nodes_of(merge_k(heads), 40)\n"
             "    return len(got) == 30 and {id(n) for n in got} == before and vals(got[0]) == sorted(vals(got[0]))\n"
             "def few_compares(k, length):\n"
             "    heads = lcg_lists(k, length, 42)\n"
             "    n = k * length\n"
             "    Num.compares = 0\n"
             "    got = vals(merge_k(heads), n + 1)\n"
             "    return len(got) == n and got == sorted(got) and Num.compares <= 4 * n * (k - 1).bit_length()\n"
             "def small_memory():\n"
             "    heads = lcg_lists(8, 25000, 99)\n"
             "    peak = extra_bytes(merge_k, heads)\n"
             "    return peak < 50000",
       hints=["Only the front node of each list can be the next smallest. Keep those k front nodes in a "
              "min-heap.",
              "Pop the smallest, attach it to the result, and push its successor (if any) from the same list.",
              "Push tuples `(value, list number, node)`. When two values are equal, Python compares the next "
              "item, and the list number is always different, so it never has to compare two nodes. Merging "
              "the lists in pairs, round after round, is another O(N log k) answer."],
       explanation="The heap holds at most k front nodes, so each push and pop costs O(log k) comparisons, "
                   "and each of the N nodes is pushed and popped once: O(N log k) time and O(k) extra memory. "
                   "Merging in pairs (lists 1 and 2, 3 and 4, ..., then the results in pairs) also takes O(N "
                   "log k), because each of the log k rounds compares at most N times. Merging the lists one "
                   "after another compares the growing result again and again, about N x k / 2 comparisons in "
                   "all, and scanning all k fronts for the minimum costs k comparisons per node.",
       wrong=[("merges the lists one after another",
               "def merge_k(lists):\n"
               "    def merge(a, b):\n"
               "        dummy = tail = ListNode()\n"
               "        while a is not None and b is not None:\n"
               "            if a.val <= b.val:\n"
               "                tail.next, a = a, a.next\n"
               "            else:\n"
               "                tail.next, b = b, b.next\n"
               "            tail = tail.next\n"
               "        tail.next = a if a is not None else b\n"
               "        return dummy.next\n"
               "    out = None\n"
               "    for head in lists:\n"
               "        out = merge(out, head)\n"
               "    return out"),
              ("scans all k fronts for the minimum at every step",
               "def merge_k(lists):\n"
               "    fronts = list(lists)\n"
               "    dummy = tail = ListNode()\n"
               "    while True:\n"
               "        best = None\n"
               "        for i, node in enumerate(fronts):\n"
               "            if node is not None and (best is None or node.val < fronts[best].val):\n"
               "                best = i\n"
               "        if best is None:\n"
               "            break\n"
               "        tail.next = fronts[best]\n"
               "        tail = tail.next\n"
               "        fronts[best] = fronts[best].next\n"
               "    tail.next = None\n"
               "    return dummy.next"),
              ("copies every node into a Python list and sorts it",
               "def merge_k(lists):\n"
               "    nodes = []\n"
               "    for head in lists:\n"
               "        while head is not None:\n"
               "            nodes.append(head)\n"
               "            head = head.next\n"
               "    nodes.sort(key=lambda node: node.val)\n"
               "    for a, b in zip(nodes, nodes[1:]):\n"
               "        a.next = b\n"
               "    if nodes:\n"
               "        nodes[-1].next = None\n"
               "    return nodes[0] if nodes else None"),
              ("puts nodes in the heap without a tie-breaker",
               "import heapq\n"
               "\n"
               "def merge_k(lists):\n"
               "    heap = [(head.val, head) for head in lists if head is not None]\n"
               "    heapq.heapify(heap)\n"
               "    dummy = tail = ListNode()\n"
               "    while heap:\n"
               "        _, node = heapq.heappop(heap)\n"
               "        tail.next = node\n"
               "        tail = node\n"
               "        if node.next is not None:\n"
               "            heapq.heappush(heap, (node.next.val, node.next))\n"
               "    tail.next = None\n"
               "    return dummy.next"),
              ("merges in pairs with a recursive merge",
               "def merge_k(lists):\n"
               "    def merge(a, b):\n"
               "        if a is None:\n"
               "            return b\n"
               "        if b is None:\n"
               "            return a\n"
               "        if a.val <= b.val:\n"
               "            a.next = merge(a.next, b)\n"
               "            return a\n"
               "        b.next = merge(a, b.next)\n"
               "        return b\n"
               "    lists = list(lists)\n"
               "    if not lists:\n"
               "        return None\n"
               "    while len(lists) > 1:\n"
               "        lists = [merge(lists[i], lists[i + 1]) if i + 1 < len(lists) else lists[i]\n"
               "                 for i in range(0, len(lists), 2)]\n"
               "    return lists[0]")]),
    ch("dsa.lm.reorder", "linear_structures.linked_lists.list_manipulation", "Reorder a list", "intermediate",
       "Rearrange a singly linked list `L0 -> L1 -> ... -> Ln` into `L0 -> Ln -> L1 -> Ln-1 -> L2 -> ...` by "
       "relinking its nodes, and return the head (`None` for an empty list).\n\n"
       "For `1 -> 2 -> 3 -> 4 -> 5` the result is `1 -> 5 -> 2 -> 4 -> 3`, and for `1 -> 2 -> 3 -> 4` it is "
       "`1 -> 4 -> 2 -> 3`.\n\n"
       "Use O(n) time and O(1) extra space: tests count how often `next` is read on a 2000-node list (at most "
       "5 reads per node) and measure memory on a 100,000-node list (under 20,000 bytes), so do not keep the "
       "nodes in a Python list or a deque. Make sure the last node's `next` is `None`.",
       "def reorder(head):\n"
       "    pass",
       "def reorder(head):\n"
       "    if head is None or head.next is None:\n"
       "        return head\n"
       "    slow = fast = head                 # 1. find the first middle\n"
       "    while fast.next is not None and fast.next.next is not None:\n"
       "        slow = slow.next\n"
       "        fast = fast.next.next\n"
       "    second = slow.next                 # 2. cut the list after it\n"
       "    slow.next = None\n"
       "    prev = None                        # 3. reverse the second half\n"
       "    while second is not None:\n"
       "        nxt = second.next\n"
       "        second.next = prev\n"
       "        prev, second = second, nxt\n"
       "    first, second = head, prev         # 4. weave: one node from each half in turn\n"
       "    while second is not None:\n"
       "        nxt1, nxt2 = first.next, second.next\n"
       "        first.next = second\n"
       "        second.next = nxt1\n"
       "        first, second = nxt1, nxt2\n"
       "    return head",
       tests=[("vals(reorder(build([1, 2, 3, 4, 5])), 20)", [1, 5, 2, 4, 3]),
              ("vals(reorder(build([1, 2, 3, 4])), 20)", [1, 4, 2, 3]),
              ("vals(reorder(build([1, 2])), 20)", [1, 2]),
              ("vals(reorder(build([7])), 20)", [7]),
              ("vals(reorder(None))", []),
              ("all_small()", True),
              ("same_nodes()", [0, 6, 1, 5, 2, 4, 3]),
              ("few_reads(2000)", True),
              ("extra_bytes(reorder, BIG) < 20000", True),
              ("check_big()", (100000, [0, 99999, 1, 99998, 2, 99997], [49998, 50001, 49999, 50000]))],
       setup="class ListNode:\n"
             "    \"\"\"A list node that counts how many times `next` is read (ListNode.reads).\"\"\"\n"
             "    __slots__ = (\"val\", \"_next\")\n"
             "    reads = 0\n"
             "    def __init__(self, val=0, next=None):\n"
             "        self.val = val\n"
             "        self._next = next\n"
             "    @property\n"
             "    def next(self):\n"
             "        ListNode.reads += 1\n"
             "        return self._next\n"
             "    @next.setter\n"
             "    def next(self, node):\n"
             "        self._next = node\n"
             "def build(values):\n"
             "    head = None\n"
             "    for v in reversed(list(values)):\n"
             "        head = ListNode(v, head)\n"
             "    return head\n"
             "def nodes_of(head, limit=10 ** 7):\n"
             "    \"\"\"The nodes from head, without counting reads; stops after `limit` nodes in case of a cycle.\"\"\"\n"
             "    out = []\n"
             "    while head is not None and len(out) <= limit:\n"
             "        out.append(head)\n"
             "        head = head._next\n"
             "    return out\n"
             "def vals(head, limit=10 ** 7):\n"
             "    return [n.val for n in nodes_of(head, limit)]\n"
             "def extra_bytes(fn, *args):\n"
             "    \"\"\"Peak memory, in bytes, that fn(*args) allocates while it runs (the input already exists).\"\"\"\n"
             "    import tracemalloc\n"
             "    tracemalloc.start()\n"
             "    fn(*args)\n"
             "    peak = tracemalloc.get_traced_memory()[1]\n"
             "    tracemalloc.stop()\n"
             "    return peak\n"
             "\n"
             "BIG = build(range(100000))\n"
             "def all_small():\n"
             "    for n in range(12):\n"
             "        want = []\n"
             "        lo, hi = 0, n - 1\n"
             "        while lo <= hi:\n"
             "            want.append(lo)\n"
             "            if lo != hi:\n"
             "                want.append(hi)\n"
             "            lo, hi = lo + 1, hi - 1\n"
             "        if vals(reorder(build(range(n))), 30) != want:\n"
             "            return n\n"
             "    return True\n"
             "def same_nodes():\n"
             "    nodes = nodes_of(build(range(7)))\n"
             "    got = nodes_of(reorder(nodes[0]), 10)\n"
             "    return [nodes.index(g) if g in nodes else \"new node\" for g in got]\n"
             "def few_reads(n):\n"
             "    head = build(range(n))\n"
             "    ListNode.reads = 0\n"
             "    reorder(head)\n"
             "    return ListNode.reads <= 5 * n\n"
             "def check_big():\n"
             "    got = vals(BIG, 100001)\n"
             "    return len(got), got[:6], got[-4:]",
       hints=["Three steps you have seen before: find the middle, reverse the second half, merge the two "
              "halves by taking one node from each in turn.",
              "Cut the list after the middle (`slow.next = None`) before you reverse, or the first half still "
              "points into the second and the weave makes a cycle.",
              "In the weave, save both `first.next` and `second.next` before you change anything."],
       explanation="With fast and slow pointers the middle costs about n/2 rounds. Reversing the second half "
                   "and weaving each visit about n/2 nodes, so the whole job is O(n) time with a handful of "
                   "references: O(1) extra space. Finding the last node again for every step is O(n^2), and "
                   "keeping the nodes in a Python list or deque is simple but uses O(n) memory.",
       wrong=[("keeps the nodes in a Python list",
               "def reorder(head):\n"
               "    nodes = []\n"
               "    while head is not None:\n"
               "        nodes.append(head)\n"
               "        head = head.next\n"
               "    i, j = 0, len(nodes) - 1\n"
               "    while i < j:\n"
               "        nodes[i].next = nodes[j]\n"
               "        i += 1\n"
               "        if i == j:\n"
               "            break\n"
               "        nodes[j].next = nodes[i]\n"
               "        j -= 1\n"
               "    if nodes:\n"
               "        nodes[i].next = None\n"
               "        return nodes[0]\n"
               "    return None"),
              ("walks to the last node again for every step",
               "def reorder(head):\n"
               "    cur = head\n"
               "    while cur is not None and cur.next is not None and cur.next.next is not None:\n"
               "        before_last = cur\n"
               "        while before_last.next.next is not None:\n"
               "            before_last = before_last.next\n"
               "        last = before_last.next\n"
               "        before_last.next = None\n"
               "        last.next = cur.next\n"
               "        cur.next = last\n"
               "        cur = last.next\n"
               "    return head"),
              ("does not cut the list before weaving",
               "def reorder(head):\n"
               "    if head is None or head.next is None:\n"
               "        return head\n"
               "    slow = fast = head\n"
               "    while fast.next is not None and fast.next.next is not None:\n"
               "        slow = slow.next\n"
               "        fast = fast.next.next\n"
               "    second, prev = slow.next, None\n"
               "    while second is not None:\n"
               "        nxt = second.next\n"
               "        second.next = prev\n"
               "        prev, second = second, nxt\n"
               "    first, second = head, prev\n"
               "    while second is not None:\n"
               "        nxt1, nxt2 = first.next, second.next\n"
               "        first.next = second\n"
               "        second.next = nxt1\n"
               "        first, second = nxt1, nxt2\n"
               "    return head"),
              ("starts the weave with the second half",
               "def reorder(head):\n"
               "    if head is None or head.next is None:\n"
               "        return head\n"
               "    slow = fast = head\n"
               "    while fast.next is not None and fast.next.next is not None:\n"
               "        slow = slow.next\n"
               "        fast = fast.next.next\n"
               "    second = slow.next\n"
               "    slow.next = None\n"
               "    prev = None\n"
               "    while second is not None:\n"
               "        nxt = second.next\n"
               "        second.next = prev\n"
               "        prev, second = second, nxt\n"
               "    first, second = prev, head\n"
               "    new_head = first\n"
               "    while second is not None:\n"
               "        nxt1, nxt2 = first.next, second.next\n"
               "        first.next = second\n"
               "        second.next = nxt1\n"
               "        first, second = nxt1, nxt2\n"
               "        if first is None:\n"
               "            break\n"
               "    return new_head")]),
    # ---- Stacks ----
    ch("dsa.stk.decode_string", "linear_structures.stacks_queues.stacks", "Decode a nested string", "intermediate",
       "A string is encoded with the rule `k[text]`, meaning `text` repeated `k` times. Encodings can be "
       "nested, `k` is a positive whole number that can have several digits, and letters outside brackets "
       "stand for themselves. Write `decode_string(s)` that returns the decoded string.\n\n"
       "`decode_string(\"3[a2[c]]\")` is `\"accaccacc\"` and `decode_string(\"2[ab]c\")` is `\"ababc\"`.\n\n"
       "The input is always well formed. One test nests 3000 levels deep, so a recursive parser will reach "
       "Python's recursion limit; use an explicit stack.",
       "def decode_string(s):\n"
       "    pass",
       "def decode_string(s):\n"
       "    stack = []                     # (text before this \"[\", repeat count) for each open bracket\n"
       "    cur, num = [], 0               # the text being built at this level, and the count being read\n"
       "    for ch in s:\n"
       "        if ch.isdigit():\n"
       "            num = num * 10 + int(ch)          # counts can have several digits\n"
       "        elif ch == \"[\":\n"
       "            stack.append((\"\".join(cur), num))\n"
       "            cur, num = [], 0\n"
       "        elif ch == \"]\":\n"
       "            before, k = stack.pop()\n"
       "            cur = [before + \"\".join(cur) * k]\n"
       "        else:\n"
       "            cur.append(ch)\n"
       "    return \"\".join(cur)",
       tests=[("decode_string(\"3[a2[c]]\")", 'accaccacc'),
              ("decode_string(\"2[ab]c\")", 'ababc'),
              ("decode_string(\"2[abc]3[cd]ef\")", 'abcabccdcdcdef'),
              ("decode_string(\"abc\")", 'abc'),
              ("decode_string(\"\")", ''),
              ("decode_string(\"10[a]\")", 'aaaaaaaaaa'),
              ("decode_string(\"x2[y3[z]]w\")", 'xyzzzyzzzw'),
              ("decode_string(\"1[\" * 3000 + \"q\" + \"]\" * 3000)", 'q'),
              ("len(decode_string(\"100[ab12[c]]\"))", 1400),
              ("decode_string(\"2[3[a]b]\") == \"aaabaaab\"", True)],
       hints=["When you meet `[`, you start a new level. Push what you have built so far at this level, "
              "together with the count you just read, and start an empty level.",
              "When you meet `]`, pop the saved text and count. The new text is the saved text followed by "
              "the current level repeated count times.",
              "Read a count digit by digit: `num = num * 10 + int(ch)`. Reset it to 0 after you push it."],
       explanation="Each `[` opens a level that must be finished before the level around it, which is exactly "
                   "last in, first out. The stack holds, for every open bracket, the text built before it and "
                   "its repeat count. On `]` the innermost level is finished and joined onto the level around "
                   "it. Each character is handled once, and the work of building the output is proportional "
                   "to its length, so the time is O(length of input + length of output). A recursive parser "
                   "does the same with Python's call stack, which fails at about 1000 levels.",
       wrong=[("reads only the last digit of the count",
               "def decode_string(s):\n"
               "    stack, cur, num = [], \"\", 0\n"
               "    for ch in s:\n"
               "        if ch.isdigit():\n"
               "            num = int(ch)\n"
               "        elif ch == \"[\":\n"
               "            stack.append((cur, num))\n"
               "            cur, num = \"\", 0\n"
               "        elif ch == \"]\":\n"
               "            before, k = stack.pop()\n"
               "            cur = before + cur * k\n"
               "        else:\n"
               "            cur += ch\n"
               "    return cur"),
              ("forgets the text before the bracket when it closes",
               "def decode_string(s):\n"
               "    counts, cur, num = [], \"\", 0\n"
               "    for ch in s:\n"
               "        if ch.isdigit():\n"
               "            num = num * 10 + int(ch)\n"
               "        elif ch == \"[\":\n"
               "            counts.append(num)\n"
               "            num = 0\n"
               "        elif ch == \"]\":\n"
               "            cur = cur * counts.pop()\n"
               "        else:\n"
               "            cur += ch\n"
               "    return cur"),
              ("handles one level only, without a stack",
               "def decode_string(s):\n"
               "    out, i = \"\", 0\n"
               "    while i < len(s):\n"
               "        if s[i].isdigit():\n"
               "            j = i\n"
               "            while s[j].isdigit():\n"
               "                j += 1\n"
               "            end = s.index(\"]\", j)\n"
               "            out += s[j + 1:end] * int(s[i:j])\n"
               "            i = end + 1\n"
               "        else:\n"
               "            out += s[i]\n"
               "            i += 1\n"
               "    return out"),
              ("recursive parser, which fails 3000 levels deep",
               "def decode_string(s):\n"
               "    def parse(i):\n"
               "        out, num = \"\", 0\n"
               "        while i < len(s):\n"
               "            ch = s[i]\n"
               "            if ch.isdigit():\n"
               "                num = num * 10 + int(ch)\n"
               "            elif ch == \"[\":\n"
               "                inner, i = parse(i + 1)\n"
               "                out += inner * num\n"
               "                num = 0\n"
               "            elif ch == \"]\":\n"
               "                return out, i\n"
               "            else:\n"
               "                out += ch\n"
               "            i += 1\n"
               "        return out, i\n"
               "    return parse(0)[0]")]),
    ch("dsa.stk.min_stack", "linear_structures.stacks_queues.stacks", "A stack that knows its minimum", "beginner",
       "Write a class `MinStack` with four methods, each O(1):\n\n"
       "- `push(x)` puts `x` on top.\n- `pop()` removes the top item and returns it.\n- `top()` returns the top "
       "item without removing it.\n- `get_min()` returns the smallest item on the stack.\n\n"
       "`pop`, `top` and `get_min` are only called when the stack is not empty. Values can repeat. The tests "
       "count order comparisons (`<`, `<=`, `>`, `>=`) between your values and allow at most 2 per operation, "
       "so `get_min` cannot look through the whole stack.",
       "class MinStack:\n"
       "    def __init__(self):\n"
       "        pass\n"
       "\n"
       "    def push(self, x):\n"
       "        pass\n"
       "\n"
       "    def pop(self):\n"
       "        pass\n"
       "\n"
       "    def top(self):\n"
       "        pass\n"
       "\n"
       "    def get_min(self):\n"
       "        pass",
       "class MinStack:\n"
       "    def __init__(self):\n"
       "        self.items = []\n"
       "        self.mins = []                         # mins[-1] is the minimum of everything on the stack\n"
       "\n"
       "    def push(self, x):\n"
       "        self.items.append(x)\n"
       "        if not self.mins or x <= self.mins[-1]:   # <= keeps one copy per equal minimum\n"
       "            self.mins.append(x)\n"
       "\n"
       "    def pop(self):\n"
       "        x = self.items.pop()\n"
       "        if x == self.mins[-1]:\n"
       "            self.mins.pop()\n"
       "        return x\n"
       "\n"
       "    def top(self):\n"
       "        return self.items[-1]\n"
       "\n"
       "    def get_min(self):\n"
       "        return self.mins[-1]",
       tests=[("run([('push', 5), ('push', 3), ('min',), ('push', 7), ('min',), ('pop',), ('pop',), ('min',)])", [3, 3, 7, 3, 5]),
              ("run([('push', 2), ('push', 2), ('push', 1), ('pop',), ('min',), ('pop',), ('min',), ('top',)])", [1, 2, 2, 2, 2]),
              ("run([('push', -1), ('top',), ('min',), ('push', -5), ('top',), ('min',), ('pop',), ('min',)])", [-1, -1, -5, -5, -5, -1]),
              ("run([('push', 4), ('push', 4), ('push', 4), ('pop',), ('min',), ('pop',), ('min',)])", [4, 4, 4, 4]),
              ("matches_model(300)", True),
              ("few_compares(2000)", True),
              ("few_compares(20000)", True)],
       setup="class Num(int):\n"
             "    \"\"\"An int that counts order comparisons (<, <=, >, >=) in Num.compares.\"\"\"\n"
             "    compares = 0\n"
             "    def __lt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__lt__(self, o)\n"
             "    def __le__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__le__(self, o)\n"
             "    def __gt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__gt__(self, o)\n"
             "    def __ge__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__ge__(self, o)\n"
             "def run(ops):\n"
             "    s, out = MinStack(), []\n"
             "    for op in ops:\n"
             "        if op[0] == \"push\":\n"
             "            s.push(op[1])\n"
             "        elif op[0] == \"pop\":\n"
             "            out.append(s.pop())\n"
             "        elif op[0] == \"top\":\n"
             "            out.append(s.top())\n"
             "        else:\n"
             "            out.append(s.get_min())\n"
             "    return out\n"
             "def script(n):\n"
             "    \"\"\"A fixed mix of operations with many repeated values; nothing is read from an empty stack.\"\"\"\n"
             "    ops, size, x = [], 0, 7\n"
             "    for i in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        if size == 0 or x % 5 < 3:\n"
             "            ops.append((\"push\", (x >> 8) % 20))\n"
             "            size += 1\n"
             "        else:\n"
             "            ops.append((\"pop\",))\n"
             "            size -= 1\n"
             "        if size:\n"
             "            ops.append((\"min\",))\n"
             "            if i % 7 == 0:\n"
             "                ops.append((\"top\",))\n"
             "    return ops\n"
             "def model(ops):\n"
             "    st, out = [], []\n"
             "    for op in ops:\n"
             "        if op[0] == \"push\":\n"
             "            st.append(op[1])\n"
             "        elif op[0] == \"pop\":\n"
             "            out.append(st.pop())\n"
             "        elif op[0] == \"top\":\n"
             "            out.append(st[-1])\n"
             "        else:\n"
             "            out.append(min(st))\n"
             "    return out\n"
             "def matches_model(n):\n"
             "    ops = script(n)\n"
             "    return run(ops) == model(ops)\n"
             "def few_compares(n):\n"
             "    ops = [(o[0], Num(o[1])) if o[0] == \"push\" else o for o in script(n)]\n"
             "    Num.compares = 0\n"
             "    ok = run(ops) == model(script(n))\n"
             "    return ok and Num.compares <= 2 * len(ops)",
       hints=["Keep a second stack beside the main one. Its top is always the minimum of everything on the "
              "main stack.",
              "On push, add `x` to the second stack only if it is smaller than or equal to the current "
              "minimum. On pop, remove the top of the second stack if the value popped equals it.",
              "Why equal values too? Push 2, 2: if only the first 2 is recorded, popping the second 2 removes "
              "the only record and the minimum is lost."],
       explanation="The minimum of a stack only changes when a new smaller item arrives or when the current "
                   "minimum leaves. The second stack records each new minimum when it is pushed, and because "
                   "items leave in the reverse order, the minimum to go back to is always just below it on "
                   "the second stack. Each operation does at most one comparison and a constant number of "
                   "list operations, so all four are O(1), and the extra memory is at most n items. Storing a "
                   "pair (value, minimum so far) for every item is an equally good solution.",
       wrong=[("finds the minimum with min() each time",
               "class MinStack:\n"
               "    def __init__(self):\n"
               "        self.items = []\n"
               "\n"
               "    def push(self, x):\n"
               "        self.items.append(x)\n"
               "\n"
               "    def pop(self):\n"
               "        return self.items.pop()\n"
               "\n"
               "    def top(self):\n"
               "        return self.items[-1]\n"
               "\n"
               "    def get_min(self):\n"
               "        return min(self.items)"),
              ("records a new minimum only when it is strictly smaller",
               "class MinStack:\n"
               "    def __init__(self):\n"
               "        self.items, self.mins = [], []\n"
               "\n"
               "    def push(self, x):\n"
               "        self.items.append(x)\n"
               "        if not self.mins or x < self.mins[-1]:\n"
               "            self.mins.append(x)\n"
               "\n"
               "    def pop(self):\n"
               "        x = self.items.pop()\n"
               "        if x == self.mins[-1]:\n"
               "            self.mins.pop()\n"
               "        return x\n"
               "\n"
               "    def top(self):\n"
               "        return self.items[-1]\n"
               "\n"
               "    def get_min(self):\n"
               "        return self.mins[-1]"),
              ("keeps one minimum and cannot go back after a pop",
               "class MinStack:\n"
               "    def __init__(self):\n"
               "        self.items, self.low = [], None\n"
               "\n"
               "    def push(self, x):\n"
               "        self.items.append(x)\n"
               "        if self.low is None or x < self.low:\n"
               "            self.low = x\n"
               "\n"
               "    def pop(self):\n"
               "        return self.items.pop()\n"
               "\n"
               "    def top(self):\n"
               "        return self.items[-1]\n"
               "\n"
               "    def get_min(self):\n"
               "        return self.low")]),
    ch("dsa.stk.asteroids", "linear_structures.stacks_queues.stacks", "Asteroid collisions", "intermediate",
       "A row of asteroids is given as a list of non-zero integers. The absolute value is the size, and the "
       "sign is the direction: positive moves right, negative moves left. All move at the same speed. When "
       "two meet, the smaller one explodes; if they are the same size, both explode. Two asteroids moving the "
       "same way never meet, and neither do a left-mover followed by a right-mover.\n\n"
       "Write `asteroids(row)` that returns the asteroids left after all collisions, in order. `asteroids([5, "
       "10, -5])` is `[5, 10]` and `asteroids([10, 2, -5])` is `[10]`.\n\n"
       "A test counts the order comparisons (`<`, `<=`, `>`, `>=`) made on the sizes and allows at most 6 per "
       "asteroid, so the row must be handled in one pass.",
       "def asteroids(row):\n"
       "    pass",
       "def asteroids(row):\n"
       "    stack = []                                 # survivors so far, left to right\n"
       "    for a in row:\n"
       "        alive = True\n"
       "        while alive and a < 0 and stack and stack[-1] > 0:   # a meets the right-mover on top\n"
       "            if stack[-1] < -a:\n"
       "                stack.pop()                    # the top explodes; a keeps going\n"
       "            elif stack[-1] == -a:\n"
       "                stack.pop()                    # both explode\n"
       "                alive = False\n"
       "            else:\n"
       "                alive = False                  # a explodes\n"
       "        if alive:\n"
       "            stack.append(a)\n"
       "    return stack",
       tests=[("asteroids([5, 10, -5])", [5, 10]),
              ("asteroids([8, -8])", []),
              ("asteroids([10, 2, -5])", [10]),
              ("asteroids([-2, -1, 1, 2])", [-2, -1, 1, 2]),
              ("asteroids([1, -2, -2, -2])", [-2, -2, -2]),
              ("asteroids([3, 5, -6, 2, -1, 4])", [-6, 2, 4]),
              ("asteroids([])", []),
              ("matches_model(9)", True),
              ("few_compares(2000)", True),
              ("big(200000)", (392, [-6, -6, -6], [5, 6, 1], -1571))],
       setup="class Num(int):\n"
             "    \"\"\"An int that counts order comparisons (<, <=, >, >=) in Num.compares.\"\"\"\n"
             "    compares = 0\n"
             "    def __lt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__lt__(self, o)\n"
             "    def __le__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__le__(self, o)\n"
             "    def __gt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__gt__(self, o)\n"
             "    def __ge__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__ge__(self, o)\n"
             "def slow(row):\n"
             "    \"\"\"Simple simulation: resolve one adjacent collision at a time until none is left.\"\"\"\n"
             "    row = list(row)\n"
             "    changed = True\n"
             "    while changed:\n"
             "        changed = False\n"
             "        for i in range(len(row) - 1):\n"
             "            a, b = row[i], row[i + 1]\n"
             "            if a > 0 > b:\n"
             "                if a > -b:\n"
             "                    del row[i + 1]\n"
             "                elif a < -b:\n"
             "                    del row[i]\n"
             "                else:\n"
             "                    del row[i:i + 2]\n"
             "                changed = True\n"
             "                break\n"
             "    return row\n"
             "def rows(seed, n):\n"
             "    x, out = seed, []\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        size = (x >> 10) % 6 + 1\n"
             "        out.append(size if (x >> 20) % 2 else -size)\n"
             "    return out\n"
             "def matches_model(n):\n"
             "    for seed in range(200):\n"
             "        r = rows(seed, n)\n"
             "        if asteroids(list(r)) != slow(r):\n"
             "            return r\n"
             "    return True\n"
             "def few_compares(n):\n"
             "    rest = rows(3, n // 2 - 1)\n"
             "    want = [-(n // 2 + 1)] + slow(rest)        # the big left-mover destroys every 1 before it\n"
             "    row = [Num(x) for x in [1] * (n // 2) + [-(n // 2 + 1)] + rest]\n"
             "    Num.compares = 0\n"
             "    got = asteroids(row)\n"
             "    return got == want and Num.compares <= 6 * n\n"
             "def big(n):\n"
             "    got = asteroids(rows(11, n))\n"
             "    return len(got), got[:3], got[-3:], sum(got)",
       hints=["Keep the survivors on a stack, left to right. A new right-mover can never hit anything already "
              "there, so just push it.",
              "A new left-mover can only hit the right-movers on top of the stack. Keep comparing it with the "
              "top while the top moves right: pop smaller ones, stop if it explodes.",
              "Equal sizes: pop the top and drop the new one too. Push the new one only if it survived."],
       explanation="Only a right-mover followed by a left-mover can collide, and a left-mover always meets "
                   "the nearest surviving right-mover first, which is the top of the stack. So a left-mover "
                   "pops the smaller right-movers one by one until it explodes, both explode, or nothing to "
                   "its left moves right. Every asteroid is pushed at most once and popped at most once, so "
                   "the whole row takes O(n) time, and each step does a constant number of comparisons. "
                   "Simulating the collisions pass by pass gives the same answer but can need n passes over "
                   "the row, O(n^2).",
       wrong=[("simulates the collisions pass by pass",
               "def asteroids(row):\n"
               "    row = list(row)\n"
               "    changed = True\n"
               "    while changed:\n"
               "        changed = False\n"
               "        out = []\n"
               "        for a in row:\n"
               "            if out and out[-1] > 0 > a:\n"
               "                if out[-1] < -a:\n"
               "                    out[-1] = a\n"
               "                elif out[-1] == -a:\n"
               "                    out.pop()\n"
               "                changed = True\n"
               "            else:\n"
               "                out.append(a)\n"
               "        row = out\n"
               "    return row"),
              ("compares with the top only once (if instead of while)",
               "def asteroids(row):\n"
               "    stack = []\n"
               "    for a in row:\n"
               "        if a < 0 and stack and stack[-1] > 0:\n"
               "            if stack[-1] < -a:\n"
               "                stack.pop()\n"
               "                stack.append(a)\n"
               "            elif stack[-1] == -a:\n"
               "                stack.pop()\n"
               "        else:\n"
               "            stack.append(a)\n"
               "    return stack"),
              ("lets equal sizes pass instead of both exploding",
               "def asteroids(row):\n"
               "    stack = []\n"
               "    for a in row:\n"
               "        alive = True\n"
               "        while alive and a < 0 and stack and stack[-1] > 0:\n"
               "            if stack[-1] <= -a:\n"
               "                stack.pop()\n"
               "            else:\n"
               "                alive = False\n"
               "        if alive:\n"
               "            stack.append(a)\n"
               "    return stack"),
              ("treats a left-mover followed by a right-mover as a collision",
               "def asteroids(row):\n"
               "    stack = []\n"
               "    for a in row:\n"
               "        alive = True\n"
               "        while alive and stack and (stack[-1] > 0) != (a > 0):\n"
               "            if abs(stack[-1]) < abs(a):\n"
               "                stack.pop()\n"
               "            elif abs(stack[-1]) == abs(a):\n"
               "                stack.pop()\n"
               "                alive = False\n"
               "            else:\n"
               "                alive = False\n"
               "        if alive:\n"
               "            stack.append(a)\n"
               "    return stack")]),
    # ---- Queues and Deques ----
    ch("dsa.que.two_stack_queue", "linear_structures.stacks_queues.queues", "A queue from two stacks", "beginner",
       "Write a class `MyQueue` with `push(x)` (add at the back), `pop()` (remove and return the front), "
       "`peek()` (return the front) and `empty()`. Store the items only in two objects of the class `Stack`, "
       "which the tests provide. A `Stack` has `push(x)`, `pop()`, `peek()` and `empty()`, and nothing "
       "else.\n\n"
       "`pop` and `peek` are only called when the queue is not empty. The tests count every `Stack.push` and "
       "`Stack.pop` and allow at most 4 per item, so the average cost of each operation must be O(1).",
       "class MyQueue:\n"
       "    def __init__(self):\n"
       "        pass\n"
       "\n"
       "    def push(self, x):\n"
       "        pass\n"
       "\n"
       "    def pop(self):\n"
       "        pass\n"
       "\n"
       "    def peek(self):\n"
       "        pass\n"
       "\n"
       "    def empty(self):\n"
       "        pass",
       "class MyQueue:\n"
       "    def __init__(self):\n"
       "        self.inbox = Stack()                   # new items, newest on top\n"
       "        self.outbox = Stack()                  # older items, oldest on top\n"
       "\n"
       "    def push(self, x):\n"
       "        self.inbox.push(x)\n"
       "\n"
       "    def _refill(self):\n"
       "        if self.outbox.empty():                # only when the outbox is empty, or the order breaks\n"
       "            while not self.inbox.empty():\n"
       "                self.outbox.push(self.inbox.pop())\n"
       "\n"
       "    def pop(self):\n"
       "        self._refill()\n"
       "        return self.outbox.pop()\n"
       "\n"
       "    def peek(self):\n"
       "        self._refill()\n"
       "        return self.outbox.peek()\n"
       "\n"
       "    def empty(self):\n"
       "        return self.inbox.empty() and self.outbox.empty()",
       tests=[("run([('push', 1), ('push', 2), ('peek',), ('pop',), ('empty',), ('pop',), ('empty',)])", [1, 1, False, 2, True]),
              ("run([('push', 1), ('push', 2), ('pop',), ('push', 3), ('push', 4), ('pop',), ('peek',), ('pop',), ('pop',)])", [1, 2, 3, 3, 4]),
              ("run([('empty',), ('push', 'a'), ('empty',), ('peek',), ('peek',), ('pop',), ('empty',)])", [True, False, 'a', 'a', 'a', True]),
              ("matches_model(500)", True),
              ("few_moves(2000)", True),
              ("few_moves(100000)", True)],
       setup="class Stack:\n"
             "    \"\"\"A stack that counts pushes and pops in Stack.moves. Use only push, pop, peek and empty.\"\"\"\n"
             "    moves = 0\n"
             "    def __init__(self):\n"
             "        self._items = []\n"
             "    def push(self, x):\n"
             "        Stack.moves += 1\n"
             "        self._items.append(x)\n"
             "    def pop(self):\n"
             "        Stack.moves += 1\n"
             "        return self._items.pop()\n"
             "    def peek(self):\n"
             "        return self._items[-1]\n"
             "    def empty(self):\n"
             "        return not self._items\n"
             "def run(ops):\n"
             "    q, out = MyQueue(), []\n"
             "    for op in ops:\n"
             "        if op[0] == \"push\":\n"
             "            q.push(op[1])\n"
             "        elif op[0] == \"pop\":\n"
             "            out.append(q.pop())\n"
             "        elif op[0] == \"peek\":\n"
             "            out.append(q.peek())\n"
             "        else:\n"
             "            out.append(q.empty())\n"
             "    return out\n"
             "def script(n):\n"
             "    \"\"\"A fixed mix of pushes, pops, peeks and empty checks; nothing is read from an empty queue.\"\"\"\n"
             "    ops, size, x, nxt = [], 0, 5, 0\n"
             "    while nxt < n or size:\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        r = (x >> 8) % 10\n"
             "        if nxt < n and (size == 0 or r < 5):\n"
             "            ops.append((\"push\", nxt))\n"
             "            nxt += 1\n"
             "            size += 1\n"
             "        elif r < 8:\n"
             "            ops.append((\"pop\",))\n"
             "            size -= 1\n"
             "        elif r < 9:\n"
             "            ops.append((\"peek\",))\n"
             "        else:\n"
             "            ops.append((\"empty\",))\n"
             "    return ops\n"
             "def model(ops):\n"
             "    from collections import deque\n"
             "    q, out = deque(), []\n"
             "    for op in ops:\n"
             "        if op[0] == \"push\":\n"
             "            q.append(op[1])\n"
             "        elif op[0] == \"pop\":\n"
             "            out.append(q.popleft())\n"
             "        elif op[0] == \"peek\":\n"
             "            out.append(q[0])\n"
             "        else:\n"
             "            out.append(not q)\n"
             "    return out\n"
             "def matches_model(n):\n"
             "    ops = script(n)\n"
             "    return run(ops) == model(ops)\n"
             "def few_moves(n):\n"
             "    ops = script(n)\n"
             "    Stack.moves = 0\n"
             "    ok = run(ops) == model(ops)\n"
             "    return ok and Stack.moves <= 4 * n",
       hints=["Push new items onto one stack, `inbox`. Pop items from the other stack, `outbox`.",
              "Moving every item from `inbox` to `outbox` reverses them, so the oldest item ends on top of "
              "`outbox`.",
              "Move items only when `outbox` is empty. If you move while it still holds items, newer items "
              "land on top of older ones."],
       explanation="A stack reverses order and a queue keeps it, so two reversals give a queue. New items "
                   "wait in `inbox`; when `outbox` runs out, all of `inbox` is poured into it, which puts the "
                   "oldest on top. Each item is pushed onto `inbox` once, moved once (one pop and one push) "
                   "and popped from `outbox` once: 4 stack operations per item in total. A single `pop` can "
                   "be slow when it pours, but over any sequence of operations the average is O(1), which is "
                   "called amortised O(1).",
       wrong=[("moves everything back to the inbox after every pop",
               "class MyQueue:\n"
               "    def __init__(self):\n"
               "        self.inbox, self.outbox = Stack(), Stack()\n"
               "\n"
               "    def push(self, x):\n"
               "        self.inbox.push(x)\n"
               "\n"
               "    def pop(self):\n"
               "        while not self.inbox.empty():\n"
               "            self.outbox.push(self.inbox.pop())\n"
               "        x = self.outbox.pop()\n"
               "        while not self.outbox.empty():\n"
               "            self.inbox.push(self.outbox.pop())\n"
               "        return x\n"
               "\n"
               "    def peek(self):\n"
               "        while not self.inbox.empty():\n"
               "            self.outbox.push(self.inbox.pop())\n"
               "        x = self.outbox.peek()\n"
               "        while not self.outbox.empty():\n"
               "            self.inbox.push(self.outbox.pop())\n"
               "        return x\n"
               "\n"
               "    def empty(self):\n"
               "        return self.inbox.empty()"),
              ("refills the outbox while it still holds items",
               "class MyQueue:\n"
               "    def __init__(self):\n"
               "        self.inbox, self.outbox = Stack(), Stack()\n"
               "\n"
               "    def push(self, x):\n"
               "        self.inbox.push(x)\n"
               "\n"
               "    def pop(self):\n"
               "        while not self.inbox.empty():\n"
               "            self.outbox.push(self.inbox.pop())\n"
               "        return self.outbox.pop()\n"
               "\n"
               "    def peek(self):\n"
               "        while not self.inbox.empty():\n"
               "            self.outbox.push(self.inbox.pop())\n"
               "        return self.outbox.peek()\n"
               "\n"
               "    def empty(self):\n"
               "        return self.inbox.empty() and self.outbox.empty()"),
              ("empty() looks only at the inbox",
               "class MyQueue:\n"
               "    def __init__(self):\n"
               "        self.inbox, self.outbox = Stack(), Stack()\n"
               "\n"
               "    def push(self, x):\n"
               "        self.inbox.push(x)\n"
               "\n"
               "    def _refill(self):\n"
               "        if self.outbox.empty():\n"
               "            while not self.inbox.empty():\n"
               "                self.outbox.push(self.inbox.pop())\n"
               "\n"
               "    def pop(self):\n"
               "        self._refill()\n"
               "        return self.outbox.pop()\n"
               "\n"
               "    def peek(self):\n"
               "        self._refill()\n"
               "        return self.outbox.peek()\n"
               "\n"
               "    def empty(self):\n"
               "        return self.inbox.empty()")]),
    ch("dsa.que.count_recent", "linear_structures.stacks_queues.queues", "Requests in the last few seconds", "beginner",
       "A server receives requests at the times in `times` (whole milliseconds, in non-decreasing order). For "
       "each request, count the requests so far (including itself) whose time is within `window` milliseconds "
       "before it: time `t` counts requests with `t - window <= time <= t`. Write `count_recent(times, "
       "window)` that returns these counts as a list.\n\n"
       "`count_recent([1, 100, 3001, 3002], 3000)` is `[1, 2, 3, 3]`: at time 3002 the request at 1 is too "
       "old.\n\n"
       "The tests count order comparisons (`<`, `<=`, `>`, `>=`) on the times and allow at most 3 per "
       "request, so each old request must be dropped once and never looked at again. A binary search for "
       "every request would need more.",
       "def count_recent(times, window):\n"
       "    pass",
       "from collections import deque\n"
       "\n"
       "\n"
       "def count_recent(times, window):\n"
       "    recent = deque()                       # the times still inside the window, oldest at the front\n"
       "    out = []\n"
       "    for t in times:\n"
       "        recent.append(t)\n"
       "        while recent[0] < t - window:      # too old for t, so too old for every later request too\n"
       "            recent.popleft()\n"
       "        out.append(len(recent))\n"
       "    return out",
       tests=[("count_recent([1, 100, 3001, 3002], 3000)", [1, 2, 3, 3]),
              ("count_recent([], 10)", []),
              ("count_recent([5, 5, 5], 0)", [1, 2, 3]),
              ("count_recent([0, 10, 20, 30, 40], 10)", [1, 2, 2, 2, 2]),
              ("count_recent([0, 1, 2, 100, 101, 250], 100)", [1, 2, 3, 4, 4, 1]),
              ("matches_model()", True),
              ("few_compares(2000, 500)", True),
              ("few_compares(100000, 5000)", True),
              ("big(300000)", (300000, [1, 2, 3, 4, 5], 727, 199862410))],
       setup="class Num(int):\n"
             "    \"\"\"An int that counts order comparisons (<, <=, >, >=) in Num.compares.\"\"\"\n"
             "    compares = 0\n"
             "    def __lt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__lt__(self, o)\n"
             "    def __le__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__le__(self, o)\n"
             "    def __gt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__gt__(self, o)\n"
             "    def __ge__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__ge__(self, o)\n"
             "def model(times, window):\n"
             "    return [sum(1 for u in times[:i + 1] if t - window <= u) for i, t in enumerate(times)]\n"
             "def make(n, seed):\n"
             "    out, t, x = [], 0, seed\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        t += (x >> 10) % 7\n"
             "        out.append(t)\n"
             "    return out\n"
             "def matches_model():\n"
             "    for seed in range(40):\n"
             "        times = make(60, seed)\n"
             "        for w in (0, 3, 10, 50):\n"
             "            if count_recent(list(times), w) != model(times, w):\n"
             "                return (seed, w)\n"
             "    return True\n"
             "def few_compares(n, window):\n"
             "    times = make(n, 7)\n"
             "    nums = [Num(t) for t in times]\n"
             "    Num.compares = 0\n"
             "    got = count_recent(nums, window)\n"
             "    ok = got[:50] == model(times[:50], window) and len(got) == n\n"
             "    return ok and Num.compares <= 3 * n\n"
             "def big(n):\n"
             "    got = count_recent(make(n, 3), 2000)\n"
             "    return len(got), got[:5], max(got), sum(got)",
       hints=["Keep the times that are still inside the window in a `collections.deque`, oldest at the front.",
              "For each new time `t`, append it, then drop times from the front while they are older than `t "
              "- window`. The times are in order, so a time that is too old now is too old for every later "
              "request.",
              "The answer for `t` is the length of the deque after dropping."],
       explanation="Because the times arrive in order, the requests inside the window always form a "
                   "contiguous run at the end of what you have seen. A deque holds exactly that run: new "
                   "times join at the back and expired ones leave from the front. Each time is appended once "
                   "and removed at most once, and each check of the front either removes a time or ends the "
                   "loop, so the total work is O(n). Scanning back through the earlier times for every "
                   "request is O(n * w) for w requests per window, and a binary search per request is O(n log "
                   "n).",
       wrong=[("scans every earlier request each time",
               "def count_recent(times, window):\n"
               "    out = []\n"
               "    for i, t in enumerate(times):\n"
               "        out.append(sum(1 for u in times[:i + 1] if u >= t - window))\n"
               "    return out"),
              ("also drops a time exactly window old, which should still count",
               "from collections import deque\n"
               "\n"
               "\n"
               "def count_recent(times, window):\n"
               "    recent, out = deque(), []\n"
               "    for t in times:\n"
               "        recent.append(t)\n"
               "        while recent[0] <= t - window:\n"
               "            recent.popleft()\n"
               "        out.append(len(recent))\n"
               "    return out"),
              ("uses a list and pop(0), and forgets the request itself",
               "def count_recent(times, window):\n"
               "    recent, out = [], []\n"
               "    for t in times:\n"
               "        while recent and recent[0] < t - window:\n"
               "            recent.pop(0)\n"
               "        out.append(len(recent))\n"
               "        recent.append(t)\n"
               "    return out")]),
    ch("dsa.que.moving_average", "linear_structures.stacks_queues.queues", "Moving average of the last k values", "beginner",
       "Write `moving_average(values, k)` that returns, for each position, the average of the last `k` values "
       "up to and including that one. Before `k` values have arrived, average the values so far.\n\n"
       "`moving_average([10, 20, 30, 40], 3)` is `[10.0, 15.0, 20.0, 30.0]`.\n\n"
       "The values are whole numbers. The tests count additions and subtractions on them and allow at most 2 "
       "per value, however large `k` is, so keep a running total instead of adding up the window each time.",
       "def moving_average(values, k):\n"
       "    pass",
       "from collections import deque\n"
       "\n"
       "\n"
       "def moving_average(values, k):\n"
       "    window = deque()\n"
       "    total = 0\n"
       "    out = []\n"
       "    for v in values:\n"
       "        window.append(v)\n"
       "        total = total + v\n"
       "        if len(window) > k:\n"
       "            total = total - window.popleft()   # the oldest value leaves the window\n"
       "        out.append(total / len(window))\n"
       "    return out",
       tests=[("moving_average([10, 20, 30, 40], 3)", [10.0, 15.0, 20.0, 30.0]),
              ("moving_average([], 4)", []),
              ("moving_average([7], 1)", [7.0]),
              ("moving_average([1, 2, 3, 4, 5], 1)", [1.0, 2.0, 3.0, 4.0, 5.0]),
              ("moving_average([4, -2, 6, 0, 10, 2], 4)", [4.0, 1.0, 2.6666666666666665, 2.0, 3.5, 4.5]),
              ("moving_average([3, 3, 3], 10)", [3.0, 3.0, 3.0]),
              ("matches_model()", True),
              ("few_ops(3000, 500)", True),
              ("big(200000, 1000)", (200000, -14.459, 6.249, 279.0))],
       setup="class Num(int):\n"
             "    \"\"\"An int that counts additions and subtractions in Num.ops.\"\"\"\n"
             "    ops = 0\n"
             "    def __add__(self, o):\n"
             "        Num.ops += 1\n"
             "        return int.__add__(self, o)\n"
             "    def __radd__(self, o):\n"
             "        Num.ops += 1\n"
             "        return int.__radd__(self, o)\n"
             "    def __sub__(self, o):\n"
             "        Num.ops += 1\n"
             "        return int.__sub__(self, o)\n"
             "    def __rsub__(self, o):\n"
             "        Num.ops += 1\n"
             "        return int.__rsub__(self, o)\n"
             "def make(n, seed):\n"
             "    out, x = [], seed\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        out.append((x >> 8) % 2001 - 1000)\n"
             "    return out\n"
             "def model(values, k):\n"
             "    return [sum(values[max(0, i - k + 1):i + 1]) / min(k, i + 1) for i in range(len(values))]\n"
             "def matches_model():\n"
             "    for seed in range(30):\n"
             "        vals = make(40, seed)\n"
             "        for k in (1, 2, 5, 40, 41):\n"
             "            if moving_average(list(vals), k) != model(vals, k):\n"
             "                return (seed, k)\n"
             "    return True\n"
             "def few_ops(n, k):\n"
             "    vals = make(n, 9)\n"
             "    Num.ops = 0\n"
             "    got = moving_average([Num(v) for v in vals], k)\n"
             "    return got == model(vals, k) and Num.ops <= 2 * n\n"
             "def big(n, k):\n"
             "    got = moving_average(make(n, 4), k)\n"
             "    return len(got), round(got[999], 6), round(got[-1], 6), round(max(got), 6)",
       hints=["Keep the values in the window in a `collections.deque` and keep their sum in a variable.",
              "When a value arrives, append it and add it to the total. If the window now holds more than `k` "
              "values, pop the oldest from the left and subtract it.",
              "The average is the total divided by the number of values in the window."],
       explanation="Each new value changes the window by one value in and at most one value out, so the sum "
                   "can be updated with one addition and at most one subtraction instead of being recomputed "
                   "from k values. The deque gives the value to subtract in O(1). The whole list takes O(n) "
                   "time and O(k) extra memory. Summing the window from scratch is O(n * k). Because the "
                   "values are whole numbers, the running total is exact, so the averages match the direct "
                   "sums exactly.",
       wrong=[("adds up the whole window again for every value",
               "def moving_average(values, k):\n"
               "    out = []\n"
               "    for i in range(len(values)):\n"
               "        window = values[max(0, i - k + 1):i + 1]\n"
               "        out.append(sum(window) / len(window))\n"
               "    return out"),
              ("never subtracts the value that leaves the window",
               "from collections import deque\n"
               "\n"
               "\n"
               "def moving_average(values, k):\n"
               "    window, total, out = deque(maxlen=k), 0, []\n"
               "    for v in values:\n"
               "        window.append(v)\n"
               "        total = total + v\n"
               "        out.append(total / len(window))\n"
               "    return out"),
              ("always divides by k, even before k values have arrived",
               "from collections import deque\n"
               "\n"
               "\n"
               "def moving_average(values, k):\n"
               "    window, total, out = deque(), 0, []\n"
               "    for v in values:\n"
               "        window.append(v)\n"
               "        total = total + v\n"
               "        if len(window) > k:\n"
               "            total = total - window.popleft()\n"
               "        out.append(total / k)\n"
               "    return out")]),
    # ---- Monotonic Stacks ----
    ch("dsa.mono.days_until_warmer", "linear_structures.stacks_queues.monotonic_stack", "Days until a warmer day", "intermediate",
       "`temps[i]` is the temperature on day i. Write `days_until_warmer(temps)` that returns a list whose "
       "entry i is the number of days you must wait after day i for a strictly warmer day, or 0 if there is "
       "none.\n\n"
       "`days_until_warmer([73, 74, 75, 71, 69, 72, 76, 73])` is `[1, 1, 4, 2, 1, 1, 0, 0]`.\n\n"
       "The tests count order comparisons (`<`, `<=`, `>`, `>=`) on the temperatures and allow at most 2 per "
       "day, so looking ahead from every day is too slow.",
       "def days_until_warmer(temps):\n"
       "    pass",
       "def days_until_warmer(temps):\n"
       "    out = [0] * len(temps)\n"
       "    stack = []                                  # days still waiting for a warmer day; temperatures fall upwards\n"
       "    for i, t in enumerate(temps):\n"
       "        while stack and temps[stack[-1]] < t:   # day i is the first warmer day for these\n"
       "            j = stack.pop()\n"
       "            out[j] = i - j\n"
       "        stack.append(i)\n"
       "    return out",
       tests=[("days_until_warmer([73, 74, 75, 71, 69, 72, 76, 73])", [1, 1, 4, 2, 1, 1, 0, 0]),
              ("days_until_warmer([30, 40, 50, 60])", [1, 1, 1, 0]),
              ("days_until_warmer([60, 50, 40, 30])", [0, 0, 0, 0]),
              ("days_until_warmer([50, 50, 50, 51])", [3, 2, 1, 0]),
              ("days_until_warmer([])", []),
              ("days_until_warmer([42])", [0]),
              ("matches_brute()", True),
              ("few_compares(2000, 'falling')", True),
              ("few_compares(2000, 'random')", True),
              ("big(200000)", (200000, [3, 1, 1, 2, 1, 10], 968, 1049454))],
       setup="class Num(int):\n"
             "    \"\"\"An int that counts order comparisons (<, <=, >, >=) in Num.compares.\"\"\"\n"
             "    compares = 0\n"
             "    def __lt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__lt__(self, o)\n"
             "    def __le__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__le__(self, o)\n"
             "    def __gt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__gt__(self, o)\n"
             "    def __ge__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__ge__(self, o)\n"
             "def lcg(n, seed, mod):\n"
             "    out, x = [], seed\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        out.append((x >> 10) % mod)\n"
             "    return out\n"
             "def brute(temps):\n"
             "    out = []\n"
             "    for i, t in enumerate(temps):\n"
             "        out.append(next((j - i for j in range(i + 1, len(temps)) if temps[j] > t), 0))\n"
             "    return out\n"
             "def matches_brute():\n"
             "    for seed in range(60):\n"
             "        for mod in (3, 10, 100):\n"
             "            t = lcg(30, seed, mod)\n"
             "            if days_until_warmer(list(t)) != brute(t):\n"
             "                return t\n"
             "    return True\n"
             "def few_compares(n, kind):\n"
             "    t = list(range(n, 0, -1)) if kind == \"falling\" else lcg(n, 5, 50)\n"
             "    nums = [Num(v) for v in t]\n"
             "    Num.compares = 0\n"
             "    got = days_until_warmer(nums)\n"
             "    ok = got[:100] == brute(t)[:100] if kind == \"random\" else got == [0] * n\n"
             "    return ok and Num.compares <= 2 * n\n"
             "def big(n):\n"
             "    got = days_until_warmer(lcg(n, 9, 100))\n"
             "    return len(got), got[:6], max(got), sum(got)",
       hints=["Walk through the days from left to right and keep a stack of the days that have not yet found "
              "a warmer day.",
              "Those waiting days have temperatures that never rise from bottom to top, so when day i is "
              "warmer than the day on top, it is warmer than nothing below it that you have not checked yet. "
              "Pop and answer while the top is colder than today.",
              "Store day numbers (indices) on the stack, not temperatures, so you can write `i - j`."],
       explanation="This is the next greater element with distances. A day stays on the stack until the first "
                   "warmer day arrives, and every day on the stack is at least as warm as the one above it, "
                   "so the days a new day answers are exactly those on top that are colder. Each day is "
                   "pushed once and popped at most once, and each day ends its `while` loop with at most one "
                   "failed comparison, so there are at most 2n - 2 comparisons and O(n) time. Looking ahead "
                   "from every day costs n(n - 1)/2 comparisons when the temperatures only fall.",
       wrong=[("looks ahead from every day",
               "def days_until_warmer(temps):\n"
               "    out = []\n"
               "    for i, t in enumerate(temps):\n"
               "        wait = 0\n"
               "        for j in range(i + 1, len(temps)):\n"
               "            if temps[j] > t:\n"
               "                wait = j - i\n"
               "                break\n"
               "        out.append(wait)\n"
               "    return out"),
              ("counts an equally warm day as warmer",
               "def days_until_warmer(temps):\n"
               "    out, stack = [0] * len(temps), []\n"
               "    for i, t in enumerate(temps):\n"
               "        while stack and temps[stack[-1]] <= t:\n"
               "            j = stack.pop()\n"
               "            out[j] = i - j\n"
               "        stack.append(i)\n"
               "    return out"),
              ("answers only the top day (if instead of while)",
               "def days_until_warmer(temps):\n"
               "    out, stack = [0] * len(temps), []\n"
               "    for i, t in enumerate(temps):\n"
               "        if stack and temps[stack[-1]] < t:\n"
               "            j = stack.pop()\n"
               "            out[j] = i - j\n"
               "        stack.append(i)\n"
               "    return out"),
              ("writes how many days were popped instead of the distance",
               "def days_until_warmer(temps):\n"
               "    out, stack = [0] * len(temps), []\n"
               "    for i, t in enumerate(temps):\n"
               "        popped = 0\n"
               "        while stack and temps[stack[-1]] < t:\n"
               "            popped += 1\n"
               "            out[stack.pop()] = popped\n"
               "        stack.append(i)\n"
               "    return out")]),
    ch("dsa.mono.largest_rectangle", "linear_structures.stacks_queues.monotonic_stack", "Largest rectangle in a histogram", "advanced",
       "A histogram has bars of width 1 and heights `heights` (whole numbers, 0 or more), standing side by "
       "side. Write `largest_rectangle(heights)` that returns the area of the largest rectangle that fits "
       "under the bars.\n\n"
       "`largest_rectangle([2, 1, 5, 6, 2, 3])` is 10: height 5 over the bars of height 5 and 6.\n\n"
       "The tests count order comparisons (`<`, `<=`, `>`, `>=`) on the heights and allow at most 3 per bar, "
       "so trying every pair of ends is too slow.",
       "def largest_rectangle(heights):\n"
       "    pass",
       "def largest_rectangle(heights):\n"
       "    best = 0\n"
       "    stack = []                                   # bar indices, heights rising from bottom to top\n"
       "    for i in range(len(heights) + 1):\n"
       "        h = heights[i] if i < len(heights) else 0   # a last bar of height 0 empties the stack\n"
       "        while stack and heights[stack[-1]] >= h:   # the bar on top cannot reach past bar i\n"
       "            j = stack.pop()\n"
       "            left = stack[-1] + 1 if stack else 0     # it reaches back to just after the next lower bar\n"
       "            best = max(best, heights[j] * (i - left))\n"
       "        stack.append(i)\n"
       "    return best",
       tests=[("largest_rectangle([2, 1, 5, 6, 2, 3])", 10),
              ("largest_rectangle([2, 4])", 4),
              ("largest_rectangle([6, 2, 5, 4, 5, 1, 6])", 12),
              ("largest_rectangle([3, 3, 3, 3])", 12),
              ("largest_rectangle([1, 2, 3, 4, 5])", 9),
              ("largest_rectangle([])", 0),
              ("largest_rectangle([0, 0, 7, 0])", 7),
              ("matches_brute()", True),
              ("few_compares(2000)", True),
              ("big(200000)", (134602, 1400000))],
       setup="class Num(int):\n"
             "    \"\"\"An int that counts order comparisons (<, <=, >, >=) in Num.compares.\"\"\"\n"
             "    compares = 0\n"
             "    def __lt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__lt__(self, o)\n"
             "    def __le__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__le__(self, o)\n"
             "    def __gt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__gt__(self, o)\n"
             "    def __ge__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__ge__(self, o)\n"
             "def lcg(n, seed, mod):\n"
             "    out, x = [], seed\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        out.append((x >> 10) % mod)\n"
             "    return out\n"
             "def brute(h):\n"
             "    best = 0\n"
             "    for i in range(len(h)):\n"
             "        low = h[i] if h else 0\n"
             "        for j in range(i, len(h)):\n"
             "            low = min(low, h[j])\n"
             "            best = max(best, low * (j - i + 1))\n"
             "    return best\n"
             "def matches_brute():\n"
             "    for seed in range(80):\n"
             "        for mod in (2, 4, 9):\n"
             "            h = lcg(seed % 12 + 1, seed, mod)\n"
             "            if largest_rectangle(list(h)) != brute(h):\n"
             "                return h\n"
             "    return True\n"
             "def few_compares(n):\n"
             "    cases = [(list(range(n)), max(k * (n - k) for k in range(n))),\n"
             "             (list(range(n, 0, -1)), max(v * (n - v + 1) for v in range(1, n + 1))),\n"
             "             ([5] * n, 5 * n),\n"
             "             (lcg(n, 3, 1000), None)]\n"
             "    for h, want in cases:\n"
             "        nums = [Num(v) for v in h]\n"
             "        Num.compares = 0\n"
             "        got = largest_rectangle(nums)\n"
             "        if Num.compares > 3 * n or (want is not None and got != want):\n"
             "            return False\n"
             "    return True\n"
             "def big(n):\n"
             "    h = lcg(n, 21, 10000)\n"
             "    return largest_rectangle(h), largest_rectangle([7] * n)",
       hints=["The best rectangle has the height of its lowest bar, and it stretches left and right until a "
              "lower bar stops it. So for each bar you need the nearest lower bar on each side.",
              "Keep a stack of bar indices whose heights rise from bottom to top. When bar i is not higher "
              "than the bar on top, bar i is the right edge for the top bar: pop it.",
              "After popping bar j, the new top is the nearest lower bar to its left, so the width is `i - "
              "(new top + 1)`, or `i` if the stack is now empty. Add a bar of height 0 at the end to pop "
              "everything that remains."],
       explanation="For each bar j, the widest rectangle of height `heights[j]` runs between the nearest "
                   "lower bars on each side, and the answer is the largest of these. An increasing stack "
                   "finds both sides at once: the bar that pops j is its right boundary, and the bar left on "
                   "top after popping is its left boundary. With equal heights the first of a run may get too "
                   "small a width, but the last one of the run gets the full width, so the maximum is still "
                   "right. Each bar is pushed and popped once, so the time is O(n), against O(n^2) for trying "
                   "every pair of ends.",
       wrong=[("tries every pair of ends",
               "def largest_rectangle(heights):\n"
               "    best = 0\n"
               "    for i in range(len(heights)):\n"
               "        low = heights[i]\n"
               "        for j in range(i, len(heights)):\n"
               "            if heights[j] < low:\n"
               "                low = heights[j]\n"
               "            if low * (j - i + 1) > best:\n"
               "                best = low * (j - i + 1)\n"
               "    return best"),
              ("uses the popped bar's own index as the left edge",
               "def largest_rectangle(heights):\n"
               "    best, stack = 0, []\n"
               "    for i in range(len(heights) + 1):\n"
               "        h = heights[i] if i < len(heights) else 0\n"
               "        while stack and heights[stack[-1]] >= h:\n"
               "            j = stack.pop()\n"
               "            best = max(best, heights[j] * (i - j))\n"
               "        stack.append(i)\n"
               "    return best"),
              ("forgets the bars left on the stack at the end",
               "def largest_rectangle(heights):\n"
               "    best, stack = 0, []\n"
               "    for i, h in enumerate(heights):\n"
               "        while stack and heights[stack[-1]] >= h:\n"
               "            j = stack.pop()\n"
               "            left = stack[-1] + 1 if stack else 0\n"
               "            best = max(best, heights[j] * (i - left))\n"
               "        stack.append(i)\n"
               "    return best"),
              ("measures the width from the lower bar itself, one bar too wide",
               "def largest_rectangle(heights):\n"
               "    best, stack = 0, []\n"
               "    for i in range(len(heights) + 1):\n"
               "        h = heights[i] if i < len(heights) else 0\n"
               "        while stack and heights[stack[-1]] >= h:\n"
               "            j = stack.pop()\n"
               "            left = stack[-1] if stack else 0\n"
               "            best = max(best, heights[j] * (i - left))\n"
               "        stack.append(i)\n"
               "    return best")]),
    ch("dsa.mono.stock_spanner", "linear_structures.stacks_queues.monotonic_stack", "Online stock span", "intermediate",
       "Write a class `StockSpanner` with one method, `next(price)`, called once per day with that day's "
       "price. It returns the **span**: the number of consecutive days, ending today and including today, on "
       "which the price was less than or equal to today's price.\n\n"
       "For the prices 100, 80, 60, 70, 60, 75, 85 the spans are 1, 1, 1, 2, 1, 4, 6.\n\n"
       "The tests count order comparisons (`<`, `<=`, `>`, `>=`) on the prices and allow at most 2 per day on "
       "average, so a day must not look back through every earlier day.",
       "class StockSpanner:\n"
       "    def __init__(self):\n"
       "        pass\n"
       "\n"
       "    def next(self, price):\n"
       "        pass",
       "class StockSpanner:\n"
       "    def __init__(self):\n"
       "        self.stack = []                         # (price, span) pairs, prices falling from bottom to top\n"
       "\n"
       "    def next(self, price):\n"
       "        span = 1\n"
       "        while self.stack and self.stack[-1][0] <= price:\n"
       "            span += self.stack.pop()[1]         # this day covers the popped day's whole span too\n"
       "        self.stack.append((price, span))\n"
       "        return span",
       tests=[("spans([100, 80, 60, 70, 60, 75, 85])", [1, 1, 1, 2, 1, 4, 6]),
              ("spans([10, 20, 30])", [1, 2, 3]),
              ("spans([30, 20, 10])", [1, 1, 1]),
              ("spans([5, 5, 5, 5])", [1, 2, 3, 4]),
              ("spans([7])", [1]),
              ("two_objects()", [1, 1, 2, 1, 3]),
              ("matches_brute()", True),
              ("few_compares(3000)", True),
              ("big(200000)", (198755, 21288455, [1, 1, 2, 4, 1]))],
       setup="class Num(int):\n"
             "    \"\"\"An int that counts order comparisons (<, <=, >, >=) in Num.compares.\"\"\"\n"
             "    compares = 0\n"
             "    def __lt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__lt__(self, o)\n"
             "    def __le__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__le__(self, o)\n"
             "    def __gt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__gt__(self, o)\n"
             "    def __ge__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__ge__(self, o)\n"
             "def lcg(n, seed, mod):\n"
             "    out, x = [], seed\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        out.append((x >> 10) % mod)\n"
             "    return out\n"
             "def spans(prices):\n"
             "    s = StockSpanner()\n"
             "    return [s.next(p) for p in prices]\n"
             "def brute(prices):\n"
             "    out = []\n"
             "    for i, p in enumerate(prices):\n"
             "        k = i\n"
             "        while k >= 0 and prices[k] <= p:\n"
             "            k -= 1\n"
             "        out.append(i - k)\n"
             "    return out\n"
             "def two_objects():\n"
             "    a, b = StockSpanner(), StockSpanner()\n"
             "    return [a.next(5), b.next(9), a.next(6), b.next(1), a.next(7)]\n"
             "def matches_brute():\n"
             "    for seed in range(60):\n"
             "        for mod in (3, 10, 200):\n"
             "            p = lcg(40, seed, mod)\n"
             "            if spans(p) != brute(p):\n"
             "                return p\n"
             "    return True\n"
             "def few_compares(n):\n"
             "    for p in (list(range(n)), list(range(n, 0, -1)), [4] * n, lcg(n, 2, 30)):\n"
             "        s = StockSpanner()\n"
             "        Num.compares = 0\n"
             "        got = [s.next(Num(v)) for v in p]\n"
             "        if Num.compares > 2 * n or got[-50:] != brute(p)[-50:]:\n"
             "            return False\n"
             "    return True\n"
             "def big(n):\n"
             "    got = spans(lcg(n, 8, 1000))\n"
             "    return max(got), sum(got), got[-5:]",
       hints=["Today's span reaches back to the most recent earlier day with a higher price. Days in between "
              "can never stop a later span, because today's price is at least as high as theirs.",
              "Keep a stack of `(price, span)` for the days that could still stop a span. Pop every day whose "
              "price is at most today's and add its span to today's.",
              "The prices on the stack then fall from bottom to top, and each day is pushed and popped at "
              "most once."],
       explanation="A day with a price at most today's can never be the day that stops a later span: today is "
                   "between it and every later day, and today is at least as high. So it can be removed once "
                   "today arrives, and its span is added to today's because those days are all covered too. "
                   "The stack keeps only the days with falling prices that can still stop a span. Each day is "
                   "pushed once and popped at most once, so `next` is O(1) amortised and n days cost O(n). "
                   "Looking back day by day is O(n) per call when prices keep rising.",
       wrong=[("keeps every price and looks back day by day",
               "class StockSpanner:\n"
               "    def __init__(self):\n"
               "        self.prices = []\n"
               "\n"
               "    def next(self, price):\n"
               "        self.prices.append(price)\n"
               "        span = 0\n"
               "        for p in reversed(self.prices):\n"
               "            if p > price:\n"
               "                break\n"
               "            span += 1\n"
               "        return span"),
              ("stops at a day with an equal price",
               "class StockSpanner:\n"
               "    def __init__(self):\n"
               "        self.stack = []\n"
               "\n"
               "    def next(self, price):\n"
               "        span = 1\n"
               "        while self.stack and self.stack[-1][0] < price:\n"
               "            span += self.stack.pop()[1]\n"
               "        self.stack.append((price, span))\n"
               "        return span"),
              ("pops days but counts each one as a single day",
               "class StockSpanner:\n"
               "    def __init__(self):\n"
               "        self.stack = []\n"
               "\n"
               "    def next(self, price):\n"
               "        span = 1\n"
               "        while self.stack and self.stack[-1] <= price:\n"
               "            self.stack.pop()\n"
               "            span += 1\n"
               "        self.stack.append(price)\n"
               "        return span"),
              ("shares one stack between all StockSpanner objects",
               "class StockSpanner:\n"
               "    stack = []\n"
               "\n"
               "    def next(self, price):\n"
               "        span = 1\n"
               "        while self.stack and self.stack[-1][0] <= price:\n"
               "            span += self.stack.pop()[1]\n"
               "        self.stack.append((price, span))\n"
               "        return span")]),
    # ---- Monotonic Queues ----
    ch("dsa.mq.longest_within_limit", "linear_structures.stacks_queues.monotonic_queue", "Longest window within a limit", "advanced",
       "Write `longest_within(nums, limit)` that returns the length of the longest run of consecutive values "
       "in which the largest value minus the smallest value is at most `limit` (a whole number, 0 or more). "
       "Return 0 for an empty list.\n\n"
       "`longest_within([10, 1, 2, 4, 7, 2], 5)` is 4, for the run `[2, 4, 7, 2]`.\n\n"
       "The tests count order comparisons (`<`, `<=`, `>`, `>=`) on the values and allow at most 8 per value, "
       "so checking every run, or calling `max` and `min` on the window, is too slow.",
       "def longest_within(nums, limit):\n"
       "    pass",
       "from collections import deque\n"
       "\n"
       "def longest_within(nums, limit):\n"
       "    maxq, minq = deque(), deque()               # values fall in maxq and rise in minq, front to back\n"
       "    left = best = 0\n"
       "    for right, x in enumerate(nums):\n"
       "        while maxq and nums[maxq[-1]] <= x:\n"
       "            maxq.pop()\n"
       "        maxq.append(right)\n"
       "        while minq and nums[minq[-1]] >= x:\n"
       "            minq.pop()\n"
       "        minq.append(right)\n"
       "        while nums[maxq[0]] - nums[minq[0]] > limit:   # shrink until the window is valid again\n"
       "            left += 1\n"
       "            if maxq[0] < left:\n"
       "                maxq.popleft()\n"
       "            if minq[0] < left:\n"
       "                minq.popleft()\n"
       "        best = max(best, right - left + 1)\n"
       "    return best",
       tests=[("longest_within([10, 1, 2, 4, 7, 2], 5)", 4),
              ("longest_within([8, 2, 4, 7], 4)", 2),
              ("longest_within([4, 2, 2, 2, 4, 4, 2, 2], 0)", 3),
              ("longest_within([], 3)", 0),
              ("longest_within([5], 0)", 1),
              ("longest_within([1, 5, 9, 13], 100)", 4),
              ("longest_within([1, 9, 1, 9, 2, 3, 2, 9], 1)", 3),
              ("matches_brute()", True),
              ("few_compares(3000)", True),
              ("big(200000)", (3, 5, 1000))],
       setup="class Num(int):\n"
             "    \"\"\"An int that counts order comparisons (<, <=, >, >=) in Num.compares.\"\"\"\n"
             "    compares = 0\n"
             "    def __lt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__lt__(self, o)\n"
             "    def __le__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__le__(self, o)\n"
             "    def __gt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__gt__(self, o)\n"
             "    def __ge__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__ge__(self, o)\n"
             "def lcg(n, seed, mod):\n"
             "    out, x = [], seed\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        out.append((x >> 10) % mod)\n"
             "    return out\n"
             "def brute(a, limit):\n"
             "    best = 0\n"
             "    for i in range(len(a)):\n"
             "        hi = lo = a[i]\n"
             "        for j in range(i, len(a)):\n"
             "            hi, lo = max(hi, a[j]), min(lo, a[j])\n"
             "            if hi - lo > limit:\n"
             "                break\n"
             "            best = max(best, j - i + 1)\n"
             "    return best\n"
             "def matches_brute():\n"
             "    for seed in range(80):\n"
             "        a = lcg(seed % 20 + 1, seed, 12)\n"
             "        for limit in (0, 1, 3, 6, 20):\n"
             "            if longest_within(list(a), limit) != brute(a, limit):\n"
             "                return a, limit\n"
             "    return True\n"
             "def few_compares(n):\n"
             "    for a, limit, want in ((list(range(n)), 10, 11), (list(range(n, 0, -1)), 10, 11), ([3] * n, 0, n),\n"
             "                           (lcg(n, 6, 1000), 400, None), (lcg(n, 8, 50), 5, None)):\n"
             "        nums = [Num(v) for v in a]\n"
             "        Num.compares = 0\n"
             "        got = longest_within(nums, limit)\n"
             "        if Num.compares > 8 * n or got != (brute(a, limit) if want is None else want):\n"
             "            return False\n"
             "    return True\n"
             "def big(n):\n"
             "    a = lcg(n, 15, 10 ** 6)\n"
             "    return longest_within(a, 2000), longest_within(a, 50000), longest_within(list(range(n)), 999)",
       hints=["Use two pointers: move `right` one step at a time, and move `left` forward while the window is "
              "too spread out. You need the window's maximum and minimum after every move.",
              "Keep one deque of indices whose values fall from front to back (for the maximum) and one whose "
              "values rise (for the minimum), exactly as for a sliding window maximum.",
              "When `left` moves past the index at the front of either deque, pop that front. The window "
              "`left .. right` is valid once `nums[maxq[0]] - nums[minq[0]] <= limit`."],
       explanation="Both pointers only move forward, and every index enters and leaves each deque once, so "
                   "the scan is O(n). The fronts of the two deques are the maximum and minimum of "
                   "`nums[left:right + 1]` at every moment, so the spread check costs O(1). Calling `max` and "
                   "`min` on the window instead makes each check O(window length), and checking every run is "
                   "O(n^2).",
       wrong=[("calls max and min on the window after every move",
               "def longest_within(nums, limit):\n"
               "    left = best = 0\n"
               "    for right in range(len(nums)):\n"
               "        while max(nums[left:right + 1]) - min(nums[left:right + 1]) > limit:\n"
               "            left += 1\n"
               "        best = max(best, right - left + 1)\n"
               "    return best"),
              ("starts again from the right end whenever the window becomes invalid",
               "def longest_within(nums, limit):\n"
               "    best = 0\n"
               "    left = 0\n"
               "    hi = lo = None\n"
               "    for right, x in enumerate(nums):\n"
               "        if hi is None:\n"
               "            hi = lo = x\n"
               "        hi, lo = max(hi, x), min(lo, x)\n"
               "        if hi - lo > limit:\n"
               "            left = right\n"
               "            hi = lo = x\n"
               "        best = max(best, right - left + 1)\n"
               "    return best"),
              ("compares each new value only with the value at the left end",
               "def longest_within(nums, limit):\n"
               "    left = best = 0\n"
               "    for right, x in enumerate(nums):\n"
               "        while abs(x - nums[left]) > limit:\n"
               "            left += 1\n"
               "        best = max(best, right - left + 1)\n"
               "    return best"),
              ("returns the length one too long",
               "from collections import deque\n"
               "\n"
               "def longest_within(nums, limit):\n"
               "    maxq, minq = deque(), deque()\n"
               "    left = best = 0\n"
               "    for right, x in enumerate(nums):\n"
               "        while maxq and nums[maxq[-1]] <= x:\n"
               "            maxq.pop()\n"
               "        maxq.append(right)\n"
               "        while minq and nums[minq[-1]] >= x:\n"
               "            minq.pop()\n"
               "        minq.append(right)\n"
               "        while nums[maxq[0]] - nums[minq[0]] > limit:\n"
               "            left += 1\n"
               "            if maxq[0] < left:\n"
               "                maxq.popleft()\n"
               "            if minq[0] < left:\n"
               "                minq.popleft()\n"
               "        best = max(best, right - left + 2)\n"
               "    return best if nums else 0")]),
    ch("dsa.mq.shortest_at_least", "linear_structures.stacks_queues.monotonic_queue", "Shortest subarray with a large enough sum", "advanced",
       "`nums` is a list of whole numbers, some of which may be negative, and `target` is a positive whole "
       "number. Write `shortest_at_least(nums, target)` that returns the length of the shortest non-empty run "
       "of consecutive values whose sum is at least `target`, or 0 if there is none.\n\n"
       "`shortest_at_least([2, -1, 2], 3)` is 3 and `shortest_at_least([-5, 1, 6], 6)` is 1.\n\n"
       "The tests count order comparisons (`<`, `<=`, `>`, `>=`) between sums and allow at most 6 per value, "
       "so trying every start and end is too slow. Because values can be negative, a window that grows and "
       "shrinks gives wrong answers.",
       "def shortest_at_least(nums, target):\n"
       "    pass",
       "from collections import deque\n"
       "\n"
       "def shortest_at_least(nums, target):\n"
       "    prefix = [0]\n"
       "    for x in nums:\n"
       "        prefix.append(prefix[-1] + x)\n"
       "    best, dq = len(nums) + 1, deque()           # start indices, prefix values rising front to back\n"
       "    for j, p in enumerate(prefix):\n"
       "        while dq and p - prefix[dq[0]] >= target:\n"
       "            best = min(best, j - dq.popleft())  # later ends would only be longer from this start\n"
       "        while dq and prefix[dq[-1]] >= p:\n"
       "            dq.pop()                            # start j is later and no larger: strictly better\n"
       "        dq.append(j)\n"
       "    return best if best <= len(nums) else 0",
       tests=[("shortest_at_least([2, -1, 2], 3)", 3),
              ("shortest_at_least([-5, 1, 6], 6)", 1),
              ("shortest_at_least([1, 2], 4)", 0),
              ("shortest_at_least([84, -37, 32, 40, 95], 167)", 3),
              ("shortest_at_least([], 1)", 0),
              ("shortest_at_least([5], 5)", 1),
              ("shortest_at_least([1, 1, 1, -10, 2, 2, 2], 6)", 3),
              ("matches_brute()", True),
              ("few_compares(3000)", True),
              ("big(200000)", (19, 0, 11))],
       setup="class Num(int):\n"
             "    \"\"\"An int that counts order comparisons (<, <=, >, >=) in Num.compares.\"\"\"\n"
             "    compares = 0\n"
             "    def __lt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__lt__(self, o)\n"
             "    def __le__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__le__(self, o)\n"
             "    def __gt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__gt__(self, o)\n"
             "    def __ge__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__ge__(self, o)\n"
             "def lcg(n, seed, mod):\n"
             "    out, x = [], seed\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        out.append((x >> 10) % mod)\n"
             "    return out\n"
             "def brute(a, t):\n"
             "    best = 0\n"
             "    for i in range(len(a)):\n"
             "        s = 0\n"
             "        for j in range(i, len(a) if best == 0 else min(len(a), i + best - 1)):\n"
             "            s += a[j]\n"
             "            if s >= t and (best == 0 or j - i + 1 < best):\n"
             "                best = j - i + 1\n"
             "    return best\n"
             "def matches_brute():\n"
             "    for seed in range(120):\n"
             "        a = [v - 10 for v in lcg(seed % 18 + 1, seed, 25)]\n"
             "        for t in (1, 5, 12, 30):\n"
             "            if shortest_at_least(list(a), t) != brute(a, t):\n"
             "                return a, t\n"
             "    return True\n"
             "class Sum(Num):\n"
             "    def __add__(self, o):\n"
             "        return Sum(int(self) + int(o))\n"
             "    __radd__ = __add__\n"
             "    def __sub__(self, o):\n"
             "        return Sum(int(self) - int(o))\n"
             "    def __rsub__(self, o):\n"
             "        return Sum(int(o) - int(self))\n"
             "def few_compares(n):\n"
             "    for a, t in ((list(range(1, n + 1)), n), ([v - 50 for v in lcg(n, 2, 100)], 300),\n"
             "                 ([(-1) ** i * 7 for i in range(n)], 50), (lcg(n, 9, 30), 10 ** 9)):\n"
             "        nums = [Sum(v) for v in a]\n"
             "        Num.compares = 0\n"
             "        got = shortest_at_least(nums, t)\n"
             "        if Num.compares > 6 * n or got != brute(a, t):\n"
             "            return False\n"
             "    return True\n"
             "def big(n):\n"
             "    a = [v - 500 for v in lcg(n, 13, 1001)]\n"
             "    return shortest_at_least(a, 5000), shortest_at_least(a, 10 ** 12), shortest_at_least(list(range(n)), n * 10)",
       hints=["Use prefix sums: with `prefix[0] = 0`, the sum of `nums[i:j]` is `prefix[j] - prefix[i]`. You "
              "want the smallest `j - i` with `prefix[j] - prefix[i] >= target`.",
              "Scan j from left to right and keep a deque of candidate starts i with rising prefix values. "
              "While the front start already gives a large enough sum, record `j - front` and pop it: later "
              "ends would only be longer.",
              "Before appending j, pop from the back every start whose prefix is at least `prefix[j]`. Start "
              "j is later (so shorter) and gives a sum at least as large, so those starts can never win."],
       explanation="Each prefix index enters the deque once and leaves at most once, from the front when it "
                   "has given its shortest answer or from the back when a later, smaller prefix makes it "
                   "useless. So the scan does O(n) work. The front pop is safe because any later end gives a "
                   "longer run from that start; the back pop is safe because a later start with a smaller or "
                   "equal prefix gives a larger or equal sum over a shorter run. A growing and shrinking "
                   "window fails here because adding a negative value can lower the sum.",
       wrong=[("tries every start and end",
               "def shortest_at_least(nums, target):\n"
               "    best = 0\n"
               "    for i in range(len(nums)):\n"
               "        s = 0\n"
               "        for j in range(i, len(nums)):\n"
               "            s += nums[j]\n"
               "            if s >= target and (best == 0 or j - i + 1 < best):\n"
               "                best = j - i + 1\n"
               "    return best"),
              ("uses a growing and shrinking window, which only works without negative values",
               "def shortest_at_least(nums, target):\n"
               "    best, left, s = 0, 0, 0\n"
               "    for right, x in enumerate(nums):\n"
               "        s += x\n"
               "        while left <= right and s >= target:\n"
               "            if best == 0 or right - left + 1 < best:\n"
               "                best = right - left + 1\n"
               "            s -= nums[left]\n"
               "            left += 1\n"
               "    return best"),
              ("never drops starts from the back of the deque",
               "from collections import deque\n"
               "\n"
               "def shortest_at_least(nums, target):\n"
               "    prefix = [0]\n"
               "    for x in nums:\n"
               "        prefix.append(prefix[-1] + x)\n"
               "    best, dq = len(nums) + 1, deque()\n"
               "    for j, p in enumerate(prefix):\n"
               "        while dq and p - prefix[dq[0]] >= target:\n"
               "            best = min(best, j - dq.popleft())\n"
               "        dq.append(j)\n"
               "    return best if best <= len(nums) else 0"),
              ("returns len(nums) + 1 instead of 0 when no run is long enough",
               "from collections import deque\n"
               "\n"
               "def shortest_at_least(nums, target):\n"
               "    prefix = [0]\n"
               "    for x in nums:\n"
               "        prefix.append(prefix[-1] + x)\n"
               "    best, dq = len(nums) + 1, deque()\n"
               "    for j, p in enumerate(prefix):\n"
               "        while dq and p - prefix[dq[0]] >= target:\n"
               "            best = min(best, j - dq.popleft())\n"
               "        while dq and prefix[dq[-1]] >= p:\n"
               "            dq.pop()\n"
               "        dq.append(j)\n"
               "    return best")]),
    ch("dsa.mq.best_jump_sum", "linear_structures.stacks_queues.monotonic_queue", "Best sum with jumps of at most k", "advanced",
       "You pick a non-empty set of positions in `nums`, from left to right, so that each picked position is "
       "at most `k` places after the previous pick (you may start and stop anywhere). Write "
       "`best_jump_sum(nums, k)` that returns the largest possible sum of the picked values. You may assume "
       "`nums` is not empty and `k >= 1`.\n\n"
       "`best_jump_sum([10, 2, -10, 5, 20], 2)` is 37: pick 10, 2, 5 and 20, jumping over -10.\n\n"
       "The tests count order comparisons (`<`, `<=`, `>`, `>=`, and those inside `max`) between the running "
       "best sums and allow at most 5 per value, so looking back over the last k sums for every position is "
       "too slow.",
       "def best_jump_sum(nums, k):\n"
       "    pass",
       "from collections import deque\n"
       "\n"
       "def best_jump_sum(nums, k):\n"
       "    best = []                                   # best[i]: best sum of a pick that ends at position i\n"
       "    dq = deque()                                # indices of best[], values falling from front to back\n"
       "    for i, x in enumerate(nums):\n"
       "        if dq and dq[0] < i - k:                # too far back to jump from\n"
       "            dq.popleft()\n"
       "        prev = best[dq[0]] if dq else 0\n"
       "        best.append(x + prev if dq and prev > 0 else x)   # extend the best earlier pick, or start here\n"
       "        while dq and best[dq[-1]] <= best[i]:\n"
       "            dq.pop()\n"
       "        dq.append(i)\n"
       "    return max(best)",
       tests=[("best_jump_sum([10, 2, -10, 5, 20], 2)", 37),
              ("best_jump_sum([-1, -2, -3], 1)", -1),
              ("best_jump_sum([10, -2, -10, -5, 20], 2)", 23),
              ("best_jump_sum([3, -9, -9, 4], 3)", 7),
              ("best_jump_sum([3, -9, -9, 4], 2)", 4),
              ("best_jump_sum([7], 5)", 7),
              ("matches_brute()", True),
              ("few_compares(3000, 50)", True),
              ("few_compares(3000, 1)", True),
              ("big(200000, 500)", (22972119, -1))],
       setup="class Num(int):\n"
             "    \"\"\"An int that counts order comparisons (<, <=, >, >=) in Num.compares.\"\"\"\n"
             "    compares = 0\n"
             "    def __lt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__lt__(self, o)\n"
             "    def __le__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__le__(self, o)\n"
             "    def __gt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__gt__(self, o)\n"
             "    def __ge__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__ge__(self, o)\n"
             "def lcg(n, seed, mod):\n"
             "    out, x = [], seed\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        out.append((x >> 10) % mod)\n"
             "    return out\n"
             "class Sum(Num):\n"
             "    def __add__(self, o):\n"
             "        return Sum(int(self) + int(o))\n"
             "    __radd__ = __add__\n"
             "def brute(a, k):\n"
             "    best = []\n"
             "    for i, x in enumerate(a):\n"
             "        best.append(x + max([0] + best[max(0, i - k):i]))\n"
             "    return max(best)\n"
             "def matches_brute():\n"
             "    for seed in range(80):\n"
             "        a = [v - 12 for v in lcg(seed % 16 + 1, seed, 25)]\n"
             "        for k in range(1, len(a) + 1):\n"
             "            if best_jump_sum(list(a), k) != brute(a, k):\n"
             "                return a, k\n"
             "    return True\n"
             "def few_compares(n, k):\n"
             "    for a in ([v - 50 for v in lcg(n, 3, 101)], list(range(n)), list(range(-n, 0)), [(-1) ** i * 9 for i in range(n)]):\n"
             "        nums = [Sum(v) for v in a]\n"
             "        Num.compares = 0\n"
             "        got = best_jump_sum(nums, k)\n"
             "        if Num.compares > 5 * n or got != brute(a, k):\n"
             "            return False\n"
             "    return True\n"
             "def big(n, k):\n"
             "    a = [v - 520 for v in lcg(n, 17, 1000)]\n"
             "    return best_jump_sum(a, k), best_jump_sum([-v - 1 for v in lcg(n, 5, 100)], k)",
       hints=["Let `best[i]` be the best sum of a pick that ends at position i. Then `best[i]` is `nums[i]` "
              "plus the largest of `best[i - k] .. best[i - 1]`, or just `nums[i]` if that largest value is "
              "not positive.",
              "You need the maximum of the last k values of `best` at every step: a sliding window maximum. "
              "Keep a deque of indices of `best` whose values fall from front to back.",
              "Drop the front when its index is less than `i - k`, read `best[dq[0]]`, compute `best[i]`, "
              "then pop from the back every index whose `best` is at most `best[i]` before appending i. The "
              "answer is the largest `best[i]`."],
       explanation="The recurrence `best[i] = nums[i] + max(0, best[i - k], ..., best[i - 1])` is a dynamic "
                   "programme whose transition is the maximum of a sliding window over its own earlier "
                   "results. Recomputing that maximum costs O(k) per position, O(nk) in all. A monotonic "
                   "deque keeps it at the front: each index joins once and leaves once, so the whole "
                   "programme is O(n) time and O(k) extra space for the deque.",
       wrong=[("looks back over the last k sums for every position",
               "def best_jump_sum(nums, k):\n"
               "    best = []\n"
               "    for i, x in enumerate(nums):\n"
               "        back = best[max(0, i - k):i]\n"
               "        best.append(x + max([0] + back))\n"
               "    return max(best)"),
              ("always extends the previous pick, even when its sum is negative",
               "from collections import deque\n"
               "\n"
               "def best_jump_sum(nums, k):\n"
               "    best, dq = [], deque()\n"
               "    for i, x in enumerate(nums):\n"
               "        if dq and dq[0] < i - k:\n"
               "            dq.popleft()\n"
               "        best.append(x + (best[dq[0]] if dq else 0))\n"
               "        while dq and best[dq[-1]] <= best[i]:\n"
               "            dq.pop()\n"
               "        dq.append(i)\n"
               "    return max(best)"),
              ("allows jumps of k + 1 places",
               "from collections import deque\n"
               "\n"
               "def best_jump_sum(nums, k):\n"
               "    best, dq = [], deque()\n"
               "    for i, x in enumerate(nums):\n"
               "        if dq and dq[0] < i - k - 1:\n"
               "            dq.popleft()\n"
               "        prev = best[dq[0]] if dq else 0\n"
               "        best.append(x + prev if dq and prev > 0 else x)\n"
               "        while dq and best[dq[-1]] <= best[i]:\n"
               "            dq.pop()\n"
               "        dq.append(i)\n"
               "    return max(best)"),
              ("returns the best sum ending at the last position",
               "from collections import deque\n"
               "\n"
               "def best_jump_sum(nums, k):\n"
               "    best, dq = [], deque()\n"
               "    for i, x in enumerate(nums):\n"
               "        if dq and dq[0] < i - k:\n"
               "            dq.popleft()\n"
               "        prev = best[dq[0]] if dq else 0\n"
               "        best.append(x + prev if dq and prev > 0 else x)\n"
               "        while dq and best[dq[-1]] <= best[i]:\n"
               "            dq.pop()\n"
               "        dq.append(i)\n"
               "    return best[-1]")]),
    # ---- Linear Search ----
    ch("dsa.lin.first_match", "searching_sorting.searching.linear_search", "First item that passes a test", "beginner",
       "Write `first_match(items, test)` that returns the index of the first item for which `test(item)` is "
       "true, or -1 if there is none. `test` is a function that returns `True` or `False`.\n\n"
       "`first_match([3, 8, 12, 5], lambda x: x > 7)` is 1.\n\n"
       "The tests count how many times `test` is called: stop as soon as you find a match, so an item at "
       "position p costs p + 1 calls.",
       "def first_match(items, test):\n"
       "    pass",
       "def first_match(items, test):\n"
       "    for i, item in enumerate(items):\n"
       "        if test(item):\n"
       "            return i                            # stop at the first item that passes\n"
       "    return -1",
       tests=[("first_match([3, 8, 12, 5], lambda x: x > 7)", 1),
              ("first_match([3, 8, 12, 5], lambda x: x > 20)", -1),
              ("first_match([], lambda x: True)", -1),
              ("first_match(['pear', 'fig', 'plum'], lambda w: len(w) == 3)", 1),
              ("first_match([0, 0, 0], lambda x: x == 0)", 0),
              ("first_match(iter([4, 9, 16]), lambda x: x % 2 == 1)", 1),
              ("calls_used(1000, 10)", (10, 11)),
              ("calls_used(1000, 999)", (999, 1000)),
              ("calls_used(1000, -1)", (-1, 1000)),
              ("big(300000)", (53234, -1))],
       setup="def lcg(n, seed, mod):\n"
             "    out, x = [], seed\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        out.append((x >> 10) % mod)\n"
             "    return out\n"
             "def calls_used(n, pos):\n"
             "    calls = [0]\n"
             "    def test(x):\n"
             "        calls[0] += 1\n"
             "        return x == pos\n"
             "    got = first_match(list(range(n)), test)\n"
             "    return got, calls[0]\n"
             "def big(n):\n"
             "    a = lcg(n, 3, 10 ** 6)\n"
             "    return first_match(a, lambda x: x > 999990), first_match(a, lambda x: x < 0)",
       hints=["Loop over the items with `enumerate`, so you have both the index and the item.",
              "Return the index as soon as `test(item)` is true; there is no need to look further.",
              "Only after the loop has looked at every item do you know there is no match: return -1 there."],
       explanation="This is linear search with a condition instead of an equality test. It works on any "
                   "iterable, even one you can read only once, because it never goes back. Finding the item "
                   "at position p calls `test` p + 1 times, and a missing item costs one call per item: O(n) "
                   "in the worst case. The same idea in one line is `next((i for i, x in enumerate(items) if "
                   "test(x)), -1)`.",
       wrong=[("collects every match and takes the first",
               "def first_match(items, test):\n"
               "    hits = [i for i, item in enumerate(items) if test(item)]\n"
               "    return hits[0] if hits else -1"),
              ("keeps going and returns the last match",
               "def first_match(items, test):\n"
               "    found = -1\n"
               "    for i, item in enumerate(items):\n"
               "        if test(item):\n"
               "            found = i\n"
               "    return found"),
              ("returns -1 as soon as the first item fails",
               "def first_match(items, test):\n"
               "    for i, item in enumerate(items):\n"
               "        if test(item):\n"
               "            return i\n"
               "        else:\n"
               "            return -1\n"
               "    return -1"),
              ("returns the item instead of its index",
               "def first_match(items, test):\n"
               "    for item in items:\n"
               "        if test(item):\n"
               "            return item\n"
               "    return -1")]),
    ch("dsa.lin.first_common", "searching_sorting.searching.linear_search", "First value that is also in another list", "beginner",
       "Write `first_common(a, b)` that returns the first value in `a` (scanning `a` from the start) that "
       "also appears somewhere in `b`, or `None` if there is none. The values are integers.\n\n"
       "`first_common([5, 1, 7, 3], [3, 7, 9])` is 7.\n\n"
       "The tests count equality and order comparisons (`==`, `!=`, `<`, `<=`, `>`, `>=`) between values and "
       "allow at most 2 per value in `a` and `b` together, so searching the list `b` once for every value of "
       "`a` is too slow.",
       "def first_common(a, b):\n"
       "    pass",
       "def first_common(a, b):\n"
       "    seen = set(b)                               # one hash lookup per value of a instead of a scan of b\n"
       "    for x in a:\n"
       "        if x in seen:\n"
       "            return x\n"
       "    return None",
       tests=[("first_common([5, 1, 7, 3], [3, 7, 9])", 7),
              ("first_common([1, 2], [3, 4])", None),
              ("first_common([], [1])", None),
              ("first_common([4, 4, 2], [2, 4])", 4),
              ("first_common([8, 6, 6], [6, 6, 6])", 6),
              ("first_common([-3, 0, 3], [0, -3])", -3),
              ("few_compares(3000, 2000)", True),
              ("few_compares(2000, 3000)", True),
              ("matches_brute()", True),
              ("big(200000)", (400010, 663665, None))],
       setup="def lcg(n, seed, mod):\n"
             "    out, x = [], seed\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        out.append((x >> 10) % mod)\n"
             "    return out\n"
             "class Val(int):\n"
             "    \"\"\"An int that counts comparisons in Val.compares; hashing stays free.\"\"\"\n"
             "    compares = 0\n"
             "    __hash__ = int.__hash__\n"
             "    def __eq__(self, o):\n"
             "        Val.compares += 1\n"
             "        return int.__eq__(self, o)\n"
             "    def __ne__(self, o):\n"
             "        Val.compares += 1\n"
             "        return int.__ne__(self, o)\n"
             "    def __lt__(self, o):\n"
             "        Val.compares += 1\n"
             "        return int.__lt__(self, o)\n"
             "    def __le__(self, o):\n"
             "        Val.compares += 1\n"
             "        return int.__le__(self, o)\n"
             "    def __gt__(self, o):\n"
             "        Val.compares += 1\n"
             "        return int.__gt__(self, o)\n"
             "    def __ge__(self, o):\n"
             "        Val.compares += 1\n"
             "        return int.__ge__(self, o)\n"
             "def brute(a, b):\n"
             "    for x in a:\n"
             "        if x in b:\n"
             "            return x\n"
             "    return None\n"
             "def few_compares(n, m):\n"
             "    a = [Val(v) for v in lcg(n, 7, 10 ** 6)]\n"
             "    b = [Val(v + 10 ** 6) for v in lcg(m, 8, 10 ** 6)]      # no value of b is in a ...\n"
             "    b[m // 2] = Val(int(a[n - 5]))                         # ... except this one\n"
             "    Val.compares = 0\n"
             "    got = first_common(a, b)\n"
             "    return got == int(a[n - 5]) and Val.compares <= 2 * (n + m)\n"
             "def matches_brute():\n"
             "    for seed in range(60):\n"
             "        a, b = lcg(seed % 9, seed, 12), lcg(seed % 7, seed + 100, 12)\n"
             "        if first_common(list(a), list(b)) != brute(a, b):\n"
             "            return a, b\n"
             "    return True\n"
             "def big(n):\n"
             "    a, b = lcg(n, 21, 10 ** 9), lcg(n, 22, 10 ** 9)\n"
             "    return first_common(a, b), first_common(a, [a[-1]]), first_common(a, [-1])",
       hints=["For each value of `a`, in order, you need to know quickly whether it is in `b`.",
              "`x in b` scans the whole list `b` when x is missing. Build a set from `b` once, before the "
              "loop.",
              "Loop over `a` and return the first value that is in the set; return `None` after the loop."],
       explanation="`x in b` on a list is itself a linear search, so doing it for every value of `a` costs up "
                   "to len(a) * len(b) comparisons. A set built once from `b` answers each membership "
                   "question by hashing, with an equality check only when the hashes match, so the whole "
                   "function is O(len(a) + len(b)) on average. The order of the answer still comes from "
                   "scanning `a` from the start.",
       wrong=[("searches the list b for every value of a",
               "def first_common(a, b):\n"
               "    for x in a:\n"
               "        if x in b:\n"
               "            return x\n"
               "    return None"),
              ("returns the first value of b that is in a",
               "def first_common(a, b):\n"
               "    seen = set(a)\n"
               "    for x in b:\n"
               "        if x in seen:\n"
               "            return x\n"
               "    return None"),
              ("intersects two sets and takes any common value",
               "def first_common(a, b):\n"
               "    both = set(a) & set(b)\n"
               "    return min(both) if both else None"),
              ("sorts b and binary searches it",
               "import bisect\n"
               "\n"
               "def first_common(a, b):\n"
               "    s = sorted(b)\n"
               "    for x in a:\n"
               "        i = bisect.bisect_left(s, x)\n"
               "        if i < len(s) and s[i] == x:\n"
               "            return x\n"
               "    return None")]),
    ch("dsa.lin.min_and_max", "searching_sorting.searching.linear_search", "Minimum and maximum in fewer comparisons", "intermediate",
       "Write `min_and_max(a)` that returns the pair `(smallest, largest)` of a non-empty list of numbers.\n\n"
       "`min_and_max([4, 9, 1, 7])` is `(1, 9)`.\n\n"
       "The tests count order comparisons (`<`, `<=`, `>`, `>=`, and those inside `min`, `max` and `sorted`) "
       "and allow at most 3 * (n // 2) for n values, so calling `min` and then `max` (2n - 2 comparisons) is "
       "too slow.",
       "def min_and_max(a):\n"
       "    pass",
       "def min_and_max(a):\n"
       "    n = len(a)\n"
       "    if n % 2:\n"
       "        lo = hi = a[0]\n"
       "        start = 1\n"
       "    else:\n"
       "        lo, hi = (a[0], a[1]) if a[0] < a[1] else (a[1], a[0])\n"
       "        start = 2\n"
       "    for i in range(start, n - 1, 2):\n"
       "        x, y = a[i], a[i + 1]\n"
       "        small, big = (x, y) if x < y else (y, x)   # 1 comparison inside the pair\n"
       "        if small < lo:                              # only the smaller can be a new minimum\n"
       "            lo = small\n"
       "        if big > hi:                                # only the larger can be a new maximum\n"
       "            hi = big\n"
       "    return lo, hi",
       tests=[("min_and_max([4, 9, 1, 7])", (1, 9)),
              ("min_and_max([5])", (5, 5)),
              ("min_and_max([2, 1])", (1, 2)),
              ("min_and_max([3, 3, 3])", (3, 3)),
              ("min_and_max([-2, 8, 0, -9, 8])", (-9, 8)),
              ("min_and_max([1.5, -0.5, 2.25])", (-0.5, 2.25)),
              ("matches_builtin()", True),
              ("few_compares(1000)", True),
              ("few_compares(1001)", True),
              ("big(300000)", ((7, 2097149), (7, 2097149)))],
       setup="def lcg(n, seed, mod):\n"
             "    out, x = [], seed\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        out.append((x >> 10) % mod)\n"
             "    return out\n"
             "class Num(int):\n"
             "    \"\"\"An int that counts order comparisons (<, <=, >, >=) in Num.compares.\"\"\"\n"
             "    compares = 0\n"
             "    def __lt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__lt__(self, o)\n"
             "    def __le__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__le__(self, o)\n"
             "    def __gt__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__gt__(self, o)\n"
             "    def __ge__(self, o):\n"
             "        Num.compares += 1\n"
             "        return int.__ge__(self, o)\n"
             "def matches_builtin():\n"
             "    for seed in range(80):\n"
             "        a = lcg(seed % 11 + 1, seed, 20)\n"
             "        if min_and_max(list(a)) != (min(a), max(a)):\n"
             "            return a\n"
             "    return True\n"
             "def few_compares(n):\n"
             "    for a in (list(range(n)), list(range(n, 0, -1)), lcg(n, 5, 1000), [4] * n):\n"
             "        nums = [Num(v) for v in a]\n"
             "        Num.compares = 0\n"
             "        got = min_and_max(nums)\n"
             "        if got != (min(a), max(a)) or Num.compares > 3 * (n // 2):\n"
             "            return False\n"
             "    return True\n"
             "def big(n):\n"
             "    a = lcg(n, 12, 10 ** 9)\n"
             "    return min_and_max(a), min_and_max(a[:n - 1])",
       hints=["Take the values two at a time. Compare the two values of a pair with each other first.",
              "The smaller of the pair can only be a new minimum, and the larger can only be a new maximum, "
              "so each needs only one more comparison: 3 per pair instead of 4.",
              "Start with the first value as both minimum and maximum if n is odd, or with the first pair "
              "(sorted by one comparison) if n is even, then go through the remaining pairs."],
       explanation="Two separate scans cost (n - 1) + (n - 1) = 2n - 2 comparisons. Comparing in pairs costs "
                   "3 per pair: for n even, 1 for the first pair and 3 for each of the other n/2 - 1 pairs, "
                   "3n/2 - 2 in all; for n odd, 3(n - 1)/2. That is about 25% fewer. The skipped comparisons "
                   "could never change the answer: the larger of a pair is never the overall minimum unless "
                   "the two are equal.",
       wrong=[("calls min and then max",
               "def min_and_max(a):\n"
               "    return min(a), max(a)"),
              ("sorts the list and takes both ends",
               "def min_and_max(a):\n"
               "    s = sorted(a)\n"
               "    return s[0], s[-1]"),
              ("compares both values of every pair with both the minimum and the maximum",
               "def min_and_max(a):\n"
               "    lo = hi = a[0]\n"
               "    for i in range(1, len(a) - 1, 2):\n"
               "        for v in (a[i], a[i + 1]):\n"
               "            if v < lo:\n"
               "                lo = v\n"
               "            if v > hi:\n"
               "                hi = v\n"
               "    if len(a) % 2 == 0 and len(a) > 1:\n"
               "        lo, hi = min(lo, a[-1]), max(hi, a[-1])\n"
               "    return lo, hi"),
              ("forgets the last value when n is even",
               "def min_and_max(a):\n"
               "    lo = hi = a[0]\n"
               "    for i in range(1, len(a) - 1, 2):\n"
               "        x, y = a[i], a[i + 1]\n"
               "        small, big = (x, y) if x < y else (y, x)\n"
               "        if small < lo:\n"
               "            lo = small\n"
               "        if big > hi:\n"
               "            hi = big\n"
               "    return lo, hi")]),
    # ---- Binary Search ----
    ch("dsa.bin.closest_value", "searching_sorting.searching.binary_search", "Closest value in a sorted list", "beginner",
       "`a` is a non-empty list of numbers sorted from smallest to largest. Write `closest(a, x)` that "
       "returns the value in `a` nearest to `x`. If two values are equally near, return the smaller one.\n\n"
       "`closest([1, 4, 9, 15], 11)` is 9, and `closest([1, 4, 9, 15], 12)` is 9 as well (9 and 15 are both 3 "
       "away).\n\n"
       "The tests also pass a read-only sequence that supports only `len(a)`, `a[i]` (and slices) and `for` "
       "loops, and counts every item read. A search may read at most `2 * len(a).bit_length() + 4` items, so "
       "scanning the list is too slow.",
       "def closest(a, x):\n"
       "    pass",
       "def closest(a, x):\n"
       "    lo, hi = 0, len(a)                          # find the first index whose value is >= x\n"
       "    while lo < hi:\n"
       "        mid = (lo + hi) // 2\n"
       "        if a[mid] < x:\n"
       "            lo = mid + 1\n"
       "        else:\n"
       "            hi = mid\n"
       "    if lo == 0:\n"
       "        return a[0]\n"
       "    if lo == len(a):\n"
       "        return a[-1]\n"
       "    before, after = a[lo - 1], a[lo]            # x lies between these two neighbours\n"
       "    return before if x - before <= after - x else after",
       tests=[("closest([1, 4, 9, 15], 11)", 9),
              ("closest([1, 4, 9, 15], 12)", 9),
              ("closest([1, 4, 9, 15], -5)", 1),
              ("closest([1, 4, 9, 15], 100)", 15),
              ("closest([1, 4, 9, 15], 9)", 9),
              ("closest([7], 3)", 7),
              ("closest([2, 2, 2, 8], 5)", 2),
              ("matches_brute()", True),
              ("few_reads(100000)", True),
              ("big(300000)", [1, 123455, 1999988, 999998])],
       setup="class Probe:\n"
             "    \"\"\"A read-only sequence that counts reads in Probe.reads: len(a), a[i], slices and iteration.\"\"\"\n"
             "    reads = 0\n"
             "    def __init__(self, data):\n"
             "        self._d = list(data)\n"
             "    def __len__(self):\n"
             "        return len(self._d)\n"
             "    def __getitem__(self, i):\n"
             "        if isinstance(i, slice):\n"
             "            part = self._d[i]\n"
             "            Probe.reads += len(part)\n"
             "            return part\n"
             "        Probe.reads += 1\n"
             "        return self._d[i]\n"
             "def lcg(n, seed, mod):\n"
             "    out, x = [], seed\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        out.append((x >> 10) % mod)\n"
             "    return out\n"
             "import bisect\n"
             "def brute(a, x):\n"
             "    return min(a, key=lambda v: (abs(v - x), v))\n"
             "def matches_brute():\n"
             "    for seed in range(60):\n"
             "        a = sorted(lcg(seed % 12 + 1, seed, 30))\n"
             "        for x in range(-3, 34):\n"
             "            if closest(list(a), x) != brute(a, x):\n"
             "                return a, x\n"
             "    return True\n"
             "def near(data, x):\n"
             "    i = bisect.bisect_left(data, x)\n"
             "    return min(data[max(0, i - 1):i + 1], key=lambda v: (abs(v - x), v))\n"
             "def few_reads(n):\n"
             "    data = sorted(lcg(n, 4, 10 ** 7))\n"
             "    seq = Probe(data)\n"
             "    limit = 2 * n.bit_length() + 4\n"
             "    for x in lcg(200, 9, 10 ** 7) + [-1, 10 ** 8]:\n"
             "        Probe.reads = 0\n"
             "        got = closest(seq, x)\n"
             "        if Probe.reads > limit or got != near(data, x):\n"
             "            return False, x\n"
             "    return True\n"
             "def big(n):\n"
             "    a = sorted(lcg(n, 5, 2000000))\n"
             "    return [closest(a, x) for x in (0, 123456, 1999999, 1000000)]",
       hints=["Find the first index whose value is at least x, with a lower-bound binary search.",
              "The closest value is either at that index or just before it. Check both, taking care when the "
              "index is 0 or `len(a)`.",
              "Compare `x - before` with `after - x`; on a tie, return `before`, the smaller value."],
       explanation="The lower bound splits the list into values below x and values at least x, so the nearest "
                   "value is one of the two neighbours of that boundary. The search reads about log2 n items "
                   "and then two more, against n for a scan. Ties go to the smaller value because `x - before "
                   "<= after - x` picks `before` when the distances are equal.",
       wrong=[("scans the whole list",
               "def closest(a, x):\n"
               "    best = a[0]\n"
               "    for v in a:\n"
               "        if abs(v - x) < abs(best - x):\n"
               "            best = v\n"
               "    return best"),
              ("returns the larger value on a tie",
               "def closest(a, x):\n"
               "    lo, hi = 0, len(a)\n"
               "    while lo < hi:\n"
               "        mid = (lo + hi) // 2\n"
               "        if a[mid] < x:\n"
               "            lo = mid + 1\n"
               "        else:\n"
               "            hi = mid\n"
               "    if lo == 0:\n"
               "        return a[0]\n"
               "    if lo == len(a):\n"
               "        return a[-1]\n"
               "    before, after = a[lo - 1], a[lo]\n"
               "    return before if x - before < after - x else after"),
              ("returns the value at the insertion point without checking the one before it",
               "def closest(a, x):\n"
               "    lo, hi = 0, len(a)\n"
               "    while lo < hi:\n"
               "        mid = (lo + hi) // 2\n"
               "        if a[mid] < x:\n"
               "            lo = mid + 1\n"
               "        else:\n"
               "            hi = mid\n"
               "    return a[min(lo, len(a) - 1)]"),
              ("forgets that x can be beyond the last value",
               "def closest(a, x):\n"
               "    lo, hi = 0, len(a)\n"
               "    while lo < hi:\n"
               "        mid = (lo + hi) // 2\n"
               "        if a[mid] < x:\n"
               "            lo = mid + 1\n"
               "        else:\n"
               "            hi = mid\n"
               "    if lo == 0:\n"
               "        return a[0]\n"
               "    before, after = a[lo - 1], a[lo]\n"
               "    return before if x - before <= after - x else after")]),
    ch("dsa.bin.first_last", "searching_sorting.searching.binary_search", "First and last position of a value", "intermediate",
       "`a` is a list sorted from smallest to largest, possibly with repeated values. Write `first_last(a, "
       "x)` that returns the pair `(first, last)` of the first and last indices holding `x`, or `(-1, -1)` if "
       "`x` is not there.\n\n"
       "`first_last([2, 4, 4, 4, 7], 4)` is `(1, 3)`.\n\n"
       "The tests also pass a read-only sequence that supports only `len(a)`, `a[i]` (and slices) and `for` "
       "loops, and counts every item read. A search may read at most `4 * len(a).bit_length() + 6` items, so "
       "finding one copy and walking left and right from it is too slow when there are many copies.",
       "def first_last(a, x):\n"
       "    pass",
       "def first_last(a, x):\n"
       "    def bound(strict):\n"
       "        lo, hi = 0, len(a)                      # half-open interval [lo, hi)\n"
       "        while lo < hi:\n"
       "            mid = (lo + hi) // 2\n"
       "            if a[mid] < x or (not strict and a[mid] == x):\n"
       "                lo = mid + 1\n"
       "            else:\n"
       "                hi = mid\n"
       "        return lo\n"
       "    first = bound(True)                         # first index with a value >= x\n"
       "    if first == len(a) or a[first] != x:\n"
       "        return (-1, -1)\n"
       "    return (first, bound(False) - 1)            # first index with a value > x, minus one",
       tests=[("first_last([2, 4, 4, 4, 7], 4)", (1, 3)),
              ("first_last([2, 4, 4, 4, 7], 5)", (-1, -1)),
              ("first_last([2, 4, 4, 4, 7], 2)", (0, 0)),
              ("first_last([2, 4, 4, 4, 7], 7)", (4, 4)),
              ("first_last([], 1)", (-1, -1)),
              ("first_last([3, 3, 3], 3)", (0, 2)),
              ("first_last([1, 2, 3], 0)", (-1, -1)),
              ("matches_brute()", True),
              ("few_reads(100000)", True),
              ("big(300000)", ((0, 301), (150221, 150505), (299706, 299999), (-1, -1)))],
       setup="class Probe:\n"
             "    \"\"\"A read-only sequence that counts reads in Probe.reads: len(a), a[i], slices and iteration.\"\"\"\n"
             "    reads = 0\n"
             "    def __init__(self, data):\n"
             "        self._d = list(data)\n"
             "    def __len__(self):\n"
             "        return len(self._d)\n"
             "    def __getitem__(self, i):\n"
             "        if isinstance(i, slice):\n"
             "            part = self._d[i]\n"
             "            Probe.reads += len(part)\n"
             "            return part\n"
             "        Probe.reads += 1\n"
             "        return self._d[i]\n"
             "def lcg(n, seed, mod):\n"
             "    out, x = [], seed\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        out.append((x >> 10) % mod)\n"
             "    return out\n"
             "def brute(a, x):\n"
             "    idx = [i for i, v in enumerate(a) if v == x]\n"
             "    return (idx[0], idx[-1]) if idx else (-1, -1)\n"
             "def matches_brute():\n"
             "    for seed in range(60):\n"
             "        a = sorted(lcg(seed % 14, seed, 6))\n"
             "        for x in range(-1, 8):\n"
             "            if first_last(list(a), x) != brute(a, x):\n"
             "                return a, x\n"
             "    return True\n"
             "def few_reads(n):\n"
             "    for data in ([5] * n, sorted(lcg(n, 3, 50)), list(range(n))):\n"
             "        seq = Probe(data)\n"
             "        limit = 4 * n.bit_length() + 6\n"
             "        for x in (5, 0, 25, 49, n - 1, -1, n + 3):\n"
             "            Probe.reads = 0\n"
             "            got = first_last(seq, x)\n"
             "            if Probe.reads > limit:\n"
             "                return False, x\n"
             "    return True\n"
             "def big(n):\n"
             "    a = sorted(lcg(n, 8, 1000))\n"
             "    return first_last(a, 0), first_last(a, 500), first_last(a, 999), first_last(a, 1000)",
       hints=["Use two binary searches with a half-open interval: one for the first index whose value is at "
              "least x, and one for the first index whose value is greater than x.",
              "If the first search ends at `len(a)`, or the value there is not x, then x is missing.",
              "The last copy is one before the second search's answer."],
       explanation="Lower bound and upper bound each take about log2 n reads, whatever the number of copies, "
                   "so the pair costs O(log n). Finding one copy and stepping outwards costs O(log n + k) for "
                   "k copies, which is O(n) when most of the list is x. The count of x is `upper - lower`, so "
                   "the same two searches answer 'how many times does x appear?'.",
       wrong=[("finds one copy, then walks left and right",
               "def first_last(a, x):\n"
               "    lo, hi = 0, len(a) - 1\n"
               "    while lo <= hi:\n"
               "        mid = (lo + hi) // 2\n"
               "        if a[mid] == x:\n"
               "            first = last = mid\n"
               "            while first > 0 and a[first - 1] == x:\n"
               "                first -= 1\n"
               "            while last < len(a) - 1 and a[last + 1] == x:\n"
               "                last += 1\n"
               "            return (first, last)\n"
               "        if a[mid] < x:\n"
               "            lo = mid + 1\n"
               "        else:\n"
               "            hi = mid - 1\n"
               "    return (-1, -1)"),
              ("returns the upper bound itself as the last index",
               "import bisect\n"
               "\n"
               "def first_last(a, x):\n"
               "    first = bisect.bisect_left(a, x)\n"
               "    if first == len(a) or a[first] != x:\n"
               "        return (-1, -1)\n"
               "    return (first, bisect.bisect_right(a, x))"),
              ("never checks that x is actually there",
               "import bisect\n"
               "\n"
               "def first_last(a, x):\n"
               "    return (bisect.bisect_left(a, x), bisect.bisect_right(a, x) - 1)"),
              ("returns any copy as both first and last",
               "def first_last(a, x):\n"
               "    lo, hi = 0, len(a) - 1\n"
               "    while lo <= hi:\n"
               "        mid = (lo + hi) // 2\n"
               "        if a[mid] == x:\n"
               "            return (mid, mid)\n"
               "        if a[mid] < x:\n"
               "            lo = mid + 1\n"
               "        else:\n"
               "            hi = mid - 1\n"
               "    return (-1, -1)")]),
    ch("dsa.bin.search_rotated", "searching_sorting.searching.binary_search", "Search a rotated sorted list", "intermediate",
       "A list of distinct numbers was sorted and then rotated: some items from the front were moved, in "
       "order, to the back. For example `[3, 9, 15, 22, 40, 52]` rotated by 4 is `[40, 52, 3, 9, 15, 22]`. "
       "Write `search_rotated(a, target)` that returns the index of `target`, or -1 if it is not there.\n\n"
       "`search_rotated([40, 52, 3, 9, 15, 22], 9)` is 3.\n\n"
       "The tests also pass a read-only sequence that supports only `len(a)`, `a[i]` (and slices) and `for` "
       "loops, and counts every item read. A search may read at most `6 * len(a).bit_length() + 6` items, so "
       "scanning, or finding the rotation point by scanning, is too slow.",
       "def search_rotated(a, target):\n"
       "    pass",
       "def search_rotated(a, target):\n"
       "    lo, hi = 0, len(a) - 1\n"
       "    while lo <= hi:\n"
       "        mid = (lo + hi) // 2\n"
       "        m = a[mid]\n"
       "        if m == target:\n"
       "            return mid\n"
       "        first, last = a[lo], a[hi]\n"
       "        if first <= m:                          # a[lo..mid] is in order\n"
       "            if first <= target < m:\n"
       "                hi = mid - 1\n"
       "            else:\n"
       "                lo = mid + 1\n"
       "        else:                                   # a[mid..hi] is in order\n"
       "            if m < target <= last:\n"
       "                lo = mid + 1\n"
       "            else:\n"
       "                hi = mid - 1\n"
       "    return -1",
       tests=[("search_rotated([40, 52, 3, 9, 15, 22], 9)", 3),
              ("search_rotated([40, 52, 3, 9, 15, 22], 52)", 1),
              ("search_rotated([40, 52, 3, 9, 15, 22], 10)", -1),
              ("search_rotated([4, 5, 6, 7, 0, 1, 2], 0)", 4),
              ("search_rotated([1], 1)", 0),
              ("search_rotated([], 5)", -1),
              ("search_rotated([5, 1, 3], 5)", 0),
              ("matches_index()", True),
              ("few_reads(100000)", True),
              ("big(300000)", (200000, 199999, -1, 200388))],
       setup="class Probe:\n"
             "    \"\"\"A read-only sequence that counts reads in Probe.reads: len(a), a[i], slices and iteration.\"\"\"\n"
             "    reads = 0\n"
             "    def __init__(self, data):\n"
             "        self._d = list(data)\n"
             "    def __len__(self):\n"
             "        return len(self._d)\n"
             "    def __getitem__(self, i):\n"
             "        if isinstance(i, slice):\n"
             "            part = self._d[i]\n"
             "            Probe.reads += len(part)\n"
             "            return part\n"
             "        Probe.reads += 1\n"
             "        return self._d[i]\n"
             "def lcg(n, seed, mod):\n"
             "    out, x = [], seed\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        out.append((x >> 10) % mod)\n"
             "    return out\n"
             "def matches_index():\n"
             "    base = [2, 5, 8, 13, 21, 34, 55, 89]\n"
             "    for size in range(len(base) + 1):\n"
             "        part = base[:size]\n"
             "        for k in range(max(size, 1)):\n"
             "            a = part[k:] + part[:k]\n"
             "            for t in range(0, 92):\n"
             "                want = a.index(t) if t in a else -1\n"
             "                if search_rotated(list(a), t) != want:\n"
             "                    return a, t\n"
             "    return True\n"
             "def few_reads(n):\n"
             "    base = list(range(0, 3 * n, 3))\n"
             "    limit = 6 * n.bit_length() + 6\n"
             "    for k in (0, 1, n // 3, n - 1):\n"
             "        data = base[k:] + base[:k]\n"
             "        seq = Probe(data)\n"
             "        for t in (data[0], data[-1], data[n // 2], 3 * (n // 7), 1, -3, 3 * n):\n"
             "            Probe.reads = 0\n"
             "            got = search_rotated(seq, t)\n"
             "            want = data.index(t) if 0 <= t < 3 * n and t % 3 == 0 else -1\n"
             "            if got != want or Probe.reads > limit:\n"
             "                return False, k, t\n"
             "    return True\n"
             "def big(n):\n"
             "    base = list(range(1, 2 * n, 2))\n"
             "    a = base[n // 3:] + base[:n // 3]\n"
             "    return search_rotated(a, 1), search_rotated(a, 2 * n - 1), search_rotated(a, 4), search_rotated(a, 777)",
       hints=["At every step at least one half of `a[lo..hi]` is in sorted order. Compare `a[lo]` with "
              "`a[mid]` to find out which.",
              "If the left half `a[lo..mid]` is in order and `a[lo] <= target < a[mid]`, the target can only "
              "be on the left; otherwise it can only be on the right.",
              "If instead the right half `a[mid..hi]` is in order, check `a[mid] < target <= a[hi]` the same "
              "way. Use `<=` when comparing `a[lo]` with `a[mid]`, because they are the same item when `lo == "
              "mid`."],
       explanation="A rotated sorted list is two sorted runs. Whatever `mid` is, one of `a[lo..mid]` and "
                   "`a[mid..hi]` lies inside a single run and so is sorted, and its first and last values "
                   "tell you whether the target can be inside it. Each step still discards half the interval, "
                   "so the search is O(log n). Finding the rotation point by scanning first costs O(n).",
       wrong=[("scans the list",
               "def search_rotated(a, target):\n"
               "    for i in range(len(a)):\n"
               "        if a[i] == target:\n"
               "            return i\n"
               "    return -1"),
              ("searches as if the list were not rotated",
               "def search_rotated(a, target):\n"
               "    lo, hi = 0, len(a) - 1\n"
               "    while lo <= hi:\n"
               "        mid = (lo + hi) // 2\n"
               "        if a[mid] == target:\n"
               "            return mid\n"
               "        if a[mid] < target:\n"
               "            lo = mid + 1\n"
               "        else:\n"
               "            hi = mid - 1\n"
               "    return -1"),
              ("uses < instead of <= to decide that the left half is in order",
               "def search_rotated(a, target):\n"
               "    lo, hi = 0, len(a) - 1\n"
               "    while lo <= hi:\n"
               "        mid = (lo + hi) // 2\n"
               "        if a[mid] == target:\n"
               "            return mid\n"
               "        if a[lo] < a[mid]:\n"
               "            if a[lo] <= target < a[mid]:\n"
               "                hi = mid - 1\n"
               "            else:\n"
               "                lo = mid + 1\n"
               "        else:\n"
               "            if a[mid] < target <= a[hi]:\n"
               "                lo = mid + 1\n"
               "            else:\n"
               "                hi = mid - 1\n"
               "    return -1"),
              ("finds the rotation point by scanning, then binary searches",
               "import bisect\n"
               "\n"
               "def search_rotated(a, target):\n"
               "    n = len(a)\n"
               "    k = 0\n"
               "    while k + 1 < n and a[k] < a[k + 1]:\n"
               "        k += 1\n"
               "    start = (k + 1) % n if n else 0\n"
               "    order = [a[(start + i) % n] for i in range(n)]\n"
               "    i = bisect.bisect_left(order, target)\n"
               "    if i < n and order[i] == target:\n"
               "        return (start + i) % n\n"
               "    return -1")]),
    # ---- Binary Search on the Answer ----
    ch("dsa.bsa.min_capacity", "searching_sorting.searching.binary_search_answer", "Smallest ship capacity", "intermediate",
       "Packages with positive whole-number weights `weights` must be shipped in the given order. Each day "
       "the ship loads packages from the front of the queue until the next one would take the total over its "
       "capacity. Write `min_capacity(weights, days)` that returns the smallest whole-number capacity that "
       "ships every package within `days` days. `days` is at least 1.\n\n"
       "`min_capacity([3, 2, 2, 4, 1, 4], 3)` is 6: the days carry [3, 2], [2, 4] and [1, 4].\n\n"
       "The tests also pass a read-only sequence that supports only `len(a)`, `a[i]` (and slices) and `for` "
       "loops, and counts every item read. With n packages and total weight W, a call may read at most "
       "`(W.bit_length() + 4) * n` items, so trying every capacity one by one is too slow.",
       "def min_capacity(weights, days):\n"
       "    pass",
       "def min_capacity(weights, days):\n"
       "    def fits(cap):                              # can capacity cap do it within days?\n"
       "        used, load = 1, 0\n"
       "        for w in weights:\n"
       "            if load + w > cap:\n"
       "                used, load = used + 1, 0\n"
       "            load += w\n"
       "        return used <= days\n"
       "    lo, hi = max(weights), sum(weights)         # hi always works; below lo never does\n"
       "    while lo < hi:\n"
       "        mid = (lo + hi) // 2\n"
       "        if fits(mid):\n"
       "            hi = mid\n"
       "        else:\n"
       "            lo = mid + 1\n"
       "    return lo",
       tests=[("min_capacity([3, 2, 2, 4, 1, 4], 3)", 6),
              ("min_capacity([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 5)", 15),
              ("min_capacity([1, 2, 3, 1, 1], 4)", 3),
              ("min_capacity([7], 1)", 7),
              ("min_capacity([5, 5, 5], 1)", 15),
              ("min_capacity([5, 5, 5], 10)", 5),
              ("matches_brute()", True),
              ("few_reads(2000)", True),
              ("big(200000)", [95736379805, 13676890234, 96068913])],
       setup="class Probe:\n"
             "    \"\"\"A read-only sequence that counts reads in Probe.reads: len(a), a[i], slices and iteration.\n"
             "    Once Probe.reads passes Probe.cap it raises ReadLimit, so a slow search stops early.\"\"\"\n"
             "    reads, cap = 0, None\n"
             "    def __init__(self, data):\n"
             "        self._d = list(data)\n"
             "    def __len__(self):\n"
             "        return len(self._d)\n"
             "    def __getitem__(self, i):\n"
             "        if isinstance(i, slice):\n"
             "            part = self._d[i]\n"
             "            Probe.reads += len(part)\n"
             "        else:\n"
             "            Probe.reads += 1\n"
             "            part = self._d[i]\n"
             "        if Probe.cap is not None and Probe.reads > Probe.cap:\n"
             "            raise ReadLimit(Probe.reads)\n"
             "        return part\n"
             "class ReadLimit(Exception):\n"
             "    pass\n"
             "def lcg(n, seed, mod):\n"
             "    out, x = [], seed\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        out.append((x >> 10) % mod)\n"
             "    return out\n"
             "def days_for(ws, cap):\n"
             "    used, load = 1, 0\n"
             "    for w in ws:\n"
             "        if load + w > cap:\n"
             "            used, load = used + 1, 0\n"
             "        load += w\n"
             "    return used\n"
             "def brute(ws, days):\n"
             "    cap = max(ws)\n"
             "    while days_for(ws, cap) > days:\n"
             "        cap += 1\n"
             "    return cap\n"
             "def matches_brute():\n"
             "    for seed in range(80):\n"
             "        ws = [w + 1 for w in lcg(seed % 9 + 1, seed, 12)]\n"
             "        for days in range(1, len(ws) + 2):\n"
             "            if min_capacity(list(ws), days) != brute(ws, days):\n"
             "                return ws, days\n"
             "    return True\n"
             "def few_reads(n):\n"
             "    for seed, days in ((3, 2), (4, 17), (5, n)):\n"
             "        ws = [w + 1 for w in lcg(n, seed, 100000)]\n"
             "        limit = (sum(ws).bit_length() + 4) * n\n"
             "        Probe.reads, Probe.cap = 0, limit\n"
             "        try:\n"
             "            got = min_capacity(Probe(ws), days)\n"
             "        except ReadLimit:\n"
             "            return False, days\n"
             "        finally:\n"
             "            Probe.cap = None\n"
             "        if Probe.reads > limit or days_for(ws, got) > days or (got > max(ws) and days_for(ws, got - 1) <= days):\n"
             "            return False, days\n"
             "    return True\n"
             "def big(n):\n"
             "    ws = [w + 1 for w in lcg(n, 9, 1000000)]\n"
             "    return [min_capacity(ws, d) for d in (1, 7, 1000)]",
       hints=["The answer lies between `max(weights)` (every package must fit) and `sum(weights)` (one day "
              "for everything).",
              "Write `fits(cap)`: walk the weights once, starting a new day when the next package would "
              "overflow, and compare the number of days with `days`.",
              "If a capacity fits, every larger one fits too. Binary search for the first capacity that fits."],
       explanation="Larger capacities never need more days, so `fits` is false up to some capacity and true "
                   "from there on. Binary search over `[max(weights), sum(weights)]` finds the first true "
                   "capacity with about `log2 W` checks, each one pass over the n weights: O(n log W) in all. "
                   "Starting below `max(weights)` would let `fits` accept a capacity that cannot carry the "
                   "heaviest package.",
       wrong=[("tries every capacity from the heaviest package upwards",
               "def min_capacity(weights, days):\n"
               "    cap = max(weights)\n"
               "    while True:\n"
               "        used, load = 1, 0\n"
               "        for w in weights:\n"
               "            if load + w > cap:\n"
               "                used, load = used + 1, 0\n"
               "            load += w\n"
               "        if used <= days:\n"
               "            return cap\n"
               "        cap += 1"),
              ("starts the search at 1, so a capacity below the heaviest package can pass",
               "def min_capacity(weights, days):\n"
               "    def fits(cap):\n"
               "        used, load = 1, 0\n"
               "        for w in weights:\n"
               "            if load + w > cap:\n"
               "                used, load = used + 1, 0\n"
               "            load += w\n"
               "        return used <= days\n"
               "    lo, hi = 1, sum(weights)\n"
               "    while lo < hi:\n"
               "        mid = (lo + hi) // 2\n"
               "        if fits(mid):\n"
               "            hi = mid\n"
               "        else:\n"
               "            lo = mid + 1\n"
               "    return lo"),
              ("starts a new day only when the load goes over, so a day can carry too much",
               "def min_capacity(weights, days):\n"
               "    def fits(cap):\n"
               "        used, load = 1, 0\n"
               "        for w in weights:\n"
               "            load += w\n"
               "            if load > cap + w:\n"
               "                used, load = used + 1, w\n"
               "        return used <= days\n"
               "    lo, hi = max(weights), sum(weights)\n"
               "    while lo < hi:\n"
               "        mid = (lo + hi) // 2\n"
               "        if fits(mid):\n"
               "            hi = mid\n"
               "        else:\n"
               "            lo = mid + 1\n"
               "    return lo"),
              ("returns one less than the first capacity that fits",
               "def min_capacity(weights, days):\n"
               "    def fits(cap):\n"
               "        used, load = 1, 0\n"
               "        for w in weights:\n"
               "            if load + w > cap:\n"
               "                used, load = used + 1, 0\n"
               "            load += w\n"
               "        return used <= days\n"
               "    lo, hi = max(weights), sum(weights)\n"
               "    while lo <= hi:\n"
               "        mid = (lo + hi) // 2\n"
               "        if fits(mid):\n"
               "            hi = mid - 1\n"
               "        else:\n"
               "            lo = mid + 1\n"
               "    return hi")]),
    ch("dsa.bsa.max_min_gap", "searching_sorting.searching.binary_search_answer", "Spread out k stations", "intermediate",
       "`pos` is a list of distinct whole-number positions sorted from smallest to largest. Choose `k` of "
       "them (2 <= k <= len(pos)) so that the smallest distance between two chosen positions is as large as "
       "possible. Write `max_min_gap(pos, k)` that returns that largest possible smallest distance.\n\n"
       "`max_min_gap([1, 2, 4, 8, 9], 3)` is 3: choose 1, 4 and 8 (or 1, 4 and 9).\n\n"
       "The tests also pass a read-only sequence that supports only `len(a)`, `a[i]` (and slices) and `for` "
       "loops, and counts every item read. With n positions spanning a distance R, a call may read at most "
       "`(R.bit_length() + 4) * n` items.",
       "def max_min_gap(pos, k):\n"
       "    pass",
       "def max_min_gap(pos, k):\n"
       "    def can(gap):                               # can k positions be at least gap apart?\n"
       "        count, last = 1, pos[0]\n"
       "        for p in pos:\n"
       "            if p - last >= gap:                 # greedily take the first position far enough away\n"
       "                count, last = count + 1, p\n"
       "        return count >= k\n"
       "    lo, hi = 1, pos[-1] - pos[0]                # can(lo) is true; look for the last true gap\n"
       "    while lo < hi:\n"
       "        mid = (lo + hi + 1) // 2                # round up so that lo = mid always moves\n"
       "        if can(mid):\n"
       "            lo = mid\n"
       "        else:\n"
       "            hi = mid - 1\n"
       "    return lo",
       tests=[("max_min_gap([1, 2, 4, 8, 9], 3)", 3),
              ("max_min_gap([1, 2, 4, 8, 9], 2)", 8),
              ("max_min_gap([1, 2, 4, 8, 9], 5)", 1),
              ("max_min_gap([0, 10], 2)", 10),
              ("max_min_gap([1, 2, 3, 4, 5, 6, 7], 4)", 2),
              ("max_min_gap([0, 3, 4, 7, 10, 20], 4)", 4),
              ("matches_brute()", True),
              ("few_reads(3000)", True),
              ("big(200000)", [1999987, 222211, 1992, 21])],
       setup="class Probe:\n"
             "    \"\"\"A read-only sequence that counts reads in Probe.reads: len(a), a[i], slices and iteration.\n"
             "    Once Probe.reads passes Probe.cap it raises ReadLimit, so a slow search stops early.\"\"\"\n"
             "    reads, cap = 0, None\n"
             "    def __init__(self, data):\n"
             "        self._d = list(data)\n"
             "    def __len__(self):\n"
             "        return len(self._d)\n"
             "    def __getitem__(self, i):\n"
             "        if isinstance(i, slice):\n"
             "            part = self._d[i]\n"
             "            Probe.reads += len(part)\n"
             "        else:\n"
             "            Probe.reads += 1\n"
             "            part = self._d[i]\n"
             "        if Probe.cap is not None and Probe.reads > Probe.cap:\n"
             "            raise ReadLimit(Probe.reads)\n"
             "        return part\n"
             "class ReadLimit(Exception):\n"
             "    pass\n"
             "def lcg(n, seed, mod):\n"
             "    out, x = [], seed\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        out.append((x >> 10) % mod)\n"
             "    return out\n"
             "from itertools import combinations\n"
             "def brute(pos, k):\n"
             "    return max(min(b - a for a, b in zip(c, c[1:])) for c in combinations(pos, k))\n"
             "def matches_brute():\n"
             "    for seed in range(80):\n"
             "        pos = sorted(set(lcg(seed % 8 + 2, seed, 40)))\n"
             "        for k in range(2, len(pos) + 1):\n"
             "            if max_min_gap(list(pos), k) != brute(pos, k):\n"
             "                return pos, k\n"
             "    return True\n"
             "def can_place(pos, k, gap):\n"
             "    count, last = 1, pos[0]\n"
             "    for p in pos:\n"
             "        if p - last >= gap:\n"
             "            count, last = count + 1, p\n"
             "    return count >= k\n"
             "def few_reads(n):\n"
             "    pos = sorted(set(lcg(n, 6, 2000000)))\n"
             "    limit = (pos[-1] - pos[0]).bit_length() * len(pos) + 4 * len(pos)\n"
             "    for k in (2, 3, 40, len(pos) // 2, len(pos)):\n"
             "        Probe.reads, Probe.cap = 0, limit\n"
             "        try:\n"
             "            got = max_min_gap(Probe(pos), k)\n"
             "        except ReadLimit:\n"
             "            return False, k\n"
             "        finally:\n"
             "            Probe.cap = None\n"
             "        if Probe.reads > limit or not can_place(pos, k, got) or can_place(pos, k, got + 1):\n"
             "            return False, k\n"
             "    return True\n"
             "def big(n):\n"
             "    pos = sorted(set(lcg(n, 12, 2000000)))\n"
             "    return [max_min_gap(pos, k) for k in (2, 10, 1000, len(pos) // 3)]",
       hints=["Turn the question round: for a given gap, can you choose k positions that are all at least "
              "that far apart? Walk left to right and take every position that is far enough from the last "
              "one taken.",
              "If a gap can be achieved, every smaller gap can too, so the answers look like true ... true "
              "false ... false. You want the last true.",
              "When you search for the last true with `lo = mid`, round `mid` up, or a two-item range never "
              "shrinks."],
       explanation="Taking the leftmost position that is far enough away never hurts, so the greedy check is "
                   "exact. Smaller gaps are always easier, so the check is true up to the best gap and false "
                   "after it. Binary search over `[1, pos[-1] - pos[0]]` for the last true gap takes about "
                   "`log2 R` checks, each a pass over the n positions: O(n log R). With `lo = mid`, `mid = "
                   "(lo + hi) // 2` would equal `lo` when `hi = lo + 1` and the loop would never end, so "
                   "`mid` rounds up.",
       wrong=[("tries every gap from 1 upwards",
               "def max_min_gap(pos, k):\n"
               "    def can(gap):\n"
               "        count, last = 1, pos[0]\n"
               "        for p in pos:\n"
               "            if p - last >= gap:\n"
               "                count, last = count + 1, p\n"
               "        return count >= k\n"
               "    gap = 1\n"
               "    while can(gap + 1):\n"
               "        gap += 1\n"
               "    return gap"),
              ("rounds mid down while setting lo = mid, so the loop can stop moving",
               "def max_min_gap(pos, k):\n"
               "    def can(gap):\n"
               "        count, last = 1, pos[0]\n"
               "        for p in pos:\n"
               "            if p - last >= gap:\n"
               "                count, last = count + 1, p\n"
               "        return count >= k\n"
               "    lo, hi = 1, pos[-1] - pos[0]\n"
               "    while lo < hi:\n"
               "        mid = (lo + hi) // 2\n"
               "        if can(mid):\n"
               "            lo = mid\n"
               "        else:\n"
               "            hi = mid - 1\n"
               "    return lo", "timeout"),
              ("returns the first gap that fails instead of the last that works",
               "def max_min_gap(pos, k):\n"
               "    def can(gap):\n"
               "        count, last = 1, pos[0]\n"
               "        for p in pos:\n"
               "            if p - last >= gap:\n"
               "                count, last = count + 1, p\n"
               "        return count >= k\n"
               "    lo, hi = 1, pos[-1] - pos[0] + 1\n"
               "    while lo < hi:\n"
               "        mid = (lo + hi) // 2\n"
               "        if can(mid):\n"
               "            lo = mid + 1\n"
               "        else:\n"
               "            hi = mid\n"
               "    return lo"),
              ("uses the gaps between neighbours only, splitting the k - 1 largest",
               "def max_min_gap(pos, k):\n"
               "    gaps = sorted((b - a for a, b in zip(pos, pos[1:])), reverse=True)\n"
               "    return min(gaps[:k - 1])")]),
    ch("dsa.bsa.min_time", "searching_sorting.searching.binary_search_answer", "Least time to make m items", "intermediate",
       "Machine i makes one item every `times[i]` minutes, all machines working at once, so in t minutes it "
       "makes `t // times[i]` items. Write `min_time(times, m)` that returns the smallest whole number of "
       "minutes in which the machines make at least `m` items together. Every time is at least 1 and `m` is "
       "at least 1.\n\n"
       "`min_time([2, 3], 5)` is 6: in 6 minutes the machines make 3 + 2 = 5 items, and in 5 minutes only 2 + "
       "1 = 3.\n\n"
       "The tests also pass a read-only sequence that supports only `len(a)`, `a[i]` (and slices) and `for` "
       "loops, and counts every item read. A call may read at most `((max(times) * m).bit_length() + 4) * n` "
       "items for n machines, and m can be as large as 10**12, so stepping through the minutes is far too "
       "slow.",
       "def min_time(times, m):\n"
       "    pass",
       "def min_time(times, m):\n"
       "    def made(t):                                # items made in t minutes\n"
       "        return sum(t // x for x in times)\n"
       "    lo, hi = 1, min(times) * m                  # the fastest machine alone makes m items by hi\n"
       "    while lo < hi:\n"
       "        mid = (lo + hi) // 2\n"
       "        if made(mid) >= m:\n"
       "            hi = mid\n"
       "        else:\n"
       "            lo = mid + 1\n"
       "    return lo",
       tests=[("min_time([2, 3], 5)", 6),
              ("min_time([2, 3], 1)", 2),
              ("min_time([1], 7)", 7),
              ("min_time([5, 5, 5], 3)", 5),
              ("min_time([5, 5, 5], 4)", 10),
              ("min_time([3, 4, 10], 10)", 16),
              ("matches_brute()", True),
              ("few_reads(1000)", True),
              ("big(100000)", [5, 606705, 574745287984])],
       setup="class Probe:\n"
             "    \"\"\"A read-only sequence that counts reads in Probe.reads: len(a), a[i], slices and iteration.\n"
             "    Once Probe.reads passes Probe.cap it raises ReadLimit, so a slow search stops early.\"\"\"\n"
             "    reads, cap = 0, None\n"
             "    def __init__(self, data):\n"
             "        self._d = list(data)\n"
             "    def __len__(self):\n"
             "        return len(self._d)\n"
             "    def __getitem__(self, i):\n"
             "        if isinstance(i, slice):\n"
             "            part = self._d[i]\n"
             "            Probe.reads += len(part)\n"
             "        else:\n"
             "            Probe.reads += 1\n"
             "            part = self._d[i]\n"
             "        if Probe.cap is not None and Probe.reads > Probe.cap:\n"
             "            raise ReadLimit(Probe.reads)\n"
             "        return part\n"
             "class ReadLimit(Exception):\n"
             "    pass\n"
             "def lcg(n, seed, mod):\n"
             "    out, x = [], seed\n"
             "    for _ in range(n):\n"
             "        x = (x * 1103515245 + 12345) % 2147483648\n"
             "        out.append((x >> 10) % mod)\n"
             "    return out\n"
             "def brute(times, m):\n"
             "    t = 1\n"
             "    while sum(t // x for x in times) < m:\n"
             "        t += 1\n"
             "    return t\n"
             "def matches_brute():\n"
             "    for seed in range(80):\n"
             "        times = [x + 1 for x in lcg(seed % 6 + 1, seed, 9)]\n"
             "        for m in range(1, 25):\n"
             "            if min_time(list(times), m) != brute(times, m):\n"
             "                return times, m\n"
             "    return True\n"
             "def few_reads(n):\n"
             "    times = [x + 1 for x in lcg(n, 2, 50000)]\n"
             "    for m in (1, 999, 10 ** 6, 10 ** 12):\n"
             "        limit = ((max(times) * m).bit_length() + 4) * n\n"
             "        Probe.reads, Probe.cap = 0, limit\n"
             "        try:\n"
             "            got = min_time(Probe(times), m)\n"
             "        except ReadLimit:\n"
             "            return False, m\n"
             "        finally:\n"
             "            Probe.cap = None\n"
             "        if Probe.reads > limit or got != expect(times, m):\n"
             "            return False, m\n"
             "    return True\n"
             "def expect(times, m):\n"
             "    lo, hi = 1, min(times) * m\n"
             "    while lo < hi:\n"
             "        mid = (lo + hi) // 2\n"
             "        if sum(mid // x for x in times) >= m:\n"
             "            hi = mid\n"
             "        else:\n"
             "            lo = mid + 1\n"
             "    return lo\n"
             "def big(n):\n"
             "    times = [x + 1 for x in lcg(n, 5, 1000000)]\n"
             "    return [min_time(times, m) for m in (1, 10 ** 6, 10 ** 12)]",
       hints=["In more time the machines never make fewer items, so 'at least m items by time t' is false and "
              "then true. Find the first t where it becomes true.",
              "An upper bound that always works: the fastest machine alone makes m items in `min(times) * m` "
              "minutes.",
              "Each check is one pass: `sum(t // x for x in times)`."],
       explanation="The number of items made by time t only grows with t, so the condition `made(t) >= m` "
                   "flips once from false to true. Binary search over `[1, min(times) * m]` finds the first "
                   "true t with about `log2(min(times) * m)` checks, each a pass over the n machines. For m = "
                   "10**12 that is about 40 passes, where stepping minute by minute would need trillions.",
       wrong=[("steps through the minutes one at a time",
               "def min_time(times, m):\n"
               "    t = 1\n"
               "    while sum(t // x for x in times) < m:\n"
               "        t += 1\n"
               "    return t"),
              ("stops one minute early on the closed interval",
               "def min_time(times, m):\n"
               "    lo, hi = 1, min(times) * m\n"
               "    while lo < hi:\n"
               "        mid = (lo + hi) // 2\n"
               "        if sum(mid // x for x in times) >= m:\n"
               "            hi = mid - 1\n"
               "        else:\n"
               "            lo = mid + 1\n"
               "    return lo"),
              ("uses m as the upper bound, which is too small when every machine is slower than one minute",
               "def min_time(times, m):\n"
               "    lo, hi = 1, m\n"
               "    while lo < hi:\n"
               "        mid = (lo + hi) // 2\n"
               "        if sum(mid // x for x in times) >= m:\n"
               "            hi = mid\n"
               "        else:\n"
               "            lo = mid + 1\n"
               "    return lo"),
              ("divides by the average time instead of searching",
               "def min_time(times, m):\n"
               "    import math\n"
               "    rate = sum(1 / x for x in times)\n"
               "    return math.ceil(m / rate)")]),
]

CHALLENGE_BY_ID = {c["id"]: c for c in CHALLENGES}


def build_harness(ch: dict) -> str:
    """Python source appended after the learner's code to check function-based tests."""
    lines = ["import json as _academy_json, math as _academy_math, time as _academy_time", ch.get("setup", ""),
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
        "    _start = _academy_time.perf_counter()",
        "    try:",
        "        _got = eval(_expr)",
        "        _ok = bool(_academy_cmp(_got, _exp, _approx))",
        "        _shown = repr(_got)[:300]",
        "    except Exception as _e:",
        "        _ok, _shown = False, f'{type(_e).__name__}: {_e}'[:300]",
        "    _ms = round((_academy_time.perf_counter() - _start) * 1000)",
        # flush at once: after a timeout, the results that arrived show which test was running (feature 12)
        f"    print({RESULT_MARKER!r} + _academy_json.dumps({{'test': _expr, 'passed': _ok, 'got': _shown, "
        "'expected': _exp_src, 'ms': _ms}), flush=True)",
    ]
    return "\n".join(lines) + "\n"

