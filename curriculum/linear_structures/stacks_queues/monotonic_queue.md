---
title: Monotonic Queues
level: intermediate
minutes: 45
runtime: 0
prerequisites: linear_structures.stacks_queues.queues, linear_structures.stacks_queues.monotonic_stack, linear_structures.arrays_strings.sliding_window
exercises: dsa.mq.longest_within_limit, dsa.mq.shortest_at_least, dsa.mq.best_jump_sum
---

## Learning Objectives

By the end of this lesson you will be able to:

- Find the maximum (or minimum) of every window of k consecutive values in O(n) with a deque whose values only
  decrease (or increase) from front to back.
- Explain why each index leaves the deque at most once, so the whole scan does at most 2n − 2 value comparisons.
- Tell the two ways an index leaves: from the back because a newer value beats it, and from the front because it
  has slid out of the window.
- Combine a maximum deque and a minimum deque with two pointers to find the longest window whose spread is within a
  limit.
- Use an increasing deque of prefix sums to find the shortest subarray with sum at least T when values can be
  negative, and use a window maximum inside a dynamic programme.

## Prerequisites

- [Queues and Deques](topic:linear_structures.stacks_queues.queues): `collections.deque` with O(1) `append`, `pop`
  and `popleft`.
- [Monotonic Stacks](topic:linear_structures.stacks_queues.monotonic_stack): pop the values that a new value makes
  useless before pushing it.
- [Sliding Window](topic:linear_structures.arrays_strings.sliding_window): a window of fixed or varying length that
  moves left to right.

## Introduction

A sliding window sum is easy to keep up to date: add the value that enters and subtract the value that leaves. A
sliding window **maximum** is not. When the largest value leaves the window, nothing in the running answer tells
you what the next largest is.

A **monotonic queue** solves this. It is a deque of indices whose values, read from front to back, only decrease.
The front is always the maximum of the current window. New values join at the back after removing every smaller
value in front of them, exactly as in a monotonic stack. Old values leave at the front when they slide out of the
window, exactly as in an ordinary queue. So the structure is a monotonic stack at the back and a queue at the
front.

The [Collections Module](topic:foundations.python_for_dsa.collections_module) lesson used this deque for its
`window_max` challenge. This lesson explains why it works, counts its cost and uses it for harder problems.

## Why This Concept Exists

The obvious method takes `max` of every window. For n values and window length k that is n − k + 1 windows of
k − 1 comparisons each. The program counts 188,199 comparisons for n = 2000 and k = 100, on every input, because
`max` cannot stop early. The deque gets the same answers with 1,999 comparisons on increasing and decreasing
inputs and 3,956 on random values.

The same deque is the missing piece in several problems that look like they need a sorted structure or a heap:
the longest window whose largest and smallest values are close, the shortest subarray with a large enough sum when
negative values break the usual two-pointer method, and dynamic programmes whose next state depends on the best of
the last k states.

## Detailed Explanation

### The deque for the window maximum

Keep a `deque` of **indices**. Their values decrease from front to back. For each new index i with value x:

1. **Clean the back.** While the value at the back is less than or equal to x, pop it. Those values are older than
   x and no larger, so x will outlive them in every future window and is at least as large. They can never be a
   maximum again.
2. **Join at the back.** Append i.
3. **Expire the front.** If the front index is `i - k` or earlier, it is no longer inside the window
   `i - k + 1 .. i`; pop it from the front. This is a check on the **index**, not on a value.
4. **Read the answer.** Once i ≥ k − 1, the value at the front is the maximum of the window.

At most one index can expire per step, because the window moves one place and the deque's indices increase from
front to back. A single `if` is enough for step 3.

### Why the front is the maximum

After each step the deque holds exactly the indices j in the window whose value is larger than every value after
j in the window. Call them the "record holders seen from the right". The first of them is larger than everything
after it, and every value before it in the window was popped because something later was at least as large. So
the front's value is the window's maximum.

### Minimum instead of maximum

Flip the comparison in step 1: pop while the back's value is **greater than or equal to** x. The values then
increase from front to back, and the front is the minimum.

### Two deques and two pointers

"Find the longest subarray whose maximum minus minimum is at most `limit`" needs both the maximum and the minimum
of a window whose length changes. Keep a decreasing deque for the maximum and an increasing deque for the minimum.
Extend the right end one value at a time. While the spread `a[maxq[0]] - a[minq[0]]` is too large, move the left
end forward, and pop the front of either deque if its index has fallen behind the left end. Both pointers only
move forward, so the whole scan is O(n).

### Shortest subarray with sum at least T, negatives allowed

With only positive values, a growing and shrinking window works, because adding a value always increases the sum.
A negative value breaks that, so use prefix sums instead: the sum of `nums[i:j]` is `prefix[j] - prefix[i]`. Scan
j from left to right and keep a deque of candidate start indices i, with prefix values increasing from front to
back.

- **Front:** while `prefix[j] - prefix[front] >= T`, record the length `j - front` and pop the front. A later end
  would only give a longer subarray from that start, so the start is finished.
- **Back:** while `prefix[back] >= prefix[j]`, pop the back. Start j is later (shorter) and has a smaller or equal
  prefix (larger sums), so it is better in every way.

Each index enters once and leaves once, so this is O(n), against O(n²) for trying every start and end.

### A window maximum inside a dynamic programme

"Pick a non-empty subsequence where consecutive picks are at most k places apart, and maximise its sum" has the
recurrence

`best[i] = a[i] + max(0, best[i-k], ..., best[i-1])`.

Taking the maximum of the last k values for every i costs O(nk). A decreasing deque over `best` gives that maximum
in O(1) amortised, so the whole programme is O(n).

## Intuition

Think of a queue of job candidates where only the strongest present candidate matters. When a new candidate
arrives who is at least as strong as the people at the back, those people can go home: the newcomer will stay
longer and is no weaker, so they will never be the strongest. Candidates also leave from the front when their time
is up. The person at the front is always the strongest one still waiting.

## Mathematical Foundation

For n values, each index is appended once and removed at most once, from the back or the front. A value
comparison happens only in the back-cleaning loop. With \( P \) back pops and \( F \) failed comparisons,

$$ C = P + F \le (n - 1) + (n - 1) = 2n - 2. $$

The brute force does

$$ (n - k + 1)(k - 1) $$

comparisons for every input. For n = 2000 and k = 100 that is 1901 × 99 = 188,199, which the program prints.

The deque never holds more than k indices, because all of them lie inside the current window, so the extra space
is O(k). The answer list is n − k + 1 long.

For the shortest subarray, with \( p_0 = 0 \) and \( p_j = p_{j-1} + x_j \),

$$ \text{answer} = \min \{\, j - i : 0 \le i < j \le n,\ p_j - p_i \ge T \,\}, $$

or 0 when no pair qualifies.

## Mathematical Derivation

**At most 2n − 2 comparisons.** A true comparison pops one index from the back. The index just appended at step i
is never removed at step i (it is inside the window, since k ≥ 1), so at least one index stays at the end and
\( P \le n - 1 \). A false comparison ends the loop for the current value, so there is at most one per value. The
first value meets an empty deque, and every later value meets a deque that still holds the previous index, so
\( F \le n - 1 \). Hence \( C \le 2n - 2 \). On an increasing input every value pops its one predecessor and then
meets an empty deque: \( P = n - 1 \), \( F = 0 \). On a decreasing input nothing is popped from the back:
\( P = 0 \), \( F = n - 1 \). Both give 1,999 for n = 2000, as the program prints.

**Why popping the front is safe in the shortest subarray.** Suppose \( p_j - p_i \ge T \) for the front index i.
Any later end \( j' > j \) gives \( j' - i > j - i \), so i cannot give a shorter answer later; pop it.

**Why popping the back is safe.** Suppose \( p_b \ge p_j \) for the back index b < j. For any later end m,
\( p_m - p_j \ge p_m - p_b \) and \( m - j < m - b \). So start j gives a sum at least as large and a length
strictly shorter than start b; b can never be the best start.

## Diagrams

Window maximum for `[1, 3, -1, -3, 5, 3, 6, 7]`, k = 3 (deque shown as values, front on the left):

```text
read  1                                deque [1]
read  3   drop 1 from the back         deque [3]
read -1                                deque [3, -1]          window [1, 3, -1]   max 3
read -3                                deque [3, -1, -3]      window [3, -1, -3]  max 3
read  5   drop -3, -1, 3 from the back deque [5]              window [-1, -3, 5]  max 5
read  3                                deque [5, 3]           window [-3, 5, 3]   max 5
read  6   drop 3, 5 from the back      deque [6]              window [5, 3, 6]    max 6
read  7   drop 6 from the back         deque [7]              window [3, 6, 7]    max 7
```

A falling run, where indices leave from the front instead:

```text
read 9    deque [9]
read 8    deque [9, 8]
read 7    deque [9, 8, 7]        max 9
read 6    9 expires at the front, deque [8, 7, 6]    max 8
read 5    8 expires at the front, deque [7, 6, 5]    max 7
```

The two ends do different jobs:

```text
          front                                  back
 expire  <---  [ oldest, largest ... newest, smallest ]  <---  join
 (index too old)                              (pop values <= new value first)
```

## Python Implementation

The program counts comparisons with an `int` subclass, checks the deque against `max` of every window, traces the
deque on two inputs, flips it for the minimum, and solves the longest window within a limit, the shortest subarray
with sum at least T, and a dynamic programme that needs a window maximum. Every method is checked against a brute
force.

```python
from collections import deque


class Num(int):
    """An int that counts order comparisons, so the program can count the work each method does."""
    compares = 0

    def __lt__(self, other):
        Num.compares += 1
        return int.__lt__(self, other)

    def __le__(self, other):
        Num.compares += 1
        return int.__le__(self, other)

    def __gt__(self, other):
        Num.compares += 1
        return int.__gt__(self, other)

    def __ge__(self, other):
        Num.compares += 1
        return int.__ge__(self, other)


def window_max_brute(a, k):
    return [max(a[i:i + k]) for i in range(len(a) - k + 1)]


def window_max(a, k):
    out, dq = [], deque()                       # indices; their values decrease from front to back
    for i, x in enumerate(a):
        while dq and a[dq[-1]] <= x:            # smaller or equal values behind x can never be a maximum again
            dq.pop()
        dq.append(i)
        if dq[0] <= i - k:                      # the front has slid out of the window (an index check, not a value)
            dq.popleft()
        if i >= k - 1:
            out.append(a[dq[0]])                # the front is the maximum of the window
    return out


print("1. Sliding window maximum, k = 3")
a = [1, 3, -1, -3, 5, 3, 6, 7]
print("   values      :", a)
print("   brute force :", window_max_brute(a, 3))
print("   deque       :", window_max(a, 3))
def trace(a, k):
    dq = deque()
    for i, x in enumerate(a):
        removed = []
        while dq and a[dq[-1]] <= x:
            removed.append(a[dq.pop()])
        dq.append(i)
        expired = []
        if dq[0] <= i - k:
            expired.append(a[dq.popleft()])
        window = a[max(0, i - k + 1):i + 1]
        print(f"     read {x:2}: dropped from back {removed!s:12} expired {expired!s:5} "
              f"deque values {[a[j] for j in dq]!s:12} window {window}")


trace(a, 3)
print("   a falling run, where the front expires:", window_max([9, 8, 7, 6, 5], 3))
trace([9, 8, 7, 6, 5], 3)

print()
print("2. Counting comparisons for n = 2000 values and k = 100")


def make(kind, n):
    if kind == "increasing":
        return list(range(n))
    if kind == "decreasing":
        return list(range(n, 0, -1))
    x, out = 3, []
    for _ in range(n):
        x = (x * 1103515245 + 12345) % 2147483648
        out.append((x >> 10) % 1000)
    return out


for kind in ("increasing", "decreasing", "random"):
    nums = [Num(v) for v in make(kind, 2000)]
    Num.compares = 0
    r1 = window_max_brute(nums, 100)
    brute = Num.compares
    Num.compares = 0
    r2 = window_max(nums, 100)
    print(f"   {kind:10}: brute force {brute:7,}  deque {Num.compares:5,}  same answer: {r1 == r2}")
print("   brute force does (n - k + 1)(k - 1) =", (2000 - 100 + 1) * (100 - 1), "comparisons on every input")

print()
print("3. Sliding window minimum: flip the comparison")


def window_min(a, k):
    out, dq = [], deque()                       # values increase from front to back
    for i, x in enumerate(a):
        while dq and a[dq[-1]] >= x:
            dq.pop()
        dq.append(i)
        if dq[0] <= i - k:
            dq.popleft()
        if i >= k - 1:
            out.append(a[dq[0]])
    return out


print("   minimum, k = 3:", window_min(a, 3))
print("   minimum, k = 1:", window_min(a, 1), "| k = len:", window_min(a, len(a)))

print()
print("4. Longest subarray whose max - min is at most a limit: two deques and two pointers")


def longest_within(a, limit):
    maxq, minq = deque(), deque()               # decreasing and increasing deques of indices
    left = best = 0
    for right, x in enumerate(a):
        while maxq and a[maxq[-1]] <= x:
            maxq.pop()
        maxq.append(right)
        while minq and a[minq[-1]] >= x:
            minq.pop()
        minq.append(right)
        while a[maxq[0]] - a[minq[0]] > limit:  # shrink from the left until the window is valid again
            left += 1
            if maxq[0] < left:
                maxq.popleft()
            if minq[0] < left:
                minq.popleft()
        best = max(best, right - left + 1)
    return best


def longest_within_brute(a, limit):
    return max((j - i + 1 for i in range(len(a)) for j in range(i, len(a))
                if max(a[i:j + 1]) - min(a[i:j + 1]) <= limit), default=0)


for arr, limit in (([8, 2, 4, 7], 4), ([10, 1, 2, 4, 7, 2], 5), ([4, 2, 2, 2, 4, 4, 2, 2], 0), ([5], 0)):
    print(f"   {arr!s:26} limit {limit}: {longest_within(arr, limit)} (brute force {longest_within_brute(arr, limit)})")

print()
print("5. Shortest subarray with sum at least T, negative values allowed (prefix sums + increasing deque)")


def shortest_at_least(nums, target):
    prefix = [0]
    for x in nums:
        prefix.append(prefix[-1] + x)
    best, dq = len(nums) + 1, deque()           # start indices; prefix values increase from front to back
    for j, p in enumerate(prefix):
        while dq and p - prefix[dq[0]] >= target:
            best = min(best, j - dq.popleft())  # the front can never give a shorter run with a later end
        while dq and prefix[dq[-1]] >= p:
            dq.pop()                            # a later, smaller prefix is a better start
        dq.append(j)
    return best if best <= len(nums) else 0


def shortest_brute(nums, target):
    best = 0
    for i in range(len(nums)):
        for j in range(i, len(nums)):
            if sum(nums[i:j + 1]) >= target and (best == 0 or j - i + 1 < best):
                best = j - i + 1
    return best


for nums, target in (([-5, 1, 6], 6), ([2, -1, 2], 3), ([1, 2], 4), ([84, -37, 32, 40, 95], 167), ([3, -2, 5], 4)):
    print(f"   {nums!s:24} T = {target:3}: {shortest_at_least(nums, target)} (brute force {shortest_brute(nums, target)})")

print()
print("6. A dynamic programme that needs a window maximum: best sum when each step jumps at most k places")


def best_jump_sum(a, k):
    """Pick a subsequence starting anywhere, where consecutive picks are at most k apart; maximise its sum."""
    best = [0] * len(a)
    dq = deque()                                # indices of best[], values decreasing from front to back
    for i, x in enumerate(a):
        if dq and dq[0] < i - k:
            dq.popleft()
        best[i] = x + max(0, best[dq[0]] if dq else 0)   # extend the best reachable pick, or start here
        while dq and best[dq[-1]] <= best[i]:
            dq.pop()
        dq.append(i)
    return max(best)


def best_jump_sum_brute(a, k):
    best = []
    for i, x in enumerate(a):
        best.append(x + max([0] + best[max(0, i - k):i]))
    return max(best)


for arr, k in (([10, 2, -10, 5, 20], 2), ([-1, -2, -3], 1), ([10, -2, -10, -5, 20], 2), ([3, -9, -9, 4], 3)):
    print(f"   {arr!s:24} k = {k}: {best_jump_sum(arr, k)} (checking all k previous: {best_jump_sum_brute(arr, k)})")
```

Output of this program:

```text
1. Sliding window maximum, k = 3
   values      : [1, 3, -1, -3, 5, 3, 6, 7]
   brute force : [3, 3, 5, 5, 6, 7]
   deque       : [3, 3, 5, 5, 6, 7]
     read  1: dropped from back []           expired []    deque values [1]          window [1]
     read  3: dropped from back [1]          expired []    deque values [3]          window [1, 3]
     read -1: dropped from back []           expired []    deque values [3, -1]      window [1, 3, -1]
     read -3: dropped from back []           expired []    deque values [3, -1, -3]  window [3, -1, -3]
     read  5: dropped from back [-3, -1, 3]  expired []    deque values [5]          window [-1, -3, 5]
     read  3: dropped from back []           expired []    deque values [5, 3]       window [-3, 5, 3]
     read  6: dropped from back [3, 5]       expired []    deque values [6]          window [5, 3, 6]
     read  7: dropped from back [6]          expired []    deque values [7]          window [3, 6, 7]
   a falling run, where the front expires: [9, 8, 7]
     read  9: dropped from back []           expired []    deque values [9]          window [9]
     read  8: dropped from back []           expired []    deque values [9, 8]       window [9, 8]
     read  7: dropped from back []           expired []    deque values [9, 8, 7]    window [9, 8, 7]
     read  6: dropped from back []           expired [9]   deque values [8, 7, 6]    window [8, 7, 6]
     read  5: dropped from back []           expired [8]   deque values [7, 6, 5]    window [7, 6, 5]

2. Counting comparisons for n = 2000 values and k = 100
   increasing: brute force 188,199  deque 1,999  same answer: True
   decreasing: brute force 188,199  deque 1,999  same answer: True
   random    : brute force 188,199  deque 3,956  same answer: True
   brute force does (n - k + 1)(k - 1) = 188199 comparisons on every input

3. Sliding window minimum: flip the comparison
   minimum, k = 3: [-1, -3, -3, -3, 3, 3]
   minimum, k = 1: [1, 3, -1, -3, 5, 3, 6, 7] | k = len: [-3]

4. Longest subarray whose max - min is at most a limit: two deques and two pointers
   [8, 2, 4, 7]               limit 4: 2 (brute force 2)
   [10, 1, 2, 4, 7, 2]        limit 5: 4 (brute force 4)
   [4, 2, 2, 2, 4, 4, 2, 2]   limit 0: 3 (brute force 3)
   [5]                        limit 0: 1 (brute force 1)

5. Shortest subarray with sum at least T, negative values allowed (prefix sums + increasing deque)
   [-5, 1, 6]               T =   6: 1 (brute force 1)
   [2, -1, 2]               T =   3: 3 (brute force 3)
   [1, 2]                   T =   4: 0 (brute force 0)
   [84, -37, 32, 40, 95]    T = 167: 3 (brute force 3)
   [3, -2, 5]               T =   4: 1 (brute force 1)

6. A dynamic programme that needs a window maximum: best sum when each step jumps at most k places
   [10, 2, -10, 5, 20]      k = 2: 37 (checking all k previous: 37)
   [-1, -2, -3]             k = 1: -1 (checking all k previous: -1)
   [10, -2, -10, -5, 20]    k = 2: 23 (checking all k previous: 23)
   [3, -9, -9, 4]           k = 3: 7 (checking all k previous: 7)
```

## Step-by-Step Code Explanation

1. **Sliding window maximum.** Brute force and the deque agree. In the first trace nothing expires at the front:
   every index leaves from the back because a later value beats it. In the falling run nothing leaves from the
   back, and the old maximum expires at the front at every step.
2. **Counting.** The brute force does 188,199 comparisons for n = 2000 and k = 100 on every input. The deque does
   1,999 on increasing and decreasing values and 3,956 on random values, all within 2n − 2 = 3,998.
3. **Minimum.** Popping while the back is greater than or equal to the new value keeps the deque increasing. With
   k = 1 every value is its own window; with k equal to the length there is one window and one answer, −3.
4. **Longest window within a limit.** `[10, 1, 2, 4, 7, 2]` with limit 5 gives 4, the window `[2, 4, 7, 2]`. The
   left end moves forward only while the spread is too large, and each deque drops its front when that index falls
   behind the left end.
5. **Shortest subarray.** `[-5, 1, 6]` with T = 6 gives 1 (the single 6). `[2, -1, 2]` with T = 3 needs all three
   values. `[1, 2]` with T = 4 has no answer, so the function returns 0.
6. **Dynamic programme.** `[10, 2, -10, 5, 20]` with k = 2 gives 37 by picking 10, 2, 5 and 20 and jumping over
   −10. For `[-1, -2, -3]` the best non-empty choice is −1 alone. `[3, -9, -9, 4]` with k = 3 jumps straight from 3
   to 4 for 7.

## Practical Examples

1. **Sliding window maximum and minimum** over sensor readings, prices or scores, for every window at once.
2. **Longest stable period:** the longest run of readings whose highest and lowest values differ by at most a
   tolerance.
3. **Shortest burst:** the shortest stretch of transactions whose total reaches a threshold, when refunds make
   some amounts negative.
4. **Jump games with a reach of k:** the best score when each move goes at most k places forward is a window
   maximum over earlier scores.
5. **Bounded-gap selection:** choosing items so that no two consecutive picks are more than k apart, as in the
   constrained subsequence sum in the program.

## Real-World Applications

- **Monitoring and alerting:** the maximum CPU load or latency over the last k samples, updated as each sample
  arrives, in O(1) amortised per sample.
- **Finance:** the highest high and lowest low over a rolling window, which several trading indicators use.
- **Image processing:** a running maximum or minimum along each row and then each column gives the dilation and
  erosion of an image with a rectangular window in time that does not depend on the window size.
- **Streaming analytics:** rolling maxima over the last k events need only O(k) memory, not the whole stream.
- **Scheduling:** dynamic programmes over time where the next decision may depend on any of the last k states.

## Common Mistakes

1. **Storing values instead of indices.** Expiry is decided by position, so the deque must hold indices (or value
   and index pairs).
2. **Expiring by value.** Comparing the front's value with the value that leaves the window goes wrong with equal
   values unless every tie is kept. Compare indices.
3. **Off-by-one in the expiry check.** The window ending at i starts at `i - k + 1`, so the front expires when its
   index is `i - k` or less, not `i - k - 1`.
4. **Reading the answer too early.** The first full window ends at index k − 1; earlier fronts are maxima of
   partial windows.
5. **Using a list and `pop(0)`.** That is O(n) per call and turns the method into O(nk). Use `collections.deque`.
6. **Applying the positive-values two-pointer method to negative values** in the shortest subarray problem. It
   misses answers; use prefix sums with an increasing deque.
7. **Shrinking with `if` instead of `while`** in the longest-window problem when the left end must move several
   places, or forgetting to drop deque fronts that fall behind the left end.

## Limitations

- **Windows must move forward.** Both ends of the window must only move right. For arbitrary ranges, use a sparse
  table (no updates) or a segment tree (with updates).
- **Only maximum or minimum.** The deque does not give the median, the second largest or the k-th largest of a
  window; those need two heaps or a balanced tree.
- **One extreme per deque.** The maximum and the minimum need separate deques.
- **Memory.** The deque can hold up to k indices, for example on a falling run.

## Comparison with Related Concepts

| Technique | Answers | Time for all windows | Notes |
|---|---|---|---|
| `max` of every window | window maximum | O(nk) | simple, fine for small k |
| heap with lazy deletion | window maximum | O(n log n) | also handles windows that do not move in step |
| monotonic queue | window maximum or minimum | O(n) | both ends must move forward |
| monotonic stack | nearest greater or smaller | O(n) | no window, no front removal |
| sparse table | maximum of any range | O(n log n) build, O(1) query | no updates |
| running sum | window sum | O(n) | works because sums can be subtracted |

## Interview Questions

1. **Sliding window maximum.** Decreasing deque of indices; pop the back while its value is at most the new value,
   expire the front by index: O(n) time, O(k) extra space.
2. **Longest subarray with absolute difference at most a limit.** A maximum deque, a minimum deque and two pointers:
   O(n).
3. **Shortest subarray with sum at least K, with negative values.** Prefix sums and an increasing deque of start
   indices: O(n).
4. **Constrained subsequence sum.** `best[i] = a[i] + max(0, max of the last k best values)` with a deque: O(n).
5. **Why not a heap?** A heap gives O(n log n) and needs lazy deletion of expired values; the deque gives O(n)
   because a value that can never be the maximum again is dropped at once.
6. **What is the worst case for the deque's size?** A strictly falling run: nothing leaves from the back, so it
   holds k indices.

## Mini Assignment

1. Write `window_max_min(a, k)` that returns both lists in one pass with two deques, and check it against `max` and
   `min` of every window for small random inputs.
2. Count the comparisons `longest_within` makes on increasing, decreasing and random values for n = 1000, and
   explain why they stay within a small constant times n.
3. Write the shortest subarray with sum at least T without the back-popping loop and find a small input on which it
   gives a wrong answer. Explain which start index it should have dropped.
4. Use a window maximum to solve a jump game: from index i you may jump to any of the next k indices, the score is
   the sum of the values you land on, and you must end on the last index.

## Summary

- A monotonic queue is a deque of indices whose values decrease (for maxima) or increase (for minima) from front
  to back.
- New indices join at the back after popping every value they make useless; old indices leave at the front when
  their position falls outside the window.
- Each index enters once and leaves once, so all the windows together take O(n) time and at most 2n − 2 value
  comparisons, against (n − k + 1)(k − 1) for `max` of every window.
- The same idea handles windows that grow and shrink (two pointers), prefix sums with negative values, and dynamic
  programmes that need the best of the last k states.

## Further Reading

- Robert Sedgewick and Kevin Wayne, *Algorithms*, 4th edition, Addison-Wesley, Section 1.3 (bags, queues and
  stacks).
- Python documentation, [collections.deque](https://docs.python.org/3/library/collections.html#collections.deque).
- [Sliding Window](topic:linear_structures.arrays_strings.sliding_window) and
  [Prefix Sums](topic:linear_structures.arrays_strings.prefix_sums), which this lesson builds on.
