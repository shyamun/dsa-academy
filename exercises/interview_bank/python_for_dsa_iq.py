"""Interview questions for the Python for DSA module (foundations.python_for_dsa.*)."""
from exercises.interview_bank import maker

CX = maker("complexity")
HASH = maker("hashing")
SQ = maker("stacks_queues")
HEAPS = maker("heaps")
SEARCH = maker("searching_sorting")
COSTS = "foundations.python_for_dsa.builtin_costs"
COLL = "foundations.python_for_dsa.collections_module"
HEAP = "foundations.python_for_dsa.heapq_bisect"
BENCH = "foundations.python_for_dsa.benchmarking"

QUESTIONS = [
    CX("hidden_linear_builtins", "analysis", "beginner",
       "Here is a function that returns the values of `nums` without duplicates, in their original order. What is its "
       "time complexity, and how would you fix it? "
       "`def unique(nums):\\n    out = []\\n    for x in nums:\\n        if x not in out:\\n            out.append(x)\\n"
       "    return out`",
       """
**It is O(n^2) in the worst case.** The loop runs n times, and `x not in out` scans the list `out`, which can hold up
to n items. When every value is distinct, the scans cost 0 + 1 + ... + (n - 1) = n(n - 1)/2 comparisons. `append` is
amortised O(1), so the membership test dominates.

**Fix:** keep a set beside the output list. The set answers membership in average O(1), and the list keeps the order.

```python
def unique(nums):
    seen, out = set(), []
    for x in nums:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out
```

That is O(n) average time and O(n) extra space. A one-line alternative is `list(dict.fromkeys(nums))`, which works
because dicts keep insertion order (guaranteed since Python 3.7).

Points worth saying aloud: the values must be hashable for either fix, and the worst case of a set is O(n) per
operation if many values collide, which does not happen with ordinary numbers and strings.
""",
       topics=[COSTS],
       followups=["What if the values are lists, which are not hashable?",
                  "How would you do it in O(1) extra space if the input were sorted?"],
       practice={"python": "dsa.builtin.first_repeat"}),
    HASH("dict_average_vs_worst", "conceptual", "intermediate",
         "Python dict lookups are called O(1). Is that always true? When is it not?",
         """
**It is O(1) on average, not in the worst case.**

A dict is a hash table. A lookup computes `hash(key)`, goes to the slot that hash chooses, and compares only with keys
whose hash matches. CPython grows the table before it is two-thirds full, so with well-spread hashes the expected
number of probes is a small constant. Growing the table copies everything, but that happens rarely enough to be
amortised O(1) per insertion, like `list.append`.

**When it degrades:**

- **Colliding hashes.** If many keys have the same hash, every lookup must compare with all of them, so one operation
  can cost O(n). A class whose `__hash__` returns a constant shows it: building a dict of 1000 such keys takes about
  500,000 comparisons instead of about 1000.
- **Deliberate attacks.** Attackers once sent web servers request parameters with colliding string hashes to make
  each request quadratic. CPython now randomises string hashes per process (`PYTHONHASHSEED`) to prevent this.
- **Expensive hashing or equality.** Hashing a long string or a big tuple costs O(length) the first time. Strings cache
  their hash, tuples do not.

Operations that are linear whatever the hashes: iterating, `d.values()`, `x in d.values()`, copying and building a
dict from n pairs.
""",
         topics=[COSTS, "linear_structures.hashing.hash_tables"],
         followups=["What makes a good `__hash__` for a custom class?",
                    "Why must dict keys be immutable?"]),
    CX("queue_with_list", "comparison", "beginner",
       "A candidate implements breadth-first search with a Python list as the queue, using `append` to add and "
       "`pop(0)` to remove. The code is correct. What would you say about it?",
       """
**It is correct but can be O(n^2) instead of O(n + m).**

A list is a dynamic array. `pop(0)` removes the first item and shifts every remaining item one slot left, so it costs
O(length of the queue). Over a whole search every node is removed once, and the queue can hold a large fraction of the
nodes, so the removals alone can add up to O(n^2).

**Fix:** use `collections.deque`, whose `popleft()` and `append()` are both O(1).

```python
from collections import deque

queue = deque([start])
while queue:
    node = queue.popleft()
    ...
```

Two other acceptable answers: keep a list and a moving head index (`head += 1` instead of `pop(0)`), which is O(1)
per removal but keeps the removed items in memory; or process the search level by level, building a new list for each
level.
""",
       topics=[COSTS, "foundations.python_for_dsa.collections_module"],
       followups=["Why is `deque` not a good choice when you need `queue[i]` for an index in the middle?",
                  "What does `list.pop()` without an argument cost?"]),
    SQ("sliding_window_max", "coding", "advanced",
       "Given an array and a window size k, return the maximum of every window of k consecutive elements. The "
       "obvious solution is O(nk). Can you do better?",
       """
**Yes: O(n) with a monotonic deque.**

Keep a deque of **indices** whose values are in decreasing order from front to back. For each new index i:

1. Pop indices from the **back** while their values are at most `nums[i]`. Those values have a larger (or equal)
   value to their right inside every window that contains them, so they can never be a maximum again.
2. Append i.
3. If the index at the **front** has left the window (`front <= i - k`), pop it from the front.
4. Once `i >= k - 1`, the front index holds the window's maximum.

```python
from collections import deque

def window_max(nums, k):
    dq, out = deque(), []
    for i, x in enumerate(nums):
        while dq and nums[dq[-1]] <= x:
            dq.pop()
        dq.append(i)
        if dq[0] <= i - k:
            dq.popleft()
        if i >= k - 1:
            out.append(nums[dq[0]])
    return out
```

**Why O(n):** each index is appended once and popped at most once, so there are at most 2n deque operations in
total, whatever k is. Space is O(k) for the deque. A list would make the front removal O(k), which is why a deque is
needed. A heap of (value, index) pairs with lazy deletion also works, in O(n log n).
""",
       topics=[COLL, "linear_structures.stacks_queues.monotonic_queue"],
       followups=["How would you return the minimum instead?",
                  "What changes if the window size varies, as in 'longest subarray where max - min <= limit'?"],
       practice={"python": "dsa.coll.window_max"}),
    HASH("top_k_frequent", "coding", "intermediate",
         "Return the k most frequent words in a list, most frequent first, breaking ties alphabetically. What is "
         "your approach and its complexity?",
         """
**Count, then rank.**

```python
from collections import Counter

def top_k_words(words, k):
    counts = Counter(words)
    return sorted(counts, key=lambda w: (-counts[w], w))[:k]
```

- Counting is O(n) for n words with a Counter (one hash per word). Calling `words.count(w)` per distinct word would be
  O(n * d).
- Sorting the d distinct words by `(-count, word)` is O(d log d) and handles the tie rule: higher counts first, then
  alphabetical.

**Say the tie rule out loud.** `Counter.most_common(k)` is shorter but orders equal counts by first appearance, so it
gives the wrong answer here.

**Improvements when asked:**

- **Small k, many distinct words:** `heapq.nsmallest(k, counts, key=lambda w: (-counts[w], w))` is O(d log k).
- **Bucket sort:** counts are at most n, so put each word in a bucket by its count and walk the buckets from high to
  low, sorting only inside the buckets you need. That is O(n) plus the cost of sorting the ties you output.
""",
         topics=[COLL, "foundations.python_for_dsa.heapq_bisect"],
         followups=["How would you do this for a stream of words that is too big to store?",
                    "What if the ties should go to the word that reached the count first?"],
         practice={"python": "dsa.coll.top_k_words"}),
    HEAPS("kth_largest_heap", "comparison", "intermediate",
          "Find the k-th largest element of an unsorted array of n numbers. Compare the approaches you know.",
          """
| Approach | Time | Extra space | Notes |
|---|---|---|---|
| Sort, take index n - k | O(n log n) | O(n) for `sorted`, O(1) extra for `list.sort` beyond Timsort's buffer | Simplest; fine for one query |
| Min-heap of size k | O(n log k) | O(k) | Works on a stream; the root is the answer |
| `heapq.nlargest(k, nums)[-1]` | O(n log k) | O(k) | The same idea, built in |
| Quickselect | O(n) average, O(n^2) worst | O(1) extra in place | Fastest on average; random pivots make the worst case unlikely |

**The heap approach in detail:** keep a min-heap of the k largest values seen. For each new value, if the heap has
fewer than k items, push it; otherwise, if it beats the root, `heapreplace` the root. At the end `heap[0]` is the k-th
largest, because it is the smallest of the k largest.

```python
import heapq

def kth_largest(nums, k):
    heap = nums[:k]
    heapq.heapify(heap)                 # O(k)
    for x in nums[k:]:
        if x > heap[0]:
            heapq.heapreplace(heap, x)  # O(log k)
    return heap[0]
```

**What to say:** for small k or streaming data the heap wins on memory; for a single query on an array in memory
quickselect is fastest on average; if k is close to n, flip the problem and look for the (n - k + 1)-th smallest.
""",
          topics=[HEAP, "trees.heaps.binary_heap"],
          followups=["How does quickselect choose its pivot, and why does that matter?",
                     "How would you keep the median of a stream instead?"],
          practice={"python": "dsa.heap.kth_largest"}),
    SEARCH("bisect_left_right", "conceptual", "beginner",
           "What do `bisect_left` and `bisect_right` return, and how would you use them to count how many times a "
           "value appears in a sorted list?",
           """
Both return an **insertion point**: an index where the value could be inserted to keep the list sorted.

- `bisect_left(a, x)` returns the leftmost such index, before any items equal to `x`. It equals the number of items
  **less than** `x`.
- `bisect_right(a, x)` returns the rightmost such index, after any items equal to `x`. It equals the number of items
  **at most** `x`.

So the number of copies of `x` is `bisect_right(a, x) - bisect_left(a, x)`, in O(log n). For
`[10, 20, 20, 20, 30]` and `x = 20` that is 4 - 1 = 3. The same idea counts values in a range:
`bisect_right(a, hi) - bisect_left(a, lo)` counts `lo <= value <= hi`.

To test membership, check `i = bisect_left(a, x)` and then `i < len(a) and a[i] == x`.

Both need the list to be sorted already; they never check. Each makes at most ceil(log2(n + 1)) comparisons: 20 for a
million items.
""",
           topics=[HEAP, "searching_sorting.searching.binary_search"],
           followups=["How would you find the first index whose value is at least x without the library?",
                      "Why is `bisect.insort` O(n) even though it uses binary search?"],
           practice={"python": "dsa.bisect.count_in_range"}),
    CX("check_complexity_empirically", "scenario", "intermediate",
       "You believe your solution is O(n log n), but a reviewer suspects it is O(n^2). How would you check with "
       "measurements, and what would convince you either way?",
       """
**Run a doubling experiment, and back it with an operation count if the answer is close.**

1. **Pick sizes large enough to time.** Each run should take at least a few milliseconds, for example 100,000,
   200,000, 400,000 and 800,000 items. On tiny inputs noise is bigger than the effect.
2. **Time fairly.** Use `time.perf_counter` or `timeit.repeat`, run each size several times, and keep the minimum.
   Build each input outside the timed region, and give every run a fresh copy if the code changes its input.
3. **Read the ratios.** If T(n) = c n^k, then T(2n) / T(n) = 2^k. O(n log n) gives ratios a little above 2
   (2(1 + 1/log2 n), about 2.1 at these sizes); O(n^2) gives about 4. Over several sizes, the least-squares slope of
   log T against log n estimates k: about 1.1 versus about 2.
4. **Use the worst inputs, not just random ones.** A quadratic worst case may only appear on sorted, reversed or
   all-equal data. Measure those too.
5. **Count when in doubt.** Wrap the compared objects in a class that counts comparisons, or count loop iterations.
   Counts are exact and the same on every machine, so a ratio of 4.00 is unambiguous.

Measurements support the analysis but cannot prove a bound for every input. The last step is to find the line that
would be quadratic (a hidden `in` on a list, `pop(0)`, slicing in a loop) and reason about it directly.
""",
       topics=[BENCH, "foundations.complexity.time_complexity"],
       followups=["Why can an n log n algorithm look like O(n) in a doubling experiment?",
                  "What input would you use to expose a quadratic worst case in quicksort?"],
       practice={"python": "dsa.bench.growth_exponent"}),
    CX("benchmark_pitfalls", "conceptual", "beginner",
       "What are the most common mistakes when timing Python code, and how do you avoid them?",
       """
- **Timing once.** A single run mixes the code's cost with whatever else the machine was doing. Repeat it.
- **Reporting the mean.** Noise only adds time, so one interrupted run drags the mean up. Report the **minimum**,
  and the median for a typical run.
- **Using the wrong clock.** `time.time()` follows the system clock, which can jump. Use `time.perf_counter()`,
  which is monotonic and high resolution, or `timeit`, which uses it.
- **Timing set-up.** Building test data inside the timed code measures the building. Put it in `timeit`'s `setup`,
  or before the first clock reading.
- **Reusing an input the code changes.** `data.sort()` timed repeatedly sorts random data once and sorted data
  afterwards. Give each run a fresh copy, made outside the timed region.
- **Inputs that are too small.** Grow the input until one run takes milliseconds, or let `timeit`'s `autorange`
  pick the loop count.
- **Comparing across machines or times.** Run the candidates on the same machine, one after the other, with the
  same inputs.

`timeit` also switches off the garbage collector while it measures, which removes random pauses but can make code
that creates many cyclic objects look faster than it will be in production.
""",
       topics=[BENCH],
       followups=["When would you prefer counting operations to timing?",
                  "What does `timeit.Timer.autorange` do?"],
       practice={"python": "dsa.bench.measure"}),
]
