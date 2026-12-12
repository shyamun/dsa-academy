"""Interview questions for the Python for DSA module (foundations.python_for_dsa.*)."""
from exercises.interview_bank import maker

CX = maker("complexity")
HASH = maker("hashing")
COSTS = "foundations.python_for_dsa.builtin_costs"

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
]
