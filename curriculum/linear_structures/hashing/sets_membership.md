---
title: Sets and Membership Tests
level: beginner
minutes: 40
runtime: 0
prerequisites: linear_structures.hashing.hash_tables
visualizations: hash_table
exercises: dsa.set.diff_lists, dsa.set.common_elements, dsa.set.longest_consecutive
---

## Learning Objectives

By the end of this lesson you will be able to:

- Explain why `x in some_set` is O(1) on average while `x in some_list` is O(n).
- Decide when building a set pays for itself.
- Use union, intersection, difference, symmetric difference and subset tests.
- Use `frozenset` when a set must itself be hashable.
- Avoid the common surprises: `{}` is a dict, removing during iteration, equal numbers of different types.
- Solve problems such as the longest consecutive run in O(n) with a set.

## Prerequisites

- [How Hash Tables Work](topic:linear_structures.hashing.hash_tables): hashing, collisions, hashable keys.

## Introduction

A `set` is a hash table with keys and no values. It answers one question very fast: *is this value here?* It also
removes duplicates automatically and supports the operations of set theory: union, intersection and difference.

Python has two set types: `set`, which you can change, and `frozenset`, which you cannot and which is therefore
hashable. Both need hashable elements.

## Why This Concept Exists

Membership tests are everywhere: "is this user banned?", "have I visited this node?", "is this word in the
dictionary?". On a list, `x in items` compares `x` with each element in turn until it finds a match, so a miss
costs \( n \) comparisons. On a set, it hashes `x` once and looks in one slot. The program counts 1,000,000 equality
checks for 100 missing values in a list of 10,000, and 100 hashes with no equality checks in a set.

## Detailed Explanation

### How membership works

`x in s` for a set computes `hash(x)`, finds the slot, and compares with `==` only the stored keys whose hash matches
exactly. With distinct hashes, a miss usually needs no `==` at all and a hit needs one. `x in lst` for a list calls
`==` on each element from the front until one matches, so a hit at position \( i \) costs \( i + 1 \) checks and a
miss costs \( n \).

### When a set pays for itself

Building a set hashes every element once, \( n \) hashes. If you then make \( q \) lookups, the set costs about
\( n + q \) operations while the list costs up to \( qn \). For a single lookup, scanning the list is no worse. From
two lookups on, the set does less work. That is why "convert to a set first" is the standard move whenever a loop
tests membership. A set also costs extra memory, several times that of a list of the same items.

### Set algebra

| Operation | Operator | Method | Result |
|---|---|---|---|
| Union | pipe, see below | `a.union(b)` | in either |
| Intersection | `a & b` | `a.intersection(b)` | in both |
| Difference | `a - b` | `a.difference(b)` | in `a` but not `b` |
| Symmetric difference | `a ^ b` | `a.symmetric_difference(b)` | in exactly one |
| Subset | `a <= b` | `a.issubset(b)` | every element of `a` is in `b` |
| Disjoint | | `a.isdisjoint(b)` | no common element |

The union operator is the pipe character: `a | b`. The in-place forms `|=`, `&=`, `-=` and `^=` change the left set. The methods accept any iterable, so
`a.intersection([1, 2])` works, while the operators need both sides to be sets. Intersection costs
O(min(len(a), len(b))) on average, because Python loops over the smaller set.

### frozenset

A set can change, so it is not hashable and cannot be an element of another set or a dict key. `frozenset` is the
unchangeable version. Use it for "a group of things where order does not matter", such as a team or an undirected
edge `frozenset({u, v})`.

### Order

A set has no defined order. Its iteration order depends on the hashes and the insertion history, and string hashes
change between runs. Never rely on it: sort a set before printing or comparing it as a sequence. If you need
de-duplication with order, use `dict.fromkeys` from the last lesson.

### Common surprises

- `{}` is an empty **dict**. Write `set()` for an empty set.
- `set("hello")` makes a set of characters, not a set holding one string. Use `{"hello"}` for that.
- `1`, `1.0` and `True` are equal and hash the same, so `{1, 1.0, True}` has one element.
- Adding or removing elements while iterating over a set raises `RuntimeError`. Build a new set instead.
- `x in range(...)` is O(1) for integers, because `range` checks with arithmetic, not by scanning.

## Intuition

A list is a queue of people: to find out whether Asha is in it, you walk along and look at each face. A set is a
hotel with a room number for each guest computed from their name: you go straight to Asha's room and knock. You pay
up front by checking everyone in, but every question after that is answered at once.

## Mathematical Foundation

Expected work for \( q \) membership tests on \( n \) items (misses):

$$ W_{\mathrm{list}} = q\,n, \qquad W_{\mathrm{set}} = n + q $$

The set does less work when

$$ n + q < q\,n \iff q > \frac{n}{n - 1} $$

which for \( n \ge 3 \) means two or more lookups.

Sizes of the set operations satisfy

$$ |A \cup B| = |A| + |B| - |A \cap B|, \qquad |A \triangle B| = |A \cup B| - |A \cap B| $$

## Mathematical Derivation

**Break-even.** Each miss on a list compares with all \( n \) items, so \( q \) misses cost \( qn \). The set
hashes the \( n \) items once and each lookup hashes once, \( n + q \). Rearranging \( n + q < qn \) gives
\( q(n - 1) > n \), so \( q > n/(n-1) \). For \( n = 10000 \) that bound is just above 1, which matches the
program's table: one lookup favours the list (10,000 against 10,001) and two favour the set.

**Hits.** A hit on a list at a uniformly random position costs \( (n+1)/2 \) comparisons on average. The program's
100 present values sit at positions \( 97i \) for \( i = 0, \dots, 99 \), so the scans cost
\( \sum (97i + 1) = 97 \cdot 4950 + 100 = 480250 \) comparisons, the number it prints.

**Union size.** Elements in both sets are counted twice in \( |A| + |B| \), so subtracting \( |A \cap B| \) once
gives the union. The symmetric difference is the union without the common part.

## Diagrams

Membership in a list against a set:

```text
list:  [ 7 | 3 | 9 | 4 | 1 | 8 ]      4 in list ->  7? 3? 9? 4! (4 checks)
set:   hash(4) -> slot 4               4 in set  ->  look at slot 4 (1 check)
```

Set algebra on Python = {asha, ben, chen, dev} and SQL = {chen, dev, esi}:

```text
          Python                 SQL
   +-----------------+-----+-----------+
   |   asha   ben    | chen|    esi    |
   |                 | dev |           |
   +-----------------+-----+-----------+
   Python - SQL       both    SQL - Python
   union = all five, intersection = chen, dev, symmetric = asha, ben, esi
```

Longest consecutive run, only walking up from starts (`x - 1` missing):

```text
set {1, 2, 3, 4, 100, 200}
  1: 0 missing -> start, walk 1 2 3 4 -> run 4
  2, 3, 4: predecessor present -> skip
  100, 200: starts, runs of 1
```

## Python Implementation

The program counts the hashes and equality checks of list and set membership, tabulates when building a set pays
off, demonstrates set algebra, `frozenset` and the common surprises, and finds the longest consecutive run with a
set. Sets are sorted before printing so the output does not depend on hash order.

```python
class Item:
    """A value that counts how often it is hashed and compared with ==."""
    hashes = 0
    checks = 0

    def __init__(self, v):
        self.v = v

    def __hash__(self):
        Item.hashes += 1
        return hash(self.v)

    def __eq__(self, other):
        Item.checks += 1
        return isinstance(other, Item) and self.v == other.v


def reset():
    Item.hashes = Item.checks = 0


print("1. Membership: a list compares, a set hashes")
n = 10000
values = [Item(i) for i in range(n)]
as_list = list(values)
reset()
as_set = set(values)
print(f"   building a set of {n}: {Item.hashes} hashes, {Item.checks} equality checks")
probes = [Item(n + i) for i in range(100)]          # 100 values that are not there
reset()
found = sum(p in as_list for p in probes)
print(f"   100 missing values in the list: found {found}, {Item.checks} equality checks")
reset()
found = sum(p in as_set for p in probes)
print(f"   100 missing values in the set:  found {found}, {Item.hashes} hashes, {Item.checks} equality checks")
hit = [Item(i * 97) for i in range(100)]            # 100 values that are there
reset()
found = sum(p in as_list for p in hit)
print(f"   100 present values in the list: found {found}, {Item.checks} equality checks")
reset()
found = sum(p in as_set for p in hit)
print(f"   100 present values in the set:  found {found}, {Item.hashes} hashes, {Item.checks} equality checks")

print()
print("2. When is building a set worth it? (n = 10000, missing values)")
for q in [1, 2, 10, 1000]:
    list_work = q * n                 # each miss compares with every value
    set_work = n + q                  # hash every value once, then one hash per lookup
    print(f"   {q:>5} lookups: list {list_work:>9} checks, set {set_work:>6} hashes -> "
          f"{'set' if set_work < list_work else 'list'} does less")

print()
print("3. Set algebra")
python = {"asha", "ben", "chen", "dev"}
sql = {"chen", "dev", "esi"}
print("   union        :", sorted(python | sql))
print("   intersection :", sorted(python & sql))
print("   difference   :", sorted(python - sql), "|", sorted(sql - python))
print("   symmetric    :", sorted(python ^ sql))
print("   {'chen'} <= sql:", {"chen"} <= sql, "| disjoint:", python.isdisjoint({"zoe"}))

print()
print("4. Sets of sets need frozenset")
try:
    {{1, 2}}
except TypeError as e:
    print("   {{1, 2}}: TypeError, a set is unhashable")
teams = {frozenset({"asha", "ben"}), frozenset({"ben", "asha"}), frozenset({"chen"})}
print("   teams as frozensets, order ignored:", len(teams), "distinct")
rows = [(1, "a"), (2, "b"), (1, "a"), (3, "c"), (2, "b")]
print("   distinct rows:", len(set(rows)), "of", len(rows))

print()
print("5. Common surprises")
print("   type({}):", type({}).__name__, "| type(set()):", type(set()).__name__)
print("   set('hello') has", len(set("hello")), "letters:", sorted(set("hello")))
print("   {1, 1.0, True} has", len({1, 1.0, True}), "element")
s = {1, 2, 3}
try:
    for x in s:
        s.discard(x)
except RuntimeError:
    print("   removing while iterating: RuntimeError")
s = {1, 2, 3, 4}
s = {x for x in s if x % 2 == 0}
print("   rebuild instead:", sorted(s))
print("   500 in range(10**12):", 500 in range(10 ** 12), "(range checks ints with arithmetic, no scan)")

print()
print("6. Using sets in algorithms")


def longest_consecutive(nums):
    present = set(nums)
    best = 0
    for x in present:
        if x - 1 not in present:          # x starts a run
            y = x
            while y + 1 in present:
                y += 1
            best = max(best, y - x + 1)
    return best


for nums in ([100, 4, 200, 1, 3, 2], [0, 3, 7, 2, 5, 8, 4, 6, 0, 1], [9, 9, 9], []):
    print(f"   longest consecutive run in {nums}: {longest_consecutive(nums)}")


def has_duplicate(items):
    return len(set(items)) != len(items)


print("   duplicates in [3, 1, 4, 1]:", has_duplicate([3, 1, 4, 1]), "| in [2, 7, 1, 8]:", has_duplicate([2, 7, 1, 8]))
```

Output of this program:

```text
1. Membership: a list compares, a set hashes
   building a set of 10000: 10000 hashes, 0 equality checks
   100 missing values in the list: found 0, 1000000 equality checks
   100 missing values in the set:  found 0, 100 hashes, 0 equality checks
   100 present values in the list: found 100, 480250 equality checks
   100 present values in the set:  found 100, 100 hashes, 100 equality checks

2. When is building a set worth it? (n = 10000, missing values)
       1 lookups: list     10000 checks, set  10001 hashes -> list does less
       2 lookups: list     20000 checks, set  10002 hashes -> set does less
      10 lookups: list    100000 checks, set  10010 hashes -> set does less
    1000 lookups: list  10000000 checks, set  11000 hashes -> set does less

3. Set algebra
   union        : ['asha', 'ben', 'chen', 'dev', 'esi']
   intersection : ['chen', 'dev']
   difference   : ['asha', 'ben'] | ['esi']
   symmetric    : ['asha', 'ben', 'esi']
   {'chen'} <= sql: True | disjoint: True

4. Sets of sets need frozenset
   {{1, 2}}: TypeError, a set is unhashable
   teams as frozensets, order ignored: 2 distinct
   distinct rows: 3 of 5

5. Common surprises
   type({}): dict | type(set()): set
   set('hello') has 4 letters: ['e', 'h', 'l', 'o']
   {1, 1.0, True} has 1 element
   removing while iterating: RuntimeError
   rebuild instead: [2, 4]
   500 in range(10**12): True (range checks ints with arithmetic, no scan)

6. Using sets in algorithms
   longest consecutive run in [100, 4, 200, 1, 3, 2]: 4
   longest consecutive run in [0, 3, 7, 2, 5, 8, 4, 6, 0, 1]: 9
   longest consecutive run in [9, 9, 9]: 1
   longest consecutive run in []: 0
   duplicates in [3, 1, 4, 1]: True | in [2, 7, 1, 8]: False
```

## Step-by-Step Code Explanation

1. **Counting.** `Item` counts calls to `__hash__` and `__eq__`. Building a set of 10,000 distinct items hashes each
   once and never calls `==`. 100 misses on the list make 1,000,000 checks; on the set, 100 hashes and none. 100
   hits make 480,250 checks on the list; on the set, 100 hashes and one check each, to confirm the match.
2. **Break-even.** One lookup is cheaper on the list; from two lookups on, building the set does less work, and at
   1000 lookups the list does about 900 times more.
3. **Algebra.** Each result is sorted before printing. `<=` tests a subset and `isdisjoint` tests for no overlap.
4. **frozenset.** A set inside a set raises `TypeError`. Two frozensets with the same members in a different order
   are equal, so the set of teams has 2 elements. Tuples are hashable, so a set removes repeated rows.
5. **Surprises.** `{}` is a dict, `"hello"` has 4 distinct letters, `{1, 1.0, True}` has one element, and removing
   during iteration raises `RuntimeError`. A set comprehension builds the filtered set safely. `range` answers
   membership for an int without scanning.
6. **Longest consecutive run.** A value starts a run only if its predecessor is missing, so each value is walked
   over once. Repeated values count once, and the empty list gives 0.

## Practical Examples

1. **Visited sets.** Graph searches keep a set of visited nodes so each node is processed once.
2. **Allow and block lists.** Checking a request against a set of banned IP addresses is one hash per request.
3. **Comparing versions.** `set(new) - set(old)` lists added items and `set(old) - set(new)` removed ones, as in
   this lesson's first challenge.
4. **Tags.** Items whose tags include all of a query's tags: `query <= item_tags`.
5. **Spell checking.** A set of dictionary words answers "is this a word?" in O(1) on average.

## Real-World Applications

- **Graph algorithms.** BFS, DFS and Dijkstra's algorithm track visited or finished nodes in sets.
- **Databases.** `UNION`, `INTERSECT` and `EXCEPT` in SQL are set operations; `DISTINCT` is de-duplication.
- **Web crawlers.** A set of seen URLs stops the crawler from fetching a page twice; at very large scale this
  becomes a Bloom filter, which uses less memory but may give false positives.
- **Compilers and linters.** Sets of reserved words and of defined names.
- **Recommendation systems.** Similarity of two users is often the size of the intersection of what they liked,
  divided by the size of the union (Jaccard similarity).

## Common Mistakes

1. **Writing `{}` for an empty set.** It is a dict; use `set()`.
2. **Testing membership in a list inside a loop,** turning O(n) work into O(n^2). Convert to a set first.
3. **Relying on set order** when printing or comparing. Sort first.
4. **Putting a set or list inside a set.** Use `frozenset` or a tuple.
5. **Changing a set while iterating over it.** Iterate over a copy or build a new set.
6. **Using a set when duplicates matter,** such as counting or keeping repeated rows; use a `Counter` or a list.
7. **Converting to a set for a single lookup,** which costs more than one list scan.

## Limitations

- **No order and no indexing.** You cannot ask for the third element or the smallest quickly; `min(s)` is O(n).
- **Hashable elements only.** Lists, dicts and sets cannot be elements.
- **Memory.** A set of integers uses several times the memory of a list of the same integers, because of empty
  slots and stored hashes.
- **Averages.** Membership is O(1) on average; the worst case with many collisions is O(n).
- **Exact equality.** Floats that should be equal but differ by rounding, such as `0.1 + 0.2` and `0.3`, are
  different elements.

## Comparison with Related Concepts

| Structure | Membership | Keeps order | Duplicates | Hashable itself |
|---|---|---|---|---|
| `list` | \( O(n) \) | yes | yes | no |
| `set` | \( O(1) \) average | no | no | no |
| `frozenset` | \( O(1) \) average | no | no | yes |
| `dict` (keys) | \( O(1) \) average | insertion order | no | no |
| sorted list + `bisect` | \( O(\log n) \) | sorted | yes | no |
| `range` (ints) | \( O(1) \) | yes | no | yes |

## Interview Questions

1. **Why is membership O(1) on average for a set but O(n) for a list?** The set hashes the value to a slot; the list
   compares with each element.
2. **When would you not convert a list to a set?** For one lookup, when order or duplicates matter, or when the
   elements are not hashable.
3. **Find the longest consecutive sequence in an unsorted list in O(n).** Put the values in a set and walk up only
   from values whose predecessor is missing.
4. **What is a frozenset for?** A hashable, unchangeable set, usable as a dict key or a set element.
5. **How do you find items in one list but not another?** `set(a) - set(b)`, O(len(a) + len(b)) on average.

## Mini Assignment

1. Given a list of words, return the words whose reverse is also in the list, using a set.
2. Write `jaccard(a, b)`, the size of the intersection divided by the size of the union, and decide what it should
   return for two empty sets.
3. Given a list of edges `(u, v)`, count the distinct undirected edges using `frozenset({u, v})`.
4. Using an `Item`-style counting class, measure how many equality checks `set(a) & set(b)` makes and compare with
   `[x for x in a if x in b]` for lists of 1000 items.

## Summary

- A set is a hash table of keys: membership, insert and delete are O(1) on average.
- `x in list` compares with each element; `x in set` hashes once.
- Building a set costs one hash per element, so it pays off from about two lookups.
- Use `|`, `&`, `-`, `^` and `<=` for set algebra; sort results before showing them.
- `frozenset` is the hashable version; use it for sets of sets and dict keys.
- `{}` is a dict, sets have no order, and you must not change a set while iterating over it.

## Further Reading

- Python documentation, [Set types — set, frozenset](https://docs.python.org/3/library/stdtypes.html#set-types-set-frozenset).
- Python tutorial, [Sets](https://docs.python.org/3/tutorial/datastructures.html#sets).
- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 4th
  edition, MIT Press, Chapter 11 (hash tables).
