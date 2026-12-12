---
title: Linear Search
level: beginner
minutes: 35
runtime: 0
prerequisites: foundations.complexity.time_complexity, linear_structures.arrays_strings.arrays
exercises: dsa.lin.first_match, dsa.lin.first_common, dsa.lin.min_and_max
---

## Learning Objectives

By the end of this lesson you will be able to:

- Write a linear search that returns the first matching index, or −1, and stops as soon as it finds a match.
- Count its cost exactly: p + 1 checks to find the item at position p, (n + 1)/2 on average over every position, and
  n for an item that is not there.
- Use Python's built-in linear searches (`in`, `list.index`, `list.count`, `next` with a generator) and know that
  each of them is O(n) on a list.
- Explain the sentinel trick, self-organising lists (move to front and transpose) and finding the minimum and
  maximum together with fewer comparisons.
- Decide from the number of searches whether to search linearly, sort first, or build a set.

## Prerequisites

- [Analysing Running Time](topic:foundations.complexity.time_complexity): counting the basic steps an algorithm takes.
- [Arrays and Dynamic Arrays](topic:linear_structures.arrays_strings.arrays): indexing and scanning a Python list.

## Introduction

**Linear search** looks at the items of a sequence one by one, from the start, until it finds what it wants or runs
out of items. It needs nothing from the data: no order, no hashing, not even random access. That makes it the
search you use on a list nobody has sorted, on a stream you can read only once, on a linked list, and with a
condition more complicated than equality, such as "the first order over 100 pounds".

Its cost grows with the length of the sequence: O(n) in the worst case. The rest of the module is about doing
better when the data allows it. This lesson is about doing linear search well and knowing when it is the right
choice.

## Why This Concept Exists

Every faster search needs something prepared in advance. Binary search needs sorted data, and sorting 10,000
values costs the program 120,158 comparisons. A hash set needs every item hashed and stored. When you search only
a few times, that preparation costs more than it saves: the program finds that for 10,000 values, linear search is
cheaper than sorting first for up to 24 searches, and sorting first wins from the 25th.

Linear search is also the only choice when the data cannot be prepared: a generator that produces values once, a
file read line by line, or a condition you cannot sort or hash by.

## Detailed Explanation

### The algorithm

```python-norun
def linear_search(a, target):
    for i, x in enumerate(a):
        if x == target:
            return i          # stop at the first match
    return -1                 # looked at every item
```

Two details matter. It returns the **first** match, because it stops at once. And it returns a value that cannot
be an index, −1, when the target is missing. Python's own `list.index` raises `ValueError` instead.

### Cost

Count equality checks. Finding the item at position p costs p + 1 checks. If the target is equally likely to be at
any of the n positions, the average is

(1 + 2 + ... + n) / n = (n + 1) / 2,

which is 500.5 for n = 1000, as the program prints. A missing item costs n checks, and so does the last one. So
linear search is O(n) in the worst and average cases and O(1) in the best case.

### Built-in linear searches

On a list, all of these scan from the start:

- `x in a` stops at the first match and returns `True` or `False`.
- `a.index(x)` returns the first index and raises `ValueError` if there is none.
- `a.count(x)` always scans everything.
- `next((v for v in a if cond(v)), default)` returns the first item that satisfies a condition, or `default`.
- `[i for i, v in enumerate(a) if v == x]` collects every index.

They run in C and are much faster per item than a Python loop, but the number of items they look at is the same.
On a `set` or `dict`, `in` is a hash lookup, not a linear search: see
[Sets and Membership Tests](topic:linear_structures.hashing.sets_membership).

### The sentinel trick

A plain loop makes two tests per item: "is the index still inside the list?" and "is this the target?". If you
first put the target at the end of the list (the **sentinel**), the search is sure to stop, so the bounds test can
go. The program counts 2n + 1 tests against n + 1 for a missing item. In Python the bounds test is hidden inside
`for`, so the trick matters mainly in languages like C; the list must also be restored afterwards.

### Self-organising lists

If some items are asked for much more often than others, moving them towards the front makes later searches
shorter. Two simple rules:

- **Move to front:** after finding an item, move it to position 0.
- **Transpose:** after finding an item, swap it with the item in front of it.

On 20,000 skewed requests over 200 keys, the program counts 86.3 checks per request with a fixed order, 49.3 with
transpose and 46.9 with move to front. The best fixed order (most popular first) gives 33.9, but you can only
build it if you know the frequencies in advance.

### Minimum and maximum together

Finding the minimum takes n − 1 comparisons and the maximum another n − 1. Taking the items in pairs does better:
compare the two items of a pair with each other, then compare only the smaller with the minimum so far and only the
larger with the maximum so far. That is 3 comparisons per pair, so about 3n/2 in all: 1,498 instead of 1,998 for
n = 1000.

## Intuition

Linear search is looking for your keys by checking every pocket in turn. You stop when you find them; if they are
in the last pocket, or not there at all, you check every pocket. Putting the keys in the same pocket every time is
the self-organising idea; labelling the pockets is the preparation that faster searches need.

## Mathematical Foundation

With n items and the target equally likely to be at each position, the number of checks C is uniform on
\( \{1, 2, \ldots, n\} \), so

$$ E[C] = \frac{1}{n} \sum_{p=1}^{n} p = \frac{n + 1}{2}. $$

For k searches, linear search costs about \( k(n + 1)/2 \) checks. Sorting first costs \( S(n) \) comparisons,
about \( n \log_2 n \), and then each binary search costs about \( \log_2 n \). Sorting first pays off when

$$ k \cdot \frac{n + 1}{2} > S(n) + k \log_2 n. $$

For minimum and maximum together, n even: one comparison for the first pair and 3 for each of the other
\( n/2 - 1 \) pairs,

$$ 1 + 3\left(\frac{n}{2} - 1\right) = \frac{3n}{2} - 2, $$

and for n odd, \( 3(n - 1)/2 \). Both are at most \( 3\lfloor n/2 \rfloor \).

## Mathematical Derivation

**The average.** The sum \( 1 + 2 + \cdots + n = n(n + 1)/2 \), so dividing by n gives \( (n + 1)/2 \). For
n = 1000 this is 500.5.

**The crossover for n = 10,000.** The program measures \( S(n) = 120{,}158 \) comparisons for Python's sort on
these values and 13 for one binary search. Linear search costs \( 5000.5k \). At k = 24 that is 120,012 against
\( 120{,}158 + 24 \cdot 13 = 120{,}470 \), so linear search is still cheaper. At k = 25 it is 125,012.5 against
120,483, so sorting first wins.

**Why the pair method cannot miss.** The minimum of the whole list is the smaller item of its pair (or the single
unpaired item), so it is always compared with the minimum so far. The same holds for the maximum and the larger
item. Each of the comparisons skipped would compare a value that cannot win.

## Diagrams

Searching for 3 in `[7, 3, 9, 3, 1]`:

```text
index   0   1   2   3   4
value   7   3   9   3   1
check   no  yes               stops after 2 checks and returns 1 (the second 3 is never reached)
```

Searching for 8:

```text
check   no  no  no  no  no    5 checks, returns -1
```

Move to front after a request for C:

```text
before   A  B  C  D  E      found after 3 checks
after    C  A  B  D  E      the next request for C costs 1 check
```

## Python Implementation

The program counts equality and order comparisons with an `int` subclass. It shows linear search and the built-ins,
counts the average and worst cases, compares a plain loop with the sentinel version, serves skewed requests with
self-organising lists, finds where sorting first starts to pay off, and finds the minimum and maximum in pairs.

```python
import bisect


class Num(int):
    """An int that counts == checks (in eq) and order comparisons < and > (in lt)."""
    eq = 0
    lt = 0

    def __eq__(self, other):
        Num.eq += 1
        return int.__eq__(self, other)

    def __lt__(self, other):
        Num.lt += 1
        return int.__lt__(self, other)

    def __gt__(self, other):
        Num.lt += 1                             # counted with < : both are order comparisons
        return int.__gt__(self, other)

    __hash__ = int.__hash__


def lcg(n, seed, mod):
    out, x = [], seed
    for _ in range(n):
        x = (x * 1103515245 + 12345) % 2147483648
        out.append((x >> 10) % mod)
    return out


def linear_search(a, target):
    for i, x in enumerate(a):
        if x == target:
            return i                            # stop at the first match
    return -1                                   # looked at every item


print("1. Linear search returns the first matching index, or -1")
a = [7, 3, 9, 3, 1]
print("   a =", a)
print("   search 3 ->", linear_search(a, 3), "| search 1 ->", linear_search(a, 1), "| search 8 ->", linear_search(a, 8))
print("   built-ins:", "8 in a ->", 8 in a, "| a.index(3) ->", a.index(3), "| a.count(3) ->", a.count(3))
print("   every index of 3:", [i for i, x in enumerate(a) if x == 3])
print("   first value above 5:", next((x for x in a if x > 5), None),
      "| first value above 10:", next((x for x in a if x > 10), None))

print()
print("2. Counting equality checks for n = 1000")
n = 1000
nums = [Num(v) for v in range(n)]
total = 0
for v in range(n):
    Num.eq = 0
    linear_search(nums, v)
    total += Num.eq
print("   found at position p costs p + 1 checks; average over every position:", total / n)
Num.eq = 0
linear_search(nums, -1)
print("   a missing value costs", Num.eq, "checks")
Num.eq = 0
print("   `in` on the same list:", -1 in nums, "after", Num.eq, "checks")

print()
print("3. The sentinel trick: one test per item instead of two")


def plain_counted(a, target):
    tests = 0
    i = 0
    while True:
        tests += 1                              # the bounds test i < len(a)
        if i >= len(a):
            return -1, tests
        tests += 1                              # the value test
        if a[i] == target:
            return i, tests
        i += 1


def sentinel_counted(a, target):
    tests = 0
    a.append(target)                            # the search must stop at the sentinel at the latest
    i = 0
    while True:
        tests += 1                              # only the value test
        if a[i] == target:
            break
        i += 1
    a.pop()                                     # put the list back as it was
    return (i if i < len(a) else -1), tests


b = list(range(1000))
for t in (0, 499, -1):
    print(f"   target {t:3}: plain {plain_counted(b, t)}  sentinel {sentinel_counted(b, t)}")
print("   the list is unchanged:", b == list(range(1000)))

print()
print("4. Self-organising lists on 20,000 skewed requests over 200 keys")
keys = list(range(200))
weights = [1 / (r + 1) for r in range(200)]       # key r is requested about 1/(r+1) as often as key 0
cum, s = [], 0.0
for w in weights:
    s += w
    cum.append(s)
order = [(k * 7919) % 200 for k in range(200)]   # the popular keys start in scattered places
requests = []
x = 12345
for _ in range(20000):
    x = (x * 1103515245 + 12345) % 2147483648
    requests.append(bisect.bisect_right(cum, (x / 2147483648) * s))


def serve(policy):
    lst = list(order)
    checks = 0
    for r in requests:
        i = lst.index(r)
        checks += i + 1
        if policy == "move to front" and i:
            lst.insert(0, lst.pop(i))
        elif policy == "transpose" and i:
            lst[i - 1], lst[i] = lst[i], lst[i - 1]
    return checks


for policy in ("static", "transpose", "move to front"):
    print(f"   {policy:16}: {serve(policy):9,} checks, {serve(policy) / len(requests):6.1f} per request")
best = sorted(order, key=lambda k: -weights[k])
ideal = sum(best.index(r) + 1 for r in requests)
print(f"   {'best fixed order':16}: {ideal:9,} checks, {ideal / len(requests):6.1f} per request (needs the frequencies in advance)")

print()
print("5. When to sort first: k searches in 10,000 unsorted values")
n = 10_000
vals = [Num(v) for v in lcg(n, 77, 10 ** 9)]
Num.lt = 0
srt = sorted(vals)
sort_cost = Num.lt
Num.lt = 0
bisect.bisect_left(srt, Num(vals[1234]))
one_binary = Num.lt
print("   sorting once costs", f"{sort_cost:,}", "comparisons; one binary search costs", one_binary)
print("   a successful linear search costs about (n + 1) / 2 =", (n + 1) / 2)
for k in (1, 10, 100, 1000):
    linear = k * (n + 1) / 2
    sorted_way = sort_cost + k * one_binary
    print(f"   k = {k:4}: linear {linear:12,.1f}  sort then binary {sorted_way:9,}  cheaper: "
          f"{'linear' if linear < sorted_way else 'sort first'}")
k = 1
while k * (n + 1) / 2 < sort_cost + k * one_binary:
    k += 1
print("   sorting first wins from k =", k, "searches")

print()
print("6. Minimum and maximum together: compare in pairs")


def min_max_separately(a):
    return min(a), max(a)                       # n - 1 comparisons each


def min_max_pairs(a):
    n = len(a)
    if n % 2:
        lo = hi = a[0]
        start = 1
    else:
        lo, hi = (a[0], a[1]) if a[0] < a[1] else (a[1], a[0])
        start = 2
    for i in range(start, n - 1, 2):
        x, y = a[i], a[i + 1]
        small, big = (x, y) if x < y else (y, x)   # 1 comparison inside the pair
        if small < lo:                              # the smaller can only be a new minimum
            lo = small
        if big > hi:                                # the larger can only be a new maximum
            hi = big
    return lo, hi


for n in (1000, 1001):
    vals = [Num(v) for v in lcg(n, 31, 10 ** 6)]
    Num.lt = 0
    r1 = min_max_separately(vals)
    sep = Num.lt
    Num.lt = 0
    r2 = min_max_pairs(vals)
    print(f"   n = {n}: separately {sep} comparisons, in pairs {Num.lt}, same answer: {r1 == r2}, "
          f"3 * floor(n / 2) = {3 * (n // 2)}")
```

Output of this program:

```text
1. Linear search returns the first matching index, or -1
   a = [7, 3, 9, 3, 1]
   search 3 -> 1 | search 1 -> 4 | search 8 -> -1
   built-ins: 8 in a -> False | a.index(3) -> 1 | a.count(3) -> 2
   every index of 3: [1, 3]
   first value above 5: 7 | first value above 10: None

2. Counting equality checks for n = 1000
   found at position p costs p + 1 checks; average over every position: 500.5
   a missing value costs 1000 checks
   `in` on the same list: False after 1000 checks

3. The sentinel trick: one test per item instead of two
   target   0: plain (0, 2)  sentinel (0, 1)
   target 499: plain (499, 1000)  sentinel (499, 500)
   target  -1: plain (-1, 2001)  sentinel (-1, 1001)
   the list is unchanged: True

4. Self-organising lists on 20,000 skewed requests over 200 keys
   static          : 1,725,099 checks,   86.3 per request
   transpose       :   985,560 checks,   49.3 per request
   move to front   :   937,566 checks,   46.9 per request
   best fixed order:   677,981 checks,   33.9 per request (needs the frequencies in advance)

5. When to sort first: k searches in 10,000 unsorted values
   sorting once costs 120,158 comparisons; one binary search costs 13
   a successful linear search costs about (n + 1) / 2 = 5000.5
   k =    1: linear      5,000.5  sort then binary   120,171  cheaper: linear
   k =   10: linear     50,005.0  sort then binary   120,288  cheaper: linear
   k =  100: linear    500,050.0  sort then binary   121,458  cheaper: sort first
   k = 1000: linear  5,000,500.0  sort then binary   133,158  cheaper: sort first
   sorting first wins from k = 25 searches

6. Minimum and maximum together: compare in pairs
   n = 1000: separately 1998 comparisons, in pairs 1498, same answer: True, 3 * floor(n / 2) = 1500
   n = 1001: separately 2000 comparisons, in pairs 1500, same answer: True, 3 * floor(n / 2) = 1500
```

## Step-by-Step Code Explanation

1. **Linear search and built-ins.** Searching for 3 returns 1, the first of the two copies. `next` with a default
   returns `None` when no value is above 10.
2. **Counting.** Over all 1000 positions the average is 500.5 checks; a missing value costs 1000, and `in` makes the
   same 1000 checks.
3. **Sentinel.** For the first item the plain loop makes 2 tests and the sentinel loop 1. For a missing item it is
   2001 against 1001. The list is the same afterwards because the sentinel is popped.
4. **Self-organising lists.** The requests favour a few keys, but those keys start in scattered places. Moving each
   found key forward roughly halves the checks per request.
5. **When to sort first.** One sort of 10,000 values costs 120,158 comparisons; after that each binary search costs
   13. From 25 searches on, sorting first is cheaper in comparisons.
6. **Minimum and maximum.** Separately: 1998 comparisons for 1000 values and 2000 for 1001. In pairs: 1498 and 1500.

## Practical Examples

1. **Finding a record by a condition:** the first order over a limit, the first line of a log that contains an error.
2. **Small lists:** searching a list of 10 settings is faster with `in` than building a set first.
3. **Streams and files:** reading a file line by line until a header is found.
4. **Linked lists:** without random access, linear search is the only search.
5. **Validation:** checking that no item breaks a rule (`all`, `any`) is a linear search for a counterexample.

## Real-World Applications

- **Command-line tools:** `grep` scans every line of a file for a pattern.
- **Small caches and lookup tables:** a few entries are searched linearly because a hash table would cost more than
  it saves.
- **Recently used lists:** "recent files" menus keep the most recent item first, the move-to-front rule.
- **Databases without an index:** a query on a column with no index reads every row, a full table scan.
- **Embedded systems:** tiny tables in firmware are searched linearly to keep the code small.

## Common Mistakes

1. **Returning −1 inside the loop.** `return -1` belongs after the loop, not in an `else` inside it, or the search
   gives up after the first item.
2. **Using `a.index(x)` without handling `ValueError`** when x may be missing.
3. **Searching a list inside a loop.** `for x in a: if x in b` is O(nm) when b is a list. Make b a set first.
4. **Collecting every match to use the first.** `[v for v in a if cond(v)][0]` scans everything and fails on an
   empty result; `next(..., default)` stops at the first match.
5. **Thinking `in` is O(1) on a list.** It is O(1) on a set or dict, but O(n) on a list or tuple.
6. **Sorting for a single search.** Sorting costs about n log n comparisons, more than one linear search.

## Limitations

- **O(n) per search.** For many searches over the same data, sorting or hashing first is far cheaper.
- **No use of structure.** It ignores order the data may already have; on sorted data binary search needs
  O(log n).
- **Self-organising lists need skew.** If requests are spread evenly, moving items around saves nothing and costs
  moves.
- **Python loops are slow per item.** A hand-written loop is much slower than `in` or `index`, which scan in C.

## Comparison with Related Concepts

| Method | Preparation | Cost per search | Needs |
|---|---|---|---|
| linear search | none | O(n) | nothing |
| self-organising list | none | O(n), less for popular items | skewed requests |
| binary search | sort, O(n log n) | O(log n) | sorted data, random access |
| hash set or dict | build, O(n) | O(1) on average | hashable items |

## Interview Questions

1. **What is the average number of comparisons for a successful linear search?** (n + 1)/2 if every position is
   equally likely.
2. **When is linear search better than binary search?** Unsorted data searched only a few times, very small lists,
   linked lists, streams, and conditions you cannot sort by.
3. **Find the minimum and maximum with fewer than 2n − 2 comparisons.** Compare in pairs: about 3n/2.
4. **Find the first value of one list that appears in another.** Put the second list in a set, then scan the first:
   O(n + m) instead of O(nm).
5. **What does the sentinel trick save?** The bounds test in each step; the list must be restored afterwards.

## Mini Assignment

1. Write `last_index(a, target)` that scans from the end, and count its checks for the first and last positions.
2. Change the self-organising experiment so that every key is equally likely. Compare move to front, transpose and
   the fixed order, and explain the result.
3. Find the value of k at which sorting first beats linear search for n = 1,000 and n = 100,000, using the program's
   counting method.
4. Write `second_largest(a)` in one pass and count its comparisons on increasing and decreasing input.

## Summary

- Linear search checks items one by one and stops at the first match: p + 1 checks for position p, (n + 1)/2 on
  average and n when the item is missing.
- `in`, `index`, `count` and `next` with a generator are linear searches on a list; on a set or dict, `in` is a hash
  lookup.
- The sentinel trick removes the bounds test; self-organising lists move popular items forward; pairs find the
  minimum and maximum in about 3n/2 comparisons.
- Prepare the data (sort or hash) only when there are enough searches to repay it.

## Further Reading

- Donald E. Knuth, *The Art of Computer Programming*, Volume 3: *Sorting and Searching*, 2nd edition,
  Addison-Wesley, Section 6.1 (sequential searching), which covers the sentinel and self-organising files.
- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 3rd
  edition, MIT Press, Section 9.1 (minimum and maximum), which proves the 3⌊n/2⌋ bound.
- Python documentation, [Common Sequence Operations](https://docs.python.org/3/library/stdtypes.html#common-sequence-operations).
