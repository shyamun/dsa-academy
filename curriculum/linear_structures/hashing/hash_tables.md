---
title: How Hash Tables Work
level: beginner
minutes: 50
runtime: 0
prerequisites: linear_structures.arrays_strings.arrays, foundations.python_for_dsa.builtin_costs
visualizations: hash_table
exercises: dsa.hash.chained_map, dsa.hash.probe_ops, dsa.hash.make_hashable
---

## Learning Objectives

By the end of this lesson you will be able to:

- Explain how a hash function turns a key into an array index.
- Build a hash map with separate chaining, including resizing.
- Explain open addressing with linear probing, and why deletion needs tombstones.
- Relate the load factor to the number of probes, and check it against the standard formulas.
- Explain why `dict` keys must be hashable and must not change while stored.

## Prerequisites

- [Arrays and Dynamic Arrays](topic:linear_structures.arrays_strings.arrays): \( O(1) \) indexing and doubling.
- [Time Cost of Python Built-ins](topic:foundations.python_for_dsa.builtin_costs): `dict` and `set` lookups are
  \( O(1) \) on average.

## Introduction

An array finds `a[i]` in \( O(1) \) because `i` is a position. A **hash table** gets the same speed for keys that
are not positions, such as names or tuples. A **hash function** turns the key into an integer, and that integer
modulo the table size picks a slot:

$$ \mathrm{slot}(k) = h(k) \bmod m $$

Two keys can land in the same slot, which is a **collision**. Every hash table is mostly about handling collisions
well: either keep a small list per slot (**separate chaining**) or move on to another slot (**open addressing**).
Python's `dict` and `set` are hash tables that use open addressing.

## Why This Concept Exists

Searching an unsorted list costs \( O(n) \). Sorting first gives \( O(\log n) \) lookups but makes inserts
\( O(n) \). A hash table gives \( O(1) \) average time for insert, lookup and delete, with no ordering needed. That
is why it sits behind symbol tables in compilers, caches, database indexes, de-duplication and the counting and
grouping patterns in the next lesson.

The price is that the \( O(1) \) is an *average*. It depends on a hash function that spreads keys evenly and on a
table that is not too full. A poor hash function or an adversary who picks colliding keys can make every operation
\( O(n) \).

## Detailed Explanation

### Hash functions

A hash function must give **equal hashes for equal keys**: if `a == b` then `hash(a) == hash(b)`. Different keys
should usually give different hashes, but they are allowed to collide.

In CPython, `hash` of a small integer is the integer itself (except `hash(-1)`, which is `-2` because `-1` is used
internally to signal an error), and `1`, `1.0` and `True` hash the same because they compare equal. Strings are
hashed with SipHash using a random key chosen when the interpreter starts, so `hash("abc")` changes between runs.
That randomisation stops attackers from choosing keys that all collide.

Only values that cannot change are hashable by default: numbers, strings, tuples of hashable values and frozensets.
Lists, dicts and sets raise `TypeError`.

### Separate chaining

Keep an array of `m` buckets, each a short list of `(key, value)` pairs.

- **put:** scan the key's bucket; replace the value if the key is there, otherwise append.
- **get:** scan the key's bucket and compare keys with `==`.
- **remove:** find the pair in its bucket and delete it.

With \( n \) keys in \( m \) buckets, the **load factor** is \( \alpha = n/m \), the average bucket length. Keeping
\( \alpha \) below a constant keeps every operation \( O(1) \) on average.

### Resizing

When \( \alpha \) passes a limit (0.75 here), double the number of buckets and **rehash** every pair, because
`hash(k) % m` changes when `m` does. A resize costs \( O(n) \), but doubling means it happens rarely: the program
moves 1542 entries in total for 1000 inserts, about 1.5 per insert. This is the same amortised argument as for a
dynamic array.

### Open addressing and linear probing

Store keys directly in one array of slots. If a key's home slot is taken, try the next slot, then the next, wrapping
round at the end. A lookup follows the same path and stops at the key or at an **empty** slot.

Deletion cannot simply empty a slot. A key that was pushed past the deleted slot would become unreachable, because a
search would stop at the new gap. Instead, removal leaves a **tombstone**: searches step over it, and inserts may
reuse it. The program removes 18 from a run of 10, 18, 26 and still finds 26.

Linear probing is fast in practice because the slots it visits are next to each other in memory. Its weakness is
**primary clustering**: runs of full slots grow and merge, so probes rise steeply as the table fills. Other probe
sequences (quadratic probing, double hashing, or CPython's perturbed sequence) spread keys more.

### Load factor and probes

For linear probing with a good hash function, Knuth's analysis gives the expected probes for a search that finds the
key (a hit) and one that does not (a miss):

$$ \mathrm{hit} \approx \frac{1}{2}\left(1 + \frac{1}{1 - \alpha}\right), \qquad \mathrm{miss} \approx \frac{1}{2}\left(1 + \frac{1}{(1 - \alpha)^2}\right) $$

At \( \alpha = 0.5 \) that is about 1.5 and 2.5 probes; at \( \alpha = 0.9 \), 5.5 and 50.5. The program's measured
values follow these closely, which is why open-addressing tables resize well before they are full. CPython's `dict`
resizes when it is two thirds full.

### When hashing goes wrong

If every key has the same hash, every key lands in the same chain or the same probe path, and the table behaves like
a list: inserting \( n \) keys makes about \( n^2/2 \) equality checks. The program counts at least
\( n(n-1)/4 \) checks for 400 such keys in a real `dict`, against fewer than 400 with distinct hashes.

### Keys must not change

A table files a key under its hash at insert time. If the key's hash then changes, the table looks in the wrong place
and cannot find it, even with an equal key. That is why Python refuses lists as keys. A class that defines
`__eq__` and `__hash__` must base both on fields that never change while the object is in a set or used as a key.

## Intuition

A hash table is a cloakroom. Instead of searching every coat, you get a ticket number (the hash) that says which hook
to go to. Two people can get the same hook number (a collision): with chaining, the hook holds several coats and you
check each; with open addressing, the attendant puts your coat on the next free hook and remembers to keep looking
there. If the cloakroom is nearly full, the attendant walks a long way to find a free hook, which is the load factor
at work.

## Mathematical Foundation

Slot and load factor for \( n \) keys in \( m \) slots:

$$ \mathrm{slot}(k) = h(k) \bmod m, \qquad \alpha = \frac{n}{m} $$

Separate chaining with a uniform hash, expected comparisons for a miss and a hit:

$$ E[\mathrm{miss}] = \alpha, \qquad E[\mathrm{hit}] \approx 1 + \frac{\alpha}{2} $$

Total moves for doubling from capacity \( c_0 \) up to the first capacity above \( n/0.75 \):

$$ \mathrm{moves} \le 0.75\,(c_0 + 2c_0 + 4c_0 + \cdots) < 1.5\,n + c_0 $$

## Mathematical Derivation

**Chaining.** With a uniform hash, each of the \( n \) keys lands in a given bucket with probability \( 1/m \), so a
bucket's expected length is \( n/m = \alpha \). A miss compares the key with every entry in its bucket: \( \alpha \)
on average. A hit compares with the entries inserted before the wanted key in its bucket, about half the other keys
there, plus the key itself: \( 1 + \alpha/2 \) roughly.

**Resizing.** A resize happens when the size passes \( 0.75c \) for the current capacity \( c \), and moves those
entries. Capacities double, so the moves form a geometric series whose largest term is at most \( 0.75 \) of the
final capacity, about \( n \), and whose sum is less than twice its largest term. For 1000 inserts starting at
capacity 4, the program counts 1542 moves.

**Linear probing.** Knuth's result for linear probing is derived by counting how long runs of occupied slots grow
under random insertion; the full proof is in *The Art of Computer Programming*, volume 3, section 6.4. The program
checks it empirically instead: at \( \alpha = 0.75 \) it measures 2.52 probes per hit against the formula's 2.50.

## Diagrams

Step through puts, gets and removes yourself, with chaining or with probing:

[[viz:hash_table|Hash table operations, one comparison or probe per step]]

Separate chaining, 4 buckets, slot = key % 4:

```text
bucket 0: (4, 40)
bucket 1: (9, 90)
bucket 2:
bucket 3: (3, 30) -> (7, 70) -> (11, 110)     three keys collide; get(11) checks 3 keys
```

Linear probing with a tombstone, 8 slots, slot = key % 8:

```text
slots:          0   1   2   3   4   5   6   7
insert 10,18,26 .   .  10  18  26   .   .   .     all three start at slot 2
insert 3        .   .  10  18  26   3   .   .     slot 3 taken, ends at 5
remove 18       .   .  10   X  26   3   .   .     X is a tombstone, not a gap
get(26): 2 (10) -> 3 (X, keep going) -> 4 (26, found)
```

Probes per lookup rise sharply as the table fills:

```text
load   0.25  0.50  0.75  0.90
hit    1.2   1.5   2.5   5.2      measured by the program
miss   1.5   2.8  10.6  45.3
```

## Python Implementation

The program looks at Python's `hash`, builds a chained map with resizing, builds a linear-probing map with
tombstones, measures probes against the load factor, counts the equality checks a bad hash causes in a real `dict`,
and shows what happens when a key changes after insertion. Every number is computed by the code.

```python
print("1. Python's hash()")
print("   hash(42) =", hash(42), "| hash(-1) =", hash(-1), "| hash(1) == hash(1.0) == hash(True):",
      hash(1) == hash(1.0) == hash(True))
print("   equal strings, equal hashes:", hash("table") == hash("ta" + "ble"))
print("   tuples of hashable values are hashable:", isinstance(hash((1, "a")), int))
try:
    hash([1, 2])
except TypeError as e:
    print("   hash([1, 2]) raises TypeError:", type(e).__name__)


class ChainedMap:
    """A hash map with separate chaining. Keys are ints; the bucket is key % capacity."""

    def __init__(self, capacity=4, max_load=0.75):
        self.buckets = [[] for _ in range(capacity)]
        self.size = 0
        self.max_load = max_load
        self.moves = 0          # entries copied during resizes

    def _bucket(self, key):
        return self.buckets[key % len(self.buckets)]

    def put(self, key, value):
        bucket = self._bucket(key)
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket[i] = (key, value)
                return
        bucket.append((key, value))
        self.size += 1
        if self.size / len(self.buckets) > self.max_load:
            self._resize(2 * len(self.buckets))

    def get(self, key, default=None):
        for k, v in self._bucket(key):
            if k == key:
                return v
        return default

    def remove(self, key):
        bucket = self._bucket(key)
        for i, (k, _) in enumerate(bucket):
            if k == key:
                bucket.pop(i)
                self.size -= 1
                return True
        return False

    def _resize(self, capacity):
        old = self.buckets
        self.buckets = [[] for _ in range(capacity)]
        for bucket in old:
            for k, v in bucket:
                self.buckets[k % capacity].append((k, v))
                self.moves += 1


print()
print("2. Separate chaining")
m = ChainedMap(capacity=4, max_load=10)     # no resizing yet, to show the chains
for key in [3, 7, 11, 4, 9]:
    m.put(key, key * 10)
for i, bucket in enumerate(m.buckets):
    print(f"   bucket {i}: {bucket}")
print("   get(11) =", m.get(11), "| get(5) =", m.get(5), "| remove(7):", m.remove(7), "| size:", m.size)

print()
print("3. Resizing keeps the load factor low")
m = ChainedMap()
for key in range(1, 1001):
    m.put(key * 7, key)
print("   1000 inserts: capacity", len(m.buckets), "| load factor", round(m.size / len(m.buckets), 3))
print("   entries moved by all resizes:", m.moves, "| per insert:", round(m.moves / m.size, 2))
print("   longest chain:", max(len(b) for b in m.buckets))


class LinearProbingMap:
    """Open addressing with linear probing. Deleted slots keep a tombstone so later keys stay reachable."""
    EMPTY, DELETED = object(), object()

    def __init__(self, capacity):
        self.keys = [self.EMPTY] * capacity
        self.values = [None] * capacity
        self.probes = 0

    def _slots(self, key):
        start = key % len(self.keys)
        for step in range(len(self.keys)):
            self.probes += 1
            yield (start + step) % len(self.keys)

    def put(self, key, value):
        first_free = None
        for i in self._slots(key):
            k = self.keys[i]
            if k is self.EMPTY:
                target = i if first_free is None else first_free
                self.keys[target], self.values[target] = key, value
                return
            if k is self.DELETED:
                if first_free is None:
                    first_free = i
            elif k == key:
                self.values[i] = value
                return
        if first_free is None:
            raise RuntimeError("table full")
        self.keys[first_free], self.values[first_free] = key, value

    def get(self, key, default=None):
        for i in self._slots(key):
            k = self.keys[i]
            if k is self.EMPTY:
                return default
            if k is not self.DELETED and k == key:
                return self.values[i]
        return default

    def remove(self, key):
        for i in self._slots(key):
            k = self.keys[i]
            if k is self.EMPTY:
                return False
            if k is not self.DELETED and k == key:
                self.keys[i] = self.DELETED
                self.values[i] = None
                return True
        return False

    def layout(self):
        def show(k):
            return "." if k is self.EMPTY else "X" if k is self.DELETED else str(k)
        return " ".join(show(k) for k in self.keys)


print()
print("4. Linear probing and tombstones (capacity 8, slot = key % 8)")
lp = LinearProbingMap(8)
for key in [10, 18, 26, 3]:
    lp.put(key, str(key))
print("   after 10, 18, 26, 3:", lp.layout())
lp.remove(18)
print("   after removing 18:  ", lp.layout())
print("   get(26) still finds it:", lp.get(26))


def lcg_keys(n, seed=12345):
    keys, x = set(), seed
    while len(keys) < n:
        x = (x * 1103515245 + 12345) % 2 ** 31
        keys.add(x)
    return sorted(keys)


print()
print("5. Load factor against probes (linear probing, 10007 slots, keys from a fixed generator)")
capacity = 10007
for alpha in (0.25, 0.5, 0.75, 0.9):
    n = int(alpha * capacity)
    keys = lcg_keys(n)
    table = LinearProbingMap(capacity)
    for k in keys:
        table.put(k, None)
    table.probes = 0
    for k in keys:
        table.get(k)
    hit = table.probes / n
    table.probes = 0
    for k in range(1, 2001):
        table.get(-k)                    # negative keys are never stored
    miss = table.probes / 2000
    formula_hit = 0.5 * (1 + 1 / (1 - alpha))
    formula_miss = 0.5 * (1 + 1 / (1 - alpha) ** 2)
    print(f"   load {alpha:.2f}: hit {hit:5.2f} probes (Knuth {formula_hit:5.2f}), "
          f"miss {miss:6.2f} (Knuth {formula_miss:6.2f})")


class BadKey:
    """Every key has the same hash, so all keys collide. Counts calls to __eq__."""
    checks = 0

    def __init__(self, v):
        self.v = v

    def __hash__(self):
        return 0

    def __eq__(self, other):
        BadKey.checks += 1
        return isinstance(other, BadKey) and self.v == other.v


class GoodKey(BadKey):
    def __hash__(self):
        return hash(self.v)


print()
print("6. A bad hash function turns a dict into a list")
n = 400
BadKey.checks = 0
good = {GoodKey(i): i for i in range(n)}
print(f"   distinct hashes, {n} inserts: fewer than {n} equality checks: {BadKey.checks < n}")
BadKey.checks = 0
bad = {BadKey(i): i for i in range(n)}
print(f"   one shared hash, {n} inserts: at least n(n-1)/4 = {n * (n - 1) // 4} equality checks: "
      f"{BadKey.checks >= n * (n - 1) // 4}")
BadKey.checks = 0
found = BadKey(n - 1) in bad
print(f"   one lookup of the last key: found {found}, at least {n // 2} equality checks: {BadKey.checks >= n // 2}")


class Point:
    def __init__(self, x, y):
        self.x, self.y = x, y

    def __hash__(self):
        return hash((self.x, self.y))

    def __eq__(self, other):
        return (self.x, self.y) == (other.x, other.y)


print()
print("7. Mutating a key after inserting it")
p = Point(1, 2)
seen = {p}
p.x = 5                                   # the hash changes, but the set still files p under the old one
print("   p in seen:", p in seen, "| Point(1, 2) in seen:", Point(1, 2) in seen, "| len(seen):", len(seen))
print("   frozen alternative, a tuple:", (1, 2) in {(1, 2)})
```

Output of this program:

```text
1. Python's hash()
   hash(42) = 42 | hash(-1) = -2 | hash(1) == hash(1.0) == hash(True): True
   equal strings, equal hashes: True
   tuples of hashable values are hashable: True
   hash([1, 2]) raises TypeError: TypeError

2. Separate chaining
   bucket 0: [(4, 40)]
   bucket 1: [(9, 90)]
   bucket 2: []
   bucket 3: [(3, 30), (7, 70), (11, 110)]
   get(11) = 110 | get(5) = None | remove(7): True | size: 4

3. Resizing keeps the load factor low
   1000 inserts: capacity 2048 | load factor 0.488
   entries moved by all resizes: 1542 | per insert: 1.54
   longest chain: 1

4. Linear probing and tombstones (capacity 8, slot = key % 8)
   after 10, 18, 26, 3: . . 10 18 26 3 . .
   after removing 18:   . . 10 X 26 3 . .
   get(26) still finds it: 26

5. Load factor against probes (linear probing, 10007 slots, keys from a fixed generator)
   load 0.25: hit  1.18 probes (Knuth  1.17), miss   1.45 (Knuth   1.39)
   load 0.50: hit  1.54 probes (Knuth  1.50), miss   2.76 (Knuth   2.50)
   load 0.75: hit  2.52 probes (Knuth  2.50), miss  10.55 (Knuth   8.50)
   load 0.90: hit  5.23 probes (Knuth  5.50), miss  45.30 (Knuth  50.50)

6. A bad hash function turns a dict into a list
   distinct hashes, 400 inserts: fewer than 400 equality checks: True
   one shared hash, 400 inserts: at least n(n-1)/4 = 39900 equality checks: True
   one lookup of the last key: found True, at least 200 equality checks: True

7. Mutating a key after inserting it
   p in seen: False | Point(1, 2) in seen: False | len(seen): 1
   frozen alternative, a tuple: True
```

## Step-by-Step Code Explanation

1. **`hash`.** Small integers hash to themselves, `hash(-1)` is `-2`, and equal numbers of different types hash the
   same. Equal strings hash the same within a run (the value itself changes between runs, so it is not printed).
   A list is refused.
2. **Chaining.** With resizing switched off, keys 3, 7 and 11 share bucket 3, so `get(11)` compares three keys.
   Removing 7 shortens that chain.
3. **Resizing.** 1000 inserts end with 2048 buckets and a load factor below 0.5. All the resizes together moved 1542
   entries, 1.54 per insert, and the longest chain has 1 key.
4. **Linear probing.** 10, 18 and 26 all start at slot 2 and fill 2, 3 and 4. After removing 18, its slot holds a
   tombstone, and `get(26)` still succeeds.
5. **Load factor.** For 10,007 slots and keys from a fixed generator, measured hits and misses follow Knuth's
   formulas: about 1.5 and 2.8 probes at half full, 5.2 and 45.3 at 90% full.
6. **Bad hash.** In a real `dict`, 400 keys with distinct hashes need fewer than 400 equality checks; 400 keys that
   all hash to 0 need at least 39,900, and even one lookup checks at least 200 keys.
7. **Changing a key.** After `p.x = 5`, the set still holds `p` under the hash of `(1, 2)`. Looking up `p` searches
   under the hash of `(5, 2)` and fails, and looking up `Point(1, 2)` finds the slot but the stored key no longer
   compares equal. The set still has one element that cannot be found.

## Practical Examples

1. **Counting words.** `Counter` or a `dict` keeps a count per word with one hash per word, instead of comparing each
   word with every other.
2. **De-duplication.** Adding items to a `set` removes repeats in \( O(n) \) average time.
3. **Caching.** `functools.lru_cache` stores results in a dict keyed by the arguments, which is why the arguments
   must be hashable.
4. **Joining data.** Building a dict from one table's key column and looking up each row of another is a hash join,
   \( O(n + m) \) instead of \( O(nm) \).

## Real-World Applications

- **Programming languages.** Python objects, modules and classes store their attributes in dicts; compilers keep
  symbol tables in hash tables.
- **Databases.** Hash indexes and hash joins find matching rows without sorting.
- **Caches and key-value stores.** Memcached and Redis map keys to values with hash tables.
- **Networking.** Routers and load balancers hash connection details to pick a server consistently.
- **Security.** Randomised string hashing (SipHash in CPython) protects web servers from hash-flooding attacks, where
  an attacker sends many keys chosen to collide.

## Common Mistakes

1. **Using a mutable object as a key, or mutating it after insertion.** The table files it under its old hash and
   cannot find it again.
2. **Defining `__eq__` without a matching `__hash__`.** Equal objects must have equal hashes; Python sets `__hash__`
   to `None` when a class defines only `__eq__`, which makes instances unhashable.
3. **Emptying a slot on deletion with open addressing.** Later keys in the same run become unreachable; use a
   tombstone.
4. **Forgetting to rehash on resize.** `hash(k) % m` depends on `m`, so every key must move to its new slot.
5. **Assuming \( O(1) \) always.** It is an average; many collisions or a nearly full table make operations slow.
6. **Relying on `hash()` of strings being the same between runs.** It is randomised; use `hashlib` for stable
   hashes, such as file checksums.

## Limitations

- **Average, not worst case.** The worst case is \( O(n) \) per operation when keys collide.
- **No order.** A hash table cannot give the smallest key or keys in a range quickly; use a sorted list with `bisect`
  or a balanced tree for that. (Python's `dict` remembers insertion order, but not sorted order.)
- **Memory overhead.** Empty slots and stored hashes cost space; a dict uses noticeably more memory than a list of
  the same pairs.
- **Resizing pauses.** One insert that triggers a resize costs \( O(n) \), which matters in real-time systems.

## Comparison with Related Concepts

| Structure | Lookup | Insert | Ordered | Notes |
|---|---|---|---|---|
| Unsorted list | \( O(n) \) | \( O(1) \) append | no | simplest |
| Sorted list + `bisect` | \( O(\log n) \) | \( O(n) \) | yes | good for static data |
| Hash table, chaining | \( O(1) \) average | \( O(1) \) average | no | handles high load gracefully |
| Hash table, open addressing | \( O(1) \) average | \( O(1) \) average | no | cache-friendly; used by `dict` |
| Balanced BST | \( O(\log n) \) | \( O(\log n) \) | yes | range queries, worst-case bounds |

## Interview Questions

1. **How does a hash table achieve \( O(1) \) average lookup?** A hash function maps the key to a slot; with a good
   hash and a bounded load factor, each slot holds \( O(1) \) keys on average.
2. **Compare separate chaining and open addressing.** Chaining keeps a list per slot and degrades slowly as the load
   grows; open addressing stores keys in the array, is cache-friendly, but needs tombstones and a lower load factor.
3. **Why does deletion in open addressing need tombstones?** Emptying a slot would break the probe path for keys
   stored after it.
4. **Why must dictionary keys be immutable?** A key's hash decides where it is stored; if the key changed, its hash
   would change and lookups would search the wrong place.
5. **What is the load factor and why resize?** It is keys divided by slots; probes grow quickly as it approaches 1,
   so tables double when it passes a limit, keeping operations \( O(1) \) amortised.

## Mini Assignment

1. Add a `keys()` method to the chained map that yields every key, and a `__contains__` method so `k in m` works.
2. Change the linear-probing map to **rebuild** itself (reinsert live keys into a fresh array) when tombstones fill
   more than a quarter of the slots, and count how often that happens in a long random run.
3. Implement **double hashing** (step size from a second hash) and compare its miss probes with linear probing at
   load factors 0.5, 0.75 and 0.9.
4. Write a class `Card(rank, suit)` with `__eq__` and `__hash__`, make it immutable with `@dataclass(frozen=True)`,
   and show that changing a field raises an error.

## Summary

- A hash table maps a key to a slot with `hash(key) % m`; collisions are normal.
- Separate chaining keeps a list per slot; open addressing probes for the next free slot and needs tombstones.
- The load factor \( \alpha = n/m \) controls the cost; tables double before \( \alpha \) gets large.
- Linear probing needs about \( \frac{1}{2}(1 + \frac{1}{1-\alpha}) \) probes per hit, and many more per miss.
- \( O(1) \) is an average: a bad hash makes operations \( O(n) \).
- Keys must be hashable and must not change while stored.

## Further Reading

- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 4th
  edition, MIT Press, Chapter 11 (hash tables).
- Donald E. Knuth, *The Art of Computer Programming*, Volume 3: *Sorting and Searching*, 2nd edition, Section 6.4
  (hashing).
- Python documentation, [object.\_\_hash\_\_](https://docs.python.org/3/reference/datamodel.html#object.__hash__).
- Python glossary, [hashable](https://docs.python.org/3/glossary.html#term-hashable).
