---
title: heapq and bisect
level: beginner
minutes: 45
runtime: 0
prerequisites: foundations.python_for_dsa.builtin_costs, foundations.python_for_dsa.collections_module
visualizations: binary_search, binary_heap
exercises: dsa.heap.kth_largest, dsa.heap.min_rooms, dsa.bisect.count_in_range
---

## Learning Objectives

By the end of this lesson you will be able to:

- Use `heapq` to keep a **priority queue** in a plain list: push in \( O(\log n) \), read the smallest in \( O(1) \),
  pop it in \( O(\log n) \), and build a heap from a list in \( O(n) \).
- Make a max-heap with negated keys, and break ties safely with `(priority, counter, item)` tuples.
- Choose between sorting, `heapq.nsmallest` and a size-\( k \) heap for "the \( k \) best" questions.
- Use `bisect` for binary search on a sorted list: find insertion points, count values in a range, and map scores to
  grades.
- Explain why `bisect.insort` is \( O(n) \) even though its search is \( O(\log n) \).

## Prerequisites

- [Time Cost of Python Built-ins](topic:foundations.python_for_dsa.builtin_costs): list costs and why inserting into
  the middle of a list is \( O(n) \).
- [deque, Counter and defaultdict](topic:foundations.python_for_dsa.collections_module): queues that serve the oldest
  item, which heaps generalise to "serve the smallest".
- Logarithms: \( \log_2 n \) is the number of times you can halve \( n \) before reaching 1.

## Introduction

Two questions come up again and again in algorithms:

- **"What is the smallest item right now?"**, asked many times while items keep arriving and leaving. Task
  schedulers, Dijkstra's shortest paths and merging sorted files all ask it. A **heap** answers it in \( O(1) \) and
  updates in \( O(\log n) \).
- **"Where would this value go in a sorted list?"** A **binary search** answers it in \( O(\log n) \).

Python ships both in the standard library: `heapq` turns a list into a binary heap, and `bisect` searches a sorted
list. In this lesson's program, finding the 10 smallest of 100,000 values with `heapq.nsmallest` takes **100,318**
comparisons, and `sorted` takes more than ten times as many. Searching a sorted list of a million items with `bisect`
never needs more than **20** comparisons.

## Why This Concept Exists

A sorted list answers "what is the smallest?" in \( O(1) \), but keeping it sorted while items arrive costs \( O(n) \) per
insertion, because later items shift. An unsorted list inserts in \( O(1) \) but needs an \( O(n) \) scan to find the
smallest. A heap sits between them: it keeps just enough order that the smallest item is always at the front, and
restoring that order after a change touches only one path of length \( \log_2 n \).

Binary search exists because sorted data has structure that a linear scan ignores. One comparison with the middle item
rules out half of the remaining list, so \( n \) items need about \( \log_2 n \) comparisons. Writing binary search by hand
is famously error-prone (off-by-one errors in the bounds), so `bisect` gives you a tested version.

## Detailed Explanation

### The heap property

`heapq` stores a binary tree in a list without pointers. The children of the item at index \( k \) are at \( 2k + 1 \) and
\( 2k + 2 \), and its parent is at \( \lfloor (k - 1)/2 \rfloor \). A list is a **min-heap** when every parent is at most its
children:

$$a[k] \le a[2k+1] \quad \mathrm{and} \quad a[k] \le a[2k+2]$$

So `a[0]` is the smallest item. The rest is only partly ordered: our program pushes 5, 3, 8, 1, 9, 2 and gets the
list `[1, 3, 2, 5, 9, 8]`, which is a valid heap but not sorted. Popping six times returns `1, 2, 3, 5, 8, 9`.

### The operations and their costs

| Function | What it does | Cost |
|---|---|---|
| `heapq.heappush(h, x)` | Add `x`, then move it up while it is smaller than its parent | \( O(\log n) \) |
| `heapq.heappop(h)` | Remove and return the smallest; move the last item to the root and sift it down | \( O(\log n) \) |
| `h[0]` | Read the smallest without removing it | \( O(1) \) |
| `heapq.heapify(a)` | Rearrange a list into a heap in place | \( O(n) \) |
| `heapq.heapreplace(h, x)` | Pop the smallest, then push `x` (one sift) | \( O(\log n) \) |
| `heapq.heappushpop(h, x)` | Push `x`, then pop the smallest (returns `x` at once if it is smallest) | \( O(\log n) \) |
| `heapq.nsmallest(k, it)`, `nlargest(k, it)` | The \( k \) smallest or largest items | \( O(n \log k) \) |
| `heapq.merge(*sorted_its)` | Lazily merge sorted inputs | \( O(N \log m) \) for \( N \) items from \( m \) inputs |

The program counts comparisons with a wrapper class to check these bounds:

- `heapify` on 1023 items makes 1737 comparisons and on 16,383 items 27,885, both under \( 2n \). Building a heap by
  pushing items one at a time is slower in the worst case.
- Pushing values in **falling** order makes every new item climb to the root: 8194 comparisons for 1023 pushes. In
  random order the same pushes take only 2138, about 2 per push, because most new items stop near the bottom.
- Popping all 1023 items takes 8900 comparisons, about \( \log_2 n \) per pop.

### Patterns you will use

**Max-heap by negation.** `heapq` only makes min-heaps. Push `-x` and negate what you pop to get the largest first.
The program pulls 9, 8, 5 from `[5, 3, 8, 1, 9, 2]` this way.

**Tuples as priorities.** Python compares tuples item by item, so `(priority, item)` orders by priority. If two
priorities are equal it compares the items, which fails when they are not comparable (dicts, custom objects) and
breaks arrival order. Insert a counter: `(priority, order, item)`. The program's tasks come out as `fix bug`,
`deploy`, `write tests`, `review`: priority 1 first, and arrival order within a priority.

**Top \( k \) with a bounded heap.** To keep the \( k \) **largest** items of a stream, keep a **min**-heap of size \( k \).
Its root is the smallest of the best \( k \), which is exactly the \( k \)-th largest. A new item that beats the root
replaces it with `heapreplace`. This uses \( O(k) \) memory however long the stream is, and the first coding challenge
builds it.

**`nsmallest` and `nlargest`.** For small \( k \) they keep a heap of \( k \) items while scanning, so most items cost one
comparison with the heap's root. The program measures 100,318 comparisons for \( k = 10 \) among 100,000 values. For
\( k = 1 \) use `min` or `max`; when \( k \) is close to \( n \), `sorted(...)[:k]` is faster.

**Merging sorted streams.** `heapq.merge` keeps one item from each input in a heap and always yields the smallest. It
reads its inputs lazily, so it can merge files too large for memory.

### bisect: binary search on a sorted list

`bisect` assumes the list is already sorted in ascending order. It never checks; on an unsorted list it returns
meaningless answers.

- `bisect_left(a, x)` returns the first index where `x` could be inserted to keep `a` sorted, which is **before** any
  items equal to `x`. It equals the number of items less than `x`.
- `bisect_right(a, x)` (also called `bisect`) returns the index **after** any items equal to `x`. It equals the
  number of items at most `x`.

For `scores = [10, 20, 20, 20, 30, 40]` the program prints 1 and 4 for 20, so 20 appears \( 4 - 1 = 3 \) times. It
prints 4 for 25 (between 20 and 30), 0 for 5 and 6 for 99. Both functions are \( O(\log n) \): at most
\( \lceil \log_2(n + 1) \rceil \) comparisons, which the program confirms as 10 for 1000 items and 20 for 1,000,000.

Common uses:

- **Membership in a sorted list:** `i = bisect_left(a, x)`, then check `i < len(a) and a[i] == x`.
- **Counting values in \( [lo, hi] \):** `bisect_right(a, hi) - bisect_left(a, lo)`. The third coding challenge asks
  for this.
- **Mapping a number to a band:** `"FDCBA"[bisect_right([60, 70, 80, 90], score)]` turns 77 into C and 90 into A.
- **Searching by a field:** since Python 3.10, `key=` searches a list sorted by some attribute, such as people sorted
  by age.

`bisect.insort(a, x)` finds the position in \( O(\log n) \) and then calls `list.insert`, which shifts the later items:
\( O(n) \) per insertion overall. If you insert many items and read the minimum, a heap is better; if you need sorted
order with fast insertion, look at balanced trees or the `sortedcontainers` package.

## Intuition

- A **heap** is a company's chain of command where every manager is at least as senior as the people reporting to
  them. The most senior person is at the top, but two people in different departments are in no particular order.
  When the top person leaves, the most senior of their direct reports moves up, and the gap travels down one line of
  the chart: \( \log_2 n \) levels, not the whole company.
- **Binary search** is finding a name in a printed phone book. You open the middle, see whether the name comes before
  or after, and throw away half the book each time. A million entries need only about 20 looks.
- **`insort`** is adding a book to a full shelf in alphabetical order: finding the gap is quick, but you still have to
  slide every book after it along.

## Mathematical Foundation

A binary heap with \( n \) items is a **complete binary tree**: every level is full except possibly the last, which fills
from the left. Its height is \( \lfloor \log_2 n \rfloor \), so a path from the root to a leaf has at most
\( \lfloor \log_2 n \rfloor \) edges. `heappush` and `heappop` each move one item along one such path, comparing at most a
constant number of items per level:

$$T_{\mathrm{push}}(n), \; T_{\mathrm{pop}}(n) = O(\log n)$$

Binary search halves the candidate range \( [lo, hi) \) with every comparison. Starting from \( n + 1 \) possible insertion
points, after \( c \) comparisons at most \( \lceil (n+1)/2^c \rceil \) remain, so finding one point needs

$$c = \lceil \log_2 (n + 1) \rceil$$

comparisons in the worst case: 10 for \( n = 1000 \) and 20 for \( n = 10^6 \).

## Mathematical Derivation

**Pushing in falling order.** When each new item is smaller than everything in the heap, it climbs from its leaf to the
root. The \( i \)-th push (counting from 1) puts the item at depth \( \lfloor \log_2 i \rfloor \) and makes one comparison per
level. For \( n = 2^m - 1 \), the \( 2^d \) items at depth \( d \) each need \( d \) comparisons:

$$\sum_{d=0}^{m-1} d \cdot 2^d = (m - 2)\, 2^m + 2$$

For \( m = 10 \) (\( n = 1023 \)): \( 8 \cdot 1024 + 2 = 8194 \). For \( m = 14 \) (\( n = 16{,}383 \)): \( 12 \cdot 16{,}384 + 2 = 196{,}610 \).
Both match the program. That is \( \Theta(n \log n) \).

**Heapify is linear.** `heapify` sifts down every non-leaf, starting from the bottom. An item at height \( h \) (distance
to the leaves) moves down at most \( h \) levels. In a perfect tree with \( n = 2^m - 1 \) items there are \( 2^{m-1-h} \) items
at height \( h \), so the total height is

$$\sum_{h=0}^{m-1} h \cdot 2^{m-1-h} = 2^m - m - 1 = n - m$$

which is 1013 for \( n = 1023 \). CPython's sift goes all the way down with one comparison per level and then climbs
back up to the right place, which adds fewer comparisons than that again. The total stays under \( 2n \): 1737 and
27,885 in the program, against \( 2n = 2046 \) and 32,766. Pushing the items one by one costs \( \Theta(n \log n) \) in the
worst case, as the falling-order count shows.

**`nsmallest`.** With \( k \) much smaller than \( n \), it heapifies the first \( k \) items, then compares each of the other
\( n - k \) items once with the root. Only items that beat the root cost another \( O(\log k) \). For \( n = 100{,}000 \) and
\( k = 10 \) that is 99,990 comparisons plus a few hundred for the replacements: 100,318 measured.

## Diagrams

The list `[1, 3, 2, 5, 9, 8]` as a tree. Index \( k \) has children \( 2k + 1 \) and \( 2k + 2 \):

```text
              1          index 0
           /     \
          3       2      indices 1, 2
         / \     /
        5   9   8        indices 3, 4, 5
```

`heappush(h, 0)`: the new item starts at the end (index 6) and swaps upward while it is smaller than its parent:

```text
append 0 at index 6 (parent index 2 holds 2):  [1, 3, 2, 5, 9, 8, 0]
0 < 2, swap with index 2:                      [1, 3, 0, 5, 9, 8, 2]
0 < 1, swap with index 0:                      [0, 3, 1, 5, 9, 8, 2]   2 comparisons = depth of index 6
```

Binary search for 25 in `[10, 20, 20, 20, 30, 40]` with `bisect_left`:

```text
lo=0 hi=6   mid=3  a[3]=20 < 25  -> lo=4
lo=4 hi=6   mid=5  a[5]=40 >= 25 -> hi=5
lo=4 hi=5   mid=4  a[4]=30 >= 25 -> hi=4
lo=hi=4     insertion point 4: between 20 and 30
```

## Python Implementation

The program builds heaps, counts comparisons with a wrapper class to check the costs above, and uses `bisect` on
sorted lists. The test data comes from a fixed pseudo-random shuffle, so every run prints the same numbers.

```python
import bisect
import heapq
import math

class Item:
    """An integer wrapper that counts how often Python compares it with <."""
    lt = 0
    def __init__(self, v):
        self.v = v
    def __lt__(self, other):
        Item.lt += 1
        return self.v < other.v
    def __repr__(self):
        return str(self.v)

def shuffled(n, seed):
    """0..n-1 in a fixed pseudo-random order (Fisher-Yates driven by a simple generator)."""
    out, s = list(range(n)), seed
    for i in range(n - 1, 0, -1):
        s = (s * 1103515245 + 12345) % 2**31
        j = s % (i + 1)
        out[i], out[j] = out[j], out[i]
    return out

def comparisons(action):
    Item.lt = 0
    action()
    return Item.lt

# 1. A heap is a list with heap[k] <= heap[2k+1] and heap[k] <= heap[2k+2].
h = []
for x in [5, 3, 8, 1, 9, 2]:
    heapq.heappush(h, x)
print("heap list after pushes:", h, "| smallest:", h[0])
print("pops in order:", [heapq.heappop(h) for _ in range(6)])

def is_heap(a):
    return all(a[(k - 1) // 2] <= a[k] for k in range(1, len(a)))

data = [9, 4, 7, 1, 8, 2, 6, 3, 5]
heapq.heapify(data)
print("heapify:", data, "| heap property holds:", is_heap(data))

# 2. Count comparisons: push and pop are O(log n), heapify is O(n).
for n in (1023, 16383):
    values = shuffled(n, seed=n)
    items = [Item(v) for v in values]
    c_heapify = comparisons(lambda: heapq.heapify(items))
    pushed = []
    c_push = comparisons(lambda: [heapq.heappush(pushed, Item(v)) for v in values])
    c_pop = comparisons(lambda: [heapq.heappop(items) for _ in range(n)])
    lg = math.log2(n + 1)
    print(f"n = {n}: heapify {c_heapify} (< 2n = {2 * n}: {c_heapify < 2 * n}),"
          f" n pops {c_pop} (<= 2 n log2(n+1): {c_pop <= 2 * n * lg})")
    falling = []
    c_falling = comparisons(lambda: [heapq.heappush(falling, Item(v)) for v in range(n, 0, -1)])
    print(f"         n pushes in random order {c_push}, in falling order {c_falling} (n log2(n+1) = {round(n * lg)})")

# 3. Max-heap by negation, and ties broken with a counter.
nums = [5, 3, 8, 1, 9, 2]
max_heap = [-x for x in nums]
heapq.heapify(max_heap)
print("largest three via negation:", [-heapq.heappop(max_heap) for _ in range(3)])

tasks = []
order = 0
for priority, name in [(2, "write tests"), (1, "fix bug"), (2, "review"), (1, "deploy")]:
    heapq.heappush(tasks, (priority, order, name))   # order breaks ties and keeps arrival order
    order += 1
print("tasks by priority:", [heapq.heappop(tasks)[2] for _ in range(4)])

# 4. k smallest: sort everything, or keep a heap of size k.
values = shuffled(100_000, seed=7)
k = 10
items = [Item(v) for v in values]
c_sort = comparisons(lambda: sorted(items)[:k])
c_nsmall = comparisons(lambda: heapq.nsmallest(k, items))
assert [i.v for i in heapq.nsmallest(k, items)] == sorted(values)[:k] == list(range(10))
print(f"10 smallest of 100000: nsmallest {c_nsmall} comparisons; sorted() over 10 times as many: {c_sort > 10 * c_nsmall}")

# Merge sorted lists lazily.
print("merge:", list(heapq.merge([1, 4, 9], [2, 3, 10], [5, 6])))

# 5. bisect: binary search on a sorted list.
scores = [10, 20, 20, 20, 30, 40]
print("bisect_left(20):", bisect.bisect_left(scores, 20), "| bisect_right(20):", bisect.bisect_right(scores, 20),
      "| count of 20:", bisect.bisect_right(scores, 20) - bisect.bisect_left(scores, 20))
print("bisect_left(25):", bisect.bisect_left(scores, 25), "| bisect_left(5):", bisect.bisect_left(scores, 5),
      "| bisect_left(99):", bisect.bisect_left(scores, 99))

def contains(sorted_list, x):
    i = bisect.bisect_left(sorted_list, x)
    return i < len(sorted_list) and sorted_list[i] == x

print("contains 30:", contains(scores, 30), "| contains 25:", contains(scores, 25))

for n in (1000, 1_000_000):
    sorted_items = [Item(v) for v in range(0, 2 * n, 2)]
    worst = 0
    for target in (-1, 0, n - 1, n, 2 * n - 1, 2 * n + 5):
        worst = max(worst, comparisons(lambda: bisect.bisect_left(sorted_items, Item(target))))
    print(f"bisect_left on {n} items: at most {worst} comparisons, ceil(log2(n + 1)) = {math.ceil(math.log2(n + 1))}")

grades = []
for mark in [72, 55, 91, 68, 85]:
    bisect.insort(grades, mark)
print("insort keeps the list sorted:", grades)

def grade(score, breakpoints=(60, 70, 80, 90), letters="FDCBA"):
    return letters[bisect.bisect_right(breakpoints, score)]
print("grades:", [grade(s) for s in [33, 60, 77, 89, 90, 100]])

people = [("Asha", 21), ("Ravi", 25), ("Meera", 30)]           # sorted by age
print("first person aged 24 or more:", people[bisect.bisect_left(people, 24, key=lambda p: p[1])][0])
```

Output of this program:

```text
heap list after pushes: [1, 3, 2, 5, 9, 8] | smallest: 1
pops in order: [1, 2, 3, 5, 8, 9]
heapify: [1, 3, 2, 4, 8, 7, 6, 9, 5] | heap property holds: True
n = 1023: heapify 1737 (< 2n = 2046: True), n pops 8900 (<= 2 n log2(n+1): True)
         n pushes in random order 2138, in falling order 8194 (n log2(n+1) = 10230)
n = 16383: heapify 27885 (< 2n = 32766: True), n pops 208186 (<= 2 n log2(n+1): True)
         n pushes in random order 34684, in falling order 196610 (n log2(n+1) = 229362)
largest three via negation: [9, 8, 5]
tasks by priority: ['fix bug', 'deploy', 'write tests', 'review']
10 smallest of 100000: nsmallest 100318 comparisons; sorted() over 10 times as many: True
merge: [1, 2, 3, 4, 5, 6, 9, 10]
bisect_left(20): 1 | bisect_right(20): 4 | count of 20: 3
bisect_left(25): 4 | bisect_left(5): 0 | bisect_left(99): 6
contains 30: True | contains 25: False
bisect_left on 1000 items: at most 10 comparisons, ceil(log2(n + 1)) = 10
bisect_left on 1000000 items: at most 20 comparisons, ceil(log2(n + 1)) = 20
insort keeps the list sorted: [55, 68, 72, 85, 91]
grades: ['F', 'D', 'C', 'B', 'A', 'A']
first person aged 24 or more: Ravi
```

## Step-by-Step Code Explanation

1. **`Item`** counts calls to `__lt__`, the only comparison `heapq` and `bisect` use. `shuffled` produces a fixed
   permutation of `0..n-1`, so the counts are the same on every run and every Python version.
2. **Pushes and pops.** Pushing 5, 3, 8, 1, 9, 2 leaves the heap list `[1, 3, 2, 5, 9, 8]`; popping returns the items
   in sorted order. `is_heap` checks every child against its parent after `heapify`.
3. **Counting costs.** For two sizes the program counts `heapify` on the shuffled items, \( n \) pushes in shuffled order,
   \( n \) pushes in falling order, and \( n \) pops. Each count is compared with the bound from the derivation.
4. **Negation and tuples.** Negating values turns the min-heap into a max-heap. The task heap stores
   `(priority, order, name)`, so equal priorities come out in arrival order and the names are never compared.
5. **`nsmallest` versus sorting.** Both return the 10 smallest values, which are `0..9` because the data is a
   permutation. The comparison counts show why `nsmallest` is the better tool for small \( k \).
6. **`merge`** yields the items of three sorted lists in sorted order.
7. **`bisect`.** The insertion points for 20, 25, 5 and 99 show the left and right variants. `contains` uses
   `bisect_left` plus one equality check. The worst-case count over several targets matches
   \( \lceil \log_2(n+1) \rceil \).
8. **`insort` and bands.** `insort` keeps `grades` sorted as marks arrive. `grade` uses `bisect_right` on the
   boundaries, so a score exactly on a boundary (90) gets the higher grade. The last line uses `key=` to search a list
   sorted by age.

## Practical Examples

**Example 1: a task scheduler.** Push `(due_time, order, task)` and pop the earliest due task each time. Python's own
`sched` module and many event loops keep their timers in a heap.

**Example 2: k-th largest in a stream.** A min-heap of size \( k \) keeps the \( k \) largest values; its root is the answer
after every new value. The first coding challenge.

**Example 3: meeting rooms.** Sort meetings by start time and keep the end times of running meetings in a min-heap.
If the earliest end is at or before the next start, that room is reused; otherwise a new room opens. The second
coding challenge.

**Example 4: merging \( k \) sorted lists.** `list(heapq.merge(*lists))` is \( O(N \log k) \). Concatenating and sorting is
\( O(N \log N) \), which is often fine in practice because Timsort detects the sorted runs, but `merge` also works on
streams that do not fit in memory.

**Example 5: a leaderboard lookup.** With scores kept sorted, `len(scores) - bisect_right(scores, s)` is the number of
players who beat score `s`, in \( O(\log n) \).

```python-norun
import bisect

def rank(sorted_scores, s):
    return len(sorted_scores) - bisect.bisect_right(sorted_scores, s) + 1   # 1 = best
```

## Real-World Applications

- **Operating systems and event loops** keep timers and ready tasks in priority queues. Python's `asyncio` stores
  scheduled callbacks in a heap.
- **Shortest paths and routing.** Dijkstra's and A* algorithms pop the closest unvisited node from a heap; maps and
  network routers depend on them.
- **External sorting and databases.** Sorting data larger than memory sorts chunks and then merges them with a heap,
  exactly like `heapq.merge`.
- **Monitoring.** "Top 10 slowest requests in the last hour" is a bounded heap over a stream.
- **Lookups in sorted tables.** Tax brackets, shipping-rate bands, version ranges and time-series indexes are binary
  searches over sorted boundaries.

## Common Mistakes

- **Treating the heap list as sorted.** Only `h[0]` is guaranteed to be the smallest. `h[1]` is not the second
  smallest in general; pop twice to get it.
- **Forgetting that `heapq` is a min-heap.** For the largest first, negate numbers or use `nlargest`.
- **Ties on uncomparable items.** `(priority, task_dict)` raises `TypeError` when two priorities are equal. Add a
  counter as the second tuple field.
- **Modifying the list behind `heapq`'s back.** `h.append(x)` or `h.sort(reverse=True)` breaks the heap property; use
  the `heapq` functions or call `heapify` again.
- **Using `bisect` on unsorted data.** It returns an index silently, and the index means nothing.
- **Mixing up left and right.** `bisect_left` stops before equal items, `bisect_right` after them. Counting
  \( [lo, hi] \) needs `bisect_right(hi) - bisect_left(lo)`.
- **Assuming `insort` is \( O(\log n) \).** The search is, but the list insertion is \( O(n) \).

## Limitations

- **No fast search or delete in a heap.** Finding or removing an arbitrary item is \( O(n) \). Programs that need to
  change priorities usually push a new entry and skip stale ones when popped ("lazy deletion").
- **No decrease-key.** `heapq` has no operation to lower an item's priority in place, which textbook Dijkstra uses.
  Lazy deletion gives the same result with at most \( O(m) \) heap entries for \( m \) edges.
- **Not thread-safe by itself.** Use `queue.PriorityQueue` to share a priority queue between threads.
- **`bisect` needs a list.** It works on any sequence with fast indexing; on a deque or a linked list, indexing is
  slow and the \( O(\log n) \) bound is lost.
- **Sorted lists are slow to update.** If the data changes often, a heap (for the minimum only) or a balanced search
  tree is the better structure.

## Comparison with Related Concepts

| Structure | Smallest | Insert | Remove smallest | Search any value | Sorted iteration |
|---|---|---|---|---|---|
| Unsorted list | \( O(n) \) | \( O(1) \) amortised | \( O(n) \) | \( O(n) \) | \( O(n \log n) \) |
| Sorted list + `bisect` | \( O(1) \) | \( O(n) \) | \( O(n) \) from the front | \( O(\log n) \) | \( O(n) \) |
| Heap (`heapq`) | \( O(1) \) | \( O(\log n) \) | \( O(\log n) \) | \( O(n) \) | \( O(n \log n) \) by popping |
| Balanced BST | \( O(\log n) \) | \( O(\log n) \) | \( O(\log n) \) | \( O(\log n) \) | \( O(n) \) |
| `deque` (FIFO queue) | oldest, not smallest | \( O(1) \) | \( O(1) \) for the oldest | \( O(n) \) | not sorted |

Heaps are studied in depth in [Binary Heaps](topic:trees.heaps.binary_heap), and binary search on its own in
[Binary Search](topic:searching_sorting.searching.binary_search).

## Interview Questions

1. **What is the time complexity of building a heap from \( n \) items?** \( O(n) \) with `heapify`, because most items are
   near the bottom and move only a few levels: the total height of all items is \( n - \log_2(n+1) \) in a perfect tree.
   Pushing them one at a time is \( O(n \log n) \) in the worst case.
2. **How do you get a max-heap in Python?** Push negated keys (`-x`) and negate on pop, or push `(-priority, order,
   item)` tuples. For a one-off "largest \( k \)" use `heapq.nlargest`.
3. **How do you find the \( k \)-th largest element of an array?** Keep a min-heap of the \( k \) largest seen so far:
   \( O(n \log k) \) time and \( O(k) \) space. Sorting is \( O(n \log n) \); quickselect is \( O(n) \) on average.
4. **What is the difference between `bisect_left` and `bisect_right`?** For a value present in the list, `bisect_left`
   returns the index of its first copy and `bisect_right` the index just after its last copy. For an absent value
   they are equal.

## Mini Assignment

1. Write `heap_sort(nums)` with `heapify` and `heappop`. Count its comparisons with `Item` on 1023 shuffled values and
   compare with `sorted`.
2. Use `heapq.merge` to merge three sorted lists of 100,000 numbers each, and check the result against `sorted`. Which
   is faster on your machine, and why might Timsort be competitive here?
3. Implement your own `bisect_left(a, x)` with a `while lo < hi` loop. Test it against the library on every insertion
   point of `[1, 3, 3, 3, 5]` and on an empty list.
4. Keep a running median of a stream with two heaps: a max-heap (negated) for the lower half and a min-heap for the
   upper half, rebalanced so their sizes differ by at most one. What is the cost per new number?

## Summary

- `heapq` keeps a binary min-heap in a list: `h[0]` is the smallest, `heappush` and `heappop` are \( O(\log n) \), and
  `heapify` is \( O(n) \).
- Use negation for a max-heap, and `(priority, counter, item)` tuples for safe ties.
- For the \( k \) best items use a size-\( k \) heap or `nsmallest`/`nlargest`: \( O(n \log k) \) time, \( O(k) \) extra space.
- `bisect` binary-searches a sorted list in at most \( \lceil \log_2(n+1) \rceil \) comparisons. `bisect_left` stops before
  equal items, `bisect_right` after them.
- `insort` searches in \( O(\log n) \) but inserts in \( O(n) \).

## Further Reading

- The Python documentation, *heapq: Heap queue algorithm*, including its sections on priority queue implementation
  notes and the theory of heaps.
- The Python documentation, *bisect: Array bisection algorithm*, with its examples for grades and searching sorted
  lists.
- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 4th
  edition, Chapter 6 (heapsort and priority queues).
- Jon Bentley, *Programming Pearls*, 2nd edition, Column 4 (writing correct programs, using binary search as the
  example).
