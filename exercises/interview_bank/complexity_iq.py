"""Interview questions for the Complexity Analysis module (foundations.complexity.*)."""
from exercises.interview_bank import maker

C = maker("complexity")
INTRO = "foundations.complexity.algorithms_intro"
ASYM = "foundations.complexity.asymptotic_notation"
TIME = "foundations.complexity.time_complexity"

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
]
