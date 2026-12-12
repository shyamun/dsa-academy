"""Interview questions for Hashing (linear_structures.hashing.*)."""
from exercises.interview_bank import maker

H = maker("hashing")
HT = "linear_structures.hashing.hash_tables"
HM = "linear_structures.hashing.hash_map_patterns"
SET = "linear_structures.hashing.sets_membership"

QUESTIONS = [
    H("design_hashmap", "coding", "intermediate",
      "Design a hash map without using `dict` or `set`. It should support `put`, `get` and `remove` in O(1) "
      "average time. How do you handle collisions and growth?",
      """
Keep an array of **buckets** and put key `k` in bucket `hash(k) % m`.

- **Collisions.** With **separate chaining**, each bucket is a short list of `(key, value)` pairs. `put` scans the
  bucket and replaces or appends; `get` and `remove` scan it and compare keys with `==`.
- **Growth.** Track the size. When `size / m` passes a limit such as 0.75, double `m` and reinsert every pair,
  because `hash(k) % m` changes with `m`. Doubling makes the total copying O(n) over n inserts, so each insert is
  O(1) amortised.
- **Cost.** With a good hash, the expected bucket length is the load factor, so every operation is O(1) on average.
  If many keys collide, a bucket becomes a long list and operations degrade to O(n).

**Open addressing** is the alternative: store keys in the array itself and probe to the next slot on a collision.
It is cache-friendly (Python's `dict` uses it) but needs a lower load factor and **tombstones** on deletion, because
emptying a slot would cut the probe path of keys stored after it.
""",
      topics=[HT],
      followups=["How would you make iteration return keys in insertion order?",
                 "What load factor would you choose for open addressing, and why lower than for chaining?",
                 "How would you shrink the table after many removals?"],
      practice={"python": "dsa.hash.chained_map"}),
    H("hashable_keys", "conceptual", "beginner",
      "Why can't a `list` be a dictionary key? What must a class provide to be used as a key safely?",
      """
A dict stores a key in the slot chosen by its **hash** when it is inserted. If the key could change, its hash would
change, and later lookups would search the wrong slot. So Python only hashes values that cannot change: numbers,
strings, tuples of hashable values and frozensets. `hash([1, 2])` raises `TypeError`.

For a class to be a safe key:

- `__eq__` and `__hash__` must agree: **equal objects must have equal hashes** (unequal objects may collide).
- Both must depend only on fields that never change while the object is stored. `@dataclass(frozen=True)` gives
  this for free.

Defining `__eq__` alone sets `__hash__` to `None`, which makes instances unhashable. Defining `__hash__` on a field
that you later change gives a key that is in the dict but cannot be found, even with an equal key.
""",
      topics=[HT],
      followups=["How would you use a list of lists as a key, for example to memoise a function on a grid?",
                 "Why does `{1: 'a', True: 'b'}` have only one entry?",
                 "Why does CPython randomise string hashes between runs?"],
      practice={"python": "dsa.hash.make_hashable"}),
    H("two_sum", "coding", "beginner",
      "Given a list of integers and a target, return the indices of two different elements that add up to the "
      "target. Can you do better than checking every pair?",
      """
Checking every pair is O(n^2). One pass with a dictionary is O(n) on average:

```python
def two_sum(nums, target):
    first = {}                         # value -> first index where it appeared
    for j, x in enumerate(nums):
        if target - x in first:        # look up before storing, so x never pairs with itself
            return first[target - x], j
        first.setdefault(x, j)
    return None
```

- Each value's partner is fixed, `target - x`, so the question "is there a pair" becomes "have I seen the partner".
- Looking up before storing handles `target = 2 * x` correctly: two equal values at different indices pair, a
  single value does not.
- It uses O(n) extra memory. If the list is already sorted, two pointers find a pair with O(1) extra memory.
""",
      topics=[HM],
      followups=["How would you return every pair of values that sums to the target, each pair once?",
                 "How does the answer change if the list is sorted?",
                 "How would you count the pairs instead of returning one?"],
      practice={"python": "dsa.hmap.two_sum"}),
    H("longest_balanced", "coding", "intermediate",
      "Given a list of 0s and 1s, find the length of the longest contiguous run with as many 0s as 1s.",
      """
Count +1 for each 1 and -1 for each 0. The run between two positions is balanced exactly when the running balance
is the same at both ends, so remember the **first** index where each balance appeared:

```python
def longest_balanced(bits):
    first = {0: -1}                    # the empty prefix has balance 0
    balance = best = 0
    for i, b in enumerate(bits):
        balance += 1 if b else -1
        if balance in first:
            best = max(best, i - first[balance])
        else:
            first[balance] = i
    return best
```

- Keeping the first index, not the last, gives the longest run ending at each position.
- The `{0: -1}` entry finds runs that start at index 0.
- O(n) time and O(n) extra space, against O(n^2) for trying every start.

This is the prefix-sum trick with a hash map: the same idea finds the longest subarray with sum `k`.
""",
      topics=[HM, "linear_structures.arrays_strings.prefix_sums"],
      followups=["How would you find the longest subarray whose sum is exactly k?",
                 "How would you count the balanced runs instead of finding the longest?",
                 "Can you do it with an array instead of a dictionary? What size does it need?"],
      practice={"python": "dsa.hmap.longest_balanced"}),
    H("longest_consecutive", "coding", "intermediate",
      "Given an unsorted list of integers, return the length of the longest run of consecutive values, such as "
      "1, 2, 3, 4. Can you do it in O(n)?",
      """
Sorting gives O(n log n). A set gives O(n) on average:

```python
def longest_consecutive(nums):
    present = set(nums)
    best = 0
    for x in present:
        if x - 1 not in present:       # x starts a run
            y = x
            while y + 1 in present:
                y += 1
            best = max(best, y - x + 1)
    return best
```

- The check `x - 1 not in present` means a walk starts only at the beginning of a run, so each value is walked over
  once. Without it, a run of length L is walked about L^2 / 2 times.
- Iterating over the set, not the list, ignores repeated values.
- O(n) time on average and O(n) extra space.
""",
      topics=[SET],
      followups=["How would you return the run itself, not just its length?",
                 "When would the sorting approach be preferable?",
                 "How would you handle a stream of numbers arriving one at a time?"],
      practice={"python": "dsa.set.longest_consecutive"}),
    H("set_or_list", "comparison", "beginner",
      "When would you convert a list to a set before searching it, and when would you not?",
      """
Convert when you will test membership **more than once**. Building a set hashes each of the n values once; after
that each `in` is O(1) on average, against up to n comparisons on a list. For q lookups that is about n + q work
instead of q * n.

Keep the list when:

- you only look up once (one scan costs the same as building the set);
- order matters, or duplicates matter, since a set keeps neither (use `dict.fromkeys` for ordered de-duplication);
- the values are not hashable, such as lists or dicts;
- memory is tight, since a set uses several times the memory of a list.

If the list is already sorted and you need range queries or the nearest value, `bisect` gives O(log n) searches
without extra memory.
""",
      topics=[SET],
      followups=["What does `x in range(10**12)` cost, and why?",
                 "How would you remove duplicates while keeping order?",
                 "What happens to set lookups when many values share a hash?"],
      practice={"python": "dsa.set.diff_lists"}),
]
