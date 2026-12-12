---
title: Two Pointers
level: beginner
minutes: 45
runtime: 0
prerequisites: linear_structures.arrays_strings.arrays, linear_structures.arrays_strings.strings
visualizations: two_pointers
exercises: dsa.tp.pair_sum_sorted, dsa.tp.max_water, dsa.tp.three_sum
---

## Learning Objectives

By the end of this lesson you will be able to:

- Recognise the three shapes of the technique: opposite ends, same direction (read and write), and one pointer on
  each of two sequences.
- Explain why moving one pointer is safe, by naming the candidates that the move rules out.
- Turn an \( O(n^2) \) pair search on a sorted array into an \( O(n) \) scan, and a triplet search into
  \( O(n^2) \).
- Filter, deduplicate and partition an array in place with a write index.
- Handle duplicates and boundaries: when the loop should stop, and how to skip repeated values.

## Prerequisites

- [Arrays and Dynamic Arrays](topic:linear_structures.arrays_strings.arrays): indexing, in-place writes and
  merging from the back.
- [Strings](topic:linear_structures.arrays_strings.strings): character tests such as `isalnum` and `lower`.
- Sorting a list with `sorted` or `list.sort`.

## Introduction

Many array problems ask about pairs: two values with a given sum, two lines that hold the most water, two
positions that mirror each other. Checking every pair takes \( n(n-1)/2 \) steps. The **two pointers** technique
keeps two indices into the array and moves one of them at each step, so the scan ends after about \( n \) steps.

The trick is that each move must be *safe*: it may only skip candidates that cannot be the answer. In a sorted
array, a pair sum that is too small proves that the smaller value has no partner at all, so its index can move on.
That argument, made once per problem, is what turns a nested loop into a single pass.

[[viz:two_pointers|Step through four two-pointer and sliding-window techniques on a small array]]

## Why This Concept Exists

The nested loop is the first solution anyone writes for a pair problem, and for 100,000 values it means about
\( 5 \times 10^9 \) checks, far too many. Most of those checks are wasted: once the array is sorted, one comparison
tells you about many pairs at once.

Two pointers also give in-place algorithms. Removing values, deduplicating or partitioning normally needs a second
array; with a read index that scans and a write index that marks where the next kept value goes, the same array
holds the answer and the memory cost drops to \( O(1) \).

## Detailed Explanation

### Shape 1: opposite ends

Put `lo` at the start and `hi` at the end, and move them towards each other until they meet.

**Pair sum in a sorted array.** Let `s = a[lo] + a[hi]`.

- If `s` equals the target, stop.
- If `s` is too small, `a[hi]` is the largest value still available, so `a[lo]` is too small for *every* partner.
  Move `lo` right.
- If `s` is too big, `a[lo]` is the smallest value available, so `a[hi]` is too big for every partner. Move `hi`
  left.

Each step rules out one value, so there are at most \( n - 1 \) steps. The loop condition is `lo < hi`, because a
value cannot pair with itself.

**Container with the most water.** The water between lines \( i < j \) is \( (j - i) \cdot \min(h_i, h_j) \). Start
with the widest pair. The shorter line limits it, and every other container using the shorter line is narrower and
no taller, so the shorter line can be dropped. Move the pointer at the shorter line.

**Palindromes.** Compare `s[lo]` and `s[hi]` and move both inwards. To ignore punctuation, move one pointer alone
past characters that do not count.

### Shape 2: same direction (read and write)

A fast pointer `read` visits every element once. A slow pointer `write` marks the end of the part of the array
that is already the answer. When `a[read]` should be kept, copy it to `a[write]` and advance `write`.

- **Remove duplicates from a sorted array:** keep `a[read]` when it differs from the last kept value `a[write - 1]`.
- **Move zeros to the end:** keep the non-zero values in order by swapping them to `write`; the zeros collect at
  the end. This is a *stable* partition: the kept values keep their order.

Afterwards the first `write` slots hold the answer. Nothing was allocated.

### Shape 3: one pointer per sequence

Merging two sorted lists walks one index along each list and always takes the smaller front value. Each step
advances one of the two indices, so merging lists of lengths \( m \) and \( n \) takes \( m + n \) steps. The same
shape checks whether one string is a subsequence of another, or finds the common values of two sorted lists.

### More than two pointers

- **Three sum.** Sort, fix the first value `a[i]`, and run the opposite-ends pair search on the rest with target
  `-a[i]`: \( O(n) \) per first value, \( O(n^2) \) in total instead of \( O(n^3) \).
- **Dutch national flag.** Three pointers `low`, `mid` and `high` sort an array of 0s, 1s and 2s in one pass. When
  `a[mid]` is 2 it is swapped to `high`, and `mid` stays put because the value swapped in has not been checked yet.

### Handling duplicates

When the answer must list distinct results, skip repeated values. In three sum, skip a first value equal to the
previous first value, and after a match move `lo` past every copy of `a[lo]`. Compare with the *previous* element,
`a[i] == a[i - 1]`, not the next one: comparing with the next skips the first copy and loses triplets such as
`[-1, -1, 2]`.

## Intuition

Imagine looking for two people in a queue sorted by height whose heights add up to 3.5 metres. Ask the shortest and
the tallest. If they add up to too little, the shortest person cannot be in any pair: even the tallest is not tall
enough for them. Send them away. If they add up to too much, the tallest cannot be in any pair. Each question sends
one person away, so the queue empties after at most \( n \) questions.

The read and write pointers are like copying a list onto a fresh page, but writing on the same page: the pen
(write) never overtakes your eye (read), so you never overwrite something you have not read yet.

## Mathematical Foundation

Pairs checked by the nested loop, against steps of an opposite-ends scan:

$$ \binom{n}{2} = \frac{n(n-1)}{2} \qquad \mathrm{versus} \qquad \mathrm{steps} \le n - 1 $$

The invariant of the sorted pair-sum scan, with target \( T \): every pair that adds up to \( T \) lies inside the
current range,

$$ a_i + a_j = T,\ i < j \implies lo \le i \ \mathrm{and}\ j \le hi $$

Water held by lines \( i < j \):

$$ W(i, j) = (j - i) \cdot \min(h_i, h_j) $$

## Mathematical Derivation

**The pair-sum scan is correct.** At the start, `lo = 0` and `hi = n - 1`, so the invariant holds. Suppose
\( a_{lo} + a_{hi} < T \). For any \( j \le hi \), \( a_{lo} + a_j \le a_{lo} + a_{hi} < T \), so no pair in range
uses index \( lo \). Moving `lo` right keeps every valid pair inside the range. The case \( a_{lo} + a_{hi} > T \)
is symmetric and moves `hi`. Each step shrinks the range by one, so after at most \( n - 1 \) steps either a pair is
found or the range is empty and, by the invariant, no pair exists.

**Moving the shorter line is safe.** Let \( h_{lo} \le h_{hi} \). Any container \( (lo, j) \) with
\( lo < j < hi \) has

$$ W(lo, j) = (j - lo) \cdot \min(h_{lo}, h_j) \le (hi - lo) \cdot h_{lo} = W(lo, hi) $$

because it is narrower and its height is at most \( h_{lo} \). So no unseen container using \( lo \) beats the one
just measured, and \( lo \) can be dropped.

**Three sum is quadratic.** Sorting costs \( O(n \log n) \). For each of the \( n \) first values the pair scan
takes at most \( n \) steps, so the total is at most \( n^2 \) steps plus the sort: \( O(n^2) \). The brute force
checks \( \binom{n}{3} \approx n^3/6 \) triplets.

## Diagrams

Pair sum with target 10 on a sorted array:

```text
index:   0   1   2   3   4
value:   1   3   4   6   9
        lo              hi     1 + 9 = 10  found (0, 4)

target 13:
        lo              hi     1 + 9 = 10 < 13  -> lo moves right
            lo          hi     3 + 9 = 12 < 13  -> lo moves right
                lo      hi     4 + 9 = 13       found (2, 4)
```

Read and write pointers removing duplicates from `[1, 1, 2, 3, 3]`:

```text
read=1: 1 equals the last kept 1, skip       [1 | 1 2 3 3]   write=1
read=2: 2 is new, copy to slot 1             [1 2 | 2 3 3]   write=2
read=3: 3 is new, copy to slot 2             [1 2 3 | 3 3]   write=3
read=4: 3 equals the last kept 3, skip       [1 2 3 | 3 3]   write=3
answer: the first 3 slots
```

Why the shorter line moves, for heights 1 and 7 at the ends:

```text
|                 |         width 8, height min(1, 7) = 1, water 8
|                 |
|  any container that keeps the line of height 1 is narrower and still
|  only 1 tall, so it holds less: drop that line
```

## Python Implementation

The program counts the checks of the nested loop and of the two-pointer scan for a pair sum on 1000 sorted values,
then runs the read-and-write techniques (deduplication and moving zeros), the palindrome scan with skipping, the
container problem against brute force, three sum against `itertools.combinations`, a two-list merge and the
three-pointer Dutch national flag. Every number is computed by the code.

```python
from itertools import combinations

# 1. Pair with a target sum in a sorted list: both ends against every pair.
def pair_brute(a, target):
    checks = 0
    for i in range(len(a)):
        for j in range(i + 1, len(a)):
            checks += 1
            if a[i] + a[j] == target:
                return (i, j), checks
    return None, checks

def pair_two_pointers(a, target):
    lo, hi, checks = 0, len(a) - 1, 0
    while lo < hi:
        checks += 1
        s = a[lo] + a[hi]
        if s == target:
            return (lo, hi), checks
        if s < target:
            lo += 1          # a[hi] is the largest value left, so a[lo] is in no pair
        else:
            hi -= 1          # a[lo] is the smallest value left, so a[hi] is in no pair
    return None, checks

a = list(range(0, 3000, 3))                      # 1000 sorted values: 0, 3, 6, ..., 2997
for target in (2997, 5991, 4):
    (p1, c1), (p2, c2) = pair_brute(a, target), pair_two_pointers(a, target)
    print(f"target {target}: brute force {p1} after {c1} checks | two pointers {p2} after {c2} checks")

# 2. Same direction: remove duplicates from a sorted list in place with a write index.
def dedup(a):
    if not a:
        return 0
    write = 1
    for read in range(1, len(a)):
        if a[read] != a[write - 1]:
            a[write] = a[read]
            write += 1
    return write

nums = [1, 1, 2, 3, 3, 3, 4, 5, 5]
k = dedup(nums)
print("dedup [1, 1, 2, 3, 3, 3, 4, 5, 5]: k =", k, "| first k:", nums[:k])

# 3. Move zeros to the end, keeping the order of the other values (a stable partition).
def move_zeros(a):
    write = 0
    for read in range(len(a)):
        if a[read] != 0:
            a[write], a[read] = a[read], a[write]
            write += 1
    return a

print("move zeros:", move_zeros([0, 1, 0, 3, 12, 0, 5]))

# 4. Opposite ends with skipping: is a phrase a palindrome, ignoring case and anything not a letter or digit?
def is_palindrome(s):
    lo, hi = 0, len(s) - 1
    while lo < hi:
        if not s[lo].isalnum():
            lo += 1
        elif not s[hi].isalnum():
            hi -= 1
        elif s[lo].lower() != s[hi].lower():
            return False
        else:
            lo, hi = lo + 1, hi - 1
    return True

for phrase in ("A man, a plan, a canal: Panama", "race a car", "", ".,"):
    print(f"palindrome {phrase!r}: {is_palindrome(phrase)}")

# 5. Container with the most water: move the shorter side, because the taller side cannot help it.
def max_area_brute(h):
    return max((j - i) * min(h[i], h[j]) for i in range(len(h)) for j in range(i + 1, len(h)))

def max_area(h):
    lo, hi, best, steps = 0, len(h) - 1, 0, 0
    while lo < hi:
        steps += 1
        best = max(best, (hi - lo) * min(h[lo], h[hi]))
        if h[lo] < h[hi]:
            lo += 1
        else:
            hi -= 1
    return best, steps

h = [1, 8, 6, 2, 5, 4, 8, 3, 7]
best, steps = max_area(h)
print("container", h, "-> best area", best, "| brute force:", max_area_brute(h), "| two-pointer steps:", steps,
      "| pairs:", len(h) * (len(h) - 1) // 2)

# 6. Three values summing to zero: sort, fix the first, then two pointers on the rest. O(n^2) instead of O(n^3).
def three_sum(nums):
    a = sorted(nums)
    out = []
    for i in range(len(a) - 2):
        if i > 0 and a[i] == a[i - 1]:
            continue                              # the same first value would repeat every triplet
        lo, hi = i + 1, len(a) - 1
        while lo < hi:
            s = a[i] + a[lo] + a[hi]
            if s < 0:
                lo += 1
            elif s > 0:
                hi -= 1
            else:
                out.append([a[i], a[lo], a[hi]])
                lo += 1
                while lo < hi and a[lo] == a[lo - 1]:
                    lo += 1                       # skip copies of the middle value
                hi -= 1
    return out

data = [-1, 0, 1, 2, -1, -4, 2, -2]
brute = sorted({tuple(sorted(c)) for c in combinations(data, 3) if sum(c) == 0})
print("three_sum", data, "->", three_sum(data), "| brute force agrees:", [list(t) for t in brute] == three_sum(data))

# 7. Two pointers on two lists: merge two sorted lists in one pass.
def merge(x, y):
    i = j = 0
    out = []
    while i < len(x) and j < len(y):
        if x[i] <= y[j]:
            out.append(x[i]); i += 1
        else:
            out.append(y[j]); j += 1
    return out + x[i:] + y[j:]

print("merge [1, 4, 9] and [2, 3, 10, 11]:", merge([1, 4, 9], [2, 3, 10, 11]))

# 8. Three pointers: sort values 0, 1 and 2 in one pass (the Dutch national flag problem).
def sort_colours(a):
    low, mid, high = 0, 0, len(a) - 1
    while mid <= high:
        if a[mid] == 0:
            a[low], a[mid] = a[mid], a[low]
            low += 1; mid += 1
        elif a[mid] == 1:
            mid += 1
        else:
            a[mid], a[high] = a[high], a[mid]
            high -= 1                              # do not advance mid: the swapped-in value is unchecked
    return a

print("sort colours [2, 0, 2, 1, 1, 0, 1, 2, 0]:", sort_colours([2, 0, 2, 1, 1, 0, 1, 2, 0]))
```

Output of this program:

```text
target 2997: brute force (0, 999) after 999 checks | two pointers (0, 999) after 1 checks
target 5991: brute force (998, 999) after 499500 checks | two pointers (998, 999) after 999 checks
target 4: brute force None after 499500 checks | two pointers None after 999 checks
dedup [1, 1, 2, 3, 3, 3, 4, 5, 5]: k = 5 | first k: [1, 2, 3, 4, 5]
move zeros: [1, 3, 12, 5, 0, 0, 0]
palindrome 'A man, a plan, a canal: Panama': True
palindrome 'race a car': False
palindrome '': True
palindrome '.,': True
container [1, 8, 6, 2, 5, 4, 8, 3, 7] -> best area 49 | brute force: 49 | two-pointer steps: 8 | pairs: 36
three_sum [-1, 0, 1, 2, -1, -4, 2, -2] -> [[-4, 2, 2], [-2, 0, 2], [-1, -1, 2], [-1, 0, 1]] | brute force agrees: True
merge [1, 4, 9] and [2, 3, 10, 11]: [1, 2, 3, 4, 9, 10, 11]
sort colours [2, 0, 2, 1, 1, 0, 1, 2, 0]: [0, 0, 0, 1, 1, 1, 2, 2, 2]
```

## Step-by-Step Code Explanation

1. **Pair sum, counted.** The list is 0, 3, 6, ..., 2997. For target 2997 both methods find (0, 999), but the
   nested loop needs 999 checks and the two pointers 1. For 5991, the sum of the two largest values, the nested loop
   checks all 499500 pairs and the two pointers 999 times. For 4, which no pair makes, the gap is the same: 499500
   against 999.
2. **Deduplication.** `write` starts at 1 because the first value is always kept. Each `read` either copies a new
   value to `a[write]` or skips a repeat. The first 5 slots end up as `[1, 2, 3, 4, 5]`.
3. **Moving zeros.** Swapping each non-zero value to `write` keeps the non-zeros in their original order and
   pushes the zeros to the end: `[1, 3, 12, 5, 0, 0, 0]`.
4. **Palindrome with skipping.** Each step either skips a character that does not count or compares two that do.
   Both pointers only move inwards, so the scan is \( O(n) \) and uses no cleaned copy of the string. The empty
   string and a string of punctuation are palindromes because nothing is compared.
5. **Container.** The two-pointer scan finds 49 in 8 steps; the brute force checks all 36 pairs and agrees.
6. **Three sum.** After sorting, each first value runs a pair scan. The skips give each triplet once, and the result
   matches a brute force over every combination with duplicates removed by a set.
7. **Merge.** One index per list, always taking the smaller front value, then the leftovers of whichever list is
   not empty.
8. **Dutch national flag.** Everything before `low` is 0, everything from `low` to `mid - 1` is 1, everything after
   `high` is 2, and `mid` to `high` is unchecked. Each step shrinks the unchecked part by one.

## Practical Examples

1. **Two-sum on sorted data.** Sorted input, such as prices in a catalogue, makes the pair search \( O(n) \) with no
   extra memory. On unsorted input, a hash map gives \( O(n) \) time with \( O(n) \) memory, or sorting first gives
   \( O(n \log n) \).
2. **Cleaning a list in place.** Removing invalid readings from a large list with a write index avoids building a
   second list of the same size.
3. **Comparing two sorted exports.** Walking one index along each of two sorted ID lists finds the IDs in both, in
   one, or in the other, in \( O(m + n) \).
4. **Validating input.** Checking whether a code reads the same backwards, ignoring separators, is the palindrome
   scan with skipping.

## Real-World Applications

- **Merge step of merge sort and external sorting.** Large files that do not fit in memory are sorted in chunks and
  merged with one pointer per chunk.
- **Database joins.** A sort-merge join walks two sorted tables with one pointer each to match keys.
- **Diff tools and version control.** Comparing two sorted lists of file names or lines uses the same two-index walk.
- **Partitioning in quicksort.** Hoare's partition moves two pointers towards each other, swapping values that are on
  the wrong side of the pivot.
- **Text processing.** Trimming, palindrome checks and in-place filtering of buffers are two-pointer scans.

## Common Mistakes

1. **Using two pointers on unsorted data for a pair sum.** The "too small means move `lo`" argument needs sorted
   order. Sort first, or use a hash map.
2. **Letting the pointers meet with `lo <= hi`.** Then a value can pair with itself: `[5]` with target 10 returns
   `(0, 0)`.
3. **Moving both pointers on a miss.** That can skip the answer: in `[2, 7, 11, 15]` with target 9, moving both after
   `2 + 15` jumps past the pair (0, 1).
4. **Moving the taller line in the container problem.** The width shrinks and the height is still limited by the
   shorter line, so the result can only get worse.
5. **Skipping duplicates by comparing with the next value.** `a[i] == a[i + 1]` skips the first copy and loses
   triplets that use two equal values. Compare with the previous value.
6. **Advancing `mid` after swapping with `high`** in the Dutch national flag. The value that arrives from `high` has
   not been checked yet.

## Limitations

- **Needs structure.** Opposite-ends pointers need sorted data or a monotone rule (such as the shorter line). Without
  it, there is no safe move.
- **Sorting has a cost.** If the input is unsorted and you need the original positions, sorting costs
  \( O(n \log n) \) and you must carry the indices along.
- **Counting all pairs is different.** Finding *one* pair is \( O(n) \), but listing every pair can produce
  \( O(n^2) \) results, and counting pairs with duplicates needs extra care.
- **Not every pair problem has a safe move.** For "two values whose product is closest to a target" with negative
  numbers, or for pairs under arbitrary conditions, there may be no argument that rules out a whole row of pairs.

## Comparison with Related Concepts

| Approach | Pair sum time | Extra memory | Needs |
|---|---|---|---|
| Nested loops | \( O(n^2) \) | \( O(1) \) | nothing |
| Two pointers | \( O(n) \) | \( O(1) \) | sorted input |
| Sort, then two pointers | \( O(n \log n) \) | \( O(n) \) or in place | a copy if positions matter |
| Hash map of complements | \( O(n) \) average | \( O(n) \) | hashable values |
| Binary search per value | \( O(n \log n) \) | \( O(1) \) | sorted input |

The **sliding window** is a close relative: both pointers move in the same direction, and the elements between them
form a window whose sum or contents you keep up to date. It is the next lesson.

## Interview Questions

1. **Find two numbers in a sorted array that add up to a target, in \( O(1) \) memory.** Pointers at both ends; move
   `lo` when the sum is too small and `hi` when it is too big. \( O(n) \) time.
2. **Why is moving the shorter line correct in the container problem?** Every other container using the shorter
   line is narrower and no taller, so it holds less water than the one just measured.
3. **Remove duplicates from a sorted array in place and return the new length.** A write index keeps the end of the
   distinct prefix; copy `a[read]` there when it differs from `a[write - 1]`.
4. **Find all distinct triplets that sum to zero.** Sort, fix the first value, run a pair scan on the rest, and skip
   repeated values. \( O(n^2) \).
5. **Sort an array of 0s, 1s and 2s in one pass.** Three pointers: `low`, `mid` and `high`, swapping 0s to `low` and
   2s to `high`, without advancing `mid` after a swap with `high`.

## Mini Assignment

1. Write `count_pairs_below(a, t)` that counts pairs \( i < j \) of a sorted list with \( a_i + a_j < t \) in
   \( O(n) \): when `a[lo] + a[hi] < t`, every partner from `lo + 1` to `hi` works. Check it against a nested loop.
2. Write `is_subsequence(s, t)` with one pointer on each string, and test it on `("ace", "abcde")` and
   `("aec", "abcde")`.
3. Change `dedup` so that each value may appear at most twice. Hint: compare `a[read]` with `a[write - 2]`.
4. Write `closest_three_sum(nums, target)` that returns the sum of three values closest to the target, using the
   three-sum structure, and check it against brute force on random small lists.

## Summary

- Two pointers replace a nested loop when each move can rule out a whole set of candidates.
- Opposite ends: on sorted data, a sum that is too small rules out the smaller value; one that is too big rules out
  the larger. \( O(n) \) instead of \( O(n^2) \).
- Same direction: a read index scans and a write index builds the answer in place, \( O(1) \) memory.
- One pointer per sequence merges or compares sorted lists in \( O(m + n) \).
- Three sum is sort plus a pair scan per first value: \( O(n^2) \). Skip duplicates by comparing with the previous
  value.
- Stop with `lo < hi`, move only one pointer per miss, and prove each move safe before you trust it.

## Further Reading

- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 3rd
  edition, Section 2.3 (the merge procedure) and Section 7.1 (partitioning).
- Edsger W. Dijkstra, *A Discipline of Programming*, Chapter 14 (the problem of the Dutch national flag).
