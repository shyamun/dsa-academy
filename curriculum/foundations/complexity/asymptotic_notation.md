---
title: Big-O, Big-Ω and Big-Θ
level: beginner
minutes: 50
runtime: 0
prerequisites: foundations.complexity.algorithms_intro
visualizations: growth_curves
exercises: dsa.bigo.smallest_n0, dsa.bigo.crossover
---

## Learning Objectives

By the end of this lesson you will be able to:

- Read and write **Big-O** (upper bound), **Big-Ω** (lower bound) and **Big-Θ** (tight bound) statements.
- Prove a statement such as \( 3n^2 + 5n + 2 = O(n^2) \) by finding **witnesses** \( c \) and \( n_0 \).
- Explain why constant factors and lower-order terms are dropped, and when they still matter in practice.
- Order the common growth classes: \( 1, \log n, n, n \log n, n^2, n^3, 2^n, n! \).
- Keep two separate ideas apart: the **case** (best, worst, average) and the **bound** (O, Ω, Θ).

## Prerequisites

- [What Is an Algorithm?](topic:foundations.complexity.algorithms_intro): cost functions \( T(n) \) and counting
  basic operations.
- School algebra: expanding brackets, solving a quadratic inequality, and the idea of a logarithm
  (\( \log_2 8 = 3 \) because \( 2^3 = 8 \)).

## Introduction

In the previous lesson we counted that checking every pair of \( n \) values makes \( n(n-1)/2 \) comparisons. Exact
counts like that are useful, but they quickly become messy. One version of a loop might make \( 3n^2 + 5n + 2 \)
operations and a tidier version \( 2n^2 + 7 \). What we really want to say is shorter: **both grow like
\( n^2 \)**. Double the input and the work roughly quadruples.

**Asymptotic notation** is the language for that statement. "Asymptotic" means "as \( n \) becomes large". The
notation keeps the part of a cost function that decides its growth, the **dominant term**, and throws away the rest:

- \( 3n^2 + 5n + 2 \) is \( \Theta(n^2) \).
- \( 1000n + 50 \) is \( \Theta(n) \).
- \( 4 \log_2 n + 9 \) is \( \Theta(\log n) \).

This lesson makes that precise. You will see the formal definitions, prove bounds by finding constants, and learn
the order of the growth classes you will meet in every later lesson.

## Why This Concept Exists

Exact operation counts have three problems.

1. **They depend on what we decide to count.** Count only comparisons, or comparisons and assignments? Each choice
   gives a different formula, but the formulas all share the same dominant term.
2. **Constant factors depend on the machine and language.** The same step can take many times longer in Python than in C.
   Multiplying a cost by a constant does not change how it grows.
3. **For large inputs only the dominant term matters.** Our run shows \( f(n)/n^2 \) for \( f(n) = 3n^2 + 5n + 2 \):
   it is 3.52 at \( n = 10 \), 3.0502 at \( n = 100 \), and 3.0005 at \( n = 10000 \). The \( 5n + 2 \) part fades away.

Growth classes, by contrast, are robust. An \( n^2 \) algorithm stays \( n^2 \) on any computer, in any language,
whatever we count. And differences between classes are enormous. Our table shows that at \( n = 1000 \), \( n \log_2 n \)
is about 9966 while \( n^2 \) is 1,000,000. At \( n = 1000 \), \( 2^n \) has **302 digits**. Choosing the right class
matters far more than shaving a constant.

## Detailed Explanation

### Big-O: an upper bound

\( f(n) = O(g(n)) \) means: **from some point on, \( f \) is at most a constant times \( g \).** In words, \( f \) grows no
faster than \( g \).

The constant \( c \) and the starting point \( n_0 \) are called **witnesses**. To prove a Big-O statement you only have
to exhibit one pair that works.

Example: \( f(n) = 3n^2 + 5n + 2 \) is \( O(n^2) \).

- With \( c = 10 \): for \( n \ge 1 \), \( 5n \le 5n^2 \) and \( 2 \le 2n^2 \), so \( f(n) \le 10n^2 \). Witnesses
  \( c = 10, n_0 = 1 \).
- With \( c = 4 \): we need \( 3n^2 + 5n + 2 \le 4n^2 \), that is \( n^2 - 5n - 2 \ge 0 \). The positive root is
  about 5.372, so it holds from \( n_0 = 6 \). Our run confirms that the smallest \( n_0 \) for \( c = 4 \) is 6, and for
  \( c = 5 \) it is 3.
- With \( c = 3 \) no \( n_0 \) works, because \( 3n^2 + 5n + 2 > 3n^2 \) for every \( n \). The search in the
  Python Implementation returns `-1` (none) for \( c = 3 \).

A smaller \( c \) needs a larger \( n_0 \). Big-O only asks that **some** pair exists.

[[figure:complexity.big_o_witness|f(n) = 3n² + 5n + 2 stays below 4n² from n₀ = 6 on, and always above 3n². So f is O(n²) and Ω(n²), hence Θ(n²).]]

### Big-Ω: a lower bound

\( f(n) = \Omega(g(n)) \) means: **from some point on, \( f \) is at least a positive constant times \( g \).** \( f \)
grows at least as fast as \( g \). For our \( f \): \( 3n^2 + 5n + 2 \ge 3n^2 \) for all \( n \ge 1 \), so
\( f(n) = \Omega(n^2) \) with \( c = 3, n_0 = 1 \).

### Big-Θ: a tight bound

\( f(n) = \Theta(g(n)) \) means **both** \( O(g(n)) \) and \( \Omega(g(n)) \): \( f \) is squeezed between two constant
multiples of \( g \). Our \( f \) is \( \Theta(n^2) \), because \( 3n^2 \le f(n) \le 4n^2 \) for \( n \ge 6 \).

Θ is the most informative statement. When people say "binary search is O(log n)", they usually mean the tight
Θ(log n) worst case; Big-O is used loosely in conversation. In an interview, say "Θ" or "tight" when you mean it.

### What is a bound **not** saying?

- **O is not "the worst case".** O is an upper bound on **some** function. You can give an upper bound on the best
  case, the worst case or the average case.
- **O is not tight by default.** \( n = O(n^2) \) is true, just not useful. Linear search is \( O(n^2) \) as well,
  and \( O(n) \), and \( \Theta(n) \) in the worst case.
- **The equals sign is a convention.** \( f(n) = O(g(n)) \) really means "\( f \) belongs to the set \( O(g(n)) \)".
  It is not symmetric: \( n = O(n^2) \) but \( n^2 \ne O(n) \).

### The growth classes

From slowest to fastest growing, these are the classes you will meet constantly:

| Class | Name | Typical example |
|---|---|---|
| \( 1 \) | constant | index a list, push onto a stack |
| \( \log n \) | logarithmic | binary search |
| \( n \) | linear | scan a list once |
| \( n \log n \) | linearithmic | merge sort, heapsort |
| \( n^2 \) | quadratic | compare every pair |
| \( n^3 \) | cubic | naive matrix multiplication |
| \( 2^n \) | exponential | try every subset |
| \( n! \) | factorial | try every ordering |

[[figure:complexity.growth_rates|The common growth functions on the same axes for n from 1 to 20. 2ⁿ soon leaves the chart.]]

### Best, average and worst case

A **case** chooses which inputs of size \( n \) we look at. A **bound** describes how the resulting count grows. They
are independent. For linear search on 1000 values our run counts:

- best case (target in the first position): **1** comparison, which is \( \Theta(1) \);
- worst case (target absent): **1000** comparisons, \( \Theta(n) \);
- average over all 1000 present targets: **500.5** comparisons, which is \( (n + 1)/2 \), still \( \Theta(n) \).

Unless someone says otherwise, a complexity claim in this course means the **worst case**: it is a guarantee that
holds for every input.

## Intuition

Imagine zooming out on a graph of the cost functions. At \( n = 5 \) the curves of \( 100n \) and \( n^2 \) look
nothing like their classes: \( 100n = 500 \) is far above \( n^2 = 25 \). Keep zooming out. Our run shows that \( n^2 \)
overtakes \( 100n \) at \( n = 101 \), and from then on it stays ahead and the gap keeps growing. Zoomed far enough
out, every \( n^2 \) curve sits above every linear curve, whatever the constants.

Big-O is a statement about that zoomed-out picture.

- The **constant \( c \)** absorbs differences such as "C is 30 times faster than Python".
- The **threshold \( n_0 \)** says "small inputs do not count". Behaviour on small inputs is real, but it is a
  separate question.

A useful rule of thumb: **look at the dominant term and drop its coefficient.**

- \( 7n^3 + 100n^2 \) becomes \( n^3 \).
- \( n + \log n \) becomes \( n \).
- \( 2^n + n^{10} \) becomes \( 2^n \). This one surprises people: for small \( n \), \( n^{10} \) is much larger, but
  every exponential eventually overtakes every polynomial.

## Mathematical Foundation

For functions \( f, g \) from the positive integers to the non-negative reals:

$$f(n) = O(g(n)) \iff \exists\, c > 0,\ n_0 \ge 1 : \forall n \ge n_0,\ f(n) \le c \cdot g(n)$$

$$f(n) = \Omega(g(n)) \iff \exists\, c > 0,\ n_0 \ge 1 : \forall n \ge n_0,\ f(n) \ge c \cdot g(n)$$

$$f(n) = \Theta(g(n)) \iff f(n) = O(g(n)) \ \mathrm{and}\ f(n) = \Omega(g(n))$$

Two stricter relatives exist. **Little-o**, \( f = o(g) \), means \( f/g \to 0 \): \( f \) grows strictly slower.
**Little-ω**, \( f = \omega(g) \), means \( f/g \to \infty \).

A **limit test** is often the quickest proof. If the limit below exists:

$$\lim_{n \to \infty} \frac{f(n)}{g(n)} = L$$

- \( 0 < L < \infty \) gives \( f = \Theta(g) \);
- \( L = 0 \) gives \( f = O(g) \) but not \( \Omega(g) \);
- \( L = \infty \) gives \( f = \Omega(g) \) but not \( O(g) \).

For \( f(n) = 3n^2 + 5n + 2 \) and \( g(n) = n^2 \) the ratio tends to 3. Our run prints 3.52, 3.0502, 3.005002 and
3.0005 for \( n = 10, 100, 1000, 10000 \).

**Useful facts.**

- **Sum rule:** \( O(f) + O(g) = O(\max(f, g)) \). Two loops in sequence cost as much as the larger one.
- **Product rule:** \( O(f) \cdot O(g) = O(f \cdot g) \). A loop of \( n \) iterations whose body costs \( O(n) \) costs
  \( O(n^2) \).
- **Bases of logarithms do not matter:** \( \log_a n = \log_b n / \log_b a \), a constant multiple. So we write
  \( O(\log n) \) with no base.
- **Polynomials:** \( a_k n^k + \cdots + a_1 n + a_0 = \Theta(n^k) \) when \( a_k > 0 \).

## Mathematical Derivation

**Claim 1: \( 3n^2 + 5n + 2 = O(n^2) \).** For \( n \ge 1 \) we have \( n \le n^2 \) and \( 1 \le n^2 \), so

$$3n^2 + 5n + 2 \le 3n^2 + 5n^2 + 2n^2 = 10n^2$$

Witnesses: \( c = 10, n_0 = 1 \). The same trick proves that every polynomial with a positive leading coefficient
\( a_k \) is \( O(n^k) \): bound each \( |a_i| n^i \) by \( |a_i| n^k \) and take \( c \) as the sum of the \( |a_i| \).

**Claim 2: \( 3n^2 + 5n + 2 = \Omega(n^2) \).** All terms are non-negative, so \( 3n^2 + 5n + 2 \ge 3n^2 \) for
\( n \ge 1 \). Witnesses \( c = 3, n_0 = 1 \). Together with Claim 1 this gives \( \Theta(n^2) \).

**Claim 3: \( n^2 \ne O(n) \).** Suppose witnesses \( c, n_0 \) existed, so \( n^2 \le cn \) for all \( n \ge n_0 \).
Dividing by \( n \) gives \( n \le c \) for all \( n \ge n_0 \). That fails for any \( n > \max(c, n_0) \). Our run
checks the first such \( n \) for \( c = 10 \), \( 1000 \) and \( 10^6 \): each time \( n^2 > cn \). Showing a few values
is not the proof; the division argument is.

**Claim 4: \( \log_2 n = O(n) \).** By induction, \( n \le 2^n \) for all \( n \ge 1 \): it holds at \( n = 1 \), and
\( n + 1 \le 2n \le 2 \cdot 2^n = 2^{n+1} \). Taking \( \log_2 \) of both sides gives \( \log_2 n \le n \), with
\( c = 1, n_0 = 1 \).

**Where the crossover sits.** \( 100n < n^2 \) exactly when \( n > 100 \), so the first integer is 101, which matches
the run. Against \( n \log_2 n \) the crossover comes much later: \( n^2 > 100 n \log_2 n \) first holds at
\( n = 997 \) in our run. Large constants delay a better growth class; they never stop it from winning.

## Diagrams

How Θ squeezes a function between two multiples of \( g \). Values from the definitions for
\( f(n) = 3n^2 + 5n + 2 \):

```text
   n      3n^2    f(n)    4n^2      3n^2 <= f(n) <= 4n^2 ?
   1         3      10       4      no  (upper bound fails: n < n0)
   5        75     102     100      no  (upper bound fails: n < n0)
   6       108     140     144      yes  <- n0 = 6
  10       300     352     400      yes
 100     30000   30502   40000      yes
```

How the case and the bound combine, for linear search on n values:

```text
            case chosen          count          bound on that count
            ------------         --------       -------------------
 inputs ->  best  (first)   ->   1          ->  Theta(1)
 of size    average         ->   (n+1)/2    ->  Theta(n)
 n          worst (absent)  ->   n          ->  Theta(n)
```

Ordering of the growth classes (each one is little-o of the next):

```text
 1  <<  log n  <<  sqrt(n)  <<  n  <<  n log n  <<  n^2  <<  n^3  <<  2^n  <<  n!
 slow growth (good)                                                  fast growth (bad)
```

## Python Implementation

The program prints every number used in this lesson: the growth table, the witnesses for \( 3n^2 + 5n + 2 \), the
ratio test, the crossovers and the three cases of linear search. Checking an inequality up to a limit is evidence,
not proof; the algebra in the previous section is the proof.

```python
import math

# 1. How fast common functions grow.
def digits_of_power_of_two(n):
    """Number of decimal digits of 2**n, without building the huge number."""
    return math.floor(n * math.log10(2)) + 1

print(f"{'n':>9} {'log2 n':>8} {'n log2 n':>12} {'n^2':>16} {'n^3':>20} {'digits of 2^n':>14}")
for n in (10, 100, 1000, 1_000_000):
    print(f"{n:>9} {math.log2(n):>8.1f} {n * math.log2(n):>12.0f} {n**2:>16} {n**3:>20} "
          f"{digits_of_power_of_two(n):>14}")

# 2. Big-O witnesses for f(n) = 3n^2 + 5n + 2 and g(n) = n^2.
def f(n):
    return 3 * n * n + 5 * n + 2

def smallest_n0(f, g, c, limit):
    """Smallest n0 with f(n) <= c*g(n) for every n in n0..limit, or -1 if there is none.
    Checking up to a limit is evidence; the lesson's algebra proves it for all n."""
    n0 = -1
    for n in range(limit, 0, -1):     # walk down while the inequality keeps holding
        if f(n) <= c * g(n):
            n0 = n
        else:
            break
    return n0

for c in (3, 4, 5, 10):
    print(f"c = {c:>2}: smallest n0 up to 10^5 is {smallest_n0(f, lambda n: n * n, c, 100_000)}")
print("root of n^2 - 5n - 2 = 0:", round((5 + math.sqrt(33)) / 2, 3))

# The squeeze 3n^2 <= f(n) <= 4n^2 at a few sizes.
for n in (1, 5, 6, 10, 100):
    print(f"n = {n:>3}: 3n^2 = {3 * n * n:>5}  f(n) = {f(n):>5}  4n^2 = {4 * n * n:>5}  "
          f"squeezed: {3 * n * n <= f(n) <= 4 * n * n}")

# 3. The ratio f(n) / n^2 settles at the leading coefficient 3.
for n in (10, 100, 1000, 10_000):
    print(f"f({n}) / {n}^2 = {f(n) / n**2:.6f}")

# 4. n^2 is not O(n): for any c, n^2 > c*n as soon as n > c.
for c in (10, 1000, 10**6):
    n = c + 1
    print(f"c = {c}: at n = {n}, n^2 = {n * n} > c*n = {c * n}: {n * n > c * n}")

# 5. Constants matter for small n: 100n versus n^2, and 100 n log2 n versus n^2.
for n in (5, 100, 101):
    print(f"n = {n}: 100n = {100 * n}, n^2 = {n * n}")
first = next(n for n in range(1, 10**6) if n * n > 100 * n)
print("n^2 first exceeds 100n at n =", first)
first = next(n for n in range(2, 10**6) if n * n > 100 * n * math.log2(n))
print("n^2 first exceeds 100 n log2 n at n =", first)

# 6. Best, worst and average case of linear search.
def comparisons_to_find(nums, target):
    for count, x in enumerate(nums, start=1):
        if x == target:
            return count
    return len(nums)

nums = list(range(1000))
print("best case (target first):", comparisons_to_find(nums, 0))
print("worst case (target absent):", comparisons_to_find(nums, -1))
average = sum(comparisons_to_find(nums, t) for t in nums) / len(nums)
print("average over every present target:", average)
```

Output of this program:

```text
        n   log2 n     n log2 n              n^2                  n^3  digits of 2^n
       10      3.3           33              100                 1000              4
      100      6.6          664            10000              1000000             31
     1000     10.0         9966          1000000           1000000000            302
  1000000     19.9     19931569    1000000000000  1000000000000000000         301030
c =  3: smallest n0 up to 10^5 is -1
c =  4: smallest n0 up to 10^5 is 6
c =  5: smallest n0 up to 10^5 is 3
c = 10: smallest n0 up to 10^5 is 1
root of n^2 - 5n - 2 = 0: 5.372
n =   1: 3n^2 =     3  f(n) =    10  4n^2 =     4  squeezed: False
n =   5: 3n^2 =    75  f(n) =   102  4n^2 =   100  squeezed: False
n =   6: 3n^2 =   108  f(n) =   140  4n^2 =   144  squeezed: True
n =  10: 3n^2 =   300  f(n) =   352  4n^2 =   400  squeezed: True
n = 100: 3n^2 = 30000  f(n) = 30502  4n^2 = 40000  squeezed: True
f(10) / 10^2 = 3.520000
f(100) / 100^2 = 3.050200
f(1000) / 1000^2 = 3.005002
f(10000) / 10000^2 = 3.000500
c = 10: at n = 11, n^2 = 121 > c*n = 110: True
c = 1000: at n = 1001, n^2 = 1002001 > c*n = 1001000: True
c = 1000000: at n = 1000001, n^2 = 1000002000001 > c*n = 1000001000000: True
n = 5: 100n = 500, n^2 = 25
n = 100: 100n = 10000, n^2 = 10000
n = 101: 100n = 10100, n^2 = 10201
n^2 first exceeds 100n at n = 101
n^2 first exceeds 100 n log2 n at n = 997
best case (target first): 1
worst case (target absent): 1000
average over every present target: 500.5
```

## Step-by-Step Code Explanation

1. **`digits_of_power_of_two`** avoids building \( 2^n \) for \( n = 10^6 \). The number of decimal digits of a positive
   integer \( x \) is \( \lfloor \log_{10} x \rfloor + 1 \), and \( \log_{10} 2^n = n \log_{10} 2 \). (Recent Python versions also
   refuse by default to convert integers with thousands of digits to strings, so `len(str(2**n))` would fail for
   large \( n \).)
2. **The growth table** prints each function at \( n = 10, 100, 1000, 10^6 \). Read it by rows: at \( n = 10^6 \) the
   \( \log_2 n \) column is about 20 while \( n^3 \) is \( 10^{18} \).
3. **`smallest_n0`** searches **downwards** from `limit`. It records each \( n \) where \( f(n) \le c\,g(n) \) and stops at
   the first failure. The last recorded value is the smallest \( n_0 \) from which the inequality holds all the way
   to `limit`. Scanning upwards and stopping at the first success would be wrong, because an inequality can hold,
   fail, and hold again.
4. **The witness search** tries \( c = 3, 4, 5, 10 \) with \( g(n) = n^2 \). It returns `-1` for \( c = 3 \), because
   \( f(n) > 3n^2 \) always. It returns 6, 3 and 1 for the others.
5. **The ratio loop** shows \( f(n)/n^2 \) approaching 3, which is the limit test in action.
6. **`n^2` is not O(n)**: for each \( c \) the program checks \( n = c + 1 \), where \( n^2 = (c + 1)n > cn \).
7. **Crossovers** use `next(...)` over a generator to find the first \( n \) where the quadratic cost exceeds the other.
8. **Linear search** returns how many comparisons it made. Averaging over all 1000 present targets gives
   \( (1 + 2 + \cdots + 1000)/1000 = 500.5 \).

## Practical Examples

**Example 1: simplify cost formulas.**

- \( 5n^3 + 2n^2 + 7 = \Theta(n^3) \).
- \( 4n + 3\log_2 n = \Theta(n) \).
- \( n^2 + 2^n = \Theta(2^n) \).
- \( 1000 = \Theta(1) \).
- \( \log_2(n^2) = 2\log_2 n = \Theta(\log n) \).
- \( \log_2(2^n) = n = \Theta(n) \).

**Example 2: true or false?**

- \( n = O(n^2) \): **true**, though loose.
- \( n^2 = O(n) \): **false** (Claim 3).
- \( 2^{n+1} = O(2^n) \): **true**, because \( 2^{n+1} = 2 \cdot 2^n \).
- \( 2^{2n} = O(2^n) \): **false**, because \( 2^{2n} / 2^n = 2^n \) grows without limit.

**Example 3: comparing two real algorithms.** Algorithm A costs about \( 100n \) steps and B about \( n^2 \) steps. B is
cheaper below \( n = 100 \), they tie at \( n = 100 \), and A is cheaper from \( n = 101 \) on. If your inputs never
exceed 50 items, B may be the better choice. This is exactly the second coding challenge.

## Real-World Applications

- **Choosing a data structure.** "Membership test: list O(n), set O(1) on average" is a Big-O statement, and it
  decides whether a duplicate filter over a million records takes seconds or hours.
- **Library documentation** states complexities in this notation. The Python wiki's *TimeComplexity* page lists
  `list.append` as O(1) amortised and `list.insert` as O(n).
- **Capacity planning.** If a report is \( \Theta(n^2) \) and the data will grow tenfold, expect about a hundredfold
  slowdown, not tenfold.
- **Security.** Cryptography relies on attacks that cost exponential time in the key length. Adding one bit to a key
  doubles the work of a brute-force attack.
- **Interviews.** Every interview solution is expected to come with its time and space complexity in this notation.

## Common Mistakes

- **Mixing up the case and the bound.** "Worst case is O, best case is Ω" is a myth. Each case has its own O, Ω and
  Θ.
- **Keeping constants.** \( O(2n) \) and \( O(n/2) \) are just \( O(n) \). Writing \( O(2n) \) is not wrong, but it
  shows the notation has not been understood.
- **Dropping a term that is not lower-order.** In \( O(n + m) \) with two independent inputs, neither term can be
  dropped: either could be the larger one.
- **Treating O as tight.** "Binary search is O(n)" is true but misleading. Give the tightest bound you can prove.
- **Believing small-n behaviour.** A quadratic method can beat a linear one on 10 items. Big-O says nothing about a
  fixed small size.
- **Wrong log arithmetic.** \( \log(n^2) = 2 \log n \) is \( \Theta(\log n) \), but \( (\log n)^2 \) is a larger class.
  \( 2^{\log_2 n} = n \).

## Limitations

- **Constants are invisible.** An \( O(n \log n) \) algorithm with a huge constant can lose to an \( O(n^2) \) one on
  every input you will ever see. Our run shows \( n^2 \) first exceeding \( 100 n \log_2 n \) only at \( n = 997 \).
- **Only growth for large n.** Real programs often work on small inputs, where lower-order terms and constants
  decide.
- **The model ignores the hardware.** Two \( \Theta(n) \) scans can differ greatly in speed because one reads memory in
  order and the other jumps around (cache effects).
- **Worst case can be pessimistic.** An algorithm whose worst case is rare may be best in practice. Average-case
  analysis needs an assumption about the input distribution, which may not hold.
- **Not every pair of functions is comparable.** For \( f(n) = n \) and \( g(n) = n^{1 + \sin n} \) neither is O of the
  other. Such cases are rare in practice but show that the classes are not a perfect line.

## Comparison with Related Concepts

| Notation | Meaning | Analogy | Example |
|---|---|---|---|
| \( O(g) \) | grows no faster than \( g \) | \( \le \) | \( 3n^2 + 5n = O(n^2) \), also \( O(n^3) \) |
| \( \Omega(g) \) | grows at least as fast as \( g \) | \( \ge \) | \( 3n^2 + 5n = \Omega(n^2) \), also \( \Omega(n) \) |
| \( \Theta(g) \) | grows at the same rate as \( g \) | \( = \) | \( 3n^2 + 5n = \Theta(n^2) \) only |
| \( o(g) \) | grows strictly slower than \( g \) | \( < \) | \( n = o(n^2) \) |
| \( \omega(g) \) | grows strictly faster than \( g \) | \( > \) | \( n^2 = \omega(n) \) |

- **Asymptotic notation versus exact counts.** The previous lesson's exact count \( n(n-1)/2 \) carries more detail;
  \( \Theta(n^2) \) carries only the growth. Use exact counts to compare algorithms of the same class.
- **Asymptotic notation versus benchmarks.** Benchmarks measure real time on real inputs and include constants and
  hardware effects; [Measuring Performance](topic:foundations.python_for_dsa.benchmarking) shows how to check a
  Big-O claim with a doubling experiment.
- **Amortised bounds** describe the average cost per operation over a sequence of operations, not over random inputs.
  See [Amortized Analysis](topic:foundations.complexity.amortized_analysis).

## Interview Questions

1. **What is the difference between O, Ω and Θ?** O is an upper bound, Ω a lower bound and Θ both at once, each up
   to a constant factor and for all large \( n \). Θ is the tight description of growth.
2. **Is binary search O(n)?** Yes, technically, because \( \log n \le n \). But its tight worst-case bound is
   \( \Theta(\log n) \), and that is what you should state.
3. **Why do we drop constants?** They depend on the machine, the language and what we count, while the growth class
   does not. For large inputs the class decides; for small inputs, measure.
4. **Is \( O(n + m) \) the same as \( O(n) \)?** Only if \( m = O(n) \). With two independent sizes, such as a graph's
   vertices and edges, keep both.

## Mini Assignment

1. Prove, by finding witnesses, that \( 7n + 20 = O(n) \). Find the smallest \( n_0 \) for \( c = 8 \), then check it
   with `smallest_n0`.
2. Put these in increasing order of growth and justify each step: \( n^{1.5} \), \( n \log_2 n \), \( 2^{n/2} \),
   \( (\log_2 n)^3 \), \( n! \), \( 100n \).
3. Use the limit test to classify \( f(n) = n \log_2 n \) against \( g(n) = n^{1.5} \). Then print \( f(n)/g(n) \) for
   \( n = 10^2, 10^4, 10^6, 10^8 \) and describe what you see.
4. Find the first \( n \) at which \( 2^n \) exceeds \( n^{10} \) once and for all. (Hint: \( 2^n \) also beats
   \( n^{10} \) at \( n = 1 \). Explain why that does not count.)

## Summary

- \( f = O(g) \): from some \( n_0 \) on, \( f \le c \cdot g \). \( f = \Omega(g) \): \( f \ge c \cdot g \). \( f = \Theta(g) \):
  both.
- Prove a bound by exhibiting witnesses. For \( 3n^2 + 5n + 2 \le c\,n^2 \) our run found \( n_0 = 6 \) for \( c = 4 \),
  \( n_0 = 1 \) for \( c = 10 \), and none for \( c = 3 \).
- Drop constants and lower-order terms: the ratio \( f(n)/n^2 \) went 3.52, 3.0502, 3.005002, 3.0005.
- Growth classes: \( 1 < \log n < n < n \log n < n^2 < n^3 < 2^n < n! \). At \( n = 1000 \), \( 2^n \) has 302 digits.
- Cases (best, average, worst) and bounds (O, Ω, Θ) are independent. Linear search on 1000 items: 1, 500.5 and
  1000 comparisons.
- Constants still matter for small inputs: \( n^2 \) stays below \( 100n \) until \( n = 101 \).
- Next: [Analysing Running Time](topic:foundations.complexity.time_complexity) applies these tools to real loops.

## Further Reading

- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 4th
  edition, MIT Press, 2022. Chapter 3, "Characterizing Running Times".
- Donald E. Knuth, "Big Omicron and Big Omega and Big Theta", *ACM SIGACT News* 8(2), 1976. The paper that fixed the
  modern meaning of Ω and Θ.
- Robert Sedgewick and Kevin Wayne, *Algorithms*, 4th edition, Addison-Wesley, 2011. Section 1.4, "Analysis of
  Algorithms", including doubling experiments.
- Python wiki, *TimeComplexity*: [wiki.python.org/moin/TimeComplexity](https://wiki.python.org/moin/TimeComplexity)
