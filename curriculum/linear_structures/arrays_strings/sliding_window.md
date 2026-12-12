---
title: Sliding Window
level: intermediate
minutes: 50
runtime: 0
prerequisites: linear_structures.arrays_strings.two_pointers, foundations.python_for_dsa.collections_module
visualizations: two_pointers
exercises: dsa.sw.shortest_at_least, dsa.sw.longest_unique, dsa.sw.min_window
---

## Learning Objectives

By the end of this lesson you will be able to:

- Slide a fixed-size window over an array, updating its sum or counts in \( O(1) \) per step.
- Grow and shrink a variable-size window to find the shortest or longest valid run.
- Keep the window's state (a sum, a `Counter`, a last-seen index, a "missing" count) so that checking validity is
  \( O(1) \).
- Count windows: every valid window ending at `right` and the "at most k minus at most k - 1" trick.
- Recognise when a sliding window does *not* apply, such as sums with negative numbers.

## Prerequisites

- [Two Pointers](topic:linear_structures.arrays_strings.two_pointers): two indices that only move forward.
- [The collections Module](topic:foundations.python_for_dsa.collections_module): `Counter` and `defaultdict`.
- Dictionaries for counting.

## Introduction

A **window** is a run of consecutive elements, `a[left:right + 1]`. Many problems ask for the best window: the
largest sum of \( k \) values in a row, the shortest run reaching a target, the longest substring without a repeated
character. Checking every window means \( O(n^2) \) windows, and computing each one from scratch adds another factor.

The sliding window keeps one window and updates it as it moves. When the right edge moves, one element enters; when
the left edge moves, one element leaves. If the window's summary (its sum, its character counts) can be updated in
\( O(1) \) per element, and neither edge ever moves back, the whole scan is \( O(n) \).

[[viz:two_pointers|Choose the fixed window or the variable window technique and step through it]]

## Why This Concept Exists

Windows appear wherever data arrives in order: the average of the last 50 readings from a sensor, the number of
requests in the last minute, the longest stretch of days without an incident. Recomputing the summary of each window
from scratch wastes almost all the work, because consecutive windows share all but one or two elements.

For variable windows the saving is larger still. "Shortest run with sum at least 100" has \( n(n+1)/2 \) candidate
runs. The sliding window visits each element at most twice, once as it enters and once as it leaves.

## Detailed Explanation

### Fixed-size windows

For windows of exactly \( k \) elements, compute the first window, then for each step add `a[right]` and remove
`a[right - k]`:

```python-norun
s = sum(a[:k])
best = s
for right in range(k, len(a)):
    s += a[right] - a[right - k]
    best = max(best, s)
```

That is \( k + 2(n - k) \) updates instead of \( k(n - k + 1) \) additions. The same shape gives moving averages,
counts of a character in every window of length \( k \), and checks such as "does any window of length \( k \) contain
each of these letters?"

### Variable-size windows

The window grows on the right one element at a time. After each addition, the left edge moves right while the window
breaks a rule (for "longest" problems) or while it still satisfies one (for "shortest" problems).

- **Longest valid window:** grow, then shrink *until the window is valid again*, then record its length.
  Example: longest substring with at most \( k \) distinct characters.
- **Shortest valid window:** grow, then *while the window is valid*, record its length and shrink. Example: shortest
  run of positive numbers with sum at least a target.

Use `while`, not `if`, for the shrinking: one new element can make several old ones unnecessary.

### Window state

The window needs a summary that can be updated as elements enter and leave and that answers "is it valid?" in
\( O(1) \).

| Problem | State | Valid when |
|---|---|---|
| sum of positives at least \( T \) | running sum `s` | `s >= T` |
| no repeated character | last index of each character | the new character's last index is before `left` |
| at most \( k \) distinct | `Counter` of the window, deleting zero counts | `len(counts) <= k` |
| covers every character of `t` | `need` counts and one number `missing` | `missing == 0` |

For the minimum window covering `t`, `need[c]` starts as the count of `c` in `t`. Each character that enters lowers
its count, and if the count was positive, `missing` drops by one. When `missing` is 0, the window covers `t`.
Removing a character raises its count, and if the count becomes positive again, `missing` rises. Keeping one number
avoids comparing whole counters at every step.

### Jumping the left edge

For "no repeated character", the left edge can jump instead of stepping: when the new character `ch` was last seen
at index `p` inside the window, every window containing both copies is invalid, so `left` becomes `p + 1`. Check
`p >= left` first. A copy seen before `left` is already outside, and jumping to it would move `left` backwards, as
in `"abba"`.

### Counting windows

When every sub-window of a valid window is also valid (as with "at most \( k \) distinct"), the number of valid
windows ending at `right` is `right - left + 1`. Adding that at each step counts all valid windows in \( O(n) \).
Counts with "exactly \( k \)" follow by subtraction:

$$ \mathrm{exactly}(k) = \mathrm{atMost}(k) - \mathrm{atMost}(k - 1) $$

### When the window fails

The variable window relies on a monotone rule: growing the window moves its measure one way and shrinking moves it
the other. A sum of **positive** numbers has this property. With **negative** numbers, removing an element can
*increase* the sum, so "shrink while the sum is at least the target" can skip the answer, and a prefix that drags the
sum down is never dropped. The program shows `[-5, 1, 6]` with target 6: the window answers 0 although `[6]` works.
Use prefix sums with a sorted structure or a monotonic deque instead.

## Intuition

A fixed window is a frame sliding along a film strip: each step, one frame enters on the right and one leaves on the
left, and you only need to look at those two.

A variable window is a caterpillar crawling along a branch. Its head moves forward to eat (grow), and its tail
catches up when the body is too long or no longer needed (shrink). Neither end ever goes backwards, so the
caterpillar crosses the branch in at most \( 2n \) moves of its head and tail together.

## Mathematical Foundation

Work for every window of length \( k \) from scratch, against a running sum, for \( n \) elements:

$$ k\,(n - k + 1) \qquad \mathrm{versus} \qquad k + 2\,(n - k) $$

For a variable window, the pointer moves are bounded because `left` never passes `right` and neither moves back:

$$ \mathrm{moves}(\mathrm{right}) + \mathrm{moves}(\mathrm{left}) \le n + n = 2n $$

Valid windows ending at index \( r \), when sub-windows of valid windows are valid, and the total count:

$$ C = \sum_{r=0}^{n-1} (r - \ell_r + 1) $$

where \( \ell_r \) is the smallest valid left edge for right edge \( r \).

## Mathematical Derivation

**Fixed window.** The first window costs \( k \) additions. Each of the remaining \( n - k \) positions costs one
addition and one subtraction, \( 2(n - k) \) in total. Summing each of the \( n - k + 1 \) windows separately costs
\( k \) additions each. For \( n = 1000 \) and \( k = 100 \): \( 100 \cdot 901 = 90100 \) against
\( 100 + 2 \cdot 900 = 1900 \), the numbers the program prints.

**Shortest run of positives.** Fix a right edge \( r \). Let \( \ell \) be the largest left edge with
\( \mathrm{sum}(\ell..r) \ge T \). For the next right edge \( r + 1 \), any left edge \( \ell' < \ell \) gives a run
longer than \( \ell..r+1 \) that also reaches \( T \), so it can never be the shortest for \( r + 1 \) or any later
edge. So `left` never needs to move back, and the loop does at most \( n \) additions and \( n \) removals.

**Exactly \( k \) distinct.** A window with exactly \( k \) distinct values has at most \( k \) and not at most
\( k - 1 \), so subtracting the two counts leaves exactly those windows. For `[1, 2, 1, 2, 3]` and \( k = 2 \), the
program gets 7 both ways.

## Diagrams

Fixed window of size 3: one value enters, one leaves.

```text
index:   0   1   2   3   4   5
value:   4   2  -1   5   3   1
        [-------]                sum 5
            [-------]            sum 5 - 4 + 5 = 6
                [-------]        sum 6 - 2 + 3 = 7
                    [-------]    sum 7 + 1 + 1 = 9
```

Shortest run with sum at least 7 in `[2, 3, 1, 2, 4, 3]`:

```text
grow to [2 3 1 2]       sum 8 >= 7   record 4, drop 2 -> [3 1 2] sum 6
grow to [3 1 2 4]       sum 10       record 4, drop 3 -> [1 2 4] sum 7
                        sum 7        record 3, drop 1 -> [2 4]   sum 6
grow to [2 4 3]         sum 9        record 3, drop 2 -> [4 3]   sum 7
                        sum 7        record 2, drop 4 -> [3]     sum 3
answer 2
```

Jumping the left edge in `"abba"`:

```text
a b        window "ab"
a b b      'b' last seen at 1 >= left 0, so left = 2: window "b"
a b b a    'a' last seen at 0 < left 2: already outside, left stays 2: window "ba"
```

## Python Implementation

The program counts the work of fixed windows from scratch and sliding, computes a moving average, finds the shortest
run reaching a target, the longest run without repeats, the longest run with at most two distinct characters, counts
subarrays with exactly two distinct values, finds the minimum window covering a pattern and shows the window failing
on negative numbers. Every number is computed by the code.

```python
from collections import Counter

# 1. Fixed window: the largest sum of k values in a row, recomputed from scratch against a running sum.
def max_window_naive(a, k):
    adds, best = 0, None
    for i in range(len(a) - k + 1):
        s = 0
        for x in a[i:i + k]:
            s += x
            adds += 1
        best = s if best is None else max(best, s)
    return best, adds

def max_window_sliding(a, k):
    s = sum(a[:k])
    updates, best = k, s
    for right in range(k, len(a)):
        s += a[right] - a[right - k]     # one value enters, one leaves
        updates += 2
        best = max(best, s)
    return best, updates

vals = [(i * 37) % 23 - 11 for i in range(1000)]
for k in (3, 100, 500):
    (b1, c1), (b2, c2) = max_window_naive(vals, k), max_window_sliding(vals, k)
    print(f"k = {k}: best {b1} = {b2} | from scratch: {c1} additions | sliding: {c2} updates")

# 2. Moving average over the last 3 readings.
readings = [10, 12, 11, 15, 20, 18, 16]
window, total, averages = 3, 0, []
for i, x in enumerate(readings):
    total += x
    if i >= window:
        total -= readings[i - window]
    if i >= window - 1:
        averages.append(round(total / window, 2))
print("moving averages of 3:", averages)

# 3. Variable window: the shortest run of positive numbers whose sum reaches a target.
def shortest_at_least(nums, target):
    left, s, best, moves = 0, 0, None, 0
    for right, x in enumerate(nums):
        s += x
        moves += 1
        while s >= target:               # valid: record it, then try to shrink from the left
            length = right - left + 1
            best = length if best is None else min(best, length)
            s -= nums[left]
            left += 1
            moves += 1
    return (best or 0), moves

for nums, target in (([2, 3, 1, 2, 4, 3], 7), ([1, 4, 4], 4), ([1, 1, 1, 1], 9)):
    best, moves = shortest_at_least(nums, target)
    print(f"shortest sum >= {target} in {nums}: {best} | pointer moves: {moves} (at most 2 * {len(nums)})")

# 4. Longest run of characters with no repeat: jump the left edge past the last copy of the repeated character.
def longest_unique(s):
    last, left, best, best_at = {}, 0, 0, 0
    for right, ch in enumerate(s):
        if ch in last and last[ch] >= left:
            left = last[ch] + 1
        last[ch] = right
        if right - left + 1 > best:
            best, best_at = right - left + 1, left
    return best, s[best_at:best_at + best]

for s in ("abcabcbb", "bbbbb", "pwwkew", "abba", "dvdf", ""):
    print(f"longest without repeats in {s!r}: {longest_unique(s)}")

# 5. Longest run with at most k distinct characters: shrink while the window has too many.
def longest_k_distinct(s, k):
    counts, left, best = Counter(), 0, 0
    for right, ch in enumerate(s):
        counts[ch] += 1
        while len(counts) > k:
            counts[s[left]] -= 1
            if counts[s[left]] == 0:
                del counts[s[left]]
            left += 1
        best = max(best, right - left + 1)
    return best

print("longest with at most 2 distinct in 'eceba':", longest_k_distinct("eceba", 2),
      "| in 'aabbcccd' with k = 2:", longest_k_distinct("aabbcccd", 2))

# 6. Counting windows: subarrays with exactly k distinct values = at most k minus at most k - 1.
def count_at_most(a, k):
    counts, left, total = Counter(), 0, 0
    for right, x in enumerate(a):
        counts[x] += 1
        while len(counts) > k:
            counts[a[left]] -= 1
            if counts[a[left]] == 0:
                del counts[a[left]]
            left += 1
        total += right - left + 1        # every window ending at right and starting at left or later
    return total

a = [1, 2, 1, 2, 3]
exactly2 = count_at_most(a, 2) - count_at_most(a, 1)
brute = sum(1 for i in range(len(a)) for j in range(i + 1, len(a) + 1) if len(set(a[i:j])) == 2)
print("subarrays of [1, 2, 1, 2, 3] with exactly 2 distinct values:", exactly2, "| brute force:", brute)

# 7. Minimum window containing every character of t, with repeats: track how many characters are still missing.
def min_window(s, t):
    if not t:
        return ""                        # nothing to cover
    need, missing = Counter(t), len(t)
    left, best = 0, (None, 0, 0)
    for right, ch in enumerate(s):
        if need[ch] > 0:
            missing -= 1
        need[ch] -= 1                    # negative counts mean surplus copies inside the window
        while missing == 0:
            if best[0] is None or right - left + 1 < best[0]:
                best = (right - left + 1, left, right + 1)
            need[s[left]] += 1
            if need[s[left]] > 0:
                missing += 1             # removing s[left] broke the window
            left += 1
    return s[best[1]:best[2]]

for s, t in (("ADOBECODEBANC", "ABC"), ("a", "aa"), ("aaflslflsldkalskaaa", "aaa"), ("xyz", "")):
    print(f"min window of {s!r} covering {t!r}: {min_window(s, t)!r}")

# 8. Why the variable window needs non-negative numbers: shrinking can throw away the answer.
nums, target = [-5, 1, 6], 6
best, _ = shortest_at_least(nums, target)
brute = min((j - i for i in range(len(nums)) for j in range(i + 1, len(nums) + 1) if sum(nums[i:j]) >= target),
            default=0)
print(f"with a negative number, {nums} target {target}: window answer {best}, true answer {brute}")
```

Output of this program:

```text
k = 3: best 14 = 14 | from scratch: 2994 additions | sliding: 1997 updates
k = 100: best 18 = 18 | from scratch: 90100 additions | sliding: 1900 updates
k = 500: best 17 = 17 | from scratch: 250500 additions | sliding: 1500 updates
moving averages of 3: [11.0, 12.67, 15.33, 17.67, 18.0]
shortest sum >= 7 in [2, 3, 1, 2, 4, 3]: 2 | pointer moves: 11 (at most 2 * 6)
shortest sum >= 4 in [1, 4, 4]: 1 | pointer moves: 6 (at most 2 * 3)
shortest sum >= 9 in [1, 1, 1, 1]: 0 | pointer moves: 4 (at most 2 * 4)
longest without repeats in 'abcabcbb': (3, 'abc')
longest without repeats in 'bbbbb': (1, 'b')
longest without repeats in 'pwwkew': (3, 'wke')
longest without repeats in 'abba': (2, 'ab')
longest without repeats in 'dvdf': (3, 'vdf')
longest without repeats in '': (0, '')
longest with at most 2 distinct in 'eceba': 3 | in 'aabbcccd' with k = 2: 5
subarrays of [1, 2, 1, 2, 3] with exactly 2 distinct values: 7 | brute force: 7
min window of 'ADOBECODEBANC' covering 'ABC': 'BANC'
min window of 'a' covering 'aa': ''
min window of 'aaflslflsldkalskaaa' covering 'aaa': 'aaa'
min window of 'xyz' covering '': ''
with a negative number, [-5, 1, 6] target 6: window answer 0, true answer 1
```

## Step-by-Step Code Explanation

1. **Fixed windows, counted.** Both methods find the same best sum for each \( k \). From scratch costs
   \( k(n - k + 1) \) additions, which peaks for \( k \) near \( n/2 \): 250500 for \( k = 500 \). The sliding
   version costs \( k + 2(n - k) \), always under \( 2n \).
2. **Moving average.** The running total adds each reading and, once the window is full, subtracts the reading that
   left. The five averages of three readings are printed rounded to two places.
3. **Shortest run.** For `[2, 3, 1, 2, 4, 3]` and target 7 the answer is 2 (`[4, 3]`). The pointer moves never
   exceed \( 2n \): 11 for 6 values. When no run reaches the target, the answer is 0.
4. **Longest without repeats.** `last` maps each character to its last index. `"abba"` gives 2 because the second
   `a` was last seen at index 0, outside the window, so `left` stays put. `"dvdf"` gives 3 (`vdf`), which a version
   that restarts the window at each repeat gets wrong.
5. **At most two distinct.** A `Counter` holds the window. When it has three keys, the left edge moves until one
   count drops to zero and is deleted. `"eceba"` gives 3 (`ece`).
6. **Counting.** `count_at_most` adds `right - left + 1` at each step, the number of valid windows ending at
   `right`. Subtracting the counts for 1 and 2 gives 7, matching the brute force.
7. **Minimum window.** `need` and `missing` track what `t` still needs. Each valid window is recorded before
   shrinking, and only strictly shorter windows replace the best, so ties keep the leftmost. `"a"` cannot cover
   `"aa"`, and an empty `t` returns `""`.
8. **Negative numbers.** The window never drops `-5`, because the sum never reaches the target, so it misses `[6]`.

## Practical Examples

1. **Rate limiting.** Count the requests in the last 60 seconds by keeping their times in a queue: add new times on
   the right and remove times older than 60 seconds from the left.
2. **Moving averages.** Smoothing a price or sensor series with a window of the last \( k \) readings costs one
   addition and one subtraction per reading.
3. **Longest streak.** The longest run of days with at most one missed workout is a variable window that allows at
   most one zero.
4. **DNA analysis.** Counting each base in every window of length \( k \) along a genome updates four counters per
   step instead of recounting \( k \) bases.

## Real-World Applications

- **Networking.** TCP's sliding window controls how many bytes can be sent before an acknowledgement, and moves
  forward as acknowledgements arrive.
- **Monitoring and alerting.** Dashboards compute error rates and averages over the last few minutes with rolling
  windows.
- **Stream processing.** Systems such as Apache Flink and Kafka Streams provide tumbling and sliding windows over
  event streams.
- **Compression.** LZ77, used inside gzip and zlib, searches for repeated text inside a sliding window of recent
  data.
- **Signal processing.** Moving-average and moving-median filters smooth noisy signals.

## Common Mistakes

1. **Shrinking with `if` instead of `while`.** One new element can make several old ones unnecessary; `if` drops at
   most one and returns a window that is too long.
2. **Moving `left` backwards.** In "no repeats", jumping to a last-seen index that is already before `left` reopens
   an invalid window. Check `last[ch] >= left`.
3. **Using a variable window with negative numbers.** Removing an element can raise the sum, so the monotone rule
   fails. Use prefix sums instead.
4. **Forgetting the empty and impossible cases.** Return 0 or `""` when no window works, not infinity or `None`,
   unless asked.
5. **Comparing whole counters at every step.** `Counter(window) >= need` is \( O(k) \) per step; keep a single
   `missing` count instead.
6. **Off-by-one window lengths.** The window `a[left..right]` has `right - left + 1` elements.

## Limitations

- **Needs a monotone rule.** The variable window works when growing never fixes a broken window that shrinking
  broke, as with sums of positives or counts of distinct values. Arbitrary conditions may not allow it.
- **Maximum and minimum of a window** cannot be updated by adding and subtracting. A monotonic deque keeps them in
  \( O(1) \) amortised per step; see [Monotonic Queues](topic:linear_structures.stacks_queues.monotonic_queue).
- **Non-consecutive selections are different.** Choosing any \( k \) elements (not consecutive) is a different
  problem, often solved with sorting or heaps.
- **Memory for state.** Counting characters needs space for every distinct value in the window, which can be large
  for wide alphabets.

## Comparison with Related Concepts

| Technique | Best for | Time | Handles negatives |
|---|---|---|---|
| Nested loops over all windows | anything, small inputs | \( O(n^2) \) or worse | yes |
| Fixed sliding window | every window of length \( k \) | \( O(n) \) | yes |
| Variable sliding window | shortest or longest window under a monotone rule | \( O(n) \) | not for sums |
| Prefix sums | sum of any range, many queries | \( O(n) \) build, \( O(1) \) per query | yes |
| Monotonic deque | window maximum or minimum | \( O(n) \) | yes |

Two pointers at opposite ends search for pairs; a sliding window keeps both pointers moving in the same direction and
cares about everything between them.

## Interview Questions

1. **Find the largest sum of \( k \) consecutive elements.** Compute the first window, then add the entering element
   and subtract the leaving one. \( O(n) \).
2. **Find the length of the longest substring without repeating characters.** Keep the last index of each character;
   when the new character's last index is inside the window, move `left` just past it.
3. **Find the shortest subarray of positive numbers with sum at least \( T \).** Grow on the right; while the sum is at
   least \( T \), record the length and drop the left element.
4. **Why does that method fail with negative numbers?** Removing a negative number raises the sum, so the window's
   validity is no longer monotone in its length. Use prefix sums with a monotonic deque.
5. **Count subarrays with exactly \( k \) distinct values.** Count those with at most \( k \) and subtract those with
   at most \( k - 1 \), each with a variable window that adds `right - left + 1` per step.

## Mini Assignment

1. Write `has_window_with_sum(a, k, t)` that reports whether any window of exactly \( k \) values sums to \( t \),
   with a fixed window, and check it against brute force on random lists with negative values.
2. Write `longest_ones(bits, k)`: the longest run of 1s you can get by flipping at most \( k \) zeros. Hint: a
   variable window with at most \( k \) zeros inside.
3. Write `find_anagrams(s, p)` that returns every start index of an anagram of `p` in `s`, with a fixed window of
   length `len(p)` and a count of matching letters.
4. Find a list with negative numbers where `shortest_at_least` returns a length that is too long (not 0), and check
   the true answer by brute force.

## Summary

- A window is `a[left:right + 1]`; sliding it updates its state as one element enters or leaves.
- Fixed windows cost \( k + 2(n - k) \) updates instead of \( k(n - k + 1) \).
- Variable windows grow on the right and shrink on the left with `while`; each pointer moves at most \( n \) times.
- Keep state that answers "is it valid?" in \( O(1) \): a sum, a `Counter`, last-seen indices or a `missing` count.
- Count windows by adding `right - left + 1` per step; exactly \( k \) is at most \( k \) minus at most \( k - 1 \).
- The variable window needs a monotone rule; sums with negative numbers break it.

## Further Reading

- Steven S. Skiena, *The Algorithm Design Manual*, 3rd edition, Chapter 3 (data structures) and its war stories.
- Python documentation, [collections.Counter](https://docs.python.org/3/library/collections.html#collections.Counter).
- Jacob Ziv and Abraham Lempel, "A Universal Algorithm for Sequential Data Compression", *IEEE Transactions on
  Information Theory*, 1977 (the sliding window of LZ77).
