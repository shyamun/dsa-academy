---
title: GCD, LCM and Primes
level: intermediate
minutes: 50
runtime: 0
prerequisites: foundations.complexity.time_complexity, foundations.recursion.recursion_basics
visualizations:
exercises: dsa.nt.gcd, dsa.nt.prime_counts, dsa.nt.factorise
---

## Learning Objectives

By the end of this lesson you will be able to:

- Compute the **greatest common divisor** with Euclid's algorithm, and explain why it takes so few steps.
- Compute the **least common multiple** from the GCD without making huge intermediate numbers.
- Test whether a number is **prime** with trial division up to its square root.
- List every prime up to \( n \) with the **Sieve of Eratosthenes**, and say why it costs \( O(n \log \log n) \).
- **Factorise** a number into primes, and use the factorisation to count its divisors.

## Prerequisites

- [Analysing Running Time](topic:foundations.complexity.time_complexity): counting the steps a loop makes.
- [Recursion Basics](topic:foundations.recursion.recursion_basics): Euclid's algorithm is a one-line recursion.
- Python's `%` (remainder) and `//` (whole-number division) operators.

## Introduction

Many algorithm problems hide a little number theory. Reduce a fraction, find when two repeating events line up,
count the primes below a million, split a number into prime factors. Each has a slow obvious answer and a fast
classic one.

This lesson covers four of the classics:

- **Euclid's algorithm** for the greatest common divisor (GCD), about 2,300 years old and still the fastest simple
  method.
- The **least common multiple** (LCM), which follows from the GCD.
- **Trial division** up to the square root, for testing primes and factorising.
- The **Sieve of Eratosthenes**, which finds every prime up to \( n \) at once.

Python already has `math.gcd`, `math.lcm` and `math.isqrt`. Knowing how they work tells you what they cost, and
interviews often ask you to write them.

## Why This Concept Exists

The direct approach to each problem is slow in a way that matters:

- **GCD by trying every candidate** from \( \min(a, b) \) down to 1 takes up to a million steps for six-digit numbers.
  Euclid takes at most 30.
- **Primality by trying every divisor** from 2 to \( n - 1 \) takes a million divisions for a prime near a million.
  Stopping at the square root takes a thousand.
- **Testing each number separately** to list the primes up to a million repeats work. The sieve shares it, and does
  about two crossings per number.

These savings turn "too slow" into "instant", and they come up in hashing, cryptography, scheduling and in
problems about fractions, cycles and divisibility.

## Detailed Explanation

### Divisibility

\( d \) **divides** \( a \), written \( d \mid a \), when \( a = d \cdot k \) for a whole number \( k \). In Python,
`a % d == 0`. The **greatest common divisor** \( \gcd(a, b) \) is the largest number dividing both. By convention
\( \gcd(a, 0) = a \).

### Euclid's algorithm

The key fact: a number divides both \( a \) and \( b \) exactly when it divides both \( b \) and \( a \bmod b \).
So the pair \( (a, b) \) can be replaced by \( (b, a \bmod b) \) without changing the GCD:

$$ \gcd(a, b) = \gcd(b,\ a \bmod b), \qquad \gcd(a, 0) = a $$

The second number shrinks every step, so the loop ends. For 1071 and 462: \( 1071 = 2 \cdot 462 + 147 \), then
\( 462 = 3 \cdot 147 + 21 \), then \( 147 = 7 \cdot 21 + 0 \). The GCD is 21, after three steps.

```python-norun
def gcd(a, b):
    while b:
        a, b = b, a % b
    return a
```

Euclid's own version subtracted the smaller number from the larger instead of taking a remainder. That is correct,
but one remainder step can replace a huge number of subtractions: \( \gcd(10^6, 3) \) needs 2 remainder steps and
333,335 subtractions.

### Least common multiple

The **least common multiple** \( \mathrm{lcm}(a, b) \) is the smallest positive number both divide. It follows from
the GCD:

$$ \mathrm{lcm}(a, b) = \frac{a \cdot b}{\gcd(a, b)} $$

Write it as `a // gcd(a, b) * b`. Dividing first keeps the intermediate number small, which matters in languages
with fixed-size integers. For several numbers, fold: \( \mathrm{lcm}(a, b, c) = \mathrm{lcm}(\mathrm{lcm}(a, b), c) \).

### Primes and trial division

A **prime** is a whole number above 1 whose only divisors are 1 and itself. 0 and 1 are not prime. To test \( n \),
try divisors \( d = 2, 3, 4, \dots \), but **only while \( d \cdot d \le n \)**. If \( n = x \cdot y \) with
\( x \le y \), then \( x \cdot x \le x \cdot y = n \), so any factorisation has a factor no larger than \( \sqrt{n} \).
If none is found by then, \( n \) is prime.

Write the bound as `d * d <= n`, or use `math.isqrt(n)`, which is exact for any size. `int(n ** 0.5)` goes through
a float and can be wrong for numbers above about \( 2^{52} \).

### The Sieve of Eratosthenes

To list all primes up to \( n \), start with every number marked "maybe prime". Take the smallest unmarked number
\( p \) (it is prime) and cross out its multiples. Repeat. Two details make it fast:

1. Start crossing out at \( p^2 \). A smaller multiple \( kp \) with \( k < p \) has a smaller prime factor and is
   already crossed out.
2. Stop once \( p^2 > n \). Every composite number up to \( n \) has a prime factor no larger than \( \sqrt{n} \).

The sieve uses \( O(n) \) memory for the marks. For \( n = 10^6 \) it makes 2,122,048 crossings, about two per number.

### Prime factorisation

Every whole number above 1 is a product of primes in exactly one way, up to order: \( 360 = 2^3 \cdot 3^2 \cdot 5 \)
(the **fundamental theorem of arithmetic**). Trial division finds it: divide out 2 as often as it goes, then 3, then
4 (which no longer divides, since the 2s are gone), and so on while \( d \cdot d \le n \). Whatever is left above 1
is a prime.

With many numbers to factorise, a **smallest-prime-factor table** is faster. A sieve stores, for every \( k \le n \),
its smallest prime factor. Factorising \( k \) is then just repeated lookup and division, one step per prime factor.

### Counting divisors

If \( n = p_1^{e_1} p_2^{e_2} \cdots p_r^{e_r} \), a divisor picks each exponent between 0 and \( e_i \)
independently:

$$ d(n) = \prod_{i=1}^{r} (e_i + 1), \qquad \sigma(n) = \prod_{i=1}^{r} \frac{p_i^{e_i + 1} - 1}{p_i - 1} $$

\( d(n) \) counts the divisors and \( \sigma(n) \) adds them up. For \( 360 = 2^3 \cdot 3^2 \cdot 5 \),
\( d = 4 \cdot 3 \cdot 2 = 24 \).

## Intuition

**Euclid as tiling.** Picture a 1071 by 462 rectangle. Cut off as many 462 by 462 squares as fit (two). The
leftover strip is 462 by 147: cut 147 by 147 squares from it (three), leaving 147 by 21, which 21 by 21 squares tile
exactly. The side of the last square, 21, tiles every rectangle before it, so it divides both 1071 and 462.

**The square root bound as a pairing.** Divisors of \( n \) come in pairs \( (d, n/d) \). One member of each pair is
at most \( \sqrt{n} \). For 36: (1, 36), (2, 18), (3, 12), (4, 9), (6, 6). Checking up to 6 sees every pair.

**The sieve as sharing work.** Testing each number separately asks "does 2 divide it? does 3?" again and again.
The sieve asks each prime once, "which numbers do you divide?", and answers by jumping in steps of \( p \).

## Mathematical Foundation

**Why Euclid is correct.** Let \( a = qb + r \) with \( r = a \bmod b \). If \( d \mid a \) and \( d \mid b \), then
\( d \mid a - qb = r \). If \( d \mid b \) and \( d \mid r \), then \( d \mid qb + r = a \). So the pairs
\( (a, b) \) and \( (b, r) \) have exactly the same common divisors, and the same greatest one.

**GCD, LCM and exponents.** Write \( a = \prod p^{\alpha_p} \) and \( b = \prod p^{\beta_p} \). Then

$$ \gcd(a, b) = \prod p^{\min(\alpha_p, \beta_p)}, \qquad \mathrm{lcm}(a, b) = \prod p^{\max(\alpha_p, \beta_p)} $$

and since \( \min + \max = \alpha_p + \beta_p \), their product is \( a \cdot b \).

**The sum of reciprocals of primes.** The sieve's cost depends on \( \sum_{p \le x} 1/p \), which grows like
\( \ln \ln x \) plus a constant (Mertens' second theorem). This grows so slowly that \( \ln \ln n \) is under 3 for
every \( n \) up to \( e^{20} \), about 485 million.

## Mathematical Derivation

**Euclid takes \( O(\log \min(a, b)) \) steps.** Take one step from \( (a, b) \) with \( a \ge b \) to
\( (b, r) \). If \( b \le a/2 \), then \( r < b \le a/2 \). If \( b > a/2 \), then \( r = a - b < a/2 \). Either way,
two steps later the first number is below half of \( a \). Halving can happen only \( \log_2 a \) times, so there
are at most \( 2 \log_2 a + 1 \) steps.

The worst inputs are consecutive Fibonacci numbers, where every quotient is 1 and the numbers shrink as slowly as
possible. **Lamé's theorem** (1844) turns this into a bound: the number of steps is at most 5 times the number of
decimal digits of the smaller number. The program finds the worst pair below 1000, (987, 610), which are Fibonacci
numbers, and checks the bound for larger Fibonacci pairs.

**Trial division takes \( O(\sqrt{n}) \) divisions.** At most \( \lfloor \sqrt{n} \rfloor - 1 \) values of \( d \) are
tried. For the prime 1,000,003, \( \lfloor \sqrt{n} \rfloor = 1000 \), so 999 divisions, against 1,000,001 when every
\( d \) up to \( n - 1 \) is tried.

**The sieve makes about \( n \ln \ln n \) crossings.** The prime \( p \) crosses out \( p^2, p^2 + p, \dots \), about
\( (n - p^2)/p + 1 \le n/p \) numbers. Adding over the primes up to \( \sqrt{n} \):

$$ \sum_{p \le \sqrt{n}} \frac{n}{p} \approx n \left( \ln \ln \sqrt{n} + M \right) = n \left( \ln \ln n - \ln 2 + M \right) $$

where \( M \approx 0.2615 \) is the Meissel–Mertens constant. The constant term does not change as \( n \) grows, so
each time \( n \) grows tenfold, crossings divided by \( n \) should rise by about as much as \( \ln \ln n \) does.
The program measures this: rises of 0.287, 0.233 and 0.191 against 0.288, 0.223 and 0.182. The overestimate from
\( n/p \) and the slow convergence explain the small gaps.

**Divisor count.** A divisor of \( p_1^{e_1} \cdots p_r^{e_r} \) is \( p_1^{f_1} \cdots p_r^{f_r} \) with
\( 0 \le f_i \le e_i \): \( e_i + 1 \) choices for each prime, chosen independently, so \( \prod (e_i + 1) \)
divisors. Their sum factors as \( \prod (1 + p_i + \dots + p_i^{e_i}) \), and each bracket is a geometric series
equal to \( (p_i^{e_i + 1} - 1)/(p_i - 1) \).

## Diagrams

Euclid on 1071 and 462, one line per step:

```text
  a      b     a = q*b + r
1071    462    1071 = 2*462 + 147
 462    147     462 = 3*147 +  21
 147     21     147 = 7*21  +   0
  21      0    gcd = 21
```

The sieve up to 30. Each prime crosses out its multiples from its square; `.` marks a crossed-out number:

```text
start:   2  3  4  5  6  7  8  9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30
p = 2:   2  3  .  5  .  7  .  9  . 11  . 13  . 15  . 17  . 19  . 21  . 23  . 25  . 27  . 29  .
p = 3:   2  3  .  5  .  7  .  .  . 11  . 13  .  .  . 17  . 19  .  .  . 23  . 25  .  .  . 29  .
p = 5:   2  3  .  5  .  7  .  .  . 11  . 13  .  .  . 17  . 19  .  .  . 23  .  .  .  .  . 29  .
p = 7:   7 * 7 = 49 > 30, so stop. The numbers left are the primes.
```

Divisor pairs of 36, with the square root at 6:

```text
1 x 36    2 x 18    3 x 12    4 x 9    6 x 6
small side <= 6 = sqrt(36) in every pair
```

## Python Implementation

The program runs Euclid with remainders and with subtraction, traces one run, searches for the slowest pair below
1000 and checks Lamé's bound, computes LCMs, compares trial division to \( n - 1 \) and to \( \sqrt{n} \), runs the
sieve at four sizes, factorises several numbers, counts divisors, and builds a smallest-prime-factor table. Every
number is computed by the code.

```python
import math

# 1. Euclid's algorithm: gcd(a, b) = gcd(b, a mod b), and gcd(a, 0) = a.
def gcd(a, b):
    while b:
        a, b = b, a % b
    return a

def gcd_steps(a, b):
    steps = 0
    while b:
        a, b = b, a % b
        steps += 1
    return a, steps

def gcd_subtract_steps(a, b):        # the original idea: subtract the smaller from the larger
    steps = 0
    while a != b:
        if a > b:
            a -= b
        else:
            b -= a
        steps += 1
    return a, steps

for a, b in ((252, 105), (1071, 462), (10**6, 3)):
    g, s = gcd_steps(a, b)
    g2, s2 = gcd_subtract_steps(a, b)
    assert g == g2 == math.gcd(a, b)
    print(f"gcd({a}, {b}) = {g}: {s} remainder steps, {s2} subtraction steps")

# Trace one run.
a, b = 1071, 462
while b:
    print(f"  {a} = {a // b} * {b} + {a % b}")
    a, b = b, a % b
print(f"  gcd is {a}")

# 2. The worst case: consecutive Fibonacci numbers (Lame's theorem).
fib = [1, 1]
while len(fib) < 41:
    fib.append(fib[-1] + fib[-2])
worst_pair, worst = None, -1
for a in range(1, 1001):
    for b in range(1, a + 1):
        s = gcd_steps(a, b)[1]
        if s > worst:
            worst, worst_pair = s, (a, b)
print(f"most steps for 1 <= b <= a <= 1000: {worst} steps at {worst_pair}")
for k in (10, 20, 40):
    a, b = fib[k], fib[k - 1]
    digits = len(str(b))
    print(f"F({k + 1}) = {a}, F({k}) = {b}: {gcd_steps(a, b)[1]} steps; Lame bound 5 * {digits} digits = {5 * digits}")

# 3. LCM from the GCD.
def lcm(a, b):
    return a // gcd(a, b) * b          # divide first, so the intermediate value stays small

print("lcm(4, 6) =", lcm(4, 6), "| lcm(21, 6) =", lcm(21, 6), "| lcm of 1..20 =", math.lcm(*range(1, 21)))
total = 1
for k in range(1, 21):
    total = lcm(total, k)
assert total == math.lcm(*range(1, 21))

# 4. Primality by trial division: only divisors up to the square root are needed.
def is_prime(n):
    if n < 2:
        return False
    d = 2
    while d * d <= n:
        if n % d == 0:
            return False
        d += 1
    return True

def divisions_naive(n):              # try every d from 2 to n - 1
    count = 0
    for d in range(2, n):
        count += 1
        if n % d == 0:
            break
    return count

def divisions_sqrt(n):
    count, d = 0, 2
    while d * d <= n:
        count += 1
        if n % d == 0:
            break
        d += 1
    return count

for n in (97, 7919, 1_000_003):
    assert is_prime(n)
    print(f"{n} is prime: {divisions_naive(n)} divisions trying every d, {divisions_sqrt(n)} up to sqrt(n) "
          f"(isqrt = {math.isqrt(n)})")

# 5. Sieve of Eratosthenes.
def sieve(n):
    is_p = [True] * (n + 1)
    is_p[0] = is_p[1] = False
    crossings = 0
    p = 2
    while p * p <= n:
        if is_p[p]:
            for m in range(p * p, n + 1, p):   # smaller multiples were crossed out by smaller primes
                is_p[m] = False
                crossings += 1
        p += 1
    return [i for i, v in enumerate(is_p) if v], crossings

primes, _ = sieve(50)
print("primes up to 50:", primes)
prev = None
for n in (10**3, 10**4, 10**5, 10**6):
    ps, c = sieve(n)
    assert all(is_prime(q) for q in ps[-20:])
    ratio, lnln = c / n, math.log(math.log(n))
    rise = "" if prev is None else f" | rise from previous row: {ratio - prev[0]:.3f} vs {lnln - prev[1]:.3f}"
    print(f"n = {n}: {len(ps)} primes, {c} crossings, crossings / n = {ratio:.3f}, ln ln n = {lnln:.3f}{rise}")
    prev = (ratio, lnln)

# 6. Prime factorisation by trial division.
def factorise(n):
    factors = {}
    d = 2
    while d * d <= n:
        while n % d == 0:
            factors[d] = factors.get(d, 0) + 1
            n //= d
        d += 1
    if n > 1:                         # what is left has no factor up to its square root: a prime
        factors[n] = factors.get(n, 0) + 1
    return factors

for n in (360, 9973, 2**10 * 3**5, 600851475143):
    f = factorise(n)
    check = math.prod(p ** e for p, e in f.items())
    assert check == n
    print(f"{n} = " + " * ".join(f"{p}^{e}" if e > 1 else str(p) for p, e in sorted(f.items())))

# 7. Number and sum of divisors from the factorisation.
def divisors_brute(n):
    return [d for d in range(1, n + 1) if n % d == 0]

n = 360
f = factorise(n)
count = math.prod(e + 1 for e in f.values())
total = math.prod((p ** (e + 1) - 1) // (p - 1) for p, e in f.items())
ds = divisors_brute(n)
assert count == len(ds) and total == sum(ds)
print(f"360 has {count} divisors summing to {total}; brute force agrees")

# 8. Smallest prime factor sieve: factorise many numbers fast.
def spf_sieve(n):
    spf = list(range(n + 1))
    p = 2
    while p * p <= n:
        if spf[p] == p:
            for m in range(p * p, n + 1, p):
                if spf[m] == m:
                    spf[m] = p
        p += 1
    return spf

spf = spf_sieve(10**5)
def factor_with_spf(n):
    out = []
    while n > 1:
        out.append(spf[n])
        n //= spf[n]
    return out

steps_total = 0
for n in range(2, 10**5 + 1):
    fs = factor_with_spf(n)
    steps_total += len(fs)
    if n in (360, 99991, 65536):
        print(f"spf factors of {n}: {fs}")
print(f"factorised 2..100000 with the table in {steps_total} divisions in total")
```

Output of this program:

```text
gcd(252, 105) = 21: 3 remainder steps, 5 subtraction steps
gcd(1071, 462) = 21: 3 remainder steps, 11 subtraction steps
gcd(1000000, 3) = 1: 2 remainder steps, 333335 subtraction steps
  1071 = 2 * 462 + 147
  462 = 3 * 147 + 21
  147 = 7 * 21 + 0
  gcd is 21
most steps for 1 <= b <= a <= 1000: 14 steps at (987, 610)
F(11) = 89, F(10) = 55: 9 steps; Lame bound 5 * 2 digits = 10
F(21) = 10946, F(20) = 6765: 19 steps; Lame bound 5 * 4 digits = 20
F(41) = 165580141, F(40) = 102334155: 39 steps; Lame bound 5 * 9 digits = 45
lcm(4, 6) = 12 | lcm(21, 6) = 42 | lcm of 1..20 = 232792560
97 is prime: 95 divisions trying every d, 8 up to sqrt(n) (isqrt = 9)
7919 is prime: 7917 divisions trying every d, 87 up to sqrt(n) (isqrt = 88)
1000003 is prime: 1000001 divisions trying every d, 999 up to sqrt(n) (isqrt = 1000)
primes up to 50: [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
n = 1000: 168 primes, 1411 crossings, crossings / n = 1.411, ln ln n = 1.933
n = 10000: 1229 primes, 16981 crossings, crossings / n = 1.698, ln ln n = 2.220 | rise from previous row: 0.287 vs 0.288
n = 100000: 9592 primes, 193078 crossings, crossings / n = 1.931, ln ln n = 2.443 | rise from previous row: 0.233 vs 0.223
n = 1000000: 78498 primes, 2122048 crossings, crossings / n = 2.122, ln ln n = 2.626 | rise from previous row: 0.191 vs 0.182
360 = 2^3 * 3^2 * 5
9973 = 9973
248832 = 2^10 * 3^5
600851475143 = 71 * 839 * 1471 * 6857
360 has 24 divisors summing to 1170; brute force agrees
spf factors of 360: [2, 2, 2, 3, 3, 5]
spf factors of 65536: [2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2]
spf factors of 99991: [99991]
factorised 2..100000 with the table in 343614 divisions in total
```

## Step-by-Step Code Explanation

1. **`gcd_steps` and `gcd_subtract_steps`** agree with `math.gcd` on all three pairs. The remainder version takes 3,
   3 and 2 steps; the subtraction version takes 5, 11 and 333,335, because it removes one copy of the smaller number
   at a time.
2. **The trace** prints each division \( a = q \cdot b + r \) for 1071 and 462, ending at remainder 0 with GCD 21.
3. **The worst-case search** tries every pair \( 1 \le b \le a \le 1000 \). The slowest, at 14 steps, is (987, 610):
   consecutive Fibonacci numbers. For \( F(41), F(40) \) Euclid takes 39 steps, inside Lamé's bound of
   \( 5 \times 9 = 45 \).
4. **`lcm`** divides by the GCD before multiplying. Folding it over 1 to 20 gives 232792560, the same as
   `math.lcm(*range(1, 21))`.
5. **`divisions_naive` and `divisions_sqrt`** count divisions for three primes. For 1,000,003 that is 1,000,001
   against 999.
6. **`sieve`** returns the primes up to \( n \) and the number of crossings. Up to 50 it finds the 15 primes listed.
   Up to \( 10^6 \) it finds 78498 primes with 2,122,048 crossings, and the rise in crossings per number tracks the
   rise in \( \ln \ln n \).
7. **`factorise`** returns a dictionary of prime to exponent. The product of the factors is checked against the
   original number. 9973 is prime, and 600851475143 splits into four primes.
8. **The divisor formulas** give 24 divisors of 360 summing to 1170, and brute force agrees.
9. **`spf_sieve`** stores the smallest prime factor of every number up to 100,000. Factorising all of 2 to 100,000
   with it takes 343614 divisions in total, one per prime factor counted with repetition.

## Practical Examples

**Example 1: reducing a fraction.** \( 462/1071 \) becomes \( 22/51 \) after dividing both by \( \gcd = 21 \).
Python's `fractions.Fraction` does this on every operation, with `math.gcd`.

**Example 2: when do two cycles line up?** A bus every 12 minutes and a train every 18 minutes, both leaving at
noon, next leave together after \( \mathrm{lcm}(12, 18) = 36 \) minutes.

**Example 3: rotating an array by \( k \).** Moving each item \( k \) places to the right in a list of length
\( n \), one item at a time, splits the positions into \( \gcd(n, k) \) separate cycles. The "juggling" rotation
algorithm walks each cycle once.

**Example 4: many prime questions.** "How many primes are at most \( q \)?" for 100,000 values of \( q \): sieve once
to the largest \( q \), keep a running count, and answer each query by a lookup. The challenge
`dsa.nt.prime_counts` asks for exactly this.

## Real-World Applications

- **Cryptography.** RSA keys are made from two large primes. Generating them needs fast primality tests (Python's
  standard library has none for huge numbers; the Miller–Rabin test is the usual choice), and computing the private
  key uses the extended Euclidean algorithm, covered in
  [Modular Arithmetic](topic:foundations.math_for_dsa.modular_arithmetic).
- **Hash tables.** Some hash table designs use a prime table size so that keys with a common pattern spread out.
- **Fractions and exact arithmetic.** `fractions.Fraction` keeps every fraction in lowest terms with the GCD.
- **Scheduling and graphics.** LCMs find when periodic tasks coincide; GCDs reduce aspect ratios such as 1920 by
  1080 to 16:9.

## Common Mistakes

1. **Treating 0 and 1 as prime**, or 2 as not prime. Write the `n < 2` case first.
2. **Stopping at `d * d < n`.** This misses squares: 49 would pass as prime. The condition is `d * d <= n`.
3. **Using `int(n ** 0.5)` for big numbers.** Floats have 53 bits of precision, so the square root can be off by
   one for large `n`. Use `math.isqrt(n)`.
4. **Forgetting the leftover factor.** After trial division up to the square root, a remaining `n > 1` is a prime
   factor. Without it, 14 factorises to just `[2]`.
5. **Computing `a * b // gcd(a, b)` with fixed-size integers.** In Python it is fine, but in C++ or Java the product
   can overflow. Divide first.
6. **Re-running the sieve or trial division for every query.** Build the table once and answer queries from it.

## Limitations

- **Trial division is too slow for big numbers.** A 30-digit prime needs about \( 10^{15} \) divisions. Large numbers
  need probabilistic tests such as Miller–Rabin, and factorising them is believed to be hard; RSA relies on that.
- **The sieve needs \( O(n) \) memory.** A list of \( 10^8 \) Python booleans takes about 800 MB (8 bytes per
  reference). A `bytearray` uses 1 byte per number, and a segmented sieve processes the range in blocks.
- **Python's big integers are not free.** Euclid's step count stays small, but each `%` on huge numbers costs time
  proportional to their length.

## Comparison with Related Concepts

| Task | Slow method | Fast method | Cost of the fast method |
|---|---|---|---|
| GCD | Try every candidate | Euclid's algorithm | \( O(\log \min(a, b)) \) steps |
| Is \( n \) prime? | Try every \( d < n \) | Trial division to \( \sqrt{n} \) | \( O(\sqrt{n}) \) |
| All primes up to \( n \) | Test each number | Sieve of Eratosthenes | \( O(n \log \log n) \) time, \( O(n) \) memory |
| Factorise one number | Try every \( d \le n \) | Trial division to \( \sqrt{n} \) | \( O(\sqrt{n}) \) |
| Factorise many numbers | Trial division each time | Smallest-prime-factor table | \( O(\log k) \) per number after the sieve |

**Euclid and binary search** both shrink the problem by a constant factor every step or two, which is why both take
logarithmic time. **The sieve and prefix sums** both pay once up front so that later questions are cheap.

## Interview Questions

1. **Why does Euclid's algorithm work, and how fast is it?** Common divisors of \( (a, b) \) and
   \( (b, a \bmod b) \) are the same, since \( a \bmod b = a - qb \). The first number at least halves every two
   steps, so it takes \( O(\log \min(a, b)) \) steps, at most 5 per decimal digit of the smaller number.
2. **Why can trial division stop at \( \sqrt{n} \)?** If \( n = xy \) with \( x \le y \), then \( x^2 \le n \). A
   composite number always has a factor no larger than its square root.
3. **Why does the sieve start crossing out at \( p^2 \)?** Every smaller multiple \( kp \) has \( k < p \), so it has
   a prime factor smaller than \( p \) and was crossed out already.
4. **How would you answer 100,000 "count primes up to \( q \)" queries?** Sieve once up to the largest \( q \), build
   a running count, then answer each query with one lookup: \( O(n \log \log n + q) \) in total.

## Mini Assignment

1. Write a recursive `gcd(a, b)` in one line. Check it against `math.gcd` for all pairs up to 200.
2. Count Euclid's steps for every pair below 10,000 and find the slowest pair. Is it a pair of Fibonacci numbers?
3. Change `sieve` to use a `bytearray` and slice assignment, `is_p[p * p :: p] = bytes(...)`. Check it gives the
   same primes up to \( 10^6 \), and measure both versions with `timeit`.
4. Using `spf_sieve`, find the number below 100,000 with the most divisors.

## Summary

- \( \gcd(a, b) = \gcd(b, a \bmod b) \): Euclid's algorithm takes \( O(\log \min(a, b)) \) steps, at most 5 per
  decimal digit of the smaller number.
- \( \mathrm{lcm}(a, b) = a / \gcd(a, b) \cdot b \).
- A composite \( n \) has a factor at most \( \sqrt{n} \), so trial division needs only \( O(\sqrt{n}) \) divisions.
  Use `d * d <= n` or `math.isqrt`.
- The Sieve of Eratosthenes lists all primes up to \( n \) in \( O(n \log \log n) \) time: start at \( p^2 \), stop at
  \( \sqrt{n} \).
- Factorise by dividing out each factor fully; a leftover above 1 is prime. A smallest-prime-factor table factorises
  many numbers quickly.
- From \( n = \prod p_i^{e_i} \): \( \prod (e_i + 1) \) divisors.

## Further Reading

- Euclid, *Elements*, Book VII, Propositions 1 and 2 (the original algorithm).
- Donald E. Knuth, *The Art of Computer Programming*, Volume 2, Section 4.5.2 (the greatest common divisor) and
  Section 4.5.3 (analysis of Euclid's algorithm).
- G. H. Hardy and E. M. Wright, *An Introduction to the Theory of Numbers*, Chapters 1 and 2 (primes and the
  fundamental theorem) and Section 22.7 (Mertens' theorems).
- The Python documentation for the `math` module: `math.gcd`, `math.lcm` and `math.isqrt`.
