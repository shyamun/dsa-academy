"""Interview questions for Arrays and Strings (linear_structures.arrays_strings.*)."""
from exercises.interview_bank import maker

A = maker("arrays")
ARR = "linear_structures.arrays_strings.arrays"

QUESTIONS = [
    A("dynamic_array", "conceptual", "beginner",
      "How does Python's `list` store its values, and why is `append` O(1) on average when a resize has to copy the "
      "whole list?",
      """
A `list` is a **dynamic array**: one contiguous block of slots, each holding an 8-byte reference to an object. It
tracks its **size** (values held) and its **capacity** (slots allocated).

- An append into spare capacity is one write.
- When size reaches capacity, CPython allocates a bigger block, copies the references across and frees the old one.
  That append costs O(n).

The capacity grows by a **constant factor** (about 12.5% plus a few slots in CPython). With factor r, the resizes
before reaching n values copied at most n + n/r + n/r^2 + ... < n * r/(r - 1) values in total. That is linear in n,
so the cost per append is O(1) **amortised**. For doubling the bound is 2n copies.

If the capacity grew by a fixed number of slots instead, resizes would happen every k appends and the copying
would add up to about n^2 / (2k): O(n) per append.

Two consequences worth naming: indexing is O(1) because element i is at base + 8i, and `insert(0, x)` or
`pop(0)` is O(n) because every other reference shifts.
""",
      topics=[ARR, "foundations.complexity.amortized_analysis"],
      followups=["Why does growing by a fixed number of slots make appends O(n) on average?",
                 "Why does a list of a million ints use much more memory than array('q') with the same values?",
                 "When would you reach for collections.deque instead of a list?"]),
    A("first_missing_positive", "coding", "advanced",
      "Given an unsorted list of integers, return the smallest positive integer that is missing. Use O(n) time and "
      "O(1) extra memory; you may rearrange the list.",
      """
**Key fact:** with n values, the answer is between 1 and n + 1, so values outside 1..n can be ignored.

**Idea:** use the list itself as the set. Index v - 1 is the "home" of value v. Swap each value in 1..n into its
home, then scan for the first index that does not hold its own value.

```python
def first_missing_positive(nums):
    n = len(nums)
    for i in range(n):
        while 1 <= nums[i] <= n and nums[nums[i] - 1] != nums[i]:
            v = nums[i]
            nums[i], nums[v - 1] = nums[v - 1], v
    for i in range(n):
        if nums[i] != i + 1:
            return i + 1
    return n + 1
```

**Why it is O(n):** every swap puts one value into its final home, and a value already home is never moved again,
so there are at most n swaps over the whole loop, however the `while` is nested.

**The trap:** the check `nums[v - 1] != v` matters. Without it, a duplicate keeps swapping with its own copy and
the loop never ends.

**Alternatives and their costs:** a set of the values is O(n) time but O(n) memory; sorting is O(n log n); testing
`k in nums` for k = 1, 2, ... is O(n^2).
""",
      topics=[ARR],
      followups=["Why can the answer never be larger than n + 1?",
                 "How would you solve it by marking seen values with a negative sign instead of swapping?",
                 "What changes if you are not allowed to modify the input?"],
      practice={"python": "dsa.arr.first_missing_positive"}),
]
