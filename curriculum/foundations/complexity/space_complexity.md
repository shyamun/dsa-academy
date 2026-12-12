---
title: Space Complexity
level: beginner
minutes: 45
runtime: 0
prerequisites: foundations.complexity.time_complexity
visualizations:
exercises: dsa.space.rotate_in_place, dsa.space.max_depth_iterative, dsa.space.min_path_two_rows
---

## Learning Objectives

By the end of this lesson you will be able to:

- Tell **auxiliary space** (the extra memory an algorithm allocates) from **total space** (that plus the input), and
  say which one a question is asking about.
- Count the memory a function needs from the data structures it builds: a new list of \( n \) items is \( \Theta(n) \),
  a fixed set of variables is \( \Theta(1) \).
- Include the **call stack**: a recursion of depth \( d \) needs \( \Theta(d) \) frames, so a recursion over every
  element costs \( \Theta(n) \) space even if it allocates nothing.
- Spot **hidden copies**: slicing inside recursion can raise the space from \( \Theta(n) \) to \( \Theta(n^2) \).
- Reduce space with in-place updates, generators, rolling rows in dynamic programming and explicit stacks.

## Prerequisites

- [Analysing Running Time](topic:foundations.complexity.time_complexity): the rules for reading costs off loops,
  and the hidden cost of slicing.
- [Big-O, Big-Ω and Big-Θ](topic:foundations.complexity.asymptotic_notation): the same notation measures memory.
- A rough idea of what a recursive function is. [Recursion Basics](topic:foundations.recursion.recursion_basics)
  covers it properly later; here we only need "a function that calls itself".

## Introduction

Time is not the only resource an algorithm spends. Every list you build, every dictionary you fill and every
function call that has not returned yet holds memory. **Space complexity** measures how that memory grows with the
input size, using the same Big-O language as running time.

Two programs can return the same answer with wildly different memory use. In this lesson's program:

- Summing a list recursively with slices keeps **405,450** list cells alive at once for \( n = 900 \). An index-based
  recursion keeps none, and only needs one stack frame per element.
- A longest-common-subsequence table for strings of 210 and 330 characters has **69,841** cells. Keeping only two rows
  needs **662** and gives the same answer, 119.
- An in-order walk of 1023 tree nodes needs a stack of **10** entries when the tree is balanced and **1023** when it
  is a chain.

## Why This Concept Exists

Memory is finite, and running out is a hard failure. A slow program finishes late; a program that exhausts memory
does not finish at all. On a phone, inside a container with a memory cap, or on a judge with a 256 MB limit, space can
be the binding constraint.

Memory also costs time. Allocating and filling a large list takes time proportional to its size, and data that no
longer fits in the processor's caches is much slower to reach. A \( \Theta(1) \)-space streaming loop often beats a
\( \Theta(n) \)-space version with the same time complexity.

Finally, Python has a special limit: CPython caps the **recursion depth** (1000 frames by default), whatever memory is
free. Our program's `depth_only(100000)` stops with a `RecursionError`. Recognising that a recursion has depth
\( n \) tells you, before you run it, that it will fail on large inputs.

Interviewers ask "what is the space complexity?" right after the time question. A common follow-up is "can you do it
in \( O(1) \) extra space?"

## Detailed Explanation

### Auxiliary space and total space

- **Input space** is the memory the input already occupies. A list of \( n \) numbers takes \( \Theta(n) \).
- **Auxiliary space** is everything the algorithm allocates on top of the input: new lists, dictionaries, strings,
  and the call stack.
- **Total space** is input plus auxiliary.

When people say "this algorithm uses \( O(1) \) space" they almost always mean **auxiliary** space, since total space
can never be smaller than the input. In an interview, say which one you mean.

The output is a grey area. A function that returns a new list of \( n \) items must allocate it, so some authors
exclude the output from auxiliary space ("\( O(1) \) extra space besides the answer"). State your convention.

### Rule 1: count what you build

- A fixed number of scalar variables (counters, indices, a running total) is \( \Theta(1) \).
- A new list, set, dict or string whose size grows with \( n \) is \( \Theta(n) \). A list of \( k \) items is
  \( \Theta(k) \).
- An \( n \times m \) table is \( \Theta(nm) \).
- A memo dictionary with one entry per distinct subproblem costs one cell per subproblem. Our `fib_memo(25)` stores
  24 entries.

`reverse_copy` builds a second list of \( n \) items: \( \Theta(n) \) auxiliary. `reverse_in_place` swaps from both ends
with two indices: \( \Theta(1) \) auxiliary. Both return the reversed list; the second one destroys the original order.

### Rule 2: the call stack counts

Each active call keeps a **frame**: its local variables and where to resume. A frame is freed when its call returns,
so what matters is the **maximum depth**, not the total number of calls.

- `sum_linear` calls itself once per element. Our run measures depth 9 for \( n = 8 \) and 901 for \( n = 900 \): one
  frame per element plus the base case. That is \( \Theta(n) \) space, though it allocates no lists.
- `sum_halves` splits the range in half. Its depth is about \( \log_2 n \): 4, 8 and 11 for \( n = 8 \), 100 and 900. It
  makes about \( 2n \) calls in total, but at most 11 are alive at once.
- `fib_plain(25)` makes 242,785 calls, yet its deepest chain is only 25 frames, so it is exponential time and
  \( \Theta(n) \) space.

### Rule 3: what each frame holds matters too

Space at the deepest point is the **sum of what every live frame holds**. `sum_by_slicing` passes `nums[1:]` down,
so frame \( k \) holds a list of \( n - k \) items, and all of them are alive at the bottom:

$$n + (n-1) + \cdots + 1 = \frac{n(n+1)}{2}$$

Our instrumented run confirms it: 55, 5050 and 405,450 live cells for \( n = 10 \), 100 and 900. Passing an index
instead of a slice keeps the recursion at \( \Theta(n) \). This is the space twin of the slicing trap from the
previous lesson.

### Rule 4: reuse memory when the algorithm only looks back a little

Many dynamic programming tables fill row \( i \) from row \( i - 1 \) alone. Then two rows are enough. Our LCS
example drops from \( (n+1)(m+1) \) cells to \( 2(m+1) \): 69,841 to 662 for 210 by 330 characters. The answer is the
same, but you lose the full table, which you would need to **reconstruct** the subsequence itself, not just its length.

### Rule 5: stream instead of storing

`sum([x * x for x in range(n)])` builds a list of \( n \) squares, then sums it. `sum(x * x for x in range(n))` feeds
one square at a time to `sum`, which keeps only a running total. Our program measures both with `tracemalloc` and
confirms that the list version's peak is more than 100 times the generator's at \( n = 200{,}000 \). The exact byte
counts depend on the Python version, so the program only prints the comparison.

### Rule 6: an explicit stack is sized by the structure

An iterative tree walk with a stack holds at most one entry per level of the tree. For 1023 nodes that is 10 in a
perfectly balanced tree and 1023 in a chain. The space is \( \Theta(h) \), where \( h \) is the height: between
\( \log_2 n \) and \( n \). Converting recursion to an explicit stack avoids the recursion limit, but it does not change
the space class.

### In-place algorithms

An algorithm is **in place** if it uses \( O(1) \) auxiliary space (some authors allow \( O(\log n) \) for a recursion
stack). Insertion sort and heap sort are in place. Merge sort needs \( \Theta(n) \) auxiliary space for merging.
Quick sort is usually called in place, but its recursion stack is \( \Theta(\log n) \) on average and \( \Theta(n) \)
in the worst case.

## Intuition

Think of a desk with a stack of paper on it.

- **Auxiliary space** is how much of the desk you cover while you work, not counting the book you are reading from.
- A **recursive call** is a new sheet put on top of the stack. You can only work on the top sheet, and you throw it
  away when that call returns. The height of the pile at its tallest is the stack space.
- **Slicing in recursion** is like photocopying the remaining chapter onto every new sheet. The pile gets heavy
  fast.
- **Rolling rows** in dynamic programming is like keeping only yesterday's page of notes, because today's page needs
  nothing older.

Time counts how many things you do. Space counts how much you must hold **at the same moment**.

## Mathematical Foundation

Let \( S(n) \) be the peak auxiliary memory, measured in cells (one cell holds one value or one reference) or in frames.
It uses the same notation as time: \( S(n) = O(g(n)) \) means at most \( c \cdot g(n) \) cells for large \( n \).

Two facts link space and time:

$$S(n) \le c \cdot T(n)$$

for some constant \( c \), because writing a cell takes at least one step. An algorithm cannot use more space than time. The reverse fails:
`fib_plain` takes exponential time in only linear space.

For a recursion, peak stack space is

$$S_{\mathrm{stack}}(n) = \max_{\mathrm{paths}} \sum_{\mathrm{frames}} \mathrm{cells}(\mathrm{frame})$$

When every frame holds \( O(1) \) cells, this is \( \Theta(\mathrm{depth}) \).

Useful depth facts:

- Reducing \( n \) by 1 per call gives depth \( n + 1 \) (counting the base case).
- Halving the range per call gives depth \( \lceil \log_2 n \rceil + 1 \) for \( n \ge 1 \).
- A balanced binary tree of \( n \) nodes has height \( \lfloor \log_2 n \rfloor \); a chain has height \( n - 1 \).

## Mathematical Derivation

**Depth of `sum_halves`.** The call on a range of length \( L \ge 2 \) calls itself on lengths \( \lfloor L/2 \rfloor \)
and \( \lceil L/2 \rceil \). The deepest path follows the longer half. Write \( D(L) \) for the depth with
\( D(1) = 1 \) and \( D(L) = 1 + D(\lceil L/2 \rceil) \). Each step divides \( L \) by 2 rounding up, and it takes
\( \lceil \log_2 L \rceil \) such steps to reach 1, so

$$D(n) = \lceil \log_2 n \rceil + 1$$

Check: \( n = 100 \) gives \( \lceil 6.64 \rceil + 1 = 8 \), and \( n = 900 \) gives \( \lceil 9.81 \rceil + 1 = 11 \), as
printed.

**Live cells for `sum_by_slicing`.** At recursion depth \( k \) (from 0) the frame holds a slice of length \( n - k \).
The deepest point has depths \( 0 \) to \( n \) alive, the last with an empty list:

$$\sum_{k=0}^{n} (n - k) = \frac{n(n+1)}{2}$$

For \( n = 900 \): \( 900 \cdot 901 / 2 = 405{,}450 \), matching the run. The time is also \( \Theta(n^2) \), because
building those slices copies the same cells.

**LCS cells.** The full table has \( (|a| + 1)(|b| + 1) \) cells: \( 211 \cdot 331 = 69{,}841 \). Two rows of
\( |b| + 1 \) give \( 2 \cdot 331 = 662 \). If you swap the strings so that the rows run over the shorter one, two
rows need \( 2(\min(|a|, |b|) + 1) \) cells.

**Memo entries.** `fib_memo` stores \( F(k) \) for \( k = 2, \ldots, 25 \): 24 entries, and makes \( 2 \cdot 24 + 1 = 49 \)
calls, because each stored value is computed once with two calls. Its time and its space are both \( \Theta(n) \).

## Diagrams

The call stack of `sum_linear([4, 7, 2], 0)` at its deepest moment. Each frame waits for the one above it:

```text
 top   sum_linear(i=3)  -> base case, returns 0
       sum_linear(i=2)  waits: 2 + ?
       sum_linear(i=1)  waits: 7 + ?
 base  sum_linear(i=0)  waits: 4 + ?
       ----------------------------------
       4 frames alive for n = 3: Theta(n)
```

The same stack for `sum_by_slicing([4, 7, 2])`. Each frame also keeps its slice alive:

```text
 top   nums = []          0 cells
       nums = [2]         1 cell
       nums = [7, 2]      2 cells
 base  nums = [4, 7, 2]   3 cells
       --------------------------
       6 cells = 3 * 4 / 2: Theta(n^2)
```

The recursion tree of `sum_halves` on 8 items. Only one root-to-leaf path is alive at once:

```text
                 [0..8)                 depth 1
           /              \
       [0..4)            [4..8)         depth 2
       /    \            /    \
   [0..2) [2..4)     [4..6) [6..8)      depth 3
    / \    / \        / \    / \
   0   1  2   3      4   5  6   7       depth 4 = ceil(log2 8) + 1
```

Rolling rows in a DP table. Row \( i \) reads only row \( i - 1 \), so older rows can be dropped:

```text
 row i-2   . . . . . . .   (no longer needed)
 row i-1   3 3 4 4 4 5 5   <- prev
 row i     3 4 4 4 5 5 6   <- cur, filled left to right from prev and cur
```

## Python Implementation

The program measures space directly. It counts recursion depth with a small `Depth` tracker, counts the list cells
that are alive at the same time, and compares peak memory with `tracemalloc` where only the comparison is stable
across Python versions.

```python
import sys
import tracemalloc

# 1. Extra memory: a reversed copy versus reversing in place.
def reverse_copy(nums):
    out = []                      # grows to len(nums) cells
    for i in range(len(nums) - 1, -1, -1):
        out.append(nums[i])
    return out

def reverse_in_place(nums):
    lo, hi = 0, len(nums) - 1     # two integers, whatever the length
    while lo < hi:
        nums[lo], nums[hi] = nums[hi], nums[lo]
        lo += 1
        hi -= 1
    return nums

data = list(range(10))
copy = reverse_copy(data)
print("reverse_copy:    ", copy, "| original unchanged:", data == list(range(10)))
print("reverse_in_place:", reverse_in_place(data))

# 2. The call stack is memory too: measure the deepest recursion.
class Depth:
    def __init__(self):
        self.now = 0
        self.max = 0
    def enter(self):
        self.now += 1
        self.max = max(self.max, self.now)
    def leave(self):
        self.now -= 1

def sum_linear(nums, i, d):
    """One call per element: depth n."""
    d.enter()
    result = 0 if i == len(nums) else nums[i] + sum_linear(nums, i + 1, d)
    d.leave()
    return result

def sum_halves(nums, lo, hi, d):
    """Split the range in half: depth about log2 n."""
    d.enter()
    if hi - lo == 0:
        result = 0
    elif hi - lo == 1:
        result = nums[lo]
    else:
        mid = (lo + hi) // 2
        result = sum_halves(nums, lo, mid, d) + sum_halves(nums, mid, hi, d)
    d.leave()
    return result

print(f"{'n':>6} {'linear depth':>13} {'halves depth':>13} {'same sum':>9}")
for n in (8, 100, 900):
    nums = list(range(n))
    d1, d2 = Depth(), Depth()
    a = sum_linear(nums, 0, d1)
    b = sum_halves(nums, 0, n, d2)
    print(f"{n:>6} {d1.max:>13} {d2.max:>13} {str(a == b == sum(nums)):>9}")

# 3. Slicing in recursion: every live frame keeps its own copy.
def sum_by_slicing(nums, live, peak):
    live[0] += len(nums)          # this frame's slice is alive until the frame returns
    peak[0] = max(peak[0], live[0])
    result = 0 if not nums else nums[0] + sum_by_slicing(nums[1:], live, peak)
    live[0] -= len(nums)
    return result

for n in (10, 100, 900):
    live, peak = [0], [0]
    total = sum_by_slicing(list(range(n)), live, peak)
    print(f"slicing recursion, n = {n}: peak live list cells = {peak[0]}, n(n+1)/2 = {n * (n + 1) // 2}")

# 4. A recursion that is too deep fails in CPython, whatever memory is free.
def depth_only(k):
    return 0 if k == 0 else 1 + depth_only(k - 1)

try:
    depth_only(100_000)
except RecursionError:
    print("depth_only(100000): RecursionError")
print("depth_only(500):", depth_only(500))

# 5. Building a list versus streaming with a generator (memory measured, only compared).
def peak_bytes(fn):
    tracemalloc.start()
    fn()
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak

n = 200_000
via_list = peak_bytes(lambda: sum([x * x for x in range(n)]))
via_gen = peak_bytes(lambda: sum(x * x for x in range(n)))
assert sum([x * x for x in range(n)]) == sum(x * x for x in range(n))
print("sum of squares below 200000:", sum(x * x for x in range(n)))
print("list version peak is more than 100 times the generator's:", via_list > 100 * via_gen)

# 6. Dynamic programming: full table versus two rows.
def lcs_table(a, b):
    rows = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                rows[i][j] = rows[i - 1][j - 1] + 1
            else:
                rows[i][j] = max(rows[i - 1][j], rows[i][j - 1])
    cells = (len(a) + 1) * (len(b) + 1)
    return rows[-1][-1], cells

def lcs_two_rows(a, b):
    prev = [0] * (len(b) + 1)
    for i in range(1, len(a) + 1):
        cur = [0] * (len(b) + 1)
        for j in range(1, len(b) + 1):
            if a[i - 1] == b[j - 1]:
                cur[j] = prev[j - 1] + 1
            else:
                cur[j] = max(prev[j], cur[j - 1])
        prev = cur
    return prev[-1], 2 * (len(b) + 1)

for a, b in (("ABCBDAB", "BDCABA"), ("dynamic" * 30, "programming" * 30)):
    (x, cells_full), (y, cells_two) = lcs_table(a, b), lcs_two_rows(a, b)
    print(f"LCS lengths {len(a)} x {len(b)}: answer {x} = {y}; table cells {cells_full}, two rows {cells_two}")

# 7. Memoization trades memory for time.
calls = {"plain": 0, "memo": 0}
def fib_plain(k):
    calls["plain"] += 1
    return k if k < 2 else fib_plain(k - 1) + fib_plain(k - 2)

memo = {}
def fib_memo(k):
    calls["memo"] += 1
    if k < 2:
        return k
    if k not in memo:
        memo[k] = fib_memo(k - 1) + fib_memo(k - 2)
    return memo[k]

assert fib_plain(25) == fib_memo(25) == 75025
print(f"fib(25) = 75025: plain calls {calls['plain']}, memo calls {calls['memo']}, memo entries {len(memo)}")

# 8. Iterative in-order traversal: an explicit stack sized by the tree's height.
def build_balanced(lo, hi):
    if lo > hi:
        return None
    mid = (lo + hi) // 2
    return (build_balanced(lo, mid - 1), mid, build_balanced(mid + 1, hi))

def inorder_with_stack(root):
    out, stack, node, biggest = [], [], root, 0
    while stack or node is not None:
        while node is not None:
            stack.append(node)
            biggest = max(biggest, len(stack))
            node = node[0]
        node = stack.pop()
        out.append(node[1])
        node = node[2]
    return out, biggest

def build_left_chain(n):
    node = None
    for v in range(n):
        node = (node, v, None)        # every node has only a left child
    return node

balanced_out, balanced_stack = inorder_with_stack(build_balanced(0, 1022))
chain_out, chain_stack = inorder_with_stack(build_left_chain(1023))
assert balanced_out == chain_out == list(range(1023))
print("in-order of 1023 nodes: largest stack, balanced tree =", balanced_stack, "| left chain =", chain_stack)
```

Output of this program:

```text
reverse_copy:     [9, 8, 7, 6, 5, 4, 3, 2, 1, 0] | original unchanged: True
reverse_in_place: [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]
     n  linear depth  halves depth  same sum
     8             9             4      True
   100           101             8      True
   900           901            11      True
slicing recursion, n = 10: peak live list cells = 55, n(n+1)/2 = 55
slicing recursion, n = 100: peak live list cells = 5050, n(n+1)/2 = 5050
slicing recursion, n = 900: peak live list cells = 405450, n(n+1)/2 = 405450
depth_only(100000): RecursionError
depth_only(500): 500
sum of squares below 200000: 2666646666700000
list version peak is more than 100 times the generator's: True
LCS lengths 7 x 6: answer 4 = 4; table cells 56, two rows 14
LCS lengths 210 x 330: answer 119 = 119; table cells 69841, two rows 662
fib(25) = 75025: plain calls 242785, memo calls 49, memo entries 24
in-order of 1023 nodes: largest stack, balanced tree = 10 | left chain = 1023
```

## Step-by-Step Code Explanation

1. **`reverse_copy` and `reverse_in_place`** produce the same order. The first builds `out`, a second list of
   \( n \) cells. The second keeps only `lo` and `hi`. The printed check shows the copy leaves the original alone, which
   is the price the in-place version pays: it overwrites its input.
2. **`Depth`** keeps the current and the deepest call depth. Every recursive function calls `enter` on the way in
   and `leave` on the way out, so `max` is the peak number of frames.
3. **`sum_linear`** recurses on `i + 1`, so the depth is \( n + 1 \): 101 for \( n = 100 \). `sum_halves` recurses on two
   halves; its depth grows like \( \log_2 n \). Both return `sum(nums)`, as the `same sum` column checks.
4. **`sum_by_slicing`** adds `len(nums)` to `live` on entry and subtracts it on exit, so `live` is the number of list
   cells held by frames that are still running. `peak` records the maximum, which equals \( n(n+1)/2 \).
5. **`depth_only(100_000)`** needs 100,001 frames. CPython refuses long before that and raises `RecursionError`,
   which the `try` block catches. `depth_only(500)` fits under the default limit.
6. **`peak_bytes`** starts `tracemalloc`, runs the function and reads the peak traced memory. The list version must
   hold all 200,000 squares at once; the generator holds one at a time. Printing the raw byte counts would differ
   between Python versions, so the program prints only whether the gap exceeds a factor of 100.
7. **`lcs_table` and `lcs_two_rows`** fill the same recurrence. The second keeps `prev` and `cur` and swaps them
   after each row. Both functions return the length and the number of cells they held.
8. **`fib_plain` and `fib_memo`** count their calls. Memoization spends 24 dictionary entries to cut 242,785 calls to
   49.
9. **`inorder_with_stack`** walks left as far as possible, pushing nodes, then pops, records and turns right.
   `biggest` records the stack's peak size, which follows the tree's height: 10 for the balanced tree, 1023 for the
   chain. Trees are tuples `(left, value, right)` to keep the code short.

## Practical Examples

**Example 1: two-sum with and without extra memory.** Checking every pair uses \( \Theta(1) \) auxiliary space and
\( \Theta(n^2) \) time. A set of the values seen so far uses \( \Theta(n) \) space and \( \Theta(n) \) time. Sorting and
moving two pointers uses \( \Theta(n \log n) \) time, and its space depends on the sort: `list.sort()` in CPython uses
up to about \( n/2 \) extra references in the worst case. Interviewers like this example because each approach trades
differently.

**Example 2: "do it in O(1) extra space".** Rotating a list right by \( k \) seems to need a copy. Reversing the whole
list, then the first \( k \) items, then the rest, does it in place with three calls to an in-place reverse. The
first coding challenge asks you to write it.

```python-norun
def rotate(nums, k):
    k %= len(nums)
    reverse(nums, 0, len(nums) - 1)
    reverse(nums, 0, k - 1)
    reverse(nums, k, len(nums) - 1)
```

**Example 3: reading a huge file.** `lines = f.readlines()` stores every line: \( \Theta(\mathrm{file\ size}) \).
`for line in f:` reads one line at a time: \( \Theta(\mathrm{longest\ line}) \). Summing a column of a 10 GB log works the
second way on a laptop and fails the first way.

**Example 4: a recursion that is fine in theory but fails in Python.** A recursive depth-first search on a path-shaped
graph of 100,000 nodes is \( \Theta(n) \) space, which is small, yet it raises `RecursionError`. The fix is an explicit
stack ([Recursion Limits and Iteration](topic:foundations.recursion.recursion_limits)), which the second coding
challenge practises on a tree.

## Real-World Applications

- **Streaming and big data.** Log processing, database scans and tools such as Unix `sort` on huge files are designed
  around bounded memory: they stream input and keep only a window, a running summary or sorted runs on disk.
- **Embedded and mobile code.** Microcontrollers may have kilobytes of RAM. In-place algorithms and fixed-size buffers
  are the norm there.
- **Dynamic programming in production.** Sequence alignment in bioinformatics compares strings of millions of
  characters. A full table would need terabytes. Linear-space techniques such as Hirschberg's algorithm make it
  practical.
- **Caching and memoization.** Every cache trades memory for time. `functools.lru_cache(maxsize=...)` bounds that
  memory by evicting old entries.
- **Online judges and interviews.** Problems state a memory limit, and "can you do it in constant extra space?" is a
  standard follow-up for array and linked-list questions.

## Common Mistakes

- **Forgetting the call stack.** A recursive function that allocates nothing still uses \( \Theta(\mathrm{depth}) \)
  space. Recursive tree code is \( \Theta(h) \), not \( \Theta(1) \).
- **Counting total calls instead of depth.** `fib_plain(25)` makes 242,785 calls but needs only 25 frames at once.
  Frames are freed when calls return.
- **Slicing in recursion.** `f(nums[1:])` copies, and every live frame keeps its copy. Pass indices.
- **Calling a copy "in place".** `nums = nums[::-1]` builds a new list and rebinds the name. `nums[:] = nums[::-1]`
  still builds the reversed copy first. `nums.reverse()` is truly in place.
- **Assuming built-ins are free.** `sorted(nums)` returns a new list (\( \Theta(n) \)). `list(set(nums))`,
  `"".join(parts)` and `dict(zip(a, b))` all allocate proportional to their input.
- **Ignoring the output.** A function that returns all subsets of \( n \) items needs \( \Theta(n 2^n) \) memory for the
  result alone. Say whether your space bound includes the output.
- **Dropping the DP table when you still need it.** Two rows give the optimal **value**. If the task asks for the
  optimal **solution** (the actual subsequence or path), you need the full table or a more careful algorithm.

## Limitations

- **Cells are an abstraction.** A Python integer, a list slot and a dictionary entry take different numbers of bytes,
  and the numbers change between Python versions. Big-O space ignores these constants. Use `tracemalloc` or
  `sys.getsizeof` when bytes matter.
- **The garbage collector decides when memory is freed.** CPython frees most objects as soon as their last reference
  disappears, but cycles wait for the cycle collector. Peak usage can be higher than the analysis suggests.
- **Memory is not returned to the operating system promptly.** A program's resident size often stays high after a
  big list is deleted, because the allocator keeps the memory for reuse.
- **Recursion depth is limited separately.** `sys.setrecursionlimit` raises the Python limit, but each frame also uses
  the C stack, so very deep recursion can crash the interpreter. Prefer iteration for depths in the tens of thousands.
- **Space and time often trade off.** Memoization, hash sets and lookup tables buy speed with memory. The best choice
  depends on which limit you are closer to.

## Comparison with Related Concepts

| Quantity | What it counts | Typical tool | Example in this lesson |
|---|---|---|---|
| Time complexity | Steps executed | Loop analysis, recurrences | `fib_plain(25)`: 242,785 calls |
| Auxiliary space | Extra cells and frames at the peak | Count structures + max depth | `sum_by_slicing`: \( n(n+1)/2 \) cells |
| Total space | Input + auxiliary | Same, plus the input | A list of \( n \) numbers is already \( \Theta(n) \) |
| Recursion depth | Frames alive at once | Depth of the recursion tree | `sum_halves`: 11 frames for \( n = 900 \) |
| Bytes in memory | Real memory use | `tracemalloc`, `sys.getsizeof` | List versus generator peak |

- **Time versus space.** Space is bounded by time, but not the other way round. A fast algorithm is often one that
  remembers more (hash sets, memo tables); a frugal one recomputes.
- **Space versus amortised cost.** A dynamic array keeps spare capacity so that appends are cheap on average. That
  spare room is extra space, at most a constant factor of the data. See
  [Amortized Analysis](topic:foundations.complexity.amortized_analysis).

## Interview Questions

1. **What is the space complexity of a recursive function that computes the height of a binary tree?**
   \( \Theta(h) \) for the call stack, where \( h \) is the height: \( \Theta(\log n) \) for a balanced tree and
   \( \Theta(n) \) for a degenerate one.
2. **Is `nums = nums[::-1]` an in-place reversal?** No. It creates a new reversed list (\( \Theta(n) \) extra space) and
   rebinds the name. `nums.reverse()` or a two-pointer swap is in place.
3. **Naive recursive Fibonacci takes exponential time. What is its space complexity?** \( \Theta(n) \). The stack is
   at most \( n \) frames deep, because each frame is freed when its call returns.
4. **How do you reduce an \( O(nm) \)-space DP to \( O(m) \)?** If row \( i \) depends only on row \( i - 1 \), keep two rows
   (or one row updated in the right order). You keep the optimal value but lose the full table needed to rebuild the
   solution.

## Mini Assignment

1. State the auxiliary space of each function, then confirm it with a counter or a depth tracker:
   (a) `def count(nums): return len([x for x in nums if x > 0])`;
   (b) the same count with a loop and an integer counter;
   (c) `def ones(n): return [] if n == 0 else [1] + ones(n - 1)`;
   (d) `def pairs(nums): return [(a, b) for a in nums for b in nums]`.
2. Rewrite `sum_by_slicing` so that it uses indices. Measure its peak live cells with the same instrumentation and
   explain the result.
3. Write a function that returns `True` if a string is a palindrome, first with `s == s[::-1]`, then with two indices
   and \( O(1) \) extra space. Which uses less time in practice? Why?
4. Edit distance between strings of lengths \( n \) and \( m \) uses an \( (n+1) \times (m+1) \) table. Reduce it to
   \( O(\min(n, m)) \) space and check that both versions agree on 20 random pairs of strings.

## Summary

- Space complexity measures peak memory as a function of \( n \). **Auxiliary** space excludes the input; say which
  convention you use, and whether the output counts.
- Count what you build: scalars are \( \Theta(1) \), a list of \( n \) items is \( \Theta(n) \), an \( n \times m \) table
  is \( \Theta(nm) \).
- The call stack is memory. Space depends on the **maximum depth**, not the total number of calls: 901 frames for a
  linear recursion on 900 items, 11 for halving.
- What each frame holds adds up. Slicing in recursion kept 405,450 cells alive for \( n = 900 \): \( \Theta(n^2) \).
- Two rows replaced a 69,841-cell LCS table with 662 cells and the same answer. Generators, in-place swaps and
  explicit stacks are the other standard ways to save memory.
- CPython limits recursion depth to about 1000 frames by default, so a depth of \( n \) fails on large inputs.

## Further Reading

- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 4th
  edition, MIT Press, 2022. Chapter 7 (quicksort, including its
  chapter problem on stack depth) and Chapter 14 (dynamic programming).
- Robert Sedgewick and Kevin Wayne, *Algorithms*, 4th edition, Addison-Wesley, 2011. Section 1.4, "Memory".
- Daniel S. Hirschberg, "A linear space algorithm for computing maximal common subsequences", *Communications of the
  ACM* 18(6), 1975.
- Python documentation, `tracemalloc`:
  [docs.python.org/3/library/tracemalloc.html](https://docs.python.org/3/library/tracemalloc.html)
- Python documentation, `sys.setrecursionlimit`:
  [docs.python.org/3/library/sys.html#sys.setrecursionlimit](https://docs.python.org/3/library/sys.html#sys.setrecursionlimit)
