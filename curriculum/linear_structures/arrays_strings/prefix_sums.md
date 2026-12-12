---
title: Prefix Sums and Difference Arrays
level: beginner
minutes: 50
runtime: 0
prerequisites: linear_structures.arrays_strings.arrays, linear_structures.arrays_strings.sliding_window
visualizations:
exercises: dsa.ps.range_sums, dsa.ps.count_sum_k, dsa.ps.apply_updates
---

## Learning Objectives

By the end of this lesson you will be able to:

- Build a prefix sum array and answer any range sum in \( O(1) \).
- Count subarrays with a given sum, including negative values, with prefix sums and a dictionary.
- Apply many range updates in \( O(1) \) each with a difference array.
- Extend prefix sums to two dimensions for rectangle sums.
- Use remainders of prefix sums to count subarrays divisible by \( k \).

## Prerequisites

- [Arrays and Dynamic Arrays](topic:linear_structures.arrays_strings.arrays): indexing and list building.
- [Sliding Window](topic:linear_structures.arrays_strings.sliding_window): this lesson fixes the case it cannot
  handle, sums with negative values.
- Dictionaries for counting.

## Introduction

A **prefix sum** array stores running totals: `P[i]` is the sum of the first `i` values, with `P[0] = 0`. Once it is
built, the sum of any run `nums[left..right]` is a single subtraction:

$$ \mathrm{sum}(\ell..r) = P[r+1] - P[\ell] $$

Building `P` costs one pass. After that, every range sum costs \( O(1) \) however long the range is. The same idea
runs backwards as a **difference array**, which turns "add \( v \) to every position from \( \ell \) to \( r \)" into
two writes.

## Why This Concept Exists

Many programs ask range questions over data that does not change: total sales between two dates, the number of
errors in a block of log lines, the sum of pixel values in a rectangle of an image. Answering each question by adding
the range costs \( O(n) \) per query, so \( q \) queries cost \( O(nq) \). For a million values and a million
queries that is far too slow. With prefix sums the same work is \( O(n + q) \).

Prefix sums also turn "find a subarray with sum \( k \)" into "find two prefixes that differ by \( k \)", which a
dictionary answers in one pass even when values are negative. That is where the sliding window fails.

## Detailed Explanation

### Building the array

Use one more slot than the input, with `P[0] = 0`:

```python-norun
prefix = [0]
for x in nums:
    prefix.append(prefix[-1] + x)
```

`itertools.accumulate(nums)` gives the same running totals without the leading 0. The leading 0 is what lets a range
that starts at index 0 use the same formula as every other range.

### Answering range sums

The values `nums[left..right]` are the first `right + 1` values minus the first `left` values, so
`prefix[right + 1] - prefix[left]`. Both ends are included. Writing ranges as half-open `[left, right)` gives the
even simpler `prefix[right] - prefix[left]`; pick one convention and keep it.

### Subarrays with sum exactly k

The run `nums[i..j]` has sum `P[j + 1] - P[i]`. So while scanning with a running total `running`, a run ending at
the current value has sum `k` exactly when an *earlier* prefix equals `running - k`. Keep a dictionary from each
prefix sum to how many times it has appeared:

1. Start with `seen = {0: 1}` for the empty prefix, so runs that start at index 0 are counted.
2. For each value, add it to `running`, add `seen[running - k]` to the count, then record `running`.

Look up *before* recording the current prefix. Recording first would pair a prefix with itself, which is an empty
run, and overcount when \( k = 0 \).

### Shortest subarray with sum at least T, negatives allowed

The sliding window lesson showed `[-5, 1, 6]` with target 6 defeating the window. With prefix sums the question is:
for each `j`, the largest `i < j` with `P[i] <= P[j] - T`. Two observations keep only useful candidates in a deque:

- If `P[j] - P[front] >= T`, record `j - front` and drop the front: any later `j` would give a longer run.
- Before adding `j`, drop candidates from the back whose prefix is at least `P[j]`: `j` is later and smaller, so it
  is always a better start.

Each index enters and leaves the deque once, so the method is \( O(n) \). The deque technique is covered in
[Monotonic Queues](topic:linear_structures.stacks_queues.monotonic_queue).

### Difference arrays

A difference array `D` stores how much each position changes compared with the one before. Adding `v` to every
position from `left` to `right` changes only two differences:

```python-norun
diff[left] += v
diff[right + 1] -= v    # diff has n + 1 slots
```

After all updates, a running sum over `diff` rebuilds the values. \( u \) updates on \( n \) positions cost
\( O(n + u) \) instead of \( O(nu) \) in the worst case. This is the prefix sum idea run in reverse: the prefix sum
of the differences gives back the array.

### Two dimensions

For a grid, let `P[r][c]` be the sum of the rectangle above and to the left of cell `(r, c)`, with an extra row and
column of zeros. Inclusion and exclusion builds it and answers rectangle sums:

$$ P[r+1][c+1] = g[r][c] + P[r][c+1] + P[r+1][c] - P[r][c] $$

$$ \mathrm{rect}(r_1, c_1, r_2, c_2) = P[r_2+1][c_2+1] - P[r_1][c_2+1] - P[r_2+1][c_1] + P[r_1][c_1] $$

The last term is added back because it was subtracted twice.

### Remainders

A run's sum is divisible by \( k \) exactly when the two prefixes around it have the same remainder modulo
\( k \). Counting remainders in a dictionary, as for sum \( k \), counts those runs in one pass. In Python `%` with a
positive \( k \) always gives a remainder from 0 to \( k - 1 \), even for negative sums, so no adjustment is needed.

## Intuition

A prefix sum is the odometer of a car. To know how far you drove between two towns, you do not retrace the road; you
subtract the odometer readings. Building the readings costs one trip, and after that every "how far between A and
B?" is a subtraction.

A difference array is the opposite: instead of repainting every metre of road between two markers, you place a
"start adding \( v \)" sign at the first marker and a "stop" sign just after the second. One drive along the road
reads the signs and rebuilds every value.

## Mathematical Foundation

Definition of the prefix array for \( n \) values:

$$ P[0] = 0, \qquad P[i] = \sum_{t=0}^{i-1} a_t \quad (1 \le i \le n) $$

Range sum and the subarray condition:

$$ \sum_{t=\ell}^{r} a_t = P[r+1] - P[\ell], \qquad \mathrm{sum}(i..j) = k \iff P[i] = P[j+1] - k $$

Difference array and its inverse:

$$ D[0] = a_0, \qquad D[i] = a_i - a_{i-1}, \qquad a_i = \sum_{t=0}^{i} D[t] $$

Cost of \( q \) range queries on \( n \) values, adding directly against prefix sums:

$$ O(nq) \qquad \mathrm{versus} \qquad O(n + q) $$

## Mathematical Derivation

**Range sum.** Split the first \( r + 1 \) values into the first \( \ell \) and the rest:

$$ P[r+1] = \sum_{t=0}^{\ell-1} a_t + \sum_{t=\ell}^{r} a_t = P[\ell] + \sum_{t=\ell}^{r} a_t $$

Subtracting \( P[\ell] \) from both sides gives the formula.

**Range update.** Adding \( v \) to positions \( \ell..r \) raises \( a_\ell \) by \( v \) but not \( a_{\ell-1} \),
so \( D[\ell] \) rises by \( v \). Inside the range both neighbours rise, so their differences do not change. After
\( r \), position \( r + 1 \) does not rise but \( a_r \) did, so \( D[r+1] \) falls by \( v \). Every other
difference is unchanged.

**Counting subarrays.** For each end \( j \), the number of runs ending at \( j \) with sum \( k \) is the number of
\( i \le j \) with \( P[i] = P[j+1] - k \). Summing over \( j \) counts every run once. The dictionary holds exactly
\( P[0], \ldots, P[j] \) when \( j \) is processed, which is why the lookup must come before the update.

**Divisible by k.** \( P[j+1] - P[i] \) is a multiple of \( k \) exactly when \( P[j+1] \) and \( P[i] \) leave the
same remainder, since their difference then has remainder 0.

## Diagrams

Prefix sums and one range query:

```text
index:    0    1    2    3    4    5    6    7
nums:     3   -1    4    1    5    9   -2    6
prefix:   0    3    2    6    7   12   21   19   25
          P0   P1   P2   P3   P4   P5   P6   P7   P8

sum of nums[2..5] = P6 - P2 = 21 - 2 = 19
```

A difference array for three updates on 5 positions:

```text
update (1, 3, +2):  diff  0  +2   0   0  -2   0
update (2, 4, +3):  diff  0  +2  +3   0  -2  -3
update (0, 2, -2):  diff -2  +2  +3  +2  -2  -3
running sum:             -2   0   3   5   3
```

Rectangle sum by inclusion and exclusion:

```text
+-----------+------+
|  A        |  B   |     rect = whole - (A + B) - (A + C) + A
+-----------+------+          = P[r2+1][c2+1] - P[r1][c2+1] - P[r2+1][c1] + P[r1][c1]
|  C        | rect |
+-----------+------+
```

## Python Implementation

The program builds a prefix array and checks range sums against direct sums, compares the work of many queries,
counts subarrays with sum \( k \) and checks against brute force, finds the shortest subarray reaching a target with
negative values, applies range updates with a difference array, computes rectangle sums, finds a pivot index and
counts subarrays divisible by \( k \). Every number is computed by the code.

```python
from collections import deque
from itertools import accumulate


def build_prefix(nums):
    """P[i] is the sum of the first i values, so P[0] = 0 and len(P) = len(nums) + 1."""
    prefix = [0]
    for x in nums:
        prefix.append(prefix[-1] + x)
    return prefix


def range_sum(prefix, left, right):
    """Sum of nums[left..right], both ends included."""
    return prefix[right + 1] - prefix[left]


print("1. Range sums from a prefix array")
nums = [3, -1, 4, 1, 5, 9, -2, 6]
prefix = build_prefix(nums)
print("   nums  ", nums)
print("   prefix", prefix)
print("   same as accumulate:", prefix == [0] + list(accumulate(nums)))
for left, right in [(0, 3), (2, 5), (4, 4), (0, 7)]:
    fast = range_sum(prefix, left, right)
    slow = sum(nums[left:right + 1])
    print(f"   sum of nums[{left}..{right}] = {fast}  (direct sum {slow})")

print()
print("2. Work for q queries on n values (each query covers about half the list)")
for n, q in [(1000, 10), (1000, 1000), (10000, 10000)]:
    queries = [(i % (n // 2), i % (n // 2) + n // 2 - 1) for i in range(q)]
    direct = sum(right - left + 1 for left, right in queries)
    with_prefix = n + 2 * q
    print(f"   n={n:>5}, q={q:>5}: direct reads {direct:>10}, prefix reads {with_prefix:>6}")


def count_sum_k(nums, k):
    """Number of subarrays with sum exactly k. Works with negative numbers."""
    seen = {0: 1}
    running = 0
    count = 0
    for x in nums:
        running += x
        count += seen.get(running - k, 0)
        seen[running] = seen.get(running, 0) + 1
    return count


def count_sum_k_brute(nums, k):
    count = 0
    for i in range(len(nums)):
        s = 0
        for j in range(i, len(nums)):
            s += nums[j]
            if s == k:
                count += 1
    return count


print()
print("3. Count subarrays with sum exactly k (negatives allowed)")
for nums, k in [([1, 1, 1], 2), ([1, 2, 3], 3), ([3, 4, 7, 2, -3, 1, 4, 2], 7), ([1, -1, 1, -1], 0)]:
    print(f"   {nums}, k={k}: {count_sum_k(nums, k)} (brute force {count_sum_k_brute(nums, k)})")


def shortest_at_least(nums, target):
    """Shortest subarray with sum >= target; negatives allowed. 0 if none."""
    prefix = build_prefix(nums)
    best = len(nums) + 1
    candidates = deque()  # indices into prefix, with increasing prefix values
    for j, pj in enumerate(prefix):
        while candidates and pj - prefix[candidates[0]] >= target:
            best = min(best, j - candidates.popleft())
        while candidates and prefix[candidates[-1]] >= pj:
            candidates.pop()
        candidates.append(j)
    return 0 if best > len(nums) else best


def shortest_brute(nums, target):
    best = 0
    for i in range(len(nums)):
        s = 0
        for j in range(i, len(nums)):
            s += nums[j]
            if s >= target and (best == 0 or j - i + 1 < best):
                best = j - i + 1
    return best


print()
print("4. Shortest subarray with sum at least T, negatives allowed")
for nums, target in [([-5, 1, 6], 6), ([2, -1, 2], 3), ([1, 2], 4), ([84, -37, 32, 40, 95], 167)]:
    print(f"   {nums}, T={target}: {shortest_at_least(nums, target)} "
          f"(brute force {shortest_brute(nums, target)})")


def apply_updates(n, updates):
    """Each update (left, right, value) adds value to positions left..right."""
    diff = [0] * (n + 1)
    for left, right, value in updates:
        diff[left] += value
        diff[right + 1] -= value
    out = []
    running = 0
    for i in range(n):
        running += diff[i]
        out.append(running)
    return out


def apply_updates_naive(n, updates):
    out = [0] * n
    for left, right, value in updates:
        for i in range(left, right + 1):
            out[i] += value
    return out


print()
print("5. Range updates with a difference array")
updates = [(1, 3, 2), (2, 4, 3), (0, 2, -2)]
print("   updates (left, right, value):", updates)
print("   result:", apply_updates(5, updates))
print("   naive: ", apply_updates_naive(5, updates))
n = 100000
many = [(i, n - 1 - i, 1) for i in range(100)]
naive_work = sum(right - left + 1 for left, right, _ in many)
print(f"   n={n}, {len(many)} wide updates: naive additions {naive_work}, difference array {2 * len(many) + n}")
print("   both agree:", apply_updates(n, many) == apply_updates_naive(n, many))


def build_prefix_2d(grid):
    rows, cols = len(grid), len(grid[0])
    P = [[0] * (cols + 1) for _ in range(rows + 1)]
    for r in range(rows):
        for c in range(cols):
            P[r + 1][c + 1] = grid[r][c] + P[r][c + 1] + P[r + 1][c] - P[r][c]
    return P


def rect_sum(P, r1, c1, r2, c2):
    """Sum of grid[r1..r2][c1..c2], all ends included."""
    return P[r2 + 1][c2 + 1] - P[r1][c2 + 1] - P[r2 + 1][c1] + P[r1][c1]


print()
print("6. Rectangle sums with a 2-D prefix array")
grid = [[3, 0, 1, 4],
        [5, 6, 3, 2],
        [1, 2, 0, 1],
        [4, 1, 0, 5]]
P = build_prefix_2d(grid)
for r1, c1, r2, c2 in [(1, 1, 2, 2), (0, 0, 3, 3), (2, 0, 3, 1), (0, 3, 3, 3)]:
    direct = sum(grid[r][c] for r in range(r1, r2 + 1) for c in range(c1, c2 + 1))
    print(f"   rows {r1}..{r2}, cols {c1}..{c2}: {rect_sum(P, r1, c1, r2, c2)} (direct {direct})")


def pivot_index(nums):
    total = sum(nums)
    left = 0
    for i, x in enumerate(nums):
        if left == total - left - x:
            return i
        left += x
    return -1


print()
print("7. Pivot index: left sum equals right sum")
for nums in ([1, 7, 3, 6, 5, 6], [1, 2, 3], [2, 1, -1], []):
    print(f"   {nums}: {pivot_index(nums)}")


print()
print("8. Count subarrays whose sum is divisible by k, using remainders")


def count_divisible(nums, k):
    seen = {0: 1}
    running = 0
    count = 0
    for x in nums:
        running = (running + x) % k
        count += seen.get(running, 0)
        seen[running] = seen.get(running, 0) + 1
    return count


for nums, k in [([4, 5, 0, -2, -3, 1], 5), ([5], 9), ([2, -2, 2, -4], 6)]:
    brute = sum(1 for i in range(len(nums)) for j in range(i, len(nums)) if sum(nums[i:j + 1]) % k == 0)
    print(f"   {nums}, k={k}: {count_divisible(nums, k)} (brute force {brute})")
```

Output of this program:

```text
1. Range sums from a prefix array
   nums   [3, -1, 4, 1, 5, 9, -2, 6]
   prefix [0, 3, 2, 6, 7, 12, 21, 19, 25]
   same as accumulate: True
   sum of nums[0..3] = 7  (direct sum 7)
   sum of nums[2..5] = 19  (direct sum 19)
   sum of nums[4..4] = 5  (direct sum 5)
   sum of nums[0..7] = 25  (direct sum 25)

2. Work for q queries on n values (each query covers about half the list)
   n= 1000, q=   10: direct reads       5000, prefix reads   1020
   n= 1000, q= 1000: direct reads     500000, prefix reads   3000
   n=10000, q=10000: direct reads   50000000, prefix reads  30000

3. Count subarrays with sum exactly k (negatives allowed)
   [1, 1, 1], k=2: 2 (brute force 2)
   [1, 2, 3], k=3: 2 (brute force 2)
   [3, 4, 7, 2, -3, 1, 4, 2], k=7: 4 (brute force 4)
   [1, -1, 1, -1], k=0: 4 (brute force 4)

4. Shortest subarray with sum at least T, negatives allowed
   [-5, 1, 6], T=6: 1 (brute force 1)
   [2, -1, 2], T=3: 3 (brute force 3)
   [1, 2], T=4: 0 (brute force 0)
   [84, -37, 32, 40, 95], T=167: 3 (brute force 3)

5. Range updates with a difference array
   updates (left, right, value): [(1, 3, 2), (2, 4, 3), (0, 2, -2)]
   result: [-2, 0, 3, 5, 3]
   naive:  [-2, 0, 3, 5, 3]
   n=100000, 100 wide updates: naive additions 9990100, difference array 100200
   both agree: True

6. Rectangle sums with a 2-D prefix array
   rows 1..2, cols 1..2: 11 (direct 11)
   rows 0..3, cols 0..3: 38 (direct 38)
   rows 2..3, cols 0..1: 8 (direct 8)
   rows 0..3, cols 3..3: 12 (direct 12)

7. Pivot index: left sum equals right sum
   [1, 7, 3, 6, 5, 6]: 3
   [1, 2, 3]: -1
   [2, 1, -1]: 0
   []: -1

8. Count subarrays whose sum is divisible by k, using remainders
   [4, 5, 0, -2, -3, 1], k=5: 7 (brute force 7)
   [5], k=9: 0 (brute force 0)
   [2, -2, 2, -4], k=6: 2 (brute force 2)
```

## Step-by-Step Code Explanation

1. **Range sums.** `build_prefix` gives one more value than the input. Each range sum from the prefix array matches
   the direct sum, and `accumulate` gives the same totals without the leading 0.
2. **Work for many queries.** Adding each range directly reads about \( n/2 \) values per query: 50 million reads for
   10000 queries on 10000 values. The prefix array reads each value once to build and two entries per query, 30000
   in total.
3. **Sum exactly k.** `count_sum_k` matches the brute force on every case, including negative values and \( k = 0 \).
   For `[1, -1, 1, -1]` four runs sum to 0: the three runs of length 2 and the whole list.
4. **Shortest at least T.** The deque method answers 1 for `[-5, 1, 6]`, where the sliding window answered 0, and
   matches the brute force on all four cases.
5. **Difference array.** Three updates give `[-2, 0, 3, 5, 3]`, the same as adding position by position. For 100
   wide updates on 100000 positions, the naive method makes 9990100 additions and the difference array 100200.
6. **Rectangle sums.** Each rectangle sum from the 2-D prefix array matches a direct double loop over the cells.
7. **Pivot index.** One running left sum and the total give the right sum at each index. `[1, 7, 3, 6, 5, 6]` has
   pivot 3 (11 on each side); `[2, 1, -1]` has pivot 0, where the left side is empty and the right sums to 0.
8. **Divisible by k.** Counting equal remainders gives 7 for `[4, 5, 0, -2, -3, 1]` with \( k = 5 \), the same as
   the brute force. Python's `%` keeps negative running sums in range.

## Practical Examples

1. **Reports over date ranges.** Daily sales in a list, prefix sums built once, and any "total from day 30 to day
   90" answered instantly.
2. **Booking systems.** Each booking adds 1 to every day it covers. A difference array applies thousands of bookings
   and then a running sum shows how many rooms are taken each day.
3. **Image processing.** An integral image (a 2-D prefix sum) gives the sum of any rectangle of pixels in four
   lookups, which box blurs and the Viola–Jones face detector rely on.
4. **Finding balanced segments.** Map one kind of event to +1 and another to -1; a segment with equal counts has
   prefix sums that match at both ends.

## Real-World Applications

- **Databases and analytics.** Cumulative sums and running totals (SQL window functions such as
  `SUM(...) OVER (ORDER BY ...)`) are prefix sums.
- **Computer vision.** Integral images, introduced for fast feature detection, are 2-D prefix sums.
- **Parallel computing.** The prefix sum, called a *scan*, is a basic building block on GPUs for sorting,
  compaction and allocation.
- **Genomics.** Prefix counts of each base along a genome answer "how many G and C bases in this region?" in
  \( O(1) \).
- **Scheduling.** Difference arrays count overlapping intervals, such as how many meetings run at each minute.

## Common Mistakes

1. **Off-by-one in the formula.** With `P[0] = 0`, the inclusive range `left..right` is `P[right + 1] - P[left]`.
   `P[right] - P[left]` leaves out `nums[right]`.
2. **No leading zero.** Without `P[0] = 0`, a range starting at 0 needs `P[left - 1]`, which reads `P[-1]`, the last
   element in Python, and silently gives a wrong answer.
3. **Forgetting `{0: 1}`.** In the subarray-sum count, runs that start at index 0 match the empty prefix.
4. **Recording before looking up.** That pairs a prefix with itself and counts empty runs when \( k = 0 \).
5. **Difference array one slot short.** An update ending at \( n - 1 \) writes to index \( n \); give `diff`
   \( n + 1 \) slots.
6. **Using prefix sums on data that keeps changing.** Changing one value invalidates every later prefix. With mixed
   updates and queries, use a Fenwick tree.

## Limitations

- **Static data.** One change to `nums` costs \( O(n) \) to repair the prefix array. For interleaved updates and
  queries, a [Fenwick tree](topic:trees.special_trees.fenwick_tree) or segment tree does both in \( O(\log n) \).
- **Only operations with an inverse.** Subtraction undoes addition, so sums work. A maximum cannot be undone, so
  range maximum needs a sparse table or a segment tree.
- **Memory.** The prefix array doubles the storage, and a 2-D prefix array is as large as the grid.
- **Overflow in other languages.** Python integers do not overflow, but in C++ or Java long prefix sums can exceed a
  32-bit integer.

## Comparison with Related Concepts

| Technique | Query | Update | Good for |
|---|---|---|---|
| Direct sum | \( O(n) \) | \( O(1) \) | a few queries |
| Prefix sums | \( O(1) \) | \( O(n) \) | many queries, no updates |
| Difference array | \( O(n) \) to rebuild | \( O(1) \) per range update | many range updates, then read once |
| Sliding window | \( O(1) \) per step | not applicable | consecutive windows, monotone rules |
| Fenwick tree | \( O(\log n) \) | \( O(\log n) \) | updates and queries mixed |

## Interview Questions

1. **How do you answer many range sum queries quickly?** Build `P` with `P[0] = 0` in \( O(n) \); each query is
   `P[right + 1] - P[left]`.
2. **Count subarrays with sum \( k \) when values can be negative.** One pass with a running total and a dictionary
   of prefix counts starting at `{0: 1}`; add `seen[running - k]` before recording `running`.
3. **Apply many "add \( v \) to a range" operations efficiently.** A difference array: two writes per update, then a
   running sum.
4. **Find the sum of any sub-rectangle of a matrix.** A 2-D prefix array and inclusion and exclusion with four
   lookups.
5. **When would you not use prefix sums?** When values change between queries; use a Fenwick or segment tree.

## Mini Assignment

1. Write `longest_balanced(bits)` that returns the length of the longest run with as many 0s as 1s. Hint: map 0 to
   -1 and record the first index of each prefix sum.
2. Write `count_odd_sum(nums)`: the number of subarrays with an odd sum, by counting even and odd prefixes.
3. Given meetings as `(start, end)` minutes, use a difference array to find the largest number running at the same
   minute, and check it against a direct count.
4. Build a 2-D difference array that adds \( v \) to a rectangle in \( O(1) \) and rebuild the grid with a 2-D
   running sum.

## Summary

- `P[0] = 0` and `P[i + 1] = P[i] + nums[i]`; the inclusive range `left..right` sums to `P[right + 1] - P[left]`.
- \( q \) queries cost \( O(n + q) \) instead of \( O(nq) \).
- A run has sum \( k \) when two prefixes differ by \( k \): count earlier prefixes in a dictionary, starting at
  `{0: 1}`.
- A difference array applies a range update with two writes; a running sum rebuilds the values.
- 2-D prefix sums answer rectangle sums with four lookups by inclusion and exclusion.
- Prefix sums suit data that does not change; use a Fenwick tree when it does.

## Further Reading

- Python documentation, [itertools.accumulate](https://docs.python.org/3/library/itertools.html#itertools.accumulate).
- Jon Bentley, *Programming Pearls*, 2nd edition, Column 8 (algorithm design techniques, including cumulative sums).
- Paul Viola and Michael Jones, "Rapid Object Detection using a Boosted Cascade of Simple Features", CVPR 2001
  (integral images).
- Guy E. Blelloch, "Prefix Sums and Their Applications", Carnegie Mellon University technical report, 1990.
