"""Interview questions for Searching and Sorting (searching_sorting.*)."""
from exercises.interview_bank import maker

S = maker("searching_sorting")
LIN = "searching_sorting.searching.linear_search"
BIN = "searching_sorting.searching.binary_search"

QUESTIONS = [
    S("linear_vs_binary", "comparison", "beginner",
      "When would you use linear search instead of binary search, even though binary search is O(log n)?",
      """
Binary search needs **sorted data with random access**. Linear search needs nothing, so it wins when:

- **The data is unsorted and you search only a few times.** Sorting costs about n log2 n comparisons. For 10,000
  values the lesson counts 120,158 comparisons to sort, against about 5,000 for one linear search, so sorting first
  pays off only from about 25 searches.
- **The list is tiny.** A handful of items is searched faster by `in` than by any preparation.
- **There is no random access:** a linked list, a generator or a file read line by line.
- **The condition cannot be sorted by:** "the first order over 100 pounds placed on a weekend".

If you will search the same data many times by equality, a set or dict (O(1) on average per lookup) usually beats
both sorting and scanning.
""",
      topics=[LIN, "searching_sorting.searching.binary_search"],
      followups=["How would you decide between sorting and building a set?",
                 "What is the average number of comparisons for a successful linear search?",
                 "How does a self-organising list change the cost of repeated searches?"],
      practice={"python": "dsa.lin.first_common"}),
    S("min_and_max_pairs", "coding", "intermediate",
      "Find both the minimum and the maximum of an array of n numbers with fewer than 2n - 2 comparisons.",
      """
Compare the values **in pairs**. Compare the two values of a pair with each other; then the smaller only needs to
be compared with the minimum so far, and the larger only with the maximum so far. That is 3 comparisons per pair
instead of 4.

```python-norun
def min_and_max(a):
    n = len(a)
    if n % 2:
        lo = hi = a[0]
        start = 1
    else:
        lo, hi = (a[0], a[1]) if a[0] < a[1] else (a[1], a[0])
        start = 2
    for i in range(start, n - 1, 2):
        small, big = (a[i], a[i + 1]) if a[i] < a[i + 1] else (a[i + 1], a[i])
        if small < lo:
            lo = small
        if big > hi:
            hi = big
    return lo, hi
```

**Count:** for n even, 1 + 3(n/2 - 1) = 3n/2 - 2; for n odd, 3(n - 1)/2. For n = 1000 that is 1498 against 1998
for `min` and then `max`. Time stays O(n); the saving is in the constant.
""",
      topics=[LIN],
      followups=["Why can the larger value of a pair never be the overall minimum?",
                 "How many comparisons do you need to find the second largest value?",
                 "Is the saving worth it in Python, where min and max run in C?"],
      practice={"python": "dsa.lin.min_and_max"}),
    S("first_last_position", "coding", "intermediate",
      "Given a sorted array that may contain repeated values, return the first and last index of a target, or "
      "(-1, -1) if it is missing, in O(log n).",
      """
Run **two** binary searches with a half-open interval: the lower bound (first index with a value at least x) and
the upper bound (first index with a value greater than x).

```python-norun
def bound(a, x, strict):
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x or (not strict and a[mid] == x):
            lo = mid + 1
        else:
            hi = mid
    return lo

def first_last(a, x):
    first = bound(a, x, True)
    if first == len(a) or a[first] != x:
        return (-1, -1)
    return (first, bound(a, x, False) - 1)
```

- Each search is O(log n) **whatever the number of copies**. Finding one copy and walking outwards is
  O(log n + k) for k copies, which is O(n) when most of the array is x.
- The count of x is `upper - lower`; the insertion point is `lower`.
- In Python these are `bisect.bisect_left` and `bisect.bisect_right`.
""",
      topics=[BIN],
      followups=["How would you count the values between low and high?",
                 "What goes wrong if you write `lo = mid` in the lower bound?",
                 "How would you do this on a sorted linked list, and what would it cost?"],
      practice={"python": "dsa.bin.first_last"}),
    S("rotated_sorted_search", "coding", "intermediate",
      "A sorted array of distinct values has been rotated at an unknown point, such as [40, 52, 3, 9, 15, 22]. "
      "Find the index of a target in O(log n).",
      """
At every step, at least one half of `a[lo..hi]` is in sorted order. Use it to decide which half to keep.

```python-norun
def search_rotated(a, t):
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] == t:
            return mid
        if a[lo] <= a[mid]:                 # left half in order (<= matters when lo == mid)
            if a[lo] <= t < a[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:                               # right half in order
            if a[mid] < t <= a[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1
```

- Each step discards half of the interval, so the search is **O(log n)**.
- `a[lo] <= a[mid]` must use `<=`: when only two items are left, `lo == mid`, and `<` would send the search the
  wrong way.
- Finding the rotation point by scanning first is O(n); it can itself be found by binary search, comparing
  `a[mid]` with `a[hi]`.
- With repeated values, `a[lo] == a[mid] == a[hi]` gives no information and the worst case becomes O(n).
""",
      topics=[BIN],
      followups=["How would you find the smallest value of the rotated array?",
                 "What changes if the array can contain duplicates?",
                 "How would you find how many places the array was rotated by?"],
      practice={"python": "dsa.bin.search_rotated"}),
]
