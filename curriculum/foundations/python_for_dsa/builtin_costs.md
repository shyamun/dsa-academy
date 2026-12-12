---
title: Time Cost of Python Built-ins
level: beginner
minutes: 45
runtime: 0
prerequisites: foundations.complexity.time_complexity, foundations.complexity.amortized_analysis
visualizations:
exercises: dsa.builtin.first_repeat, dsa.builtin.remove_value, dsa.builtin.range_sums
---

## Learning Objectives

By the end of this lesson you will be able to:

- State the cost of the common operations on `list`, `dict`, `set` and `str`, and say which ones are \( O(1) \),
  amortised \( O(1) \), \( O(n) \) or \( O(n \log n) \).
- Find the **hidden loops** inside one-liners such as `x in nums`, `nums.index(x)`, `nums.pop(0)`, `s[1:]` and
  `x in d.values()`.
- Explain why `dict` and `set` lookups are \( O(1) \) **on average** and when they degrade to \( O(n) \).
- Recognise that slices, `+` on lists and `sorted` build new objects, and choose in-place or streaming alternatives.
- Read a solution line by line and add up its real cost, including the built-ins it calls.

## Prerequisites

- [Analysing Running Time](topic:foundations.complexity.time_complexity): adding up the cost of loops.
- [Amortized Analysis](topic:foundations.complexity.amortized_analysis): why `list.append` is \( O(1) \) on average
  even though a single append can copy the whole list.
- Basic Python: lists, dictionaries, sets, strings, slices and `for` loops.

## Introduction

Python lets you write a lot of work in one short line. `if x in nums:` looks like a single step, but on a list it
compares `x` with every item until it finds a match. Put that line inside a loop and a solution that looks linear is
quadratic.

This lesson's program makes the hidden work visible. It wraps integers in a small class that counts every comparison
and every hash Python performs:

- `missing in items` on a list of 10,000 items makes **10,000** comparisons. The same question on a set makes **0**
  comparisons and **1** hash.
- `sorted` makes only **9,999** comparisons on 10,000 items that are already in order, because Python's sort
  detects runs.
- When 1000 keys share one hash value, building a dict needs at least **499,500** comparisons, not about 1000.

Knowing these costs is what turns "it works on the examples" into "it passes the 200,000-element test".

## Why This Concept Exists

Big-O analysis counts basic operations. In Python, many operations that look basic are not: they are loops written
in C. If you treat them as one step, your analysis is wrong, often by a factor of \( n \).

Three situations make this matter in practice:

- **Online judges** use inputs of \( 10^5 \) to \( 10^6 \) items. An accidental \( O(n^2) \) built-in is the most
  common reason a correct Python solution times out.
- **Interviews.** Interviewers ask "what is the complexity of this line?" about `in`, `pop(0)`, slicing and string
  building, because they separate people who know the data structure from people who know the syntax.
- **Production code.** A membership test against a list inside a request handler is fine with 50 items and becomes
  the bottleneck with 50,000.

## Detailed Explanation

### Lists: a dynamic array

A Python `list` is a contiguous array of references with spare capacity at the end. Everything follows from that
layout.

| Operation | Cost | Why |
|---|---|---|
| `nums[i]`, `nums[i] = x`, `len(nums)` | \( O(1) \) | Index arithmetic; the length is stored |
| `nums.append(x)`, `nums.pop()` | amortised \( O(1) \) | Uses the spare capacity at the end |
| `nums.insert(i, x)`, `nums.pop(i)`, `del nums[i]` | \( O(n - i) \) | Every later item shifts by one place |
| `x in nums`, `nums.index(x)`, `nums.count(x)`, `nums.remove(x)` | \( O(n) \) | Scans and compares one by one |
| `nums[a:b]` | \( O(b - a) \) | Builds a new list and copies the references |
| `nums + other` | \( O(n + m) \) | Builds a new list |
| `nums.extend(other)`, `nums += other` | amortised \( O(m) \) | Appends in place |
| `nums.sort()`, `sorted(nums)` | \( O(n \log n) \), \( O(n) \) on sorted input | Timsort detects runs |
| `min(nums)`, `max(nums)`, `sum(nums)` | \( O(n) \) | One pass |
| `nums.reverse()` | \( O(n) \) | Swaps in place |

`insert(0, x)` and `pop(0)` are the classic traps: the front of an array is the expensive end. Our program builds
20,000 items with `insert(0, x)` and confirms it is more than 10 times slower than `append`. Emptying a list with
`pop(0)` is more than 3 times slower than with `pop()`. Use `collections.deque` when you need both ends
([deque, Counter and defaultdict](topic:foundations.python_for_dsa.collections_module)).

### Membership is where the hidden loops live

`x in container` means very different things:

- On a **list, tuple or string** it is a linear scan. Our counting class shows it: finding `first` costs 1 comparison,
  finding `last` costs 10,000, and confirming that `missing` is absent also costs 10,000. `index` and `count` scan
  the same way, and `count` always reads the whole list.
- On a **set or dict** it hashes `x` once and looks in one slot. `missing in as_set` costs 1 hash and 0 comparisons
  (no stored key had the same hash); `last in as_set` costs 1 hash and 1 comparison (to confirm the match).
- On **`d.values()`** it is a linear scan again: 10,000 comparisons. Only the **keys** of a dict are hashed.

### Dicts and sets: hash tables

A `dict` stores each key in a slot chosen from `hash(key)`. Looking a key up computes the hash, goes to that slot
and compares only with keys whose hash matches. With a good hash function the expected number of comparisons is a
small constant, so these operations are \( O(1) \) **on average**:

- `d[k]`, `d[k] = v`, `k in d`, `del d[k]`, `d.get(k)`, and the same for `set.add`, `in`, `discard`.
- `len(d)`: the size is stored.

Some dict and set operations are not constant:

- Iterating, `list(d)`, `d.values()`, `max(d, key=d.get)`, `set(nums)` and `dict(pairs)` are \( O(n) \).
- `a | b`, `a & b` and `a - b` on sets are about \( O(\mathrm{len}(a) + \mathrm{len}(b)) \).
- A table that fills up is rebuilt with more slots. Like list growth, that is amortised \( O(1) \) per insertion.

The worst case is \( O(n) \) per operation: if many keys share a hash, every lookup compares against all of them. Our
`BadKey` returns 42 for every key. Building a dict of \( m \) such keys needs at least \( m(m-1)/2 \) comparisons:
4950 for 100 keys and 499,500 for 1000. The measured count is a little higher because of details inside CPython's
table, and the program checks that it stays within 10%. Built-in types such as `int` and `str` hash well, and
CPython randomises string hashes per process to stop attackers from forcing collisions.

Keys must be **hashable**: immutable values such as numbers, strings and tuples of them. A `list` cannot be a key;
convert it to a `tuple` first, which costs \( O(\mathrm{length}) \).

### Strings: immutable sequences

A `str` cannot be changed after it is created, so every operation that "changes" a string builds a new one.

- `s[i]` and `len(s)` are \( O(1) \).
- `s[a:b]`, `s + t`, `s.upper()`, `s.replace(...)`, `s.split()` and `s.strip()` build new strings: \( O(n) \).
- `t in s` and `s.find(t)` scan: up to \( O(nm) \) in the worst case for a pattern of length \( m \), usually much less.
- `"".join(parts)` is \( O(\mathrm{total\ length}) \): it measures the parts, allocates once, and copies each part once.

Building a string with `s += piece` in a loop is \( O(n^2) \) **by the language rules**, because each step may copy
everything so far. CPython has an optimisation: when nothing else refers to `s`, it can grow the string in place.
Our program shows both sides with a growth test: it builds 100,000 characters, then 200,000. With plain `s += 'x'`
the time roughly doubles, so the loop is linear. Keep one other reference to the old string inside the loop, and the
optimisation is off: the time roughly quadruples, so the same loop is quadratic. Other Python implementations do not
promise the optimisation at all. Use `join` (or
`io.StringIO`) when you build a long string piece by piece.

### Slices are copies

`nums[a:b]` creates a new list of \( b - a \) references, and `s[a:b]` a new string. The copy is shallow: the new list
refers to the same objects. The program checks both facts: `b = a[:]` is a different list, so changing `b[0]` leaves
`a` alone, while `c = a` is the same list under a second name.

A slice is cheap to write and easy to forget. `sum(big[1:])` first copies 199,999 references and then sums them. The
program measures the peak memory with `tracemalloc` and finds it more than 100 times larger than
`sum(islice(big, 1, None))`, which reads the same items without copying. Inside a loop or a recursion, a slice per
step turns \( O(n) \) into \( O(n^2) \).

### Sorting

`list.sort()` sorts in place and `sorted(it)` returns a new list. Both use Timsort, which is \( O(n \log n) \) in the
worst case and stable. Timsort first looks for **runs** that are already ascending or strictly descending. Our
program sorts 10,000 items:

- already sorted: 9,999 comparisons, one per neighbouring pair;
- reversed: 9,999 comparisons, then one reversal of the run;
- shuffled: between \( \frac{1}{2} n \log_2 n \) and \( n \log_2 n \) comparisons.

So sorting nearly sorted data is close to linear. The exact count on shuffled data depends on the Python version, so
the program checks the range instead of printing the number.

## Intuition

Picture a list as a row of numbered lockers and a dict as a wall of pigeonholes labelled by a hash.

- Opening locker 5,000 is instant: you know where it is. That is `nums[i]`.
- Asking "is there a red jumper in any locker?" means opening lockers until you find one. That is `x in nums`.
- Putting a new locker at the **front** of the row means moving every jumper one locker along. That is
  `insert(0, x)`.
- A pigeonhole wall lets you go straight to the right hole from the label, then check the few letters in it. If a
  prankster gives every letter the same label, all the letters pile into one hole and you are back to checking them
  one by one.

When a line of Python looks like one step, ask: does this need to look at every item?

## Mathematical Foundation

We count **basic operations**: one comparison, one hash, one reference copied. A built-in call contributes the
number of basic operations it performs:

$$T(\mathrm{program}) = \sum_{\mathrm{lines}} (\mathrm{times\ executed}) \times (\mathrm{cost\ per\ execution})$$

For a hash table with \( n \) keys in \( M \) slots, the **load factor** is \( \alpha = n / M \). CPython keeps
\( \alpha \le 2/3 \) by growing the table. Under the usual assumption that hashes spread keys evenly, an unsuccessful
search inspects about \( 1/(1-\alpha) \) slots on average in open addressing, which is 3 when \( \alpha = 2/3 \). That constant is
why we write \( O(1) \) on average.

If all \( m \) keys share one hash, the \( k \)-th insertion (counting from 1) must compare the new key with the
\( k - 1 \) keys already there:

$$\sum_{k=1}^{m} (k - 1) = \frac{m(m-1)}{2} = \Theta(m^2)$$

## Mathematical Derivation

**Repeated `insert(0, x)`.** The \( k \)-th insertion (counting from 1) shifts the \( k - 1 \) items already in the list.
Building \( n \) items:

$$\sum_{k=1}^{n} (k - 1) = \frac{n(n-1)}{2}$$

shifts. For \( n = 20{,}000 \) that is 199,990,000 moves, against at most \( 3n = 60{,}000 \) writes for appends (one
write each plus the amortised copies from resizing, as derived in the amortized analysis lesson).

**Repeated `out = out + [i]`.** Step \( k \) builds a new list of \( k \) items, copying \( k - 1 \) old references plus one
new one:

$$\sum_{k=1}^{n} k = \frac{n(n+1)}{2} = \Theta(n^2)$$

**Membership in a loop.** Checking `x in seen_list` for each of \( n \) values, when `seen_list` holds the values
before it, costs up to \( 0 + 1 + \cdots + (n-1) = n(n-1)/2 \) comparisons. The same loop with a set costs \( n \) hashes
and at most a few comparisons each: \( \Theta(n) \).

**Sorted input.** Timsort walks the list once to find runs. On ascending data the whole list is one run, found with
\( n - 1 \) comparisons of neighbours, and no merging is needed. For \( n = 10{,}000 \) that is 9,999, as printed. A
strictly descending list is also one run: the same \( n - 1 \) comparisons find it, and it is reversed in place
without further comparisons.

## Diagrams

Why `insert(0, x)` is \( O(n) \): every reference shifts one slot to the right.

```text
before:  [ a | b | c | d | . ]      . = spare capacity
                \   \   \   \
shift:   [ . | a | b | c | d ]      4 moves for 4 items
insert:  [ x | a | b | c | d ]
```

Why `append(x)` is amortised \( O(1) \): it writes into spare capacity at the end.

```text
before:  [ a | b | c | d | . | . | . | . ]
append:  [ a | b | c | d | x | . | . | . ]   1 write, nothing moves
```

A hash table lookup: hash, go to one slot, compare only there.

```text
hash("cat") % 8 = 5

slot:  0     1     2     3     4     5      6     7
      [ ]  [dog]  [ ]   [ ]  [owl] [cat]  [ ]   [ ]
                                     ^
                          1 hash + 1 comparison
```

The same table when every key has the same hash. CPython probes other slots, but each probe compares again:

```text
every key -> slot 2:  compare with key 1, key 2, ..., key k-1   (k - 1 comparisons for the k-th key)
```

## Python Implementation

The program counts comparisons and hashes exactly with a wrapper class, measures memory with `tracemalloc`, and
times the operations whose cost is moving memory rather than comparing. Times change from machine to machine, so it
prints only comparisons with a wide margin.

```python
import math
import random
import time
import tracemalloc
from itertools import islice

# 1. Count the hidden comparisons inside one-line operations.
class Item:
    """An integer wrapper that counts how often Python compares or hashes it."""
    eq = lt = hashes = 0
    def __init__(self, v):
        self.v = v
    def __eq__(self, other):
        Item.eq += 1
        return self.v == other.v
    def __lt__(self, other):
        Item.lt += 1
        return self.v < other.v
    def __hash__(self):
        Item.hashes += 1
        return hash(self.v)

def counted(action):
    """Run action() and return how many __eq__, __lt__ and __hash__ calls it made."""
    Item.eq = Item.lt = Item.hashes = 0
    action()
    return Item.eq, Item.lt, Item.hashes

n = 10_000
items = [Item(v) for v in range(n)]
as_set = set(items)
as_dict = {it: Item(it.v) for it in items}
missing, last, first = Item(-1), Item(n - 1), Item(0)

print(f"{'operation on 10000 items':<26} {'__eq__':>7} {'__hash__':>9}")
for name, action in [
    ("first in list", lambda: first in items),
    ("last in list", lambda: last in items),
    ("missing in list", lambda: missing in items),
    ("items.index(last)", lambda: items.index(last)),
    ("items.count(first)", lambda: items.count(first)),
    ("missing in set", lambda: missing in as_set),
    ("last in set", lambda: last in as_set),
    ("last in dict", lambda: last in as_dict),
    ("missing in dict.values()", lambda: missing in as_dict.values()),
]:
    e, _, h = counted(action)
    print(f"{name:<26} {e:>7} {h:>9}")

# 2. Sorting: Timsort finds runs, so sorted or reversed input costs n - 1 comparisons.
for label, data in [("already sorted", list(range(n))),
                    ("reversed", list(range(n, 0, -1))),
                    ("shuffled", random.Random(7).sample(range(n), n))]:
    wrapped = [Item(v) for v in data]
    _, lt, _ = counted(lambda: sorted(wrapped))
    if label == "shuffled":
        bound = n * math.log2(n)
        print(f"sorted({label}): between n log2 n / 2 and n log2 n comparisons: {bound / 2 < lt < bound}")
    else:
        print(f"sorted({label}): {lt} comparisons")

# 3. When every key has the same hash, a dict behaves like a list.
class BadKey:
    eq = 0
    def __init__(self, v):
        self.v = v
    def __hash__(self):
        return 42                      # every key lands in the same place
    def __eq__(self, other):
        BadKey.eq += 1
        return self.v == other.v

for m in (100, 1000):
    BadKey.eq = 0
    d = {BadKey(v): v for v in range(m)}
    pairs = m * (m - 1) // 2
    print(f"{m} keys, one shared hash: at least m(m-1)/2 = {pairs} comparisons: {BadKey.eq >= pairs},"
          f" within 10% of it: {BadKey.eq <= 1.1 * pairs}")

# 4. Slices are copies; plain assignment is not.
a = list(range(5))
b = a[:]
b[0] = 99
print("b = a[:] makes a new list:", b is not a, "| a unchanged:", a)
c = a
c[0] = 99
print("c = a shares one list:", c is a, "| a changed:", a)

def peak_bytes(fn):
    tracemalloc.start()
    fn()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak

big = list(range(200_000))
assert sum(big[1:]) == sum(islice(big, 1, None))
print("sum(big[1:]) peak memory over 100 times sum(islice(big, 1, None)):",
      peak_bytes(lambda: sum(big[1:])) > 100 * peak_bytes(lambda: sum(islice(big, 1, None))))

# 5. Timed comparisons with a wide gap. Only the comparison is printed, because times vary between machines.
def seconds(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - start)
    return best

def build_by_append(k):
    out = []
    for i in range(k):
        out.append(i)          # amortised O(1)
    return out

def build_by_insert_front(k):
    out = []
    for i in range(k):
        out.insert(0, i)       # shifts every item already there
    return out[::-1]

def build_by_concat(k):
    out = []
    for i in range(k):
        out = out + [i]        # copies the whole list every time
    return out

def drain_from_end(k):
    out = list(range(k))
    while out:
        out.pop()

def drain_from_front(k):
    out = list(range(k))
    while out:
        out.pop(0)             # shifts every remaining item left

k = 20_000
assert build_by_append(k) == build_by_insert_front(k) == build_by_concat(k)
t_append = seconds(lambda: build_by_append(k))
print(f"build {k} items: insert(0, x) over 10 times slower than append: {seconds(lambda: build_by_insert_front(k)) > 10 * t_append}")
print(f"build {k} items: out = out + [x] over 10 times slower than append: {seconds(lambda: build_by_concat(k)) > 10 * t_append}")
print(f"empty {k} items: pop(0) over 3 times slower than pop(): {seconds(lambda: drain_from_front(k)) > 3 * seconds(lambda: drain_from_end(k))}")

def concat_string(k):
    s = ""
    for _ in range(k):
        s += "x"
    return s

def concat_string_shared(k):
    s, previous = "", None
    for _ in range(k):
        previous = s           # a second reference to the same string
        s += "x"
    return s

def join_string(k):
    return "".join(["x" for _ in range(k)])

def growth(fn, k, repeat, trials=1):
    # With trials=3, the median of three ratios, so one noisy measurement cannot flip the answer.
    ratios = sorted(seconds(lambda: fn(2 * k), repeat) / seconds(lambda: fn(k), repeat) for _ in range(trials))
    return "roughly doubles (linear)" if ratios[trials // 2] < 3 else "roughly quadruples (quadratic)"

k = 100_000
assert concat_string(k) == concat_string_shared(k) == join_string(k)
print(f"{k} -> {2 * k} characters, s += 'x': time {growth(concat_string, k, 7, trials=3)}")
print(f"{k} -> {2 * k} characters, s += 'x' with a second reference: time {growth(concat_string_shared, k, 3)}")
```

Output of this program:

```text
operation on 10000 items    __eq__  __hash__
first in list                    1         0
last in list                 10000         0
missing in list              10000         0
items.index(last)            10000         0
items.count(first)           10000         0
missing in set                   0         1
last in set                      1         1
last in dict                     1         1
missing in dict.values()     10000         0
sorted(already sorted): 9999 comparisons
sorted(reversed): 9999 comparisons
sorted(shuffled): between n log2 n / 2 and n log2 n comparisons: True
100 keys, one shared hash: at least m(m-1)/2 = 4950 comparisons: True, within 10% of it: True
1000 keys, one shared hash: at least m(m-1)/2 = 499500 comparisons: True, within 10% of it: True
b = a[:] makes a new list: True | a unchanged: [0, 1, 2, 3, 4]
c = a shares one list: True | a changed: [99, 1, 2, 3, 4]
sum(big[1:]) peak memory over 100 times sum(islice(big, 1, None)): True
build 20000 items: insert(0, x) over 10 times slower than append: True
build 20000 items: out = out + [x] over 10 times slower than append: True
empty 20000 items: pop(0) over 3 times slower than pop(): True
100000 -> 200000 characters, s += 'x': time roughly doubles (linear)
100000 -> 200000 characters, s += 'x' with a second reference: time roughly quadruples (quadratic)
```

## Step-by-Step Code Explanation

1. **`Item`** wraps an integer and increments a class-level counter in `__eq__`, `__lt__` and `__hash__`. Python calls
   these methods whenever it compares or hashes an `Item`, so the counters record exactly what each built-in does.
   `counted` resets the counters, runs one action and returns them.
2. **The membership table.** `first in items` stops at the first item: 1 comparison. `last` and `missing` need the
   whole list: 10,000 comparisons each. `index` scans to the match and `count` always reads everything. The set and
   dict rows compute one hash; they compare only when a stored key has the same hash, which happens for `last` (the
   match) and not for `missing`. `in as_dict.values()` scans all 10,000 values, because values are not hashed.
3. **Sorting.** Each list is wrapped in `Item`s and sorted while `__lt__` is counted. The sorted and reversed lists each
   cost 9,999 comparisons. For the shuffled list the program checks that the count lies between
   \( \frac12 n \log_2 n \approx 66{,}439 \) and \( n \log_2 n \approx 132{,}877 \).
4. **`BadKey`** returns the same hash for every key, so each new key must be compared with the keys already stored.
   The program checks the count against \( m(m-1)/2 \) from below and within 10% from above, because the exact count
   depends on CPython's table layout.
5. **Slices.** `a[:]` returns a new list; assignment only adds a name. `peak_bytes` uses `tracemalloc` to compare the
   memory of summing a slice with summing an `islice`, which yields items without building a list.
6. **`seconds`** runs a function three times and keeps the fastest run, which is the least disturbed by other
   programs. The build functions produce the same list (the `assert` checks it); only their cost differs.
   `build_by_insert_front` reverses its result at the end so that all three return `0, 1, 2, ...`.
7. **Strings.** `concat_string` uses `+=`, which CPython can grow in place. `concat_string_shared` keeps `previous`
   pointing at the old string, so CPython must copy it on every step. `join_string` is the reliable linear way.
   **`growth`** times a builder at \( k \) and \( 2k \) characters and divides. A linear loop gives a ratio near 2 and a
   quadratic one near 4, so 3 separates them. Comparing a function with itself at two sizes is steadier than
   comparing two different functions against a fixed factor, because the machine's speed cancels out. The fast
   builder takes a few milliseconds, so it is timed 7 times to steady the minimum, and its ratio is measured
   three times and the middle one kept, so one noisy measurement cannot flip the answer.

## Practical Examples

**Example 1: duplicates in a list.** Both versions are correct; only one survives \( n = 10^5 \).

```python-norun
def has_duplicate_slow(nums):          # O(n^2): `in` on a growing list
    seen = []
    for x in nums:
        if x in seen:
            return True
        seen.append(x)
    return False

def has_duplicate(nums):               # O(n) average: `in` on a set
    return len(set(nums)) < len(nums)
```

**Example 2: a queue built on a list.** `queue.pop(0)` in a breadth-first search shifts the whole queue on every
step, so a BFS over \( n \) nodes costs \( O(n^2) \) instead of \( O(n) \). `collections.deque.popleft()` is \( O(1) \).

**Example 3: removing items while looping.** `while x in nums: nums.remove(x)` scans from the start on every pass and
shifts the tail on every removal: \( O(n^2) \) in the worst case. One pass with a read index and a write index, then
`del nums[write:]`, is \( O(n) \). The second coding challenge asks for this.

**Example 4: range sums.** `sum(nums[i:j])` for each of \( q \) queries copies and adds up to \( n \) items per query:
\( O(nq) \). A prefix-sum list built once in \( O(n) \) answers each query with one subtraction. The third coding
challenge asks for this, and
[Prefix Sums and Difference Arrays](topic:linear_structures.arrays_strings.prefix_sums) goes further.

**Example 5: frequency of words.** `{w: words.count(w) for w in words}` runs `count` once per word: \( O(n^2) \). A
dict updated in one pass, or `collections.Counter(words)`, is \( O(n) \).

## Real-World Applications

- **Request handlers and data pipelines.** Checking each incoming record against an allow-list stored as a list is a
  common slow spot; converting the list to a set once at start-up fixes it.
- **Log and text processing.** Assembling output with `join` or writing to a file stream keeps memory and time
  linear when the output is large.
- **Deduplication and joins.** Database-style operations in Python (grouping, matching two datasets by key) are
  fast because they build a dict or set first and then do \( O(1) \) lookups.
- **Security.** Hash flooding attacks once sent web servers thousands of keys with colliding hashes, turning each
  request into \( O(n^2) \) work. That is why CPython randomises string hashes.
- **Competitive programming.** Knowing that `list.pop(0)`, slicing and `in` on a list are linear is often the
  difference between "Accepted" and "Time Limit Exceeded" in Python.

## Common Mistakes

- **Treating `x in nums` as \( O(1) \).** It is \( O(n) \) on a list, tuple or string. Convert to a set once if you test
  membership many times.
- **Using a list as a queue.** `pop(0)` and `insert(0, x)` shift everything. Use `collections.deque`.
- **Slicing inside loops and recursion.** `nums[1:]`, `s[i:]` and `nums[::-1]` all copy.
- **Searching values instead of keys.** `x in d.values()` is a scan; if you need fast lookups by value, keep a second
  dict from value to key.
- **Counting with `count` in a loop.** `nums.count(x)` reads the whole list every call.
- **Rebuilding instead of updating.** `out = out + [x]` copies the list; `out.append(x)` does not. The same goes for
  `t = t + (x,)` on tuples, which are immutable.
- **Assuming `+=` on strings is always fine.** It is fast in CPython only while nothing else refers to the string.
  `"".join` is fast everywhere.
- **Forgetting that `sorted` returns a new list.** Sorting a copy costs \( \Theta(n) \) extra space; `nums.sort()` sorts in
  place.

## Limitations

- **Average is not worst case.** Hash-table bounds assume keys spread evenly. Adversarial or badly hashed keys
  can make every operation \( O(n) \).
- **Constants differ a lot.** Built-ins run in C, so an \( O(n) \) built-in such as `sum` can beat an \( O(n) \) Python loop
  by a factor of 10 or more. Big-O compares growth, not speed at one size.
- **The costs are CPython's.** The language reference promises behaviour, not costs. Other implementations (PyPy,
  MicroPython) may differ, especially for string concatenation.
- **Memory moves are fast.** Shifting a list in `insert(0, x)` is one `memmove` in C, so it stays fast for a few
  thousand items. The quadratic growth only shows at larger sizes.
- **Bytes are hard to predict.** Object sizes and growth patterns change between Python versions, which is why this
  lesson prints memory and time only as comparisons.

## Comparison with Related Concepts

| Need | Slow choice | Cost | Better choice | Cost |
|---|---|---|---|---|
| Many membership tests | `x in list` | \( O(n) \) each | `x in set` | \( O(1) \) average |
| Queue (add at back, take at front) | `list.pop(0)` | \( O(n) \) each | `deque.popleft()` | \( O(1) \) |
| Build a long string | `s += part` | \( O(n^2) \) without CPython's trick | `"".join(parts)` | \( O(n) \) |
| Build a list | `out = out + [x]` | \( O(n) \) each | `out.append(x)` | amortised \( O(1) \) |
| Sum of a range, many times | `sum(nums[i:j])` | \( O(j - i) \) each | prefix sums | \( O(1) \) each |
| Count occurrences | `nums.count(x)` in a loop | \( O(n) \) each | `Counter(nums)` once | \( O(n) \) total |
| Smallest item, repeatedly | `min(nums)` then remove | \( O(n) \) each | `heapq` | \( O(\log n) \) each |

The last two rows lead into the next lessons:
[deque, Counter and defaultdict](topic:foundations.python_for_dsa.collections_module) and
[heapq and bisect](topic:foundations.python_for_dsa.heapq_bisect).

## Interview Questions

1. **What is the time complexity of `x in nums` for a list, and for a set?** \( O(n) \) for a list (a linear scan with up to
   \( n \) comparisons) and \( O(1) \) on average for a set (one hash and usually at most one comparison). A set's worst
   case is \( O(n) \) when many keys collide.
2. **Why is `list.pop(0)` slow, and what do you use instead?** A list is an array, so removing the first item shifts the
   remaining \( n - 1 \) references left: \( O(n) \). `collections.deque.popleft()` is \( O(1) \).
3. **Is building a string with `+=` in a loop \( O(n^2) \)?** By the language rules, yes, because strings are immutable
   and each step may copy everything so far. CPython often grows the string in place when nothing else refers to it,
   so it is usually linear in practice. `"".join(parts)` is linear everywhere.
4. **What does `nums[1:]` cost?** \( O(n) \) time and \( O(n) \) extra space: it builds a new list of \( n - 1 \) references.
   Inside a recursion, that makes the whole function \( O(n^2) \).

## Mini Assignment

1. Give the complexity of each line for a list `nums` of length \( n \), then confirm two of them with the `Item`
   counting class: (a) `nums[-1]`; (b) `nums.index(max(nums))`; (c) `len(set(nums)) == len(nums)`;
   (d) `nums.remove(nums[0])`; (e) `sorted(nums)[0]`.
2. Rewrite `{w: words.count(w) for w in words}` in \( O(n) \) without importing anything. Use `Item` to count the
   comparisons of both versions on 2,000 words.
3. Time `build_by_insert_front(k)` for \( k = 10{,}000 \), \( 20{,}000 \) and \( 40{,}000 \). By what factor does the time grow
   when \( k \) doubles? What factor does the derivation predict?
4. Find out how many comparisons `sorted` makes on `[0, 1, 2, ..., 4999] + [4999, 4998, ..., 0]` (one ascending run
   then one descending run). Explain the number from what Timsort does with runs.

## Summary

- A Python one-liner can hide a loop. `in`, `index`, `count`, `remove`, `insert(0, x)`, `pop(0)`, slicing, `+` on
  lists and strings, and `sorted` all cost time proportional to the data they touch.
- Lists are dynamic arrays: fast at the end and by index, slow at the front and for searches.
- Dicts and sets are hash tables: `in`, lookup, insert and delete are \( O(1) \) on average, but `in d.values()` is a
  scan, and colliding hashes make every operation linear.
- Strings are immutable. Build long strings with `"".join`, not repeated `+`.
- Slices copy. Use indices, `islice` or prefix sums when you would otherwise slice inside a loop.
- Timsort is \( O(n \log n) \) and close to \( O(n) \) on data that is already nearly sorted.

## Further Reading

- The Python Wiki, *TimeComplexity*: a table of the costs of `list`, `deque`, `dict` and `set` operations in CPython.
- The Python documentation, *Sorting Techniques* (Sorting HOW TO), and Tim Peters's `listsort.txt` in the CPython
  source, which explains runs and merging in Timsort.
- Luciano Ramalho, *Fluent Python*, 2nd edition, Chapter 3 (dictionaries and sets) and Chapter 2 (sequences).
- Brett Slatkin, *Effective Python*, 2nd edition, items on `deque`, `bisect` and `heapq`.
