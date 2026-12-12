"""Interview questions for Hashing (linear_structures.hashing.*)."""
from exercises.interview_bank import maker

H = maker("hashing")
HT = "linear_structures.hashing.hash_tables"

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
]
