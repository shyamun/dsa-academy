---
title: Binary Search
level: beginner
minutes: 45
runtime: 0
prerequisites: searching_sorting.searching.linear_search, foundations.complexity.asymptotic_notation
visualizations: binary_search
exercises: dsa.bin.closest_value, dsa.bin.first_last, dsa.bin.search_rotated
---

## Learning Objectives

By the end of this lesson you will be able to:

- Write binary search on a sorted list by hand, with a closed interval `[lo, hi]` and with a half-open interval
  `[lo, hi)`, and state the invariant each version keeps.
- Explain why it takes at most \( \lfloor \log_2 n \rfloor + 1 \) loop iterations: 20 for a million values.
- Write lower bound and upper bound (first index with a value at least x, and first index with a value greater than
  x), and use them to count copies of a value and to find its first and last positions.
- Recognise and avoid the off-by-one errors that make binary search loop forever or miss the answer.
- Adapt binary search to a sorted list that has been rotated.

## Prerequisites

- [Linear Search](topic:searching_sorting.searching.linear_search): the O(n) search that binary search improves on.
- [Asymptotic Notation](topic:foundations.complexity.asymptotic_notation): what O(log n) means.

The [heapq and bisect](topic:foundations.python_for_dsa.heapq_bisect) lesson showed how to call Python's `bisect`
module. This lesson is about writing the search yourself, so you can adapt it to problems that `bisect` does not
cover.

## Introduction

**Binary search** finds a value in a **sorted** list by looking at the middle item and throwing away the half that
cannot contain the value. Each step halves the part that is left, so a million values need at most 20 steps,
where linear search needs up to a million.

The idea is simple, and the details are easy to get wrong. Most bugs come from mixing up whether `hi` is the last
index still in play or one past it, and from moving `lo` or `hi` to `mid` when it should be `mid + 1` or `mid - 1`.
The cure is to state the **invariant**, what is true about `lo` and `hi` at the start of every iteration, and to
check each line against it.

## Why This Concept Exists

Sorted data is everywhere: dictionaries, phone books, database indexes, version histories, timestamps in a log.
Sorting once and then answering many questions in O(log n) each is one of the oldest bargains in computing. For a
million values the program counts an average of 500,000.5 checks for a linear search that succeeds, against at most
20 loop iterations for binary search.

Binary search is also a pattern, not just a function. Lower and upper bounds answer "how many values lie between
a and b?", "where would this value go?" and "what is the first version after a given date?". The next lesson,
[Binary Search on the Answer](topic:searching_sorting.searching.binary_search_answer), uses the same loop to search
over possible answers instead of over a list.

## Detailed Explanation

### The closed-interval version

```python-norun
def binary_search(a, target):
    lo, hi = 0, len(a) - 1
    while lo <= hi:                 # a[lo..hi] is not empty
        mid = (lo + hi) // 2
        if a[mid] == target:
            return mid
        if a[mid] < target:
            lo = mid + 1            # everything up to mid is too small
        else:
            hi = mid - 1            # everything from mid on is too big
    return -1
```

**Invariant:** if the target is in the list, it is somewhere in `a[lo..hi]`, both ends included. At the start this
is the whole list. Comparing with `a[mid]` either finds the target or shows that `mid` and everything on one side of
it cannot hold it, so `lo` moves to `mid + 1` or `hi` to `mid - 1`. Both exclude `mid`, so the interval shrinks
every time and the loop ends. When `lo > hi` the interval is empty, and the target is not there.

### The half-open version: lower and upper bounds

Often you want a position, not just "found or not". **Lower bound** is the first index i with `a[i] >= x`, which is
where x would be inserted to keep the list sorted, before any copies of x.

```python-norun
def lower_bound(a, x):
    lo, hi = 0, len(a)              # the answer is in [lo, hi]; hi = len(a) means "after everything"
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x:
            lo = mid + 1            # mid is too small, so the answer is after it
        else:
            hi = mid                # mid could be the answer, so keep it
    return lo
```

**Invariant:** every index before `lo` holds a value less than x, and every index from `hi` on holds a value at
least x. When `lo == hi`, that index is the boundary. Here `hi = mid` (not `mid - 1`) is right because `mid` might
be the answer, and the loop still ends because `mid < hi` whenever `lo < hi`.

**Upper bound** is the same with `a[mid] <= x`: the first index with a value greater than x. Then:

- the number of copies of x is `upper_bound(a, x) - lower_bound(a, x)`;
- the first copy is at `lower_bound(a, x)` if that index holds x;
- the last copy is at `upper_bound(a, x) - 1`.

These are exactly `bisect.bisect_left` and `bisect.bisect_right`, and the program checks that they agree for every
prefix of a list with duplicates.

### Off-by-one errors

- **`lo = mid` instead of `lo = mid + 1`.** When `hi = lo + 1`, `mid` equals `lo`, so nothing changes and the loop
  never ends. The program shows `lower_bound([1, 3], 2)` stuck at `lo = 0, hi = 1`, while other inputs happen to
  work.
- **`while lo < hi` with a closed interval.** The last single item is never checked.
- **`hi = len(a)` with `while lo <= hi`.** `mid` can reach `len(a)` and index past the end.

Pick one convention and keep every line consistent with it.

### Rotated sorted lists

A sorted list rotated at an unknown point, such as `[40, 52, 61, 70, 3, 9, 15, 22, 31]`, is not sorted, but at
every step at least one half of `a[lo..hi]` is. Compare `a[lo]` with `a[mid]` to find which half is in order, check
whether the target lies inside that half's range, and keep the half that can contain it. With distinct values
this is still O(log n).

## Intuition

Think of guessing a number between 1 and 100 when you are told "higher" or "lower". Guessing 50 first rules out
half of the numbers whatever the answer is. Guessing 1, then 2, then 3 is linear search. Seven guesses are always
enough for 100 numbers, because \( 2^7 = 128 \ge 100 \).

## Mathematical Foundation

Let \( n_k \) be the number of items still in play after k iterations of the closed-interval search. The middle
item is removed and the larger side has at most \( \lfloor n_k / 2 \rfloor \) items, so

$$ n_{k+1} \le \left\lfloor \frac{n_k}{2} \right\rfloor. $$

Starting from \( n_0 = n \), after k iterations at most \( \lfloor n / 2^k \rfloor \) items remain. The loop can
run only while at least one item remains, so the number of iterations is at most

$$ \lfloor \log_2 n \rfloor + 1, $$

which is the number of binary digits of n: 10 for n = 1000, 11 for n = 1024 and 20 for n = 1,000,000.

## Mathematical Derivation

**Why the bound is reached.** If \( 2^m \le n < 2^{m+1} \), then \( \lfloor n / 2^m \rfloor = 1 \) and
\( \lfloor n / 2^{m+1} \rfloor = 0 \). So after m iterations at most one item can remain, and one more iteration
empties the interval: at most m + 1 iterations. A search that keeps landing on the larger side, for example one for
a value bigger than everything, uses all of them. The program's table shows the worst case equal to n's bit length
for every n it tries.

**Why lower bound is correct.** At the start, nothing is before `lo = 0` and nothing is from `hi = len(a)` on, so
the invariant holds. If `a[mid] < x`, every index up to `mid` holds a value less than x (the list is sorted), so
`lo = mid + 1` keeps the invariant. Otherwise `a[mid] >= x`, and so does everything after it, so `hi = mid` keeps
it. Each step makes `hi - lo` smaller, because \( lo \le mid < hi \). At the end `lo == hi`, every index before it
holds a value less than x and every index from it on holds a value at least x, which is the definition of the lower
bound.

## Diagrams

Searching for 57 in 16 sorted values (indices 0 to 15):

```text
[0..15]  mid 7  -> 31 < 57, go right
[8..15]  mid 11 -> 52 < 57, go right
[12..15] mid 13 -> 63 > 57, go left
[12..12] mid 12 -> 57 found after 4 iterations
```

Lower and upper bounds of 2 in `b = [1, 2, 2, 2, 5, 5, 8]`:

```text
index    0  1  2  3  4  5  6  7
value    1  2  2  2  5  5  8
            ^        ^
            |        upper bound 4: first value > 2
            lower bound 1: first value >= 2           count = 4 - 1 = 3
```

The **Binary Search** visualisation steps through `bisect_left` (the lower bound) on a sorted list, marking
`lo`, `mid` and `hi` at every comparison.

## Python Implementation

The program writes binary search with a trace, counts the worst and average number of iterations for several sizes,
writes lower and upper bounds and checks them against `bisect`, shows an off-by-one bug that loops forever, finds
the first and last positions of a value, searches a rotated list, and compares linear and binary search on a
million values.

```python
import bisect


def binary_search(a, target):
    """Return an index of target in the sorted list a, or -1. Closed interval: a[lo..hi] may still hold target."""
    lo, hi = 0, len(a) - 1
    while lo <= hi:                             # the interval is not empty
        mid = (lo + hi) // 2
        if a[mid] == target:
            return mid
        if a[mid] < target:
            lo = mid + 1                        # target can only be to the right of mid
        else:
            hi = mid - 1                        # target can only be to the left of mid
    return -1


print("1. Binary search on a sorted list, with a trace")
a = [3, 7, 11, 15, 19, 24, 28, 31, 36, 40, 44, 52, 57, 63, 70, 81]
print("   a =", a)
for target in (57, 3, 30):
    lo, hi, steps = 0, len(a) - 1, []
    while lo <= hi:
        mid = (lo + hi) // 2
        steps.append(f"[{lo}..{hi}] mid {mid} ({a[mid]})")
        if a[mid] == target:
            break
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    print(f"   target {target:2} -> {binary_search(a, target):2}: " + ", ".join(steps))

print()
print("2. Loop iterations: at most floor(log2 n) + 1")


def iterations(a, target):
    lo, hi, count = 0, len(a) - 1, 0
    while lo <= hi:
        count += 1
        mid = (lo + hi) // 2
        if a[mid] == target:
            return count
        if a[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return count


for n in (1, 2, 10, 16, 100, 1000, 1024):
    a = list(range(0, 2 * n, 2))                # even numbers, so odd targets are missing
    worst = max(max(iterations(a, t) for t in a), max(iterations(a, t) for t in range(-1, 2 * n + 1, 2)))
    found = sum(iterations(a, t) for t in a) / n
    print(f"   n = {n:5}: worst {worst:2} (formula {n.bit_length():2}), average when found {found:5.2f}")

print()
print("3. Lower and upper bounds, half-open interval [lo, hi)")


def lower_bound(a, x):
    """First index i with a[i] >= x (len(a) if none)."""
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] < x:
            lo = mid + 1                        # a[mid] is too small, so the answer is after mid
        else:
            hi = mid                            # a[mid] >= x, so mid may be the answer
    return lo


def upper_bound(a, x):
    """First index i with a[i] > x (len(a) if none)."""
    lo, hi = 0, len(a)
    while lo < hi:
        mid = (lo + hi) // 2
        if a[mid] <= x:
            lo = mid + 1
        else:
            hi = mid
    return lo


b = [1, 2, 2, 2, 5, 5, 8]
print("   b =", b)
for x in (2, 5, 0, 9, 4):
    lb, ub = lower_bound(b, x), upper_bound(b, x)
    print(f"   x = {x}: lower {lb}, upper {ub}, count {ub - lb}  (bisect_left {bisect.bisect_left(b, x)}, "
          f"bisect_right {bisect.bisect_right(b, x)})")
ok = all(lower_bound(b[:k], x) == bisect.bisect_left(b[:k], x) and upper_bound(b[:k], x) == bisect.bisect_right(b[:k], x)
         for k in range(len(b) + 1) for x in range(-1, 10))
print("   matches bisect for every prefix of b and every x from -1 to 9:", ok)

print()
print("4. An off-by-one bug: lo = mid instead of lo = mid + 1")


def buggy_lower_bound(a, x, limit=50):
    lo, hi, rounds = 0, len(a), 0
    while lo < hi:
        rounds += 1
        if rounds > limit:
            return f"stuck at lo = {lo}, hi = {hi} after {limit} rounds"
        mid = (lo + hi) // 2
        if a[mid] < x:
            lo = mid                            # bug: mid is known to be too small, but stays in the interval
        else:
            hi = mid
    return lo


print("   buggy lower_bound([1, 3], 2):", buggy_lower_bound([1, 3], 2))
print("   buggy lower_bound([1, 3], 0):", buggy_lower_bound([1, 3], 0), "(some inputs still work, which hides the bug)")

print()
print("5. First and last position of a value in a sorted list")
c = [2, 4, 4, 4, 4, 7, 9, 9]


def first_last(a, x):
    i = lower_bound(a, x)
    if i == len(a) or a[i] != x:
        return (-1, -1)
    return (i, upper_bound(a, x) - 1)


for x in (4, 9, 2, 5):
    print(f"   {x}: {first_last(c, x)}")

print()
print("6. Search in a sorted list that has been rotated")


def search_rotated(a, target):
    lo, hi = 0, len(a) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if a[mid] == target:
            return mid
        if a[lo] <= a[mid]:                     # the left half a[lo..mid] is in order
            if a[lo] <= target < a[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:                                   # the right half a[mid..hi] is in order
            if a[mid] < target <= a[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1


r = [40, 52, 61, 70, 3, 9, 15, 22, 31]
print("   r =", r)
print("   index of each target:", {t: search_rotated(r, t) for t in (3, 61, 31, 40, 50)})
base = [5, 8, 13, 21, 34, 55, 89]
ok = all(search_rotated(base[k:] + base[:k], t) == (base[k:] + base[:k]).index(t) if t in base else
         search_rotated(base[k:] + base[:k], t) == -1
         for k in range(len(base)) for t in range(0, 95))
print("   every rotation of", base, "and every target from 0 to 94 agrees with list.index:", ok)

print()
print("7. Linear against binary on 1,000,000 sorted values")
n = 1_000_000
print("   linear search, average checks when found:", (n + 1) / 2)
big = list(range(0, 2 * n, 2))
x, sample = 99, []
for _ in range(1000):
    x = (x * 1103515245 + 12345) % 2147483648
    sample.append(x % (2 * n))                  # even targets are found, odd ones are missing
print("   binary search, most loop iterations over 1000 searches:", max(iterations(big, t) for t in sample),
      "| floor(log2 n) + 1 =", n.bit_length())
```

Output of this program:

```text
1. Binary search on a sorted list, with a trace
   a = [3, 7, 11, 15, 19, 24, 28, 31, 36, 40, 44, 52, 57, 63, 70, 81]
   target 57 -> 12: [0..15] mid 7 (31), [8..15] mid 11 (52), [12..15] mid 13 (63), [12..12] mid 12 (57)
   target  3 ->  0: [0..15] mid 7 (31), [0..6] mid 3 (15), [0..2] mid 1 (7), [0..0] mid 0 (3)
   target 30 -> -1: [0..15] mid 7 (31), [0..6] mid 3 (15), [4..6] mid 5 (24), [6..6] mid 6 (28)

2. Loop iterations: at most floor(log2 n) + 1
   n =     1: worst  1 (formula  1), average when found  1.00
   n =     2: worst  2 (formula  2), average when found  1.50
   n =    10: worst  4 (formula  4), average when found  2.90
   n =    16: worst  5 (formula  5), average when found  3.38
   n =   100: worst  7 (formula  7), average when found  5.80
   n =  1000: worst 10 (formula 10), average when found  8.99
   n =  1024: worst 11 (formula 11), average when found  9.01

3. Lower and upper bounds, half-open interval [lo, hi)
   b = [1, 2, 2, 2, 5, 5, 8]
   x = 2: lower 1, upper 4, count 3  (bisect_left 1, bisect_right 4)
   x = 5: lower 4, upper 6, count 2  (bisect_left 4, bisect_right 6)
   x = 0: lower 0, upper 0, count 0  (bisect_left 0, bisect_right 0)
   x = 9: lower 7, upper 7, count 0  (bisect_left 7, bisect_right 7)
   x = 4: lower 4, upper 4, count 0  (bisect_left 4, bisect_right 4)
   matches bisect for every prefix of b and every x from -1 to 9: True

4. An off-by-one bug: lo = mid instead of lo = mid + 1
   buggy lower_bound([1, 3], 2): stuck at lo = 0, hi = 1 after 50 rounds
   buggy lower_bound([1, 3], 0): 0 (some inputs still work, which hides the bug)

5. First and last position of a value in a sorted list
   4: (1, 4)
   9: (6, 7)
   2: (0, 0)
   5: (-1, -1)

6. Search in a sorted list that has been rotated
   r = [40, 52, 61, 70, 3, 9, 15, 22, 31]
   index of each target: {3: 4, 61: 2, 31: 8, 40: 0, 50: -1}
   every rotation of [5, 8, 13, 21, 34, 55, 89] and every target from 0 to 94 agrees with list.index: True

7. Linear against binary on 1,000,000 sorted values
   linear search, average checks when found: 500000.5
   binary search, most loop iterations over 1000 searches: 20 | floor(log2 n) + 1 = 20
```

## Step-by-Step Code Explanation

1. **Trace.** Finding 57 takes 4 iterations; finding 3, the first value, also takes 4. Searching for 30 ends with
   an empty interval after it is squeezed between 28 and 31.
2. **Iterations.** For every size the worst case equals the bit length of n (11 for 1024, one more than for 1000).
   When the value is present, the average is one to two iterations less than the worst case.
3. **Bounds.** For 2 the lower bound is 1 and the upper bound 4, so there are 3 copies. For 4, which is missing,
   both are 4: the place it would be inserted.
4. **Off-by-one.** `lo = mid` gets stuck on `[1, 3]` with target 2 because `mid` keeps equal to `lo`; the program
   stops it after 50 rounds. The same code returns the right answer for target 0, which is why such bugs survive
   light testing.
5. **First and last.** Built from the two bounds; a missing value gives `(-1, -1)`.
6. **Rotated.** The search agrees with `list.index` for every rotation of a 7-item list and every target from 0 to
   94, found or not.
7. **Linear against binary.** 500,000.5 checks on average against at most 20 iterations for a million values.

## Practical Examples

1. **Insertion point:** where a new value goes to keep a list sorted (`lower_bound`).
2. **Counting in a range:** the number of values from `low` to `high` is
   `upper_bound(a, high) - lower_bound(a, low)`.
3. **Finding a version:** the first commit after a date in a list of commit times sorted by time.
4. **Debugging with `git bisect`:** the first bad commit in a history where every commit after a bug is also bad.
5. **Square root by halving:** the largest integer whose square is at most n, which the next lesson builds on.

## Real-World Applications

- **Databases:** B-tree indexes search sorted keys inside each page with binary search.
- **Version control:** `git bisect` halves the range of commits to find the one that introduced a bug.
- **Standard libraries:** Python's `bisect`, C++'s `std::lower_bound` and Java's `Arrays.binarySearch`.
- **Log analysis:** finding the first log line after a timestamp in a file sorted by time.
- **Networking:** looking up an address in a sorted table of address ranges.

## Common Mistakes

1. **Searching unsorted data.** Binary search gives wrong answers, not errors, on a list that is not sorted.
2. **Mixing conventions.** A closed interval needs `while lo <= hi` and `hi = mid - 1`; a half-open one needs
   `while lo < hi` and `hi = mid`.
3. **`lo = mid`** when `mid` is known to be too small, which can loop forever.
4. **Returning any copy when the first is needed.** The closed-interval search returns whichever copy it hits
   first; use lower bound for the first copy.
5. **Sorting before every search.** That costs O(n log n) each time, worse than linear search.
6. **Overflow in other languages.** In C or Java, `(lo + hi) / 2` can overflow for very large arrays; write
   `lo + (hi - lo) / 2`. Python integers do not overflow.

## Limitations

- **The data must be sorted** and stay sorted. Inserting into a sorted Python list is O(n) because items shift.
- **It needs random access.** On a linked list, reaching the middle is O(n), so binary search loses its advantage.
- **Duplicates need care:** decide whether you want any copy, the first or the last.
- **Hashing is faster for pure membership:** a set answers `x in s` in O(1) on average, but cannot answer "what is
  the next value after x?".

## Comparison with Related Concepts

| Method | Needs | Cost per search | Also answers |
|---|---|---|---|
| linear search | nothing | O(n) | any condition |
| binary search | sorted list, random access | O(log n) | position, neighbours, counts in a range |
| hash set | hashable items | O(1) on average | membership only |
| balanced search tree | a tree | O(log n) | neighbours, and inserts in O(log n) too |

## Interview Questions

1. **Find the first and last position of a value in a sorted array.** Lower bound and upper bound minus one: two
   binary searches, O(log n).
2. **Search in a rotated sorted array.** Decide which half is in order and whether the target lies in it: O(log n).
3. **Search insert position.** Lower bound.
4. **How many iterations does binary search need for a million values?** At most 20, the bit length of 1,000,000.
5. **Why can `lo = mid` loop forever?** When `hi = lo + 1`, `mid = lo`, and the interval stops shrinking.
6. **Find the value closest to x in a sorted array.** Take the lower bound and compare the values just before and at
   that index.

## Mini Assignment

1. Write `count_in_range(a, low, high)` for a sorted list using two bounds, and test it against a linear count.
2. Write `find_min_rotated(a)` that returns the smallest value of a rotated sorted list of distinct values in
   O(log n).
3. Change the closed-interval search to count comparisons with an `int` subclass, and check that the number of
   iterations never exceeds `n.bit_length()` for every n from 1 to 300.
4. Write `last_true(lo, hi, ok)` for a function `ok` that is true up to some point and false after it, and use it to
   find the largest n with \( n^2 \le 10^{12} \).

## Summary

- Binary search halves the part of a sorted list that can still hold the answer, so it needs at most
  \( \lfloor \log_2 n \rfloor + 1 \) iterations: 20 for a million values.
- State the invariant and keep every line consistent with it: closed `[lo, hi]` with `lo <= hi` and `mid ± 1`, or
  half-open `[lo, hi)` with `lo < hi` and `hi = mid`.
- Lower bound (first value at least x) and upper bound (first value greater than x) give insertion points, counts
  and first and last positions; they are `bisect_left` and `bisect_right`.
- The same reasoning handles rotated lists and, in the next lesson, searching over answers.

## Further Reading

- Jon Bentley, *Programming Pearls*, 2nd edition, Addison-Wesley, Column 4 (writing correct programs), which
  develops binary search with an invariant.
- Donald E. Knuth, *The Art of Computer Programming*, Volume 3: *Sorting and Searching*, 2nd edition,
  Addison-Wesley, Section 6.2.1 (searching an ordered table).
- Python documentation, [bisect: Array bisection algorithm](https://docs.python.org/3/library/bisect.html).
