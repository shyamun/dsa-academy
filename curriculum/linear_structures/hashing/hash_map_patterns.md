---
title: Hash Map Patterns
level: beginner
minutes: 50
runtime: 0
prerequisites: linear_structures.hashing.hash_tables, foundations.python_for_dsa.collections_module
visualizations:
exercises: dsa.hmap.two_sum, dsa.hmap.count_pairs_diff, dsa.hmap.longest_balanced
---

## Learning Objectives

By the end of this lesson you will be able to:

- Count things with a `dict` or `Counter`, and compare multisets such as anagrams.
- Replace a search over every pair with a **complement lookup**, as in two-sum.
- Group items by a computed key with `defaultdict(list)`.
- Remove duplicates in O(n) while keeping the original order.
- Use an **index map** that remembers where a value was first or last seen.
- Check that a mapping is one-to-one with two dictionaries.

## Prerequisites

- [How Hash Tables Work](topic:linear_structures.hashing.hash_tables): average O(1) insert and lookup, hashable keys.
- [The collections Module](topic:foundations.python_for_dsa.collections_module): `Counter` and `defaultdict`.

## Introduction

Many interview problems look like they need nested loops: "is there a pair that…", "which items belong
together…", "have I seen this before…". A hash map answers "have I seen X?" in O(1) on average, so one pass that
remembers the right thing replaces a search over every pair. This lesson collects the six patterns that come up most:

1. **Frequency counting:** how many of each.
2. **Complement lookup:** for each item, have I seen the partner it needs?
3. **Grouping:** put items with the same key in the same list.
4. **De-duplication:** keep the first of each.
5. **Index maps:** remember *where* a value appeared.
6. **Two-way maps:** check a one-to-one correspondence.

The question to ask each time is: *what do I need to remember about the items so far, and what key finds it?*

## Why This Concept Exists

Checking every pair of \( n \) items costs \( n(n-1)/2 \) checks. For \( n = 2000 \) the program counts
1,999,000 checks to find a pair at the very end, while one pass with a dictionary makes 2000 lookups. For a million
items, the pairs approach needs about \( 5 \times 10^{11} \) checks in the worst case, while the dictionary needs a
million lookups.

The cost is memory: the dictionary can hold up to \( n \) entries. Trading O(n) extra space for a factor of \( n \)
in time is one of the most common trades in algorithm design.

## Detailed Explanation

### 1. Frequency counting

Map each item to how many times it appears. `Counter(iterable)` does it in one pass. Two strings are **anagrams**
when their letter counts are equal. Comparing sets is not enough, because a set forgets how many: `"aab"` and `"abb"`
have the same set of letters but different counts.

Counting answers questions such as "most common item" (`most_common`), "first item that appears once", and "can
these letters make that word" (every count in the word is at most the count available).

### 2. Complement lookup

For each item `x`, the item it needs is determined: in two-sum it is `target - x`. Keep the items seen so far in a
dictionary and ask whether the complement is there. Two details matter:

- **Look before you store.** Otherwise `x` can pair with itself when `target = 2x`.
- **Decide what to store.** The value's first index, its last index or its count, depending on what the question asks.
  `two_sum` stores the first index, so it returns the smallest `i` for the first `j` that works.

The same idea counts pairs: for "pairs with difference k", count the values once, then multiply `count[x]` by
`count[x + k]`. Looking only upwards (at `x + k`, not `x - k`) counts each pair once. For `k = 0`, a value seen `m`
times makes \( m(m-1)/2 \) pairs.

### 3. Grouping by a key

Choose a key that is equal exactly for items that belong together, and append each item to the list for its key.
Sorted letters group anagrams (`"eat"`, `"tea"` and `"ate"` all give `"aet"`); length groups words by size. The key
must be hashable, so turn a list into a tuple or a string first. `defaultdict(list)` saves checking whether a key is
new.

### 4. De-duplication

`list(dict.fromkeys(items))` keeps the first copy of each item, in order, in O(n) average time. `set(items)` also
removes duplicates but does not keep order. The slow version, `if x not in kept: kept.append(x)`, scans the kept
list each time: the program counts 1,000,000 equality checks for 2000 values with 1000 distinct, against 1000 with a
dictionary.

### 5. Index maps

Sometimes the question is about distances, so store an index instead of a count.

- **First index** for the *longest* stretch. For the longest run with as many 0s as 1s, count +1 for each 1 and
  -1 for each 0. A run is balanced when the running balance is the same at both ends, so pair each index with the
  *first* index that reached the same balance. Start with `{0: -1}` for the empty prefix, so runs that begin at
  index 0 are found. This is the prefix-sum trick from
  [Prefix Sums](topic:linear_structures.arrays_strings.prefix_sums) with a hash map in place of an array.
- **Last index** for the *nearest* repeat. "Is there a duplicate within distance k?" only needs the most recent
  index of each value.

### 6. Two-way maps

"Does the pattern `abba` match the words `dog cat cat dog`?" needs a **bijection**: each letter maps to one word *and*
each word maps to one letter. One dictionary only checks the first direction, so `abba` would wrongly match
`dog dog dog dog`. Keep two dictionaries, letter to word and word to letter, and check both. Check the lengths first,
because `zip` stops at the shorter input.

## Intuition

Think of a party where each guest is looking for someone. Asking every other guest one by one is the nested loop.
A hash map is a guest list at the door: as each person arrives, you write down their name, and when someone asks
"is Asha here?", you check the list instead of walking round the room. Every pattern in this lesson is a choice of
what to write on that list (a count, an index, a group) and what to look up.

## Mathematical Foundation

Pairs among \( n \) items, the work of the nested-loop approach:

$$ \binom{n}{2} = \frac{n(n-1)}{2} $$

Pairs with difference \( k \) from value counts \( c \):

$$ P(k) = \sum_{x} c_x \, c_{x+k} \quad (k > 0), \qquad P(0) = \sum_{x} \frac{c_x (c_x - 1)}{2} $$

Balance after the first \( i \) values, for bits \( b_t \):

$$ B_i = \sum_{t < i} (2 b_t - 1), \qquad \mathrm{run}\ [j, i)\ \mathrm{balanced} \iff B_i = B_j $$

## Mathematical Derivation

**Counting pairs.** A pair with difference \( k > 0 \) is an unordered choice of one index holding some value
\( x \) and one holding \( x + k \). For a fixed \( x \) there are \( c_x \) choices for the first and
\( c_{x+k} \) for the second, and each pair is counted once, from its smaller value. For \( k = 0 \) both indices
hold the same value, and choosing 2 of its \( c_x \) copies gives \( \binom{c_x}{2} \).

**Balanced runs.** The run of values with indices \( j \) to \( i - 1 \) contributes \( B_i - B_j \), which is the
number of 1s minus the number of 0s in it. So the run is balanced exactly when \( B_i = B_j \). For a fixed end
\( i \), the longest such run uses the smallest \( j \) with the same balance, which is what the first-index map
stores. Since \( B_0 = 0 \), the map starts with balance 0 at index -1 in the 0-based loop.

**Complexity.** Each pattern does a constant number of dictionary operations per item, each O(1) on average, so it
runs in O(n) average time and O(n) extra space.

## Diagrams

Two-sum, one pass, `nums = [2, 7, 11, 15]`, `target = 9`:

```text
j=0  x=2   need 7   seen {}         not there, store 2 -> 0
j=1  x=7   need 2   seen {2: 0}     found at index 0   -> answer (0, 1)
```

Longest balanced run, bits `0 1 1 0 1 1 1 0` (+1 for 1, -1 for 0):

```text
index:     -1  0  1  2  3  4  5  6  7
bit:            0  1  1  0  1  1  1  0
balance:    0  -1  0  1  0  1  2  3  2
first seen: 0 at -1, -1 at 0, 1 at 2, 2 at 5, 3 at 6
best: balance 0 at index 3, first seen at -1 -> length 4
```

Grouping anagrams by sorted letters:

```text
eat tea ate -> key aet
tan nat     -> key ant
bat         -> key abt
```

## Python Implementation

The program runs each pattern on small inputs with known answers, checks the counting and index-map answers against
a brute-force search over every pair or subarray, and counts the work of the slow and fast versions.

```python
from collections import Counter, defaultdict

print("1. Frequency counting")
counts = Counter("mississippi")
print("   counts:", dict(counts))
print("   two most common:", counts.most_common(2))


def is_anagram(a, b):
    return Counter(a) == Counter(b)


for a, b in [("dusty", "study"), ("aab", "abb"), ("night", "thing")]:
    print(f"   {a!r} and {b!r}: anagram {is_anagram(a, b)}, same set of letters {set(a) == set(b)}")

print()
print("2. Complement lookup: two-sum")


def two_sum_pairs(nums, target):
    checks = 0
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            checks += 1
            if nums[i] + nums[j] == target:
                return (i, j), checks
    return None, checks


def two_sum_map(nums, target):
    first = {}                     # value -> first index where it appeared
    lookups = 0
    for j, x in enumerate(nums):
        lookups += 1
        if target - x in first:
            return (first[target - x], j), lookups
        first.setdefault(x, j)
    return None, lookups


nums = [2, 7, 11, 15, 3, 6]
print("   nums =", nums, "target 9")
print("   every pair:", two_sum_pairs(nums, 9)[0], "| one pass with a dict:", two_sum_map(nums, 9)[0])
print("   [3, 3] target 6:", two_sum_map([3, 3], 6)[0], "| [3] target 6:", two_sum_map([3], 6)[0])
n = 2000
big = list(range(1, n - 1)) + [10 ** 6, 10 ** 6 + 1]      # only the last two values add up to the target
pair_a, checks = two_sum_pairs(big, 2 * 10 ** 6 + 1)
pair_b, lookups = two_sum_map(big, 2 * 10 ** 6 + 1)
print(f"   n = {n}, the only pair at the end: every pair finds {pair_a} after {checks} checks")
print(f"   one pass finds {pair_b} after {lookups} lookups")

print()
print("3. Counting pairs with a given difference")


def count_diff(nums, k):
    c = Counter(nums)
    if k == 0:
        return sum(m * (m - 1) // 2 for m in c.values())
    return sum(m * c[x + k] for x, m in c.items() if x + k in c)


def count_diff_slow(nums, k):
    return sum(1 for i in range(len(nums)) for j in range(i + 1, len(nums)) if abs(nums[i] - nums[j]) == k)


for arr, k in [([1, 5, 3, 4, 2], 2), ([1, 1, 1, 2], 0), ([1, 1, 3, 3], 2)]:
    print(f"   {arr}, k = {k}: {count_diff(arr, k)} pairs (checked against all pairs: {count_diff_slow(arr, k)})")

print()
print("4. Grouping by a key")
words = ["eat", "tea", "tan", "ate", "nat", "bat"]
groups = defaultdict(list)
for w in words:
    groups["".join(sorted(w))].append(w)
for key, group in groups.items():
    print(f"   {key}: {group}")
by_len = defaultdict(list)
for w in ["a", "to", "be", "cat", "I", "dog", "on"]:
    by_len[len(w)].append(w)
print("   by length:", dict(by_len))

print()
print("5. Removing duplicates, keeping the first of each")
data = [3, 1, 3, 2, 1, 5, 2]
print("   ", data, "->", list(dict.fromkeys(data)))


class Item:
    """A value that counts how often it is compared with ==."""
    checks = 0

    def __init__(self, v):
        self.v = v

    def __hash__(self):
        return hash(self.v)

    def __eq__(self, other):
        Item.checks += 1
        return self.v == other.v


items = [Item(i % 1000) for i in range(2000)]          # 1000 distinct values, each twice
Item.checks = 0
kept = []
for x in items:
    if x not in kept:                                   # a list: compares with every kept value
        kept.append(x)
list_checks = Item.checks
Item.checks = 0
seen = {}
for x in items:
    seen.setdefault(x, None)                            # a dict: compares only on a hash match
dict_checks = Item.checks
print(f"   2000 values, 1000 distinct: kept {len(kept)} with a list, {len(seen)} with a dict")
print(f"   equality checks: list {list_checks}, dict {dict_checks}")

print()
print("6. Index maps: remember where you first or last saw something")


def longest_balanced(bits):
    first = {0: -1}               # balance -> first index where it was reached
    balance = best = 0
    for i, b in enumerate(bits):
        balance += 1 if b == 1 else -1
        if balance in first:
            best = max(best, i - first[balance])
        else:
            first[balance] = i
    return best


def longest_balanced_slow(bits):
    best = 0
    for i in range(len(bits)):
        for j in range(i, len(bits)):
            part = bits[i:j + 1]
            if part.count(0) == part.count(1):
                best = max(best, len(part))
    return best


for bits in ([0, 1, 1, 0, 1, 1, 1, 0], [1, 1, 1], [0, 0, 1, 0, 1, 1, 0, 1]):
    print(f"   {bits}: longest equal 0s and 1s = {longest_balanced(bits)} (all subarrays: {longest_balanced_slow(bits)})")


def nearby_duplicate(nums, k):
    last = {}                     # value -> last index where it appeared
    for i, x in enumerate(nums):
        if x in last and i - last[x] <= k:
            return True
        last[x] = i
    return False


print("   [1, 2, 3, 1], k = 3:", nearby_duplicate([1, 2, 3, 1], 3),
      "| k = 2:", nearby_duplicate([1, 2, 3, 1], 2),
      "| [1, 0, 1, 1], k = 1:", nearby_duplicate([1, 0, 1, 1], 1))

print()
print("7. Two-way maps: does a pattern match the words?")


def one_way(pattern, words):
    m = {}
    for p, w in zip(pattern, words):
        if m.setdefault(p, w) != w:
            return False
    return len(pattern) == len(words)


def word_pattern(pattern, words):
    if len(pattern) != len(words):
        return False
    to_word, to_letter = {}, {}
    for p, w in zip(pattern, words):
        if to_word.setdefault(p, w) != w or to_letter.setdefault(w, p) != p:
            return False
    return True


for pattern, text in [("abba", "dog cat cat dog"), ("abba", "dog dog dog dog"), ("abc", "red red blue")]:
    ws = text.split()
    print(f"   {pattern!r} ~ {text!r}: one-way map {one_way(pattern, ws)}, two-way map {word_pattern(pattern, ws)}")
```

Output of this program:

```text
1. Frequency counting
   counts: {'m': 1, 'i': 4, 's': 4, 'p': 2}
   two most common: [('i', 4), ('s', 4)]
   'dusty' and 'study': anagram True, same set of letters True
   'aab' and 'abb': anagram False, same set of letters True
   'night' and 'thing': anagram True, same set of letters True

2. Complement lookup: two-sum
   nums = [2, 7, 11, 15, 3, 6] target 9
   every pair: (0, 1) | one pass with a dict: (0, 1)
   [3, 3] target 6: (0, 1) | [3] target 6: None
   n = 2000, the only pair at the end: every pair finds (1998, 1999) after 1999000 checks
   one pass finds (1998, 1999) after 2000 lookups

3. Counting pairs with a given difference
   [1, 5, 3, 4, 2], k = 2: 3 pairs (checked against all pairs: 3)
   [1, 1, 1, 2], k = 0: 3 pairs (checked against all pairs: 3)
   [1, 1, 3, 3], k = 2: 4 pairs (checked against all pairs: 4)

4. Grouping by a key
   aet: ['eat', 'tea', 'ate']
   ant: ['tan', 'nat']
   abt: ['bat']
   by length: {1: ['a', 'I'], 2: ['to', 'be', 'on'], 3: ['cat', 'dog']}

5. Removing duplicates, keeping the first of each
    [3, 1, 3, 2, 1, 5, 2] -> [3, 1, 2, 5]
   2000 values, 1000 distinct: kept 1000 with a list, 1000 with a dict
   equality checks: list 1000000, dict 1000

6. Index maps: remember where you first or last saw something
   [0, 1, 1, 0, 1, 1, 1, 0]: longest equal 0s and 1s = 4 (all subarrays: 4)
   [1, 1, 1]: longest equal 0s and 1s = 0 (all subarrays: 0)
   [0, 0, 1, 0, 1, 1, 0, 1]: longest equal 0s and 1s = 8 (all subarrays: 8)
   [1, 2, 3, 1], k = 3: True | k = 2: False | [1, 0, 1, 1], k = 1: True

7. Two-way maps: does a pattern match the words?
   'abba' ~ 'dog cat cat dog': one-way map True, two-way map True
   'abba' ~ 'dog dog dog dog': one-way map True, two-way map False
   'abc' ~ 'red red blue': one-way map True, two-way map False
```

## Step-by-Step Code Explanation

1. **Counting.** `Counter("mississippi")` gives 4 each of `i` and `s`. `"aab"` and `"abb"` share a set of letters
   but are not anagrams, which the counts show and the sets do not.
2. **Two-sum.** `first` maps each value to its first index. On the example both methods give `(0, 1)`. `[3, 3]` with
   target 6 pairs the two different 3s, and `[3]` alone gives `None`, because each value is looked up before it is
   stored. With the only pair at the end of 2000 values, the nested loop makes 1,999,000 checks and the dictionary
   makes 2000 lookups.
3. **Pairs with a difference.** `count_diff` multiplies counts, looking only upwards. Its answers match a check of
   every pair, including `k = 0` with three equal values (3 pairs) and repeated values (4 pairs).
4. **Grouping.** The sorted letters are the key; `defaultdict(list)` collects each group in arrival order.
5. **De-duplication.** `dict.fromkeys` keeps `[3, 1, 2, 5]` in first-seen order. The `Item` class counts `==`
   calls: the list approach makes 1,000,000 and the dictionary 1000, the 1000 times a repeat meets its first copy.
6. **Index maps.** `longest_balanced` matches the search over every subarray on three inputs, including one where
   the whole list is balanced. `nearby_duplicate` keeps only the last index of each value.
7. **Two-way maps.** The one-way check accepts `'abba'` for `'dog dog dog dog'` and `'abc'` for
   `'red red blue'`; the two-way check rejects both.

## Practical Examples

1. **Log analysis.** Count requests per IP address with a `Counter`, then take `most_common(10)`.
2. **Reconciling two lists.** Index one list's records by ID in a dict, then look up each record of the other list:
   O(n + m) instead of O(nm).
3. **Duplicate files.** Group file paths by a content hash; any group with more than one path is a set of copies.
4. **Session gaps.** Keep each user's last event time in a dict to find users who came back within an hour.

## Real-World Applications

- **Databases.** A hash join builds a hash table on one table's join key and probes it with the other's rows, the
  complement-lookup pattern at scale.
- **Search engines.** Word counts per document (term frequencies) are frequency counting; an inverted index groups
  documents by word.
- **Data cleaning.** pandas `drop_duplicates` and `groupby` rest on hashing rows or keys.
- **Fraud detection.** Counting events per card or device in a time window flags unusual activity.
- **Compilers.** Symbol tables map names to declarations; a duplicate-name error is a de-duplication check.

## Common Mistakes

1. **Storing before looking up in two-sum,** so a value pairs with itself.
2. **Overwriting the index** when the question needs the first one, which makes "longest" answers too short.
3. **Forgetting the empty-prefix entry** (`{0: -1}` or `{0: 1}`), which misses runs that start at index 0.
4. **Counting pairs in both directions,** which doubles the answer.
5. **Using a set where counts matter,** such as anagram checks or counting pairs with repeats.
6. **Using an unhashable key,** such as a list; convert it to a tuple or string first.
7. **Checking only one direction of a mapping** when the problem needs a one-to-one match.

## Limitations

- **Memory.** Every pattern can store up to \( n \) entries; for huge data streams, approximate structures such as
  a count-min sketch or a Bloom filter use far less memory.
- **Averages only.** The O(n) bound assumes a good spread of hashes, as the last lesson showed.
- **No order queries.** "The smallest value above x" or "all keys between a and b" need sorting or a tree, not a
  hash map.
- **Exact matches only.** A hash map finds equal keys, not nearby ones; "closest pair" problems need sorting.

## Comparison with Related Concepts

| Problem | Nested loops | Sort first | Hash map |
|---|---|---|---|
| Pair with a given sum | \( O(n^2) \) | \( O(n \log n) \), two pointers, loses original indices unless stored | \( O(n) \) average, keeps indices |
| Remove duplicates | \( O(n^2) \) | \( O(n \log n) \), loses order | \( O(n) \), keeps order |
| Group anagrams | \( O(n^2) \) comparisons | sort the list of keys | \( O(n) \) groups |
| Longest balanced run | \( O(n^2) \) | not applicable | \( O(n) \) with a first-index map |

[Two Pointers](topic:linear_structures.arrays_strings.two_pointers) needs no extra memory when the input is already
sorted; the hash map wins when it is not.

## Interview Questions

1. **Solve two-sum in one pass. Why look up before storing?** Store each value's first index; looking first stops a
   value from pairing with itself.
2. **How do you check whether two strings are anagrams?** Compare their `Counter`s, or their sorted forms; a set
   comparison is wrong because it ignores counts.
3. **Find the longest subarray with equal 0s and 1s.** Map each running balance to its first index; equal balances
   at both ends mean a balanced run.
4. **Why does the word-pattern problem need two dictionaries?** The mapping must be one-to-one in both directions.
5. **What do you give up by using a hash map?** O(n) extra memory and any notion of order.

## Mini Assignment

1. Return every pair of *values* (not indices) that sums to the target, each pair once, even if values repeat.
2. Find the length of the longest run of consecutive values whose sum is exactly `k`, using a first-index map of
   prefix sums.
3. Given a list of words, return the first word that appears exactly once, in one counting pass and one scan.
4. Write `isomorphic(s, t)`, which checks whether the letters of `s` can be renamed one-to-one to give `t`, and test
   it on `"egg"`/`"add"` and `"foo"`/`"bar"`.

## Summary

- A hash map turns "have I seen X?" into an O(1) average lookup, so one pass replaces a search over every pair.
- **Count** with `Counter`; compare counts, not sets, when multiplicity matters.
- **Complement lookup:** look up `target - x` before storing `x`.
- **Group** by a hashable key with `defaultdict(list)`.
- **De-duplicate** with `dict.fromkeys` to keep order.
- **Index maps** store first indices for longest runs and last indices for nearest repeats; seed the empty prefix.
- **Two-way maps** check one-to-one correspondence.

## Further Reading

- Python documentation, [collections — Counter and defaultdict](https://docs.python.org/3/library/collections.html).
- Python documentation, [Mapping types — dict](https://docs.python.org/3/library/stdtypes.html#mapping-types-dict).
- Steven S. Skiena, *The Algorithm Design Manual*, 3rd edition, Springer, Chapter 3 (data structures, including
  hashing).
