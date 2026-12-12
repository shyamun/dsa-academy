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

STR = "linear_structures.arrays_strings.strings"

QUESTIONS += [
    A("string_building", "analysis", "beginner",
      "What does this function cost for n pieces, and how would you fix it?\n\n"
      "```python\ndef build(pieces):\n    out = \"\"\n    for p in pieces:\n        out += p\n    return out\n```",
      """
Python strings are **immutable**, so `out += p` cannot extend `out` where it stands in general: it builds a new
string of the combined length and copies both parts into it.

With one-character pieces, step k copies k characters, so the total is 1 + 2 + ... + n = n(n + 1)/2: **O(n^2)**.
For 1000 pieces that is 500500 copies instead of 1000.

The fix is to collect the parts and join once:

```python
def build(pieces):
    return "".join(pieces)
```

`join` adds up the lengths, allocates the result once and copies each piece once: **O(total length)**.

Worth mentioning: CPython can sometimes grow `out` in place when nothing else refers to it, so the slow version may
look fine in a quick test. That is an implementation detail, it stops working as soon as another name holds the
string, and it does not exist in other Python implementations, so do not rely on it.
""",
      topics=[STR],
      followups=["How would you build a string when the parts arrive one at a time from a loop?",
                 "Why does `\",\".join(fields)` never leave a trailing comma?",
                 "When would io.StringIO be a better fit than a list and join?"]),
    A("first_unique_char", "coding", "beginner",
      "Return the index of the first character in a string that appears exactly once, or -1 if there is none.",
      """
**Two passes:** count every character, then find the first one counted once.

```python
from collections import Counter

def first_unique(s):
    counts = Counter(s)
    for i, ch in enumerate(s):
        if counts[ch] == 1:
            return i
    return -1
```

**Cost:** O(n) time and O(k) memory for k distinct characters. For lowercase letters only, a list of 26 counts
indexed by `ord(ch) - ord("a")` makes the memory O(1).

**Common wrong versions:**

- `if s.count(ch) == 1` inside the loop rescans the string for every character: O(n^2).
- `if ch not in s[i + 1:]` only checks the characters after `i`, so in `"aabb"` it wrongly returns 1, and the slice
  makes it quadratic too.
- Returning `ch` instead of `i` answers a different question.
""",
      topics=[STR],
      followups=["How would you answer the same question for a stream of characters, one query after each new character?",
                 "What changes if the string can contain any Unicode character?"],
      practice={"python": "dsa.str.first_unique"}),
]

TP = "linear_structures.arrays_strings.two_pointers"

QUESTIONS += [
    A("container_water", "coding", "intermediate",
      "Given the heights of vertical lines, find two lines that together with the ground hold the most water. "
      "Explain why your method cannot miss the best pair.",
      """
**Water between lines i < j:** `(j - i) * min(h[i], h[j])`.

```python
def max_water(h):
    lo, hi, best = 0, len(h) - 1, 0
    while lo < hi:
        best = max(best, (hi - lo) * min(h[lo], h[hi]))
        if h[lo] < h[hi]:
            lo += 1
        else:
            hi -= 1
    return best
```

**Why it is correct:** start with the widest pair. Say `h[lo] <= h[hi]`. Every container that still uses `lo`
pairs it with some `j` between `lo` and `hi`: it is narrower, and its height is at most `h[lo]`. So none of them
beats the container just measured, and `lo` can be discarded. Each step discards one line, so every line is either
measured against its best possible partner or proven useless.

**Cost:** O(n) time, O(1) memory, against O(n^2) for trying every pair.

**Typical mistakes:** moving the taller line (the width shrinks while the shorter line still caps the height), and
using `j - i + 1` as the width.
""",
      topics=[TP],
      followups=["What should happen when the two heights are equal?",
                 "How is this different from the trapping rain water problem?"],
      practice={"python": "dsa.tp.max_water"}),
    A("two_pointer_patterns", "comparison", "beginner",
      "When does the two-pointer technique apply, and how do you choose between pointers at opposite ends, pointers "
      "moving in the same direction, and one pointer per list?",
      """
Two pointers replace a nested loop when **each move can rule out a whole set of candidates**. Name what the move
rules out before trusting it.

- **Opposite ends** (`lo` at the start, `hi` at the end, moving inwards): for pair problems on **sorted** data or
  with a monotone rule. Pair sum: a sum that is too small rules out `a[lo]` for every partner. Container: the
  shorter line is ruled out. Palindromes: compare mirrored characters.
- **Same direction** (a fast `read` index and a slow `write` index): for filtering, deduplicating or partitioning
  **in place**. `write` marks the end of the answer built so far, and `read` never falls behind it, so nothing
  unread is overwritten. O(1) extra memory.
- **One pointer per sequence**: for **two sorted inputs**. Merging, intersecting or checking a subsequence walks
  each list once, O(m + n).

**When it does not apply:** unsorted data for a pair sum (use a hash map, or sort first and accept O(n log n)), or
any problem where you cannot argue that a move discards only non-answers.

**Related:** the sliding window is the same-direction shape where the elements between the pointers form a window
whose sum or contents you maintain.
""",
      topics=[TP, "linear_structures.arrays_strings.sliding_window"],
      followups=["How would you find a pair with a given sum in an unsorted array?",
                 "Why does three sum become O(n^2) and not O(n)?"]),
]
