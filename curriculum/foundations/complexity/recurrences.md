---
title: Recurrences and the Master Theorem
level: intermediate
minutes: 60
runtime: 0
prerequisites: foundations.complexity.time_complexity, foundations.complexity.amortized_analysis
visualizations:
exercises: dsa.rec.evaluate_recurrence, dsa.rec.master_case, dsa.rec.hanoi_moves
---

## Learning Objectives

By the end of this lesson you will be able to:

- Write a **recurrence** for a recursive algorithm by reading its code: how many subproblems, of what size, and how
  much work outside the calls.
- Solve recurrences with a **recursion tree**: add the work level by level.
- Solve simple recurrences exactly by **unrolling** (repeated substitution) and check a guess by **induction**.
- Apply the **master theorem** to \( T(n) = aT(n/b) + \Theta(n^d) \) and name which of its three cases applies.
- Recognise recurrences the master theorem does not cover, such as \( T(n) = T(n-1) + n \) and \( T(n) = 2T(n-1) + 1 \).

## Prerequisites

- [Analysing Running Time](topic:foundations.complexity.time_complexity): the cost rules for loops and the sums
  \( \sum i \) and \( \sum 2^i \).
- [Amortized Analysis](topic:foundations.complexity.amortized_analysis): geometric sums and telescoping.
- Logarithm rules: \( \log_b n = \log_2 n / \log_2 b \), and \( a^{\log_b n} = n^{\log_b a} \).
- What a recursive function is. [Recursion Basics](topic:foundations.recursion.recursion_basics) covers the details.

## Introduction

Loop rules cannot analyse a function that calls itself, because the cost of the call is the very thing we are trying
to find. Instead we write an equation that expresses the cost in terms of itself on smaller inputs:

$$T(n) = 2\,T(n/2) + n$$

This **recurrence** says: "sorting \( n \) items costs two sorts of \( n/2 \) items, plus \( n \) steps to merge". It is
merge sort's cost, and its solution is \( n \log_2 n \). Our program counts the element writes of a real merge sort: exactly
**10,240** for \( n = 1024 = 2^{10} \), which is \( 1024 \times 10 \).

Recurrences describe every divide-and-conquer algorithm (binary search, merge sort, quick sort, Karatsuba
multiplication, Strassen's matrix product) and many recursive ones (Towers of Hanoi, tree traversals, naive
Fibonacci). This lesson gives three ways to solve them, from exact and careful to fast and approximate.

## Why This Concept Exists

Divide and conquer is one of the most powerful design ideas, and the details decide everything. Our program
multiplies large numbers by splitting each into two halves:

- With **four** half-size products, a 128-digit multiplication needs **16,384** single-digit products, exactly the
  \( n^2 \) of schoolbook multiplication. Splitting gained nothing.
- With Karatsuba's trick of **three** half-size products, it needs **3,725**, and the count grows about 3 times, not 4
  times, per doubling of the digits: \( \Theta(n^{1.585}) \).

The only difference is the number 3 versus 4 in the recurrence. Being able to predict that from the recurrence, before
writing the code, is the point of this lesson. It is also a staple of interviews: "write the recurrence for your
recursive solution and solve it".

## Detailed Explanation

### Step 1: write the recurrence

Read three things off the recursive function:

1. **\( a \)**: how many recursive calls each call makes.
2. **Subproblem size**: \( n/b \) for splitting, or \( n - 1 \), \( n - 2 \) for peeling off one element.
3. **\( f(n) \)**: the work done in the call itself, outside the recursive calls (splitting, merging, looping).

Then add a **base case**, usually \( T(1) = \Theta(1) \).

| Algorithm | Recurrence | Solution |
|---|---|---|
| Binary search | \( T(n) = T(n/2) + 1 \) | \( \Theta(\log n) \) |
| Sum of an array by halves | \( T(n) = 2T(n/2) + 1 \) | \( \Theta(n) \) |
| Merge sort | \( T(n) = 2T(n/2) + n \) | \( \Theta(n \log n) \) |
| Karatsuba multiplication | \( T(n) = 3T(n/2) + n \) | \( \Theta(n^{\log_2 3}) \approx \Theta(n^{1.585}) \) |
| Linear recursion (sum of a list) | \( T(n) = T(n-1) + 1 \) | \( \Theta(n) \) |
| Recursive selection sort | \( T(n) = T(n-1) + n \) | \( \Theta(n^2) \) |
| Towers of Hanoi | \( T(n) = 2T(n-1) + 1 \) | \( 2^n - 1 \) moves |

Floors and ceilings (\( \lfloor n/2 \rfloor \), \( \lceil n/2 \rceil \)) almost never change the growth class, so they are
usually dropped.

### Step 2a: solve by unrolling

Substitute the recurrence into itself until a pattern appears.

$$T(n) = T(n/2) + 1 = T(n/4) + 2 = \cdots = T(n/2^k) + k$$

The recursion stops when \( n/2^k = 1 \), that is \( k = \log_2 n \), so \( T(n) = T(1) + \log_2 n = \Theta(\log n) \). Our
instrumented binary search makes 11 calls for \( n = 1024 \) and 13 for \( n = 4096 \): \( \log_2 n + 1 \) at these powers
of two.

### Step 2b: solve with a recursion tree

Draw the calls as a tree. Write the non-recursive work \( f \) of each call at its node, add the work on each level,
then add the levels.

For \( T(n) = 2T(n/2) + n \): level \( i \) has \( 2^i \) calls of size \( n/2^i \), so its work is
\( 2^i \cdot n/2^i = n \). There are \( \log_2 n \) levels above the leaves, so the total is \( n \log_2 n \). Our
program prints the first five level sums for \( n = 64 \): `[64, 64, 64, 64, 64]`.

The tree tells you **where the work is**. Three shapes cover most cases:

- **Equal levels** (merge sort): every level costs the same, total = level cost × number of levels.
- **Growing levels** (\( 4T(n/2) + n \)): level sums `[64, 128, 256, 512, 1024]` double each time; the **leaves**
  dominate.
- **Shrinking levels** (\( 2T(n/2) + n^2 \)): level sums `[4096, 2048, 1024, 512, 256]` halve each time; the **root**
  dominates.

### Step 2c: the master theorem

For recurrences of the form

$$T(n) = a\,T(n/b) + \Theta(n^d), \qquad a \ge 1,\ b > 1,\ d \ge 0$$

compare \( d \) with the **critical exponent** \( c = \log_b a \):

1. **\( d < c \)** (leaves dominate): \( T(n) = \Theta(n^{c}) \).
2. **\( d = c \)** (every level equal): \( T(n) = \Theta(n^{d} \log n) \).
3. **\( d > c \)** (root dominates): \( T(n) = \Theta(n^{d}) \).

Why \( \log_b a \)? The tree has \( \log_b n \) levels and \( a^{\log_b n} = n^{\log_b a} \) leaves. So \( n^c \) is the total
work of the leaves, and \( n^d \) is the work of the root. Whichever is bigger wins; if they tie, you pay \( n^d \) on each
of the \( \log n \) levels.

Our program applies the theorem to eight recurrences and checks each prediction with a doubling experiment on the exact
values at \( n = 2^{16} \). The ratio \( T(2n)/T(n) \) is about \( 2^{c} \) or \( 2^d \): 3.001 for Karatsuba (\( 2^{1.585} = 3 \)),
7.000 for Strassen (\( 2^{2.807} = 7 \)), 2.118 for merge sort (a little above 2, the sign of \( n \log n \)).

### Recurrences the master theorem does not cover

- **Subtracting instead of dividing.** \( T(n) = T(n-1) + f(n) \) unrolls to a plain sum:
  \( T(n) = \sum_{k=1}^{n} f(k) \). With \( f(n) = n \) that is \( n(n+1)/2 \): 500,500 for \( n = 1000 \).
- **Several subtractions.** \( T(n) = 2T(n-1) + 1 \) doubles at each level: \( 2^n - 1 \). Our Towers of Hanoi solver makes
  1,048,575 moves for 20 discs. Naive Fibonacci, \( T(n) = T(n-1) + T(n-2) + 1 \), is exponential too.
- **Unequal splits.** \( T(n) = T(n/3) + T(2n/3) + n \) needs a recursion tree (answer: \( \Theta(n \log n) \)) or the
  more general Akra–Bazzi theorem.
- **Non-polynomial \( f \)**, such as \( T(n) = 2T(n/2) + n / \log n \), falls between the cases.

### Checking a guess: the substitution method

Guess the answer, then prove it by induction. To show \( T(n) = 2T(n/2) + n \) with \( T(1) = 0 \) equals
\( n \log_2 n \) for powers of two: it holds at \( n = 1 \) (\( 0 = 0 \)), and if it holds for \( n/2 \),

$$T(n) = 2 \cdot \frac{n}{2} \log_2 \frac{n}{2} + n = n(\log_2 n - 1) + n = n \log_2 n$$

Our program evaluates the recurrence exactly for every power of two up to \( 2^{20} \) and asserts this.

## Intuition

Think of a company's org chart. The CEO splits a job into \( a \) parts and hands each to a manager, who does the same,
down to the workers. Everyone also does some work themselves: \( f(n) \) for their share.

- If each manager does as much work as their boss (merge sort), every layer of the company works equally hard, and
  the total is that amount times the number of layers.
- If the workforce multiplies faster than the work shrinks (\( a = 4 \) halves of half the size), the bottom layer,
  the huge army of workers, does almost all the work.
- If the work shrinks faster than the workforce grows (\( 2T(n/2) + n^2 \)), the CEO's own share dominates everything
  below.

The master theorem is just asking: is the CEO busier than the whole bottom layer, less busy, or about the same?

## Mathematical Foundation

**Recursion-tree sum.** For \( T(n) = aT(n/b) + n^d \) with \( n = b^k \), level \( i \) has \( a^i \) nodes of size
\( n/b^i \):

$$T(n) = \sum_{i=0}^{k-1} a^i \left(\frac{n}{b^i}\right)^d + a^k\,T(1) = n^d \sum_{i=0}^{k-1} \left(\frac{a}{b^d}\right)^i + n^{\log_b a}\,T(1)$$

using \( a^k = a^{\log_b n} = n^{\log_b a} \). The sum is geometric with ratio \( r = a/b^d \):

- \( r < 1 \) (\( d > \log_b a \)): the sum is bounded by a constant, so \( T(n) = \Theta(n^d) \).
- \( r = 1 \) (\( d = \log_b a \)): every term is 1, the sum is \( k = \log_b n \), so \( T(n) = \Theta(n^d \log n) \).
- \( r > 1 \) (\( d < \log_b a \)): the last term dominates, \( n^d r^{k} = a^k = n^{\log_b a} \), so
  \( T(n) = \Theta(n^{\log_b a}) \).

These are the three cases of the master theorem. The general version allows any \( f(n) \) and adds a regularity
condition in case 3.

**Linear recurrences.**

$$T(n) = T(n-1) + f(n) \Rightarrow T(n) = T(0) + \sum_{k=1}^{n} f(k)$$

$$T(n) = 2T(n-1) + 1,\ T(0) = 0 \Rightarrow T(n) = 2^n - 1$$

## Mathematical Derivation

**Merge sort writes.** For \( n = 2^k \) the merge at level \( i \) writes \( n \) elements in total (\( 2^i \) merges of
\( n/2^i \) each), and there are \( k \) levels of merging, so the writes are \( nk = n \log_2 n \). For \( n = 4096 \):
\( 4096 \times 12 = 49{,}152 \), as printed. For \( n = 1000 \), which is not a power of two, the exact recurrence gives
9,976, close to \( 1000 \log_2 1000 \approx 9966 \).

**Towers of Hanoi.** To move \( n \) discs from A to C: move \( n - 1 \) to B, move the largest to C, move \( n - 1 \) from B
to C. So \( T(n) = 2T(n-1) + 1 \) with \( T(0) = 0 \). Adding 1 to both sides gives \( T(n) + 1 = 2(T(n-1) + 1) \), so
\( T(n) + 1 \) doubles each time from \( T(0) + 1 = 1 \):

$$T(n) + 1 = 2^n \Rightarrow T(n) = 2^n - 1$$

For \( n = 3 \): 7 moves, which the program lists as AC AB CB AC BA BC AC. For 64 discs (the legend), \( 2^{64} - 1 \)
moves at one per second would take about 585 billion years (the program prints this, counting a year as 365.25 days).

**Karatsuba.** \( a = 3 \), \( b = 2 \), \( d = 1 \), so \( c = \log_2 3 \approx 1.585 > 1 \): case 1,
\( \Theta(n^{1.585}) \). With four products, \( a = 4 \), \( c = 2 > 1 \): case 1 again, \( \Theta(n^2) \), the same as
schoolbook. Our counts grow by exactly 4.00 per doubling for four products, and by about 3 for Karatsuba (3.40 at the
start, 2.89 at 128 digits). Karatsuba's counts are not exactly powers of 3, because the sums \( a + b \) and \( c + d \) can
gain a digit, and some halves have leading zeros and stop early.

**Binary search, exactly.** \( T(n) = T(\lfloor n/2 \rfloor) + 1 \), \( T(1) = 1 \). Each step drops one binary digit of
\( n \), so \( T(n) \) is the number of binary digits: \( \lfloor \log_2 n \rfloor + 1 \). The program asserts this for
\( n = 1000 \) (10) and \( 2^{20} \) (21).

## Diagrams

Recursion tree for merge sort, \( T(n) = 2T(n/2) + n \). Every level costs \( n \):

```text
 level 0                n                     work n
                    /        \
 level 1         n/2          n/2             work 2 * n/2 = n
                /   \        /   \
 level 2      n/4   n/4    n/4   n/4          work 4 * n/4 = n
              ...   ...    ...   ...
 level k-1    2  2  2  2 ... 2  2  2  2       work n
                                              --------------
                                              total n * log2 n
```

Recursion tree for \( T(n) = 4T(n/2) + n \). The levels grow, so the leaves dominate:

```text
 level 0     n                               n
 level 1     n/2 n/2 n/2 n/2                 2n
 level 2     16 nodes of n/4                 4n
 ...
 leaves      n^2 nodes of size 1             n^2    <- most of the work
```

Choosing the master theorem case by comparing \( d \) with \( \log_b a \):

```text
          d < log_b a            d = log_b a             d > log_b a
       leaves dominate        all levels equal        root dominates
       Theta(n^log_b a)       Theta(n^d log n)        Theta(n^d)
   e.g. Karatsuba 3T(n/2)+n   merge sort 2T(n/2)+n    2T(n/2)+n^2
```

## Python Implementation

The program instruments real recursive algorithms, evaluates recurrences exactly with memoization, compares them with
their closed forms, and checks the master theorem's predictions with doubling ratios.

```python
import math
from functools import lru_cache

# 1. Real recursive algorithms, instrumented to count their work.
def binary_search_calls(lo, hi, counter):
    """Search an empty-handed target: always recurse into one half of [lo, hi)."""
    counter[0] += 1
    if hi - lo <= 1:
        return
    mid = (lo + hi) // 2
    binary_search_calls(mid, hi, counter)          # T(n) = T(n/2) + 1

def merge_sort(nums, counter):
    if len(nums) <= 1:
        return nums
    mid = len(nums) // 2
    left, right = merge_sort(nums[:mid], counter), merge_sort(nums[mid:], counter)
    out, i, j = [], 0, 0
    while i < len(left) or j < len(right):          # T(n) = 2T(n/2) + n
        if j == len(right) or (i < len(left) and left[i] <= right[j]):
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
        counter[0] += 1                             # one element written by the merge
    return out

def hanoi(n, src, dst, via, moves):
    if n == 0:
        return
    hanoi(n - 1, src, via, dst, moves)              # T(n) = 2T(n-1) + 1
    moves.append((src, dst))
    hanoi(n - 1, via, dst, src, moves)

def karatsuba(x, y, counter):
    """Multiply non-negative integers; count single-digit multiplications."""
    if x < 10 or y < 10:
        counter[0] += 1
        return x * y
    half = max(len(str(x)), len(str(y))) // 2
    p = 10 ** half
    a, b = divmod(x, p)
    c, d = divmod(y, p)
    ac = karatsuba(a, c, counter)
    bd = karatsuba(b, d, counter)
    mid = karatsuba(a + b, c + d, counter) - ac - bd   # T(n) = 3T(n/2) + O(n)
    return ac * p * p + mid * p + bd

def schoolbook(x, y, counter):
    """The same split, but four recursive products."""
    if x < 10 or y < 10:
        counter[0] += 1
        return x * y
    half = max(len(str(x)), len(str(y))) // 2
    p = 10 ** half
    a, b = divmod(x, p)
    c, d = divmod(y, p)
    return (schoolbook(a, c, counter) * p * p
            + (schoolbook(a, d, counter) + schoolbook(b, c, counter)) * p
            + schoolbook(b, d, counter))                # T(n) = 4T(n/2) + O(n)

print(f"{'n':>6} {'bsearch calls':>14} {'merge writes':>13} {'n log2 n':>9}")
for n in (8, 1024, 4096):
    c1, c2 = [0], [0]
    binary_search_calls(0, n, c1)
    out = merge_sort(list(range(n, 0, -1)), c2)
    assert out == list(range(1, n + 1))
    print(f"{n:>6} {c1[0]:>14} {c2[0]:>13} {n * (n.bit_length() - 1):>9}")

for n in (3, 10, 20):
    moves = []
    hanoi(n, "A", "C", "B", moves)
    print(f"hanoi({n}): {len(moves)} moves, 2^n - 1 = {2 ** n - 1}")
moves = []
hanoi(3, "A", "C", "B", moves)
print("hanoi(3) moves:", " ".join(a + b for a, b in moves))
seconds_per_year = 365.25 * 24 * 3600
print(f"hanoi(64) at one move per second: {(2 ** 64 - 1) / seconds_per_year / 1e9:.0f} billion years")

print(f"{'digits':>6} {'karatsuba':>10} {'ratio':>6} {'4 products':>11} {'ratio':>6}")
previous = None
for k in range(1, 8):
    digits = 2 ** k
    x, y = int("9" * digits), int("7" * digits)
    kc, sc = [0], [0]
    assert karatsuba(x, y, kc) == schoolbook(x, y, sc) == x * y
    r1 = f"{kc[0] / previous[0]:.2f}" if previous else "-"
    r2 = f"{sc[0] / previous[1]:.2f}" if previous else "-"
    print(f"{digits:>6} {kc[0]:>10} {r1:>6} {sc[0]:>11} {r2:>6}")
    previous = (kc[0], sc[0])

# 2. Recurrences evaluated exactly, then compared with their closed forms.
@lru_cache(maxsize=None)
def T_halving(n):              # T(n) = T(n // 2) + 1, T(1) = 1
    return 1 if n <= 1 else T_halving(n // 2) + 1

@lru_cache(maxsize=None)
def T_merge(n):                # T(n) = 2T(n/2) + n, T(1) = 0
    return 0 if n <= 1 else T_merge(n // 2) + T_merge(n - n // 2) + n

def T_linear_sum(n):           # T(n) = T(n-1) + n, T(0) = 0
    total = 0
    for k in range(1, n + 1):
        total += k
    return total

for n in (1, 2, 1000, 2 ** 20):
    assert T_halving(n) == n.bit_length()
print("T(n) = T(n/2) + 1 equals floor(log2 n) + 1 for n = 1, 2, 1000, 2^20:", T_halving(1000), T_halving(2 ** 20))
for k in range(0, 21):
    assert T_merge(2 ** k) == k * 2 ** k
print("T(n) = 2T(n/2) + n equals n log2 n at powers of two; T(1000) =", T_merge(1000),
      "| 1000 log2 1000 =", round(1000 * math.log2(1000)))
print("T(n) = T(n-1) + n at n = 1000:", T_linear_sum(1000), "= n(n+1)/2")

# 3. The master theorem for T(n) = a T(n/b) + n^d, checked by doubling ratios.
def power(e):
    if abs(e - round(e)) < 1e-9:
        e = round(e)
        return "1" if e == 0 else "n" if e == 1 else f"n^{e}"
    return f"n^{e:.3f}"

def master(a, b, d):
    c = math.log(a, b)                                # critical exponent log_b a
    if abs(c - d) < 1e-9:                             # case 2: every level costs the same
        return "Theta(log n)" if d == 0 else f"Theta({power(d)} log n)"
    if d < c:                                         # case 1: the leaves dominate
        return f"Theta({power(c)})"
    return f"Theta({power(d)})"                       # case 3: the root dominates

def evaluate(a, b, d):
    @lru_cache(maxsize=None)
    def T(n):
        return 1 if n < b else a * T(n // b) + n ** d
    return T

cases = [(1, 2, 0, "binary search"), (2, 2, 0, "sum of halves"), (2, 2, 1, "merge sort"),
         (3, 2, 1, "Karatsuba"), (4, 2, 1, "4 products"), (2, 2, 2, "2T(n/2) + n^2"),
         (1, 2, 1, "T(n/2) + n"), (7, 2, 2, "Strassen")]
n = 2 ** 16
print(f"{'recurrence':<15} {'a':>2} {'b':>2} {'d':>2} {'log_b a':>8} {'T(2n)/T(n)':>11}   master theorem")
for a, b, d, name in cases:
    T = evaluate(a, b, d)
    ratio = T(2 * n) / T(n)
    print(f"{name:<15} {a:>2} {b:>2} {d:>2} {math.log(a, b):>8.3f} {ratio:>11.3f}   {master(a, b, d)}")

# 4. Recursion-tree level sums: which levels dominate?
def level_sums(a, b, d, n, levels=5):
    return [a ** i * (n // b ** i) ** d for i in range(levels)]

for a, b, d, name in [(2, 2, 1, "2T(n/2) + n"), (4, 2, 1, "4T(n/2) + n"), (2, 2, 2, "2T(n/2) + n^2")]:
    print(f"level sums for {name:<14} at n = 64:", level_sums(a, b, d, 64))
```

Output of this program:

```text
     n  bsearch calls  merge writes  n log2 n
     8              4            24        24
  1024             11         10240     10240
  4096             13         49152     49152
hanoi(3): 7 moves, 2^n - 1 = 7
hanoi(10): 1023 moves, 2^n - 1 = 1023
hanoi(20): 1048575 moves, 2^n - 1 = 1048575
hanoi(3) moves: AC AB CB AC BA BC AC
hanoi(64) at one move per second: 585 billion years
digits  karatsuba  ratio  4 products  ratio
     2          5      -           4      -
     4         17   3.40          16   4.00
     8         51   3.00          64   4.00
    16        151   2.96         256   4.00
    32        443   2.93        1024   4.00
    64       1291   2.91        4096   4.00
   128       3725   2.89       16384   4.00
T(n) = T(n/2) + 1 equals floor(log2 n) + 1 for n = 1, 2, 1000, 2^20: 10 21
T(n) = 2T(n/2) + n equals n log2 n at powers of two; T(1000) = 9976 | 1000 log2 1000 = 9966
T(n) = T(n-1) + n at n = 1000: 500500 = n(n+1)/2
recurrence       a  b  d  log_b a  T(2n)/T(n)   master theorem
binary search    1  2  0    0.000       1.059   Theta(log n)
sum of halves    2  2  0    1.000       2.000   Theta(n)
merge sort       2  2  1    1.000       2.118   Theta(n log n)
Karatsuba        3  2  1    1.585       3.001   Theta(n^1.585)
4 products       4  2  1    2.000       4.000   Theta(n^2)
2T(n/2) + n^2    2  2  2    1.000       4.000   Theta(n^2)
T(n/2) + n       1  2  1    0.000       2.000   Theta(n)
Strassen         7  2  2    2.807       7.000   Theta(n^2.807)
level sums for 2T(n/2) + n    at n = 64: [64, 64, 64, 64, 64]
level sums for 4T(n/2) + n    at n = 64: [64, 128, 256, 512, 1024]
level sums for 2T(n/2) + n^2  at n = 64: [4096, 2048, 1024, 512, 256]
```

## Step-by-Step Code Explanation

1. **`binary_search_calls`** always recurses into one half, as an unsuccessful binary search does. Counting calls gives
   \( \log_2 n + 1 \) at powers of two: 4, 11 and 13. For other sizes it keeps the larger half, which gives
   \( \lceil \log_2 n \rceil + 1 \).
2. **`merge_sort`** sorts a descending list and counts every element written by a merge. The count equals
   \( n \log_2 n \) at powers of two. The slices `nums[:mid]` add another \( n \) copies per level, which does not change
   the class.
3. **`hanoi`** records each move. The counts match \( 2^n - 1 \), and the 7 moves for 3 discs are printed in order. The last
   `hanoi` line converts \( 2^{64} - 1 \) seconds to years without running the 64-disc case.
4. **`karatsuba`** splits each number into high and low halves with `divmod` by a power of 10, and computes the middle
   term with one product, \( (a + b)(c + d) - ac - bd \). **`schoolbook`** uses the same split with four products. Both
   are checked against Python's own `x * y`. The ratio columns are the doubling experiment.
5. **`T_halving`, `T_merge`, `T_linear_sum`** evaluate recurrences directly. `lru_cache` stores each value, so
   `T_merge` costs \( O(\log n) \) distinct calls even though the recurrence branches twice.
6. **`master`** computes \( \log_b a \) and picks the case. **`power`** prints an exponent as `n`, `n^2` or `n^1.585`.
7. **`evaluate`** builds the exact recurrence \( T(n) = aT(n // b) + n^d \) with \( T(n) = 1 \) for \( n < b \). The table
   divides \( T(2^{17}) \) by \( T(2^{16}) \) and prints the theorem's verdict beside it.
8. **`level_sums`** lists the work on the first five levels of the recursion tree, which shows the three shapes: equal,
   growing and shrinking.

## Practical Examples

**Example 1: write the recurrence from code.**

```python-norun
def count_inversions(nums):
    if len(nums) <= 1:
        return nums, 0
    mid = len(nums) // 2
    left, a = count_inversions(nums[:mid])      # T(n/2)
    right, b = count_inversions(nums[mid:])     # T(n/2)
    merged, c = merge_and_count(left, right)    # Theta(n)
    return merged, a + b + c
```

Two calls on halves plus linear work: \( T(n) = 2T(n/2) + n = \Theta(n \log n) \). A double loop over all pairs would be
\( \Theta(n^2) \).

**Example 2: the same split with a different combine step.** If the combine step above sorted the merged list with
`sorted()` instead of merging, \( f(n) \) becomes \( \Theta(n \log n) \), and the recurrence \( 2T(n/2) + n \log n \) solves to
\( \Theta(n \log^2 n) \): worse, though still far better than quadratic. This case falls between the simple master
theorem's cases; the recursion tree gives the answer (\( \log n \) levels, each costing about \( n \log n \)).

**Example 3: fast exponentiation.** Computing \( x^n \) as \( (x^{n/2})^2 \) makes one recursive call on half the
exponent: \( T(n) = T(n/2) + 1 = \Theta(\log n) \) multiplications. Writing it as `power(x, n // 2) * power(x, n // 2)`
makes two calls: \( T(n) = 2T(n/2) + 1 = \Theta(n) \). Calling the same function twice threw away the whole gain.

**Example 4: quick sort's best and worst case.** A perfect pivot gives \( T(n) = 2T(n/2) + n = \Theta(n \log n) \). A pivot
that is always the smallest element gives \( T(n) = T(n-1) + n = \Theta(n^2) \). See
[Quick Sort](topic:searching_sorting.sorting.quick_sort).

## Real-World Applications

- **Sorting libraries.** Merge sort and quick sort analyses are recurrences. Python's Timsort is merge-based and
  guarantees \( O(n \log n) \).
- **Big-number arithmetic.** CPython multiplies large integers with Karatsuba (above a size threshold of roughly 70
  machine digits). Libraries such as GMP use Toom–Cook and FFT methods whose recurrences have even smaller exponents.
- **Matrix multiplication.** Strassen's algorithm, \( 7T(n/2) + n^2 = \Theta(n^{2.807}) \), is used in some numerical
  libraries for very large matrices.
- **Signal processing.** The Fast Fourier Transform is \( T(n) = 2T(n/2) + n = \Theta(n \log n) \). It underlies audio and
  image compression and fast polynomial multiplication.
- **Computational geometry.** Closest pair of points and convex hull by divide and conquer are analysed with the same
  recurrence as merge sort.

## Common Mistakes

- **Counting the calls instead of the subproblems.** `f(n // 2) + f(n // 2)` is two calls (\( a = 2 \)), even though they
  compute the same thing. Compute it once and reuse it.
- **Forgetting the work outside the calls.** Slicing (`nums[:mid]`) costs \( \Theta(n) \). A recursion that looks like
  \( T(n/2) + 1 \) but slices is really \( T(n/2) + n = \Theta(n) \).
- **Using the master theorem on \( T(n-1) \) recurrences.** The theorem needs a division, \( n/b \) with \( b > 1 \).
  \( T(n) = 2T(n-1) + 1 \) is exponential, not \( \Theta(n) \).
- **Comparing \( d \) with \( a \) or \( b \) instead of \( \log_b a \).** For \( 4T(n/2) + n \), \( \log_2 4 = 2 > 1 \), so it is
  \( \Theta(n^2) \), not \( \Theta(n \log n) \).
- **Dropping the log in case 2.** \( 2T(n/2) + n \) is \( \Theta(n \log n) \), not \( \Theta(n) \). The \( \log \) counts the
  equally expensive levels.
- **Confusing the number of calls with the stack depth.** Merge sort makes about \( 2n \) calls but the stack is only
  \( \log_2 n \) deep. Time follows the total; space follows the depth.

## Limitations

- **The basic master theorem needs equal-sized subproblems** and a polynomial \( f(n) \). Unequal splits need recursion
  trees or the Akra–Bazzi method.
- **It gives Θ, not exact counts.** For exact answers (for example to test code), evaluate the recurrence or unroll it.
- **Recurrences model the algorithm, not the machine.** Recursion has overhead per call; real implementations switch
  to a simple method (such as insertion sort) on small inputs, which changes constants but not the class.
- **Average-case recurrences need probability.** Randomised quick sort's expected cost comes from averaging over all
  pivot positions, a recurrence of a different kind.
- **Some recurrences have no simple closed form.** Fibonacci-like recurrences need characteristic equations or
  generating functions, which are beyond this lesson.

## Comparison with Related Concepts

| Method | Gives | Effort | Use when |
|---|---|---|---|
| Unrolling | Exact closed form | Medium | One subproblem, simple \( f \) |
| Recursion tree | Θ bound, intuition for where work is | Medium | Any shape, including unequal splits |
| Master theorem | Θ bound instantly | Low | \( aT(n/b) + n^d \) |
| Substitution (induction) | Proof of a guessed bound | High | Checking a guess rigorously |
| Direct evaluation in code | Exact values for given \( n \) | Low | Testing a formula, doubling experiments |

- **Recurrences versus loop analysis.** A loop's cost is a sum. A recurrence is a sum written recursively; unrolling it
  turns it back into a sum.
- **Recurrences in DP.** Dynamic programming also writes recurrences, but for the **answer**, not the cost. The cost of
  a DP is the number of states times the work per state. See
  [Memoization and Tabulation](topic:algorithm_design.dynamic_programming.dp_basics).

## Interview Questions

1. **What recurrence describes merge sort, and what does it solve to?** \( T(n) = 2T(n/2) + \Theta(n) \). By the master
   theorem (\( a = 2 \), \( b = 2 \), \( d = 1 = \log_2 2 \)) it is \( \Theta(n \log n) \).
2. **Solve \( T(n) = 3T(n/2) + n \).** \( \log_2 3 \approx 1.585 > 1 \), so the leaves dominate:
   \( \Theta(n^{\log_2 3}) \approx \Theta(n^{1.585}) \). This is Karatsuba multiplication.
3. **What is the complexity of `def f(n): return 1 if n <= 1 else f(n - 1) + f(n - 1)`?** \( T(n) = 2T(n-1) + 1 \), so
   \( \Theta(2^n) \). The master theorem does not apply; unroll it. Computing `f(n - 1)` once and doubling it gives
   \( \Theta(n) \).
4. **Why is fast exponentiation \( O(\log n) \)?** Each call halves the exponent and makes one recursive call:
   \( T(n) = T(n/2) + O(1) \).

## Mini Assignment

1. Write the recurrence and solve it for each function, then confirm with a counter at \( n = 2^{10} \) and \( 2^{11} \):
   (a) a function that loops over its input and then recurses on the first half;
   (b) a function that recurses on all three thirds and does constant work;
   (c) a function that recurses on \( n - 2 \) and loops \( n \) times.
2. Use the master theorem on \( 8T(n/2) + n^2 \), \( 8T(n/2) + n^3 \) and \( 8T(n/2) + n^4 \). Check each with `evaluate`.
3. Draw the recursion tree of \( T(n) = T(n/3) + T(2n/3) + n \). Why is every full level's work \( n \)? How many levels
   are there? Confirm \( \Theta(n \log n) \) numerically.
4. Modify `karatsuba` to split numbers in binary instead of decimal (use `bit_length` and shifts). Do the counts
   grow by about 3 per doubling of the bits?

## Summary

- A **recurrence** expresses a recursive algorithm's cost through its cost on smaller inputs: \( a \) calls of size
  \( n/b \) plus the work \( f(n) \) outside them.
- **Unrolling** gives exact answers for simple recurrences: binary search makes \( \lfloor \log_2 n \rfloor + 1 \) calls,
  Towers of Hanoi \( 2^n - 1 \) moves (1,048,575 for 20 discs).
- The **recursion tree** shows where the work is: equal levels (merge sort, 10,240 writes for 1024 items), growing
  levels (leaves dominate) or shrinking levels (root dominates).
- **Master theorem** for \( aT(n/b) + n^d \): compare \( d \) with \( \log_b a \). Smaller: \( n^{\log_b a} \); equal:
  \( n^d \log n \); larger: \( n^d \).
- Three products instead of four turned \( n^2 \) into \( n^{1.585} \): 3,725 against 16,384 digit products at 128 digits.
- Subtractive recurrences (\( T(n-1) \)) and unequal splits are outside the basic theorem: unroll them or draw the tree.

## Further Reading

- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 4th
  edition, MIT Press, 2022. Chapter 4, "Divide-and-Conquer": the substitution method, recursion trees and the master
  method, with Strassen's algorithm.
- Jon Kleinberg and Éva Tardos, *Algorithm Design*, Addison-Wesley, 2005. Chapter 5, "Divide and Conquer", including
  integer multiplication and counting inversions.
- Anatolii Karatsuba and Yuri Ofman, "Multiplication of many-digital numbers by automatic computers", *Proceedings of
  the USSR Academy of Sciences* 145, 1962.
- Mohamad Akra and Louay Bazzi, "On the solution of linear recurrence equations", *Computational Optimization and
  Applications* 10(2), 1998.
