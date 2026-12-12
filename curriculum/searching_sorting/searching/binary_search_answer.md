---
title: Binary Search on the Answer
level: intermediate
minutes: 50
runtime: 0
prerequisites: searching_sorting.searching.binary_search
exercises: dsa.bsa.min_capacity, dsa.bsa.max_min_gap, dsa.bsa.min_time
---

## Learning Objectives

By the end of this lesson you will be able to:

- Recognise problems that ask for the smallest (or largest) value that satisfies a condition, where the condition
  flips only once as the value grows.
- Write `first_true(lo, hi, ok)` and `last_true(lo, hi, ok)` and use them in place of a search through a list.
- Write the feasibility check for a problem, such as "can the ship carry everything within D days at capacity c?",
  and explain why it is monotone.
- Work out the cost: about \( \log_2 R \) checks for a range of R candidate answers, each costing whatever one check
  costs.
- Use bisection on real numbers with a fixed number of steps, and explain why a condition that flips more than once
  breaks the method.

## Prerequisites

- [Binary Search](topic:searching_sorting.searching.binary_search): the half-open interval, lower bound and the
  off-by-one rules this lesson reuses.
- [Analysing Running Time](topic:foundations.complexity.time_complexity): counting the work done by one check.

## Introduction

[Binary Search](topic:searching_sorting.searching.binary_search) looked for a value in a sorted list. Many problems
have no list at all. They ask for the **smallest capacity**, the **least time** or the **largest distance** that
works. If you can answer the yes/no question "does this value work?", and the answer never switches back once it
has switched, you can binary search over the possible answers themselves.

This is called **binary search on the answer** (or on a monotone predicate). The search is the same loop as lower
bound. Only the test changes: instead of `a[mid] < x` it calls a function `ok(mid)` that may do real work, such as
simulating a schedule.

## Why This Concept Exists

Optimisation problems are often hard to solve directly and easy to check. Finding the smallest ship capacity that
moves 500 packages within 12 days is not obvious. Checking whether a given capacity works is one pass over the
packages. In the program, a binary search finds the capacity 21,553 after 18 checks; trying capacities one by one
from the heaviest package needs 20,556 checks, which is 10,278,000 package reads against 9,000.

The same idea turns up as the smallest speed, the shortest deadline, the largest minimum gap, the k-th smallest
value in a sorted matrix, and the square root of a number. Once you have seen the pattern, the only new work in each
problem is the check.

## Detailed Explanation

### The search over a condition

Suppose `ok(x)` is false for small x and true from some point on: false, false, ..., false, true, true, ..., true.
The answer is the first true value. The lower-bound loop finds it if the comparison is replaced by `ok`:

```python-norun
def first_true(lo, hi, ok):
    hi += 1                         # search the half-open interval [lo, hi)
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid                # mid works: the answer is mid or smaller
        else:
            lo = mid + 1            # mid fails: the answer is larger
    return lo                       # hi + 1 (the original hi) if nothing works
```

**Invariant:** every value before `lo` fails, and every value from `hi` on works. When `lo == hi`, it is the first
value that works.

For a **largest** value, where `ok` is true and then false, search for the first value where `not ok` holds and
step back one: `last_true(lo, hi, ok) = first_true(lo, hi, lambda x: not ok(x)) - 1`. If you write that search
directly with `lo = mid`, round `mid` up (`(lo + hi + 1) // 2`), or the loop stops moving when two values are left.

### Three steps for every problem

1. **Choose the range.** Find a `lo` where the answer cannot be smaller and a `hi` where it certainly works. For
   the ship, every package must fit, so `lo = max(weights)`; one day for everything works, so `hi = sum(weights)`.
2. **Write the check.** It answers "does this candidate work?", usually by a greedy pass. For the ship: load
   packages in order and start a new day whenever the next one would overflow; count the days.
3. **Show it is monotone.** If capacity c works, any larger capacity works too, because no day ever needs to be
   split. Without this step the search can return a wrong answer, as the program shows.

### Maximising the smallest gap

Given sorted positions and a number k, choose k positions so that the smallest distance between chosen ones is as
large as possible. The check for a gap g walks left to right and takes every position at least g from the last one
taken. Taking the leftmost possible position never hurts, so the greedy check is exact. A smaller gap is always
easier, so the check is true and then false, and we want the last true gap. The program checks the answers against
trying every choice of k positions.

### Real numbers

For real-valued answers there is no "next value", so the loop keeps `lo` and `hi` as floats and halves the
interval a fixed number of times. Each step halves the width, so 60 steps shrink an interval of width 10 by
\( 2^{60} \approx 10^{18} \). With 64-bit floats, the program's interval for the cube root of 10 is one unit in the
last place wide after 60 steps. A fixed number of steps is safer than `while hi - lo > eps`, which can loop forever
when `eps` is smaller than the gap between neighbouring floats.

### When the method fails

The condition must flip exactly once. If it is true, false and true again, the search can land in the wrong
stretch. In the program the condition by index is `FFTFFFFTTT`. The first middle index, 5, is false, so the
search throws away the left half, including the true value at index 2, and returns 7.

## Intuition

Imagine being asked the smallest suitcase that holds your clothes. You do not need a formula. Try a medium one: if
it closes, try smaller; if not, try bigger. Each try halves the range of sizes still possible. Binary search on the
answer is that procedure with a careful loop, and the "try" is your check function.

## Mathematical Foundation

Let the candidates be the integers in \( [L, H] \), so there are \( R = H - L + 1 \) of them, and let
\( \text{ok} \) be monotone: if \( \text{ok}(x) \) is true then \( \text{ok}(y) \) is true for every \( y \ge x \).
The half-open search over \( [L, H + 1) \) halves the interval with each check, so it makes at most

$$ \lceil \log_2 (R + 1) \rceil $$

checks, about the number of binary digits of R. If one check costs \( C \), the whole search costs

$$ O(C \log R). $$

For the ship, \( C = O(n) \) and \( R \le W \), the total weight, so the search costs \( O(n \log W) \).

## Mathematical Derivation

**Why the ship check is monotone.** Let capacity c finish within D days. Run the same greedy loading with capacity
\( c' > c \). By induction on the packages, each day under \( c' \) ends no earlier in the queue than the same day
under c: a day that could hold a run of packages under c can hold at least that run under \( c' \). So the greedy
schedule for \( c' \) uses at most as many days, and \( c' \) also works.

**Why the bounds are right.** No capacity below \( \max(w) \) can carry the heaviest package, and capacity
\( \sum w \) carries everything on day one. So the first capacity that works lies in
\( [\max(w), \sum w] \), and the search never needs to look outside.

**The number of checks.** In the program's last table, a range of \( 10^3 \) needs 10 checks, \( 10^6 \) needs 20,
\( 10^9 \) needs 30 and \( 10^{18} \) needs 60: each factor of 1000 adds about 10 checks, because
\( 2^{10} = 1024 \).

## Diagrams

Searching capacities for the first one that works (F fails, T works):

```text
capacity   998 ............................................................. 254453
check       F  F  F  F  ...  F  F  F  T  T  T  ...  T  T  T  T
                                     ^
                                     first T = the answer
each probe looks at the middle of the range still unknown and throws half of it away
```

Placing stations with gap at least g (greedy, left to right, k = 3):

```text
positions   5   6   14   35   42   53   79   83   95
g = 42      x                      x              x       5, 53, 95: three stations, so 42 works
g = 43      x                      x                      5, 53, then nothing at 96 or beyond: 43 fails
```

The best gap for k = 3 is therefore 42, which the program confirms by trying every choice of three positions.

## Python Implementation

The program writes `first_true` and `last_true`, finds integer square roots, the smallest ship capacity (and compares
the number of checks with a scan), the largest smallest gap (checked against brute force), the cube root of 10 by
bisection, a condition that flips twice and breaks the search, and the number of checks for ranges of growing size.

```python
import math


def first_true(lo, hi, ok):
    """Smallest x in [lo, hi] with ok(x) true, where ok is false ... false true ... true.
    Returns hi + 1 if ok is false everywhere."""
    hi += 1                                 # search the half-open interval [lo, hi)
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid                        # mid works: the answer is mid or smaller
        else:
            lo = mid + 1                    # mid fails: the answer is larger
    return lo


def last_true(lo, hi, ok):
    """Largest x in [lo, hi] with ok(x) true, where ok is true ... true false ... false.
    Returns lo - 1 if ok is false everywhere."""
    return first_true(lo, hi, lambda x: not ok(x)) - 1


class Counted:
    """Wraps a yes/no function and counts how many times it is called."""
    def __init__(self, f):
        self.f, self.calls = f, 0

    def __call__(self, x):
        self.calls += 1
        return self.f(x)


def lcg(n, seed, mod):
    out, x = [], seed
    for _ in range(n):
        x = (x * 1103515245 + 12345) % 2147483648
        out.append((x >> 10) % mod)
    return out


print("1. Integer square root as a search over the answer")
for n in (10, 99, 100, 10 ** 12 + 7):
    ok = Counted(lambda x, n=n: x * x > n)  # false for small x, true once x*x passes n
    root = first_true(0, n, ok) - 1         # largest x with x*x <= n
    print(f"   n = {n:>15,}  root = {root:>9,}  math.isqrt = {math.isqrt(n):>9,}  checks = {ok.calls}")


def days_needed(weights, cap):
    days, load = 1, 0
    for w in weights:
        if load + w > cap:                  # this package starts a new day
            days, load = days + 1, 0
        load += w
    return days


weights = [w + 1 for w in lcg(500, 7, 1000)]
D = 12
print()
print("2. Smallest ship capacity that moves the packages in order within D days")
print(f"   {len(weights)} packages, total weight {sum(weights):,}, heaviest {max(weights)}, D = {D}")
ok = Counted(lambda cap: days_needed(weights, cap) <= D)
best = first_true(max(weights), sum(weights), ok)
print(f"   binary search: capacity {best:,} after {ok.calls} feasibility checks")
print(f"   days at {best:,}: {days_needed(weights, best)}; days at {best - 1:,}: {days_needed(weights, best - 1)}")
scan = Counted(lambda cap: days_needed(weights, cap) <= D)
cap = max(weights)
while not scan(cap):
    cap += 1
print(f"   scanning upwards from {max(weights)}: capacity {cap:,} after {scan.calls:,} checks")
print(f"   each check reads all {len(weights)} weights: {ok.calls * len(weights):,} reads against "
      f"{scan.calls * len(weights):,}")


def can_place(pos, k, gap):
    count, last = 1, pos[0]
    for p in pos[1:]:
        if p - last >= gap:                 # far enough from the last one placed
            count, last = count + 1, p
    return count >= k


def brute_best_gap(pos, k):
    from itertools import combinations
    return max(min(b - a for a, b in zip(c, c[1:])) for c in combinations(pos, k))


print()
print("3. Maximise the smallest gap: place k stations at given positions")
pos = sorted(set(lcg(9, 3, 100)))
for k in (2, 3, 4, 5):
    ok = Counted(lambda g: can_place(pos, k, g))
    gap = last_true(1, pos[-1] - pos[0], ok)
    print(f"   positions {pos}  k = {k}: best gap {gap:>2} ({ok.calls} checks), "
          f"brute force over all choices {brute_best_gap(pos, k):>2}")
pos = sorted(set(lcg(100000, 11, 10 ** 6)))
ok = Counted(lambda g: can_place(pos, 50, g))
gap = last_true(1, pos[-1] - pos[0], ok)
print(f"   {len(pos):,} positions up to 1,000,000, k = 50: best gap {gap:,} after {ok.calls} checks")


print()
print("4. Bisection on real numbers: the cube root of 10")
lo, hi = 0.0, 10.0
for step in range(1, 61):
    mid = (lo + hi) / 2
    if mid ** 3 < 10:
        lo = mid
    else:
        hi = mid
    if step in (1, 2, 3, 4, 5, 10, 20, 30, 40, 50, 60):
        print(f"   step {step:>2}: lo = {lo:.15f}  hi = {hi:.15f}  width = {hi - lo:.3e}")
print(f"   10 ** (1 / 3) = {10 ** (1 / 3):.15f}")


print()
print("5. The condition must flip only once")
bumpy = [c == 'T' for c in 'FFTFFFFTTT']    # true at 2, false again, then true from 7
ok = Counted(lambda i: bumpy[i])
got = first_true(0, len(bumpy) - 1, ok)
print(f"   condition by index: {''.join('T' if b else 'F' for b in bumpy)}")
print(f"   binary search says the first true index is {got} after {ok.calls} checks; "
      f"the real first true index is {bumpy.index(True)}")


print()
print("6. Checks needed against the size of the answer range")
print(f"   {'range size':>26}  {'checks':>6}  {'bit_length':>10}")
for size in (10 ** 3, 10 ** 6, 10 ** 9, 10 ** 18):
    target = size // 3
    ok = Counted(lambda x: x >= target)
    assert first_true(1, size, ok) == target
    print(f"   {size:>26,}  {ok.calls:>6}  {size.bit_length():>10}")
```

Output of this program:

```text
1. Integer square root as a search over the answer
   n =              10  root =         3  math.isqrt =         3  checks = 4
   n =              99  root =         9  math.isqrt =         9  checks = 7
   n =             100  root =        10  math.isqrt =        10  checks = 7
   n = 1,000,000,000,007  root = 1,000,000  math.isqrt = 1,000,000  checks = 40

2. Smallest ship capacity that moves the packages in order within D days
   500 packages, total weight 254,453, heaviest 998, D = 12
   binary search: capacity 21,553 after 18 feasibility checks
   days at 21,553: 12; days at 21,552: 13
   scanning upwards from 998: capacity 21,553 after 20,556 checks
   each check reads all 500 weights: 9,000 reads against 10,278,000

3. Maximise the smallest gap: place k stations at given positions
   positions [5, 6, 14, 35, 42, 53, 79, 83, 95]  k = 2: best gap 90 (6 checks), brute force over all choices 90
   positions [5, 6, 14, 35, 42, 53, 79, 83, 95]  k = 3: best gap 42 (7 checks), brute force over all choices 42
   positions [5, 6, 14, 35, 42, 53, 79, 83, 95]  k = 4: best gap 18 (7 checks), brute force over all choices 18
   positions [5, 6, 14, 35, 42, 53, 79, 83, 95]  k = 5: best gap 16 (7 checks), brute force over all choices 16
   95,068 positions up to 1,000,000, k = 50: best gap 20,401 after 20 checks

4. Bisection on real numbers: the cube root of 10
   step  1: lo = 0.000000000000000  hi = 5.000000000000000  width = 5.000e+00
   step  2: lo = 0.000000000000000  hi = 2.500000000000000  width = 2.500e+00
   step  3: lo = 1.250000000000000  hi = 2.500000000000000  width = 1.250e+00
   step  4: lo = 1.875000000000000  hi = 2.500000000000000  width = 6.250e-01
   step  5: lo = 1.875000000000000  hi = 2.187500000000000  width = 3.125e-01
   step 10: lo = 2.148437500000000  hi = 2.158203125000000  width = 9.766e-03
   step 20: lo = 2.154426574707031  hi = 2.154436111450195  width = 9.537e-06
   step 30: lo = 2.154434686526656  hi = 2.154434695839882  width = 9.313e-09
   step 40: lo = 2.154434690028211  hi = 2.154434690037306  width = 9.095e-12
   step 50: lo = 2.154434690031879  hi = 2.154434690031888  width = 8.882e-15
   step 60: lo = 2.154434690031883  hi = 2.154434690031884  width = 4.441e-16
   10 ** (1 / 3) = 2.154434690031884

5. The condition must flip only once
   condition by index: FFTFFFFTTT
   binary search says the first true index is 7 after 4 checks; the real first true index is 2

6. Checks needed against the size of the answer range
                   range size  checks  bit_length
                        1,000      10          10
                    1,000,000      20          20
                1,000,000,000      30          30
    1,000,000,000,000,000,000      60          60
```

## Step-by-Step Code Explanation

1. **Integer square root.** The condition `x * x > n` is false and then true, so the first true x minus one is the
   largest x with \( x^2 \le n \). The answers match `math.isqrt`. For \( n = 10^{12} + 7 \) the search over
   \( [0, n] \) needs 40 checks; a tighter `hi` would need fewer, but 40 is already tiny.
2. **Ship capacity.** `days_needed` is the greedy check. The search returns 21,553 after 18 checks, and the program
   confirms that 21,553 needs 12 days while 21,552 needs 13, so it is the smallest. The scan from 998 reaches the
   same answer after 20,556 checks.
3. **Largest smallest gap.** `last_true` is `first_true` on the opposite condition, minus one. For every k from 2
   to 5 the answer equals the brute-force maximum over all choices of positions. On 95,068 positions with k = 50
   the search needs only 20 checks, because the range of gaps is under a million.
4. **Bisection on reals.** The width halves every step: 5 after one step, about \( 10^{-5} \) after 20 and
   \( 4.4 \times 10^{-16} \) after 60, when `lo` and `hi` are neighbouring floats around 2.154.
5. **A condition that flips twice.** The search returns index 7 after 4 checks, but the first true index is 2.
   Binary search is only correct when the condition flips once.
6. **Checks against range size.** The number of checks equals the bit length of the range: 10, 20, 30 and 60.

## Practical Examples

1. **Smallest speed** at which you can finish a pile of tasks within a deadline.
2. **Smallest largest part** when splitting an array into k contiguous parts (the ship problem in another form).
3. **Least time** for several machines with different speeds to make m items together.
4. **Largest smallest distance** between k routers, cows or stations placed on a line.
5. **k-th smallest value** in a sorted matrix or in the multiplication table: search on the value, and count how
   many entries are at most it.

## Real-World Applications

- **Capacity planning:** the smallest server count, bandwidth or truck size that meets a deadline in a simulation.
- **Numerical methods:** bisection finds a root of a continuous function that changes sign over an interval.
- **Performance testing:** the largest load a system takes before response times break a limit, found by halving
  between a load that passes and one that fails.
- **Debugging:** `git bisect` searches the history for the first commit where a test fails, which is binary search
  on a condition over commits.
- **Machine learning:** halving the range of a threshold or a learning rate when a quality measure only gets
  better or worse in one direction.

## Common Mistakes

1. **A condition that is not monotone.** If larger values can fail again, the search can skip the real answer.
   Prove that one success implies success for every larger value (or every smaller one) first.
2. **A range that misses the answer.** Starting below `max(weights)` lets the check accept a capacity that cannot
   carry the heaviest package; an upper bound that is too small returns the bound itself.
3. **Rounding `mid` down with `lo = mid`.** For "last true" searches, round up, or the loop never ends when two
   values remain.
4. **A wrong check.** The greedy check must be exact: for the ship, start a new day *before* adding the package
   that would overflow.
5. **Stopping real bisection with a tiny `eps`.** If `eps` is below the gap between floats, `hi - lo` never gets
   smaller than it; use a fixed number of steps.

## Limitations

- **It needs a monotone condition.** Many optimisation problems do not have one; they need dynamic programming or
  other methods.
- **Each check can be expensive.** The total cost is the cost of a check times \( \log R \); if a check is O(n²),
  so is each of the \( \log R \) steps.
- **It finds a boundary, not a structure.** It tells you the best capacity, not the day-by-day plan, although the
  check can usually rebuild the plan once the answer is known.
- **Real answers are approximate.** Bisection gives an interval, limited by the precision of floats.

## Comparison with Related Concepts

| Method | Searches over | Needs | Cost |
|---|---|---|---|
| binary search on a list | positions in a sorted list | sorted data | O(log n) comparisons |
| binary search on the answer | candidate answers | a monotone check | O(log R) checks |
| trying every answer | candidate answers | any check | O(R) checks |
| ternary search | candidate answers | a function with one peak or one valley | O(log R) evaluations |

## Interview Questions

1. **Ship packages within D days.** Search capacities in `[max(w), sum(w)]` with a greedy day count: O(n log W).
2. **Koko eating bananas, or any "smallest speed" problem.** Search speeds; the check sums the hours needed.
3. **Split an array into k parts minimising the largest sum.** The same as the ship problem with D = k.
4. **Aggressive cows (largest smallest gap).** Sort positions, search gaps, check greedily.
5. **Why does the condition have to be monotone?** Otherwise throwing away half the range can throw away the
   answer.
6. **How many checks for answers up to \( 10^{18} \)?** About 60, the bit length of the range.

## Mini Assignment

1. Write `min_speed(piles, hours)`: the smallest whole-number speed k at which eating `ceil(pile / k)` hours per
   pile fits within `hours`. Check it against trying every speed on small inputs.
2. Use `first_true` to find the k-th smallest value of the n by n multiplication table, counting the entries at most
   x in O(n) per check.
3. Find the square root of 2 by bisection with 60 steps and compare it with `math.sqrt(2)`.
4. Write `last_true` directly with `lo = mid` and `mid = (lo + hi + 1) // 2`, and test it against the version built
   from `first_true` on every range up to 50 and every boundary inside it.

## Summary

- When a problem asks for the smallest or largest value that works, and "works" flips only once, binary search over
  the candidate values.
- The loop is lower bound with a check in place of a comparison: about \( \log_2 R \) checks for R candidates.
- Each problem needs three things: a range that surely contains the answer, an exact check, and a reason the check
  is monotone.
- Search for the last true value by searching for the first false one, or round `mid` up.
- For real numbers, halve a fixed number of times; 60 steps reach the precision of a 64-bit float.

## Further Reading

- Steven Halim and Felix Halim, *Competitive Programming 3*, Section 3.3 (binary search the answer).
- Jon Bentley, *Programming Pearls*, 2nd edition, Addison-Wesley, Column 4 (writing correct programs).
- Richard L. Burden and J. Douglas Faires, *Numerical Analysis*, Section 2.1 (the bisection method).
