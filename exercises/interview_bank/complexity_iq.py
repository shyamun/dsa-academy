"""Interview questions for the Complexity Analysis module (foundations.complexity.*)."""
from exercises.interview_bank import maker

C = maker("complexity")
INTRO = "foundations.complexity.algorithms_intro"
ASYM = "foundations.complexity.asymptotic_notation"
TIME = "foundations.complexity.time_complexity"
SPACE = "foundations.complexity.space_complexity"
AMORT = "foundations.complexity.amortized_analysis"
REC = "foundations.complexity.recurrences"

QUESTIONS = [
    C("algorithm_correctness", "conceptual", "beginner",
      "You have written a loop that returns the largest value in a list. How would you convince an interviewer that "
      "it is correct for every input, not just the examples you tried?",
      """
Use a **loop invariant** and then check the edges.

1. **State the invariant.** "After examining the first k elements, `best` is the largest of them."
2. **Initialisation.** Before the loop, `best = nums[0]` and one element has been examined, so it holds.
3. **Maintenance.** Each iteration compares the next value with `best` and keeps the larger. If the invariant
   held for k elements, it holds for k + 1.
4. **Termination.** A `for` loop over a finite list stops. When it does, every element has been examined, so the
   invariant says `best` is the maximum of the whole list.

Then name the edge cases and how the code handles them: an empty list (decide on an error, `None` or `-1`), one
element, all values equal, all values negative (this is why `best` starts at `nums[0]`, not at `0`), and the maximum
in the first or last position. Finally, offer to back it up with an exhaustive test against `max` on every small
list, for example all lists of length 1 to 5 with values 0 to 3 (1364 lists).
""",
      topics=[INTRO],
      followups=["What changes if the list may be empty?",
                 "Write the invariant for a loop that returns the index of the first maximum."],
      practice={"python": "dsa.intro.max_index"}),
    C("count_vs_time", "comparison", "beginner",
      "A colleague timed two functions once each on their laptop and concluded that the faster one is the better "
      "algorithm. What is wrong with that reasoning, and what would you do instead?",
      """
One timing mixes several things: the algorithm's cost, the machine's speed, whatever else was running, and the one
input size that was tried. It says nothing about how the cost **grows**.

A better approach:

- **Count basic operations** as a function of the input size n. For example, checking every pair of n values for
  a duplicate makes n(n - 1)/2 comparisons in the worst case, while sorting and comparing neighbours makes n - 1
  neighbour comparisons plus the sorting cost. At n = 2000 that is 1,999,000 against 1,999 (plus sorting).
- Compare the **growth**, not one value. An algorithm that is faster at n = 100 can be far slower at n = 1,000,000.
- **Then time it properly** to confirm the prediction: several input sizes (for example doubling n each time), several
  repeats, the worst-case input, and the same machine for both functions.

Counting predicts; timing confirms. Constant factors still matter when two algorithms grow at the same rate.
""",
      topics=[INTRO, "foundations.python_for_dsa.benchmarking"],
      followups=["When would the algorithm with the worse growth rate be the right choice?"]),
    C("big_o_omega_theta", "conceptual", "beginner",
      "Explain the difference between Big-O, Big-Ω and Big-Θ. Is it wrong to say that binary search is O(n)?",
      """
All three compare how fast functions grow, ignoring constant factors and small inputs.

- **f = O(g)**: there are constants c > 0 and n0 such that f(n) <= c·g(n) for all n >= n0. An **upper bound**.
- **f = Ω(g)**: f(n) >= c·g(n) from some n0 on. A **lower bound**.
- **f = Θ(g)**: both at once. A **tight bound**: f grows at exactly the rate of g.

Example: 3n^2 + 5n + 2 is Θ(n^2), because 3n^2 <= f(n) <= 4n^2 for every n >= 6.

Saying binary search is O(n) is **true but misleading**. Its worst case makes about log2 n + 1 comparisons, and
log n <= n, so O(n) is a valid upper bound. But it hides the most important fact. The tight statement is
"Θ(log n) in the worst case", and in an interview you should always give the tightest bound you can justify.

Also keep **cases** separate from **bounds**: the best case of binary search (the middle element is the target) is
Θ(1), and its worst case is Θ(log n). O does not mean "worst case".
""",
      topics=[ASYM],
      followups=["Give a function that is O(n^2) but not Θ(n^2).",
                 "What does the limit of f(n)/g(n) tell you about their relationship?"]),
    C("drop_constants", "analysis", "intermediate",
      "Simplify each bound and explain your reasoning: O(2n + 10), O(n^2 + n log n), O(n + m) where m is the "
      "length of a second input, and O(log(n^3)). When do the constants you dropped still matter?",
      """
- **O(2n + 10) = O(n).** Constant factors and additive constants are absorbed into the witnesses c and n0:
  2n + 10 <= 3n for n >= 10.
- **O(n^2 + n log n) = O(n^2).** The sum rule keeps the larger term; n log n / n^2 = log n / n tends to 0.
- **O(n + m) stays O(n + m).** n and m are independent, so either may dominate. Dropping one is only allowed if
  you know, say, m <= n. Graph algorithms are the classic case: Θ(V + E).
- **O(log(n^3)) = O(log n)**, because log(n^3) = 3 log n. Be careful: (log n)^3 is a genuinely larger class.

**When the constants matter:** whenever two algorithms are in the **same** class (choose the one with the
smaller constant, which you find by measuring), and whenever inputs are **small**. A cost of 100n is larger than n^2
until n = 100; the two are equal at n = 100 and n^2 is larger from n = 101. If your inputs never exceed a few dozen
items, the "worse" quadratic algorithm can be the faster one.
""",
      topics=[ASYM],
      followups=["Is 2^(n+1) = O(2^n)? Is 2^(2n) = O(2^n)?"],
      practice={"python": "dsa.bigo.crossover"}),
    C("analyse_loops", "analysis", "beginner",
      "What is the time complexity of each snippet? (a) `for i in range(n): for j in range(i + 1, n): work()`; "
      "(b) `while n > 0: n //= 2`; (c) `i = 1; while i < n: [work() for _ in range(i)]; i *= 2`.",
      """
Count how many times the innermost line runs **in total**, then simplify.

- **(a) Θ(n^2).** Iteration i runs the inner loop n - 1 - i times, so the total is
  (n - 1) + (n - 2) + ... + 0 = n(n - 1)/2. That is about half of n^2, but constants are dropped.
- **(b) Θ(log n).** Each step removes one binary digit of n, so the loop runs floor(log2 n) + 1 times (n.bit_length()):
  10 for 1000, 30 for one billion.
- **(c) Θ(n), not Θ(n log n).** The outer loop takes i = 1, 2, 4, ... and the inner work is i each time:
  1 + 2 + 4 + ... + 2^(k-1) = 2^k - 1, and since 2^(k-1) < n the total is below 2n.

The trap in (c) is multiplying "log n outer iterations" by "up to n inner iterations". That gives a valid upper bound,
O(n log n), but not the tight one. When the inner bound depends on the outer variable, **sum** the inner lengths.
""",
      topics=[TIME],
      followups=["What if the inner loop in (c) ran n times instead of i times?",
                 "How would you confirm your answer experimentally?"],
      practice={"python": "dsa.time.doubling_work"}),
    C("hidden_quadratic", "scenario", "intermediate",
      "A function removes duplicates from a list while keeping the first occurrence of each value. It works on test "
      "data but takes far too long on a list of a million items. Here is the core of it: "
      "`for x in items: if x not in seen: seen.append(x)`. What is wrong, and how would you fix it?",
      """
`seen` is a **list**, and `x not in seen` scans it from the start. With k distinct values seen so far that costs up to
k comparisons, so for n distinct items the total is 0 + 1 + ... + (n - 1) = n(n - 1)/2: **Θ(n^2)**. For 1000 distinct
values that is already 499,500 comparisons; for a million it is about 5 * 10^11.

Fix: keep a **set** for membership and a list for the order.

```python
def dedupe(items):
    seen = set()
    out = []
    for x in items:
        if x not in seen:      # O(1) on average
            seen.add(x)
            out.append(x)
    return out
```

This is **Θ(n)** on average, with O(n) extra memory. (`list(dict.fromkeys(items))` does the same in one line,
because dictionaries keep insertion order.) The values must be hashable; for unhashable items such as lists,
convert each to a tuple first, or sort if the order does not matter.

The general lesson: a function call or operator inside a loop costs what its body costs. Look for `in`, `index`,
`remove`, `insert(0, ...)`, slices and `sum` on lists inside loops.
""",
      topics=[TIME],
      followups=["What is the worst case of a set lookup, and when does it happen?",
                 "How would you dedupe if the items were not hashable?"],
      practice={"python": "dsa.time.equal_pairs"}),
    C("space_of_recursion", "analysis", "beginner",
      "What are the time and space complexities of this function, which computes the height of a binary tree? "
      "`def height(node): return 0 if node is None else 1 + max(height(node.left), height(node.right))`",
      """
**Time: Θ(n).** Every node is visited once and does O(1) work besides its two calls.

**Space: Θ(h)**, where h is the height of the tree. The function allocates nothing, but each call waits for its
children, so the call stack holds one frame per level on the current root-to-leaf path. Frames are freed when calls
return, so the peak is the longest path, not the number of nodes.

- Balanced tree: h is about log2 n, so Θ(log n). A balanced tree of 1023 nodes needs about 10 frames.
- Degenerate tree (a chain): h = n, so Θ(n). In CPython a chain of 100,000 nodes raises `RecursionError`, because the
  default recursion limit is 1000.

If the depth can be large, rewrite it with an explicit stack of `(node, depth)` pairs or a level-by-level queue.
That avoids the recursion limit, but the space is still Θ(h) for the stack (or Θ(width) for the queue).
""",
      topics=[SPACE, "foundations.recursion.recursion_limits"],
      followups=["How would you write it without recursion?",
                 "Is there any way to compute the height in O(1) extra space?"],
      practice={"python": "dsa.space.max_depth_iterative"}),
    C("constant_space_rotation", "coding", "intermediate",
      "Rotate an array to the right by k positions. Your first answer copies slices. The interviewer asks for O(1) "
      "extra space. What do you do?",
      """
The slice answer, `nums[:] = nums[-k:] + nums[:-k]`, is Θ(n) time and **Θ(n) extra space**: both slices and their
concatenation are new lists. (`nums = nums[-k:] + nums[:-k]` is worse: it does not change the caller's list at all.)

**Three reversals** do it in place:

```python
def rotate(nums, k):
    n = len(nums)
    if n == 0:
        return
    k %= n                      # k may exceed n
    def reverse(lo, hi):
        while lo < hi:
            nums[lo], nums[hi] = nums[hi], nums[lo]
            lo, hi = lo + 1, hi - 1
    reverse(0, n - 1)           # [1 2 3 4 5 6 7] -> [7 6 5 4 3 2 1]
    reverse(0, k - 1)           # k = 3           -> [5 6 7 4 3 2 1]
    reverse(k, n - 1)           #                 -> [5 6 7 1 2 3 4]
```

Why it works: reversing the whole array puts the last k items first, but backwards; the two partial reversals fix the
order inside each block. About n swaps in total: Θ(n) time, **Θ(1)** extra space.

Edge cases to mention: empty array, k = 0, k a multiple of n, and k > n (reduce with `k % n`). An alternative with the
same bounds is the cyclic-replacement method, which follows gcd(n, k) cycles.
""",
      topics=[SPACE],
      followups=["How many swaps does the three-reversal method make exactly?",
                 "How would you rotate left instead?"],
      practice={"python": "dsa.space.rotate_in_place"}),
    C("dp_space_reduction", "comparison", "intermediate",
      "You have an O(n · m)-time, O(n · m)-space DP for the length of the longest common subsequence of two strings. "
      "The strings now have 100,000 characters each. What do you change, and what do you give up?",
      """
The time, 10^10 cell updates, is the first problem: in Python that is far too slow, so ask whether the problem allows
something faster (for example, if the strings are permutations, LCS reduces to a longest increasing subsequence in
O(n log n)).

The space is the second problem: a full table has about 10^10 cells, which no ordinary machine can hold. Since row i
depends only on row i - 1, keep **two rows** (or one row plus a variable for the diagonal): **O(min(n, m))** space,
running the rows over the shorter string. The answer is the same; on two strings of 210 and 330 characters the table
drops from 69,841 cells to 662.

What you give up is the **reconstruction**: without the full table you cannot walk back to recover the subsequence
itself. If it is needed, Hirschberg's algorithm recovers it in linear space by divide and conquer, at about twice the
time.
""",
      topics=[SPACE, "algorithm_design.dynamic_programming.string_dp"],
      followups=["Can you do it with one row instead of two?",
                 "Which DPs cannot be reduced this way?"],
      practice={"python": "dsa.space.min_path_two_rows"}),
    C("append_amortised", "conceptual", "intermediate",
      "Explain why appending to a dynamic array is O(1) amortised. What would change if the array grew by a fixed "
      "number of slots instead?",
      """
A dynamic array keeps a **capacity** larger than its **size**. Most appends write into a free slot: cost 1. When the
array is full, it allocates a bigger block and copies every element: cost proportional to the size.

**Aggregate argument (doubling).** Resizes happen at sizes 1, 2, 4, ..., so n appends copy 1 + 2 + 4 + ... + 2^(k-1)
= 2^k − 1 < 2n elements. Total cost < 3n, so **O(1) amortised** per append. For 10,000 appends that is 16,383 copies.

**Accounting argument.** Charge each append 3: 1 pays for the write and 2 are saved. When a block of capacity c fills,
the c/2 newest elements have saved c coins, exactly enough to copy all c elements.

**Fixed growth.** Growing by d slots means a resize every d appends, each copying everything: about n^2 / (2d) copies,
so **Θ(n) amortised**. With d = 100 and n = 10,000 that is 495,100 copies, about 30 times more than doubling, and the
gap grows with n.

Any growth **factor** above 1 works (CPython uses about 1.125, others 1.5 or 2). A smaller factor wastes less memory
but copies more often. Amortised O(1) is still not worst-case O(1): one append can take O(n).
""",
      topics=[AMORT, "linear_structures.arrays_strings.arrays"],
      followups=["How should the array shrink when elements are removed?",
                 "What would you do in a real-time system that cannot tolerate one slow append?"],
      practice={"python": "dsa.amort.resize_copies"}),
    C("two_stack_queue", "coding", "intermediate",
      "Implement a queue using two stacks and analyse its operations.",
      """
Keep an `inbox` stack for pushes and an `outbox` stack for pops.

```python
class MyQueue:
    def __init__(self):
        self.inbox, self.outbox = [], []
    def push(self, x):
        self.inbox.append(x)
    def _refill(self):
        if not self.outbox:                 # only when empty
            while self.inbox:
                self.outbox.append(self.inbox.pop())
    def pop(self):
        self._refill()
        return self.outbox.pop()
    def peek(self):
        self._refill()
        return self.outbox[-1]
    def empty(self):
        return not self.inbox and not self.outbox
```

Moving the inbox onto the outbox reverses it, so the oldest item ends up on top.

**Costs.** `push`: O(1). `pop`/`peek`: O(n) in the worst case (one refill moves everything), but **O(1) amortised**:
each item is pushed once, moved at most once and popped once, so n operations do O(n) work. A potential argument:
Φ = 2·|inbox| makes push cost 3 and a pop that moves m items cost at most 1.

The key detail is refilling **only when the outbox is empty**. Moving items back after each pop breaks the
amortisation and makes pops Θ(n) each. In Python itself you would just use `collections.deque`, which is worst-case
O(1) at both ends.
""",
      topics=[AMORT, "linear_structures.stacks_queues.queues"],
      followups=["Can you implement a stack with two queues? What does it cost?",
                 "How would you make every operation worst-case O(1)?"],
      practice={"python": "dsa.amort.two_stack_queue"}),
    C("master_theorem", "analysis", "intermediate",
      "State the master theorem and use it on T(n) = 2T(n/2) + n, T(n) = 3T(n/2) + n and T(n) = 2T(n/2) + n^2. "
      "Why does it work?",
      """
For **T(n) = a T(n/b) + Θ(n^d)** with a ≥ 1, b > 1, compare d with the critical exponent **c = log_b a**:

| Case | Condition | Solution | Where the work is |
|---|---|---|---|
| 1 | d < c | Θ(n^c) | the leaves |
| 2 | d = c | Θ(n^d log n) | every level equally |
| 3 | d > c | Θ(n^d) | the root |

- **2T(n/2) + n**: c = log_2 2 = 1 = d → Θ(n log n) (merge sort).
- **3T(n/2) + n**: c = log_2 3 ≈ 1.585 > 1 → Θ(n^1.585) (Karatsuba).
- **2T(n/2) + n^2**: c = 1 < 2 → Θ(n^2).

**Why.** Level i of the recursion tree has a^i calls of size n/b^i, so it costs n^d · (a/b^d)^i. That is a geometric
series with ratio r = a/b^d over log_b n levels. If r < 1 the first term (the root, n^d) dominates; if r = 1 every
level costs n^d and there are log_b n of them; if r > 1 the last level dominates, and there are a^(log_b n) =
n^(log_b a) leaves.

Limits: it needs equal-sized subproblems that shrink by a factor. T(n) = T(n − 1) + n (Θ(n^2)) and
T(n) = 2T(n − 1) + 1 (Θ(2^n)) must be unrolled instead, and unequal splits need a recursion tree.
""",
      topics=[REC],
      followups=["Solve T(n) = T(n/3) + T(2n/3) + n.",
                 "Why can't the master theorem handle T(n) = 2T(n/2) + n / log n?"],
      practice={"python": "dsa.rec.master_case"}),
    C("recurrence_from_code", "analysis", "intermediate",
      "Here is a recursive solution: `def f(n): return 1 if n <= 1 else f(n - 1) + f(n - 1)`. What is its "
      "complexity, and how would you fix it?",
      """
Write the recurrence: two calls on n − 1 plus constant work, so **T(n) = 2T(n − 1) + 1**. It is not a divide and
conquer recurrence (the size drops by 1, not by a factor), so unroll it:

T(n) = 2T(n − 1) + 1 = 4T(n − 2) + 2 + 1 = ... = 2^(n−1) T(1) + (2^(n−1) − 1) = 2^n − 1 calls.

So it is **Θ(2^n)** time. The stack is only n deep, so **Θ(n)** space.

Both calls compute the same value. Compute it once:

```python
def f(n):
    if n <= 1:
        return 1
    half = f(n - 1)
    return half + half       # T(n) = T(n - 1) + 1 -> Θ(n)
```

Better still, notice that f(n) = 2^(n−1) and compute it in O(log n) multiplications with fast exponentiation, or with
`1 << (n - 1)`. The same pattern (identical repeated calls) is what memoization fixes in Fibonacci-like recursions.
""",
      topics=[REC, "algorithm_design.dynamic_programming.dp_basics"],
      followups=["What changes if the two calls are f(n - 1) and f(n - 2)?",
                 "How deep is the recursion, and can it hit Python's limit?"],
      practice={"python": "dsa.rec.evaluate_recurrence"}),
]
