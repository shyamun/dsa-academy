---
title: Modular Arithmetic
level: intermediate
minutes: 50
runtime: 0
prerequisites: foundations.math_for_dsa.number_theory, foundations.recursion.recursion_basics
visualizations:
exercises: dsa.mod.power_mod, dsa.mod.inverse, dsa.mod.pairs_divisible
---

## Learning Objectives

By the end of this lesson you will be able to:

- Explain what \( a \bmod m \) means, and how Python's `%` differs from C, Java and `math.fmod` for negative numbers.
- Add, subtract and multiply modulo \( m \), reducing as you go so numbers stay small.
- Compute \( a^n \bmod m \) in \( O(\log n) \) multiplications by **repeated squaring**.
- Find a **modular inverse** with the extended Euclidean algorithm, or with Fermat's little theorem when \( m \) is
  prime, and say when no inverse exists.
- Recognise problems where only remainders matter, such as counting pairs whose sum is divisible by \( k \).

## Prerequisites

- [GCD, LCM and Primes](topic:foundations.math_for_dsa.number_theory): Euclid's algorithm and primes.
- [Recursion Basics](topic:foundations.recursion.recursion_basics): fast power by halving the exponent.
- Python's `%`, `//` and `pow`.

## Introduction

Modular arithmetic is arithmetic on a clock. On a 12-hour clock, 5 hours after 10 o'clock is 3 o'clock:
\( 10 + 5 = 15 \), and 15 leaves remainder 3 when divided by 12. Working **modulo** \( m \) means keeping only the
remainder after dividing by \( m \).

It appears all over algorithms:

- Programming problems often say "give the answer modulo \( 10^9 + 7 \)", because the true answer has thousands of
  digits.
- Hash functions reduce a key to a slot number modulo the table size.
- Cryptography raises numbers to huge powers modulo large primes.
- Cyclic structures, such as a circular buffer or the days of the week, wrap around with `% m`.

## Why This Concept Exists

Exact answers can be enormous. \( 1000! \) has 2568 digits, and \( 3^{100000} \) needs 158,497 bits. Working modulo
\( m \) keeps every number below \( m \), so each step costs the same, however big the true answer is.

Some questions only depend on remainders in the first place. Is \( a + b \) divisible by 3? That depends only on
\( a \bmod 3 \) and \( b \bmod 3 \). Seeing this turns a search over pairs into counting remainders.

## Detailed Explanation

### Remainders and congruence

For \( m \ge 1 \), \( a \bmod m \) is the remainder \( r \) with \( a = qm + r \) and \( 0 \le r < m \). Two numbers
are **congruent** modulo \( m \), written \( a \equiv b \ (\mathrm{mod}\ m) \), when they have the same remainder, which is the
same as \( m \mid a - b \).

### Negative numbers

Python's `%` always returns a result with the sign of the divisor, so for \( m > 0 \) the result is between 0 and
\( m - 1 \): `-7 % 3` is 2, because \( -7 = (-3) \cdot 3 + 2 \). Python's `//` rounds down to match, so
`(a // m) * m + a % m == a` always holds.

C, C++, Java and `math.fmod` round towards zero instead and give `-1` for \( -7 \bmod 3 \). Code translated from those
languages often adds `m` to fix negative remainders; in Python this is not needed.

### Reduce as you go

Addition, subtraction and multiplication respect remainders:

$$ (a + b) \bmod m = \big( (a \bmod m) + (b \bmod m) \big) \bmod m, \qquad (a \cdot b) \bmod m = \big( (a \bmod m)(b \bmod m) \big) \bmod m $$

So a long calculation can take `% m` after every step without changing the final remainder. The product of 1 to
1000 modulo \( 10^9 + 7 \), reduced at every step, never holds a number above \( (10^9 + 7)^2 \); the program checks
it against `math.factorial(1000) % m`.

**Division is different.** \( 10 / 4 \) modulo 7 is not \( (10 \bmod 7) / (4 \bmod 7) \). Dividing by \( b \) means
multiplying by the **inverse** of \( b \), described below.

### Fast modular exponentiation

Multiplying by \( a \) one step at a time takes \( n \) steps, hopeless for \( n = 10^{18} \). Write \( n \) in
binary. For \( n = 13 = 1101_2 \):

$$ a^{13} = a^{8} \cdot a^{4} \cdot a^{1} $$

The powers \( a, a^2, a^4, a^8, \dots \) come from squaring the previous one. So: walk the binary digits of \( n \)
from the lowest, square the base each step, and multiply it into the result when the digit is 1. Take `% m` after
each multiplication.

```python-norun
def power_mod(a, n, m):
    result, base = 1 % m, a % m
    while n > 0:
        if n & 1:
            result = result * base % m
        base = base * base % m
        n >>= 1
    return result
```

Python's built-in `pow(a, n, m)` does exactly this, in C. Starting from `1 % m` rather than 1 makes the answer
correct when \( m = 1 \), where everything is 0.

### Fermat's little theorem

If \( p \) is prime and \( p \nmid a \), then

$$ a^{p-1} \equiv 1 \ (\mathrm{mod}\ p) $$

The program checks it for \( p = 1000003 \). It fails for most composite numbers: \( 2^{1000000} \bmod 1000001 \)
is 605496, not 1, so 1000001 is not prime. But some composites, the **Carmichael numbers**, pass for every base
that shares no factor with them. \( 561 = 3 \cdot 11 \cdot 17 \) passes for all 320 such bases. That is why the Fermat
test alone is not a reliable primality test, and why Miller–Rabin adds an extra check.

### Modular inverses

The **inverse** of \( a \) modulo \( m \) is the \( x \) with \( a x \equiv 1 \ (\mathrm{mod}\ m) \). It exists **exactly when
\( \gcd(a, m) = 1 \)**. For example, 3 has inverse 7 modulo 10 (\( 3 \cdot 7 = 21 \)), but 2 has no inverse modulo 4,
because \( 2x \) is always even.

Two ways to find it:

1. **Extended Euclidean algorithm.** Euclid's algorithm can also produce \( x \) and \( y \) with
   \( a x + m y = \gcd(a, m) \) (Bézout's identity). If the GCD is 1, then \( a x \equiv 1 \), so \( x \bmod m \) is
   the inverse. This works for any \( m \).
2. **Fermat.** If \( m = p \) is prime, \( a \cdot a^{p-2} = a^{p-1} \equiv 1 \), so the inverse is
   `pow(a, p - 2, p)`. This only works for prime \( p \).

Python 3.8 and later also accept `pow(a, -1, m)`, which raises `ValueError` when there is no inverse.

### The Chinese remainder theorem

If \( m_1 \) and \( m_2 \) share no factor, the pair of remainders \( (x \bmod m_1, x \bmod m_2) \) fixes
\( x \bmod m_1 m_2 \) uniquely. "Remainder 2 modulo 3 and remainder 3 modulo 5" means \( x \equiv 8 \ (\mathrm{mod}\ 15) \).
This lets a computation modulo a large number be split into smaller independent ones.

## Intuition

**The clock.** Numbers modulo \( m \) live on a circle of \( m \) positions. Adding moves round the circle;
multiplying by \( a \) jumps in steps of \( a \). If \( \gcd(a, m) = 1 \), jumping in steps of \( a \) visits every
position, so it lands on 1 at some point: that step count is the inverse. If \( \gcd(a, m) = d > 1 \), it only
visits multiples of \( d \), and never reaches 1.

**Squaring as doubling the exponent.** Each squaring doubles the exponent: \( a \to a^2 \to a^4 \to a^8 \). To reach
\( 10^{18} \) by doubling takes about 60 steps, not \( 10^{18} \).

**Only the remainder matters.** For "is \( a + b \) divisible by \( k \)?", replace every number by its remainder.
Then two numbers pair up when their remainders add to 0 or \( k \).

## Mathematical Foundation

**Why reducing is safe.** If \( a = q_1 m + r_1 \) and \( b = q_2 m + r_2 \), then

$$ a b = (q_1 q_2 m + q_1 r_2 + q_2 r_1) m + r_1 r_2 $$

so \( ab \equiv r_1 r_2 \ (\mathrm{mod}\ m) \). The same expansion works for \( a + b \).

**When an inverse exists.** Bézout's identity says there are whole numbers \( x, y \) with
\( a x + m y = \gcd(a, m) \). If the GCD is 1, \( a x \equiv 1 \). If the GCD is \( d > 1 \), every \( ax + my \) is a
multiple of \( d \), so none equals 1 and there is no inverse.

**Fermat's little theorem.** For prime \( p \) and \( p \nmid a \), the numbers \( a, 2a, \dots, (p-1)a \) modulo
\( p \) are \( 1, 2, \dots, p - 1 \) in some order (no two are equal, since \( p \nmid (i - j) a \)). Multiplying them
all gives \( a^{p-1} (p-1)! \equiv (p-1)! \), and \( (p-1)! \) has an inverse, so \( a^{p-1} \equiv 1 \).

## Mathematical Derivation

**Counting multiplications in fast power.** Let \( b \) be the number of binary digits of \( n \) and \( s \) the
number of 1 digits. The loop runs once per digit, squaring each time (\( b \) squarings), and multiplies into the
result once per 1 digit (\( s \) multiplications):

$$ M(n) = b + s \le 2b = 2 \lfloor \log_2 n \rfloor + 2 $$

The program counts 7 for \( n = 13 \) (\( b = 4, s = 3 \)), 27 for \( n = 10^6 \) and 84 for \( n = 10^{18} \)
(\( b = 60, s = 24 \)).

**Extended Euclid.** From \( \gcd(a, b) = \gcd(b, a \bmod b) \), suppose the recursive call returns \( x', y' \) with
\( b x' + (a \bmod b) y' = g \). Substituting \( a \bmod b = a - \lfloor a/b \rfloor b \):

$$ b x' + \left(a - \left\lfloor \tfrac{a}{b} \right\rfloor b\right) y' = a y' + b \left(x' - \left\lfloor \tfrac{a}{b} \right\rfloor y'\right) = g $$

so the coefficients for \( (a, b) \) are \( x = y' \) and \( y = x' - \lfloor a/b \rfloor y' \). The base case
\( \gcd(a, 0) = a \) has \( x = 1, y = 0 \). The number of steps is the same as Euclid's, \( O(\log \min(a, b)) \).
For 240 and 46 the program finds \( 2 = 240 \cdot (-9) + 46 \cdot 47 \).

**Pairs with sum divisible by \( k \).** \( k \mid a + b \) exactly when \( (a \bmod k) + (b \bmod k) \) is 0 or
\( k \), that is, when \( b \bmod k = (k - a \bmod k) \bmod k \). Counting each remainder as the list is scanned gives
every pair once, in \( O(n + k) \) time.

## Diagrams

Multiplying by 3 modulo 7 visits every position, so it reaches 1 (\( 3 \cdot 5 = 15 \equiv 1 \)). Multiplying by 2
modulo 4 only visits even positions:

```text
k:          1  2  3  4  5  6
3k mod 7:   3  6  2  5  1  4      -> 1 at k = 5, so the inverse of 3 mod 7 is 5

k:          1  2  3
2k mod 4:   2  0  2               -> never 1: 2 has no inverse mod 4
```

Fast power for \( 3^{13} \), with \( 13 = 1101_2 \), reading the digits from the right:

```text
digit   base (3^(2^i))   result
  1        3^1           3^1
  0        3^2           3^1          (digit 0: skip)
  1        3^4           3^5
  1        3^8           3^13
```

Python's `%` against C's `%` for negative numbers:

```text
            Python  -7 % 3 =  2    (-7 = -3*3 + 2, rounds down)
C, Java, math.fmod  -7 % 3 = -1    (-7 = -2*3 - 1, rounds towards zero)
```

## Python Implementation

The program compares `%`, `//` and `math.fmod` for negative numbers, reduces a long product as it goes, counts the
multiplications in fast power, checks Fermat's little theorem and a Carmichael number, finds inverses with the
extended Euclidean algorithm and with Fermat, divides modulo 7, hashes strings, and solves a small Chinese remainder
problem. Every number is computed by the code.

```python
import math

# 1. Python's % takes the sign of the divisor; C, Java and math.fmod take the sign of the dividend.
for a in (7, -7):
    print(f"{a} % 3 = {a % 3}, {a} // 3 = {a // 3}, math.fmod({a}, 3) = {math.fmod(a, 3)}")
assert all((a // 3) * 3 + a % 3 == a for a in range(-20, 21))

# 2. Reduce as you go: (a + b) mod m and (a * b) mod m only depend on a mod m and b mod m.
m = 10**9 + 7
a, b = 123456789123456789, 987654321987654321
assert (a + b) % m == (a % m + b % m) % m
assert (a * b) % m == (a % m) * (b % m) % m
print("product of 1..1000 mod 10^9+7, reducing every step:", end=" ")
r = 1
for k in range(1, 1001):
    r = r * k % m
assert r == math.factorial(1000) % m
print(r, "| 1000! itself has", len(str(math.factorial(1000))), "digits")

# 3. Fast modular exponentiation: square and multiply, one bit of n at a time.
def power_mod(a, n, m):
    result, base, mults = 1 % m, a % m, 0
    while n > 0:
        if n & 1:                       # this bit of n is 1: multiply it in
            result = result * base % m
            mults += 1
        base = base * base % m          # a^1, a^2, a^4, a^8, ... mod m
        mults += 1
        n >>= 1
    return result, mults

for n in (13, 10**6, 10**18):
    r, k = power_mod(3, n, m)
    assert r == pow(3, n, m)
    print(f"3^{n} mod (10^9+7) = {r}: {k} multiplications "
          f"(bit length {n.bit_length()} + set bits {bin(n).count('1')})")
print("3^100000 needs", (3**100000).bit_length(), "bits before reducing; pow(3, 100000, m) =",
      pow(3, 100000, m), "needs", pow(3, 100000, m).bit_length())

# 4. Fermat's little theorem: a^(p-1) = 1 (mod p) when p is prime and p does not divide a.
p = 1_000_003
print("Fermat for p = 1000003:", all(pow(a, p - 1, p) == 1 for a in (2, 3, 10, 999_999)))
print("Fermat fails for the composite 1000001:", pow(2, 1_000_000, 1_000_001))
# Carmichael numbers fool the Fermat test for every base that shares no factor with them.
n = 561   # 3 * 11 * 17
coprime = [a for a in range(1, n) if math.gcd(a, n) == 1]
fooled = sum(pow(a, n - 1, n) == 1 for a in coprime)
print(f"561 = 3 * 11 * 17: {fooled} of {len(coprime)} coprime bases pass the Fermat test")

# 5. Modular inverse with the extended Euclidean algorithm.
def ext_gcd(a, b):
    """Return (g, x, y) with a*x + b*y = g = gcd(a, b)."""
    if b == 0:
        return a, 1, 0
    g, x, y = ext_gcd(b, a % b)
    return g, y, x - (a // b) * y

g, x, y = ext_gcd(240, 46)
print(f"ext_gcd(240, 46): gcd {g} = 240*({x}) + 46*({y})")
assert 240 * x + 46 * y == g == math.gcd(240, 46)

def inverse(a, m):
    g, x, _ = ext_gcd(a % m, m)
    return x % m if g == 1 else None

for a, mod in ((3, 7), (3, 10), (2, 4), (17, 3120)):
    inv = inverse(a, mod)
    if inv is None:
        print(f"inverse of {a} mod {mod}: none, since gcd = {math.gcd(a, mod)}")
    else:
        assert a * inv % mod == 1 and inv == pow(a, -1, mod)
        print(f"inverse of {a} mod {mod} = {inv}  (check: {a} * {inv} = {a * inv} = 1 mod {mod})")
inv_fermat = pow(3, p - 2, p)
print("inverse of 3 mod 1000003 by Fermat:", inv_fermat, "| by ext_gcd:", inverse(3, p))

# 6. Division needs the inverse: 10 / 4 is not (10 mod 7) / (4 mod 7).
mod = 7
q = 10 * pow(4, -1, mod) % mod
print(f"10 / 4 mod 7 = 10 * inverse(4) = {q}; check 4 * {q} mod 7 = {4 * q % mod} = 10 mod 7 = {10 % mod}")

# 7. A polynomial hash keeps every value below m.
def poly_hash(s, base=131, m=10**9 + 7):
    h = 0
    for ch in s:
        h = (h * base + ord(ch)) % m
    return h

for w in ("listen", "silent", "a" * 1000):
    print(f"hash({w[:10]}{'...' if len(w) > 10 else ''}) = {poly_hash(w)}")

# 8. Chinese remainder theorem for two coprime moduli.
def crt(r1, m1, r2, m2):
    # x = r1 + m1 * t, and we need m1 * t = r2 - r1 (mod m2)
    t = (r2 - r1) * pow(m1, -1, m2) % m2
    return (r1 + m1 * t) % (m1 * m2)

x = crt(2, 3, 3, 5)
print(f"x = 2 mod 3 and x = 3 mod 5: x = {x} (mod 15); brute force:",
      [v for v in range(15) if v % 3 == 2 and v % 5 == 3])
```

Output of this program:

```text
7 % 3 = 1, 7 // 3 = 2, math.fmod(7, 3) = 1.0
-7 % 3 = 2, -7 // 3 = -3, math.fmod(-7, 3) = -1.0
product of 1..1000 mod 10^9+7, reducing every step: 641419708 | 1000! itself has 2568 digits
3^13 mod (10^9+7) = 1594323: 7 multiplications (bit length 4 + set bits 3)
3^1000000 mod (10^9+7) = 64935414: 27 multiplications (bit length 20 + set bits 7)
3^1000000000000000000 mod (10^9+7) = 246336683: 84 multiplications (bit length 60 + set bits 24)
3^100000 needs 158497 bits before reducing; pow(3, 100000, m) = 916902199 needs 30
Fermat for p = 1000003: True
Fermat fails for the composite 1000001: 605496
561 = 3 * 11 * 17: 320 of 320 coprime bases pass the Fermat test
ext_gcd(240, 46): gcd 2 = 240*(-9) + 46*(47)
inverse of 3 mod 7 = 5  (check: 3 * 5 = 15 = 1 mod 7)
inverse of 3 mod 10 = 7  (check: 3 * 7 = 21 = 1 mod 10)
inverse of 2 mod 4: none, since gcd = 2
inverse of 17 mod 3120 = 2753  (check: 17 * 2753 = 46801 = 1 mod 3120)
inverse of 3 mod 1000003 by Fermat: 666669 | by ext_gcd: 666669
10 / 4 mod 7 = 10 * inverse(4) = 6; check 4 * 6 mod 7 = 3 = 10 mod 7 = 3
hash(listen) = 767879116
hash(silent) = 808311916
hash(aaaaaaaaaa...) = 253675418
x = 2 mod 3 and x = 3 mod 5: x = 8 (mod 15); brute force: [8]
```

## Step-by-Step Code Explanation

1. **`%`, `//` and `math.fmod`** agree for 7 but not for -7: Python gives remainder 2 and quotient -3, while
   `math.fmod` gives -1.0. The `assert` checks `(a // 3) * 3 + a % 3 == a` for every `a` from -20 to 20.
2. **Reduce as you go.** The two `assert` lines check the addition and multiplication rules on 18-digit numbers. The
   product of 1 to 1000, reduced at each step, is 641419708, the same as reducing the 2568-digit \( 1000! \) once.
3. **`power_mod`** returns the result and the number of multiplications: 7, 27 and 84 for the three exponents, each
   equal to bit length plus set bits, and each result agrees with `pow(3, n, m)`. Without reducing,
   \( 3^{100000} \) needs 158497 bits; reduced, the answer needs 30.
4. **Fermat's little theorem** holds for four bases modulo the prime 1000003. For the composite 1000001,
   \( 2^{1000000} \bmod 1000001 \) is 605496, which proves 1000001 composite without finding a factor. The
   Carmichael number 561 passes for all 320 bases that share no factor with it.
5. **`ext_gcd`** returns Bézout coefficients: \( 240 \cdot (-9) + 46 \cdot 47 = 2 \). **`inverse`** uses them and
   agrees with `pow(a, -1, mod)`. It finds 5 modulo 7, 7 modulo 10 and 2753 modulo 3120, and reports no inverse for
   2 modulo 4. Fermat's `pow(3, p - 2, p)` gives the same 666669 as `ext_gcd` for the prime 1000003.
6. **Division modulo 7.** \( 10 / 4 \) is \( 10 \cdot 4^{-1} \equiv 6 \), and the check \( 4 \cdot 6 \equiv 3 \equiv 10 \)
   confirms it.
7. **`poly_hash`** keeps the hash below \( 10^9 + 7 \) by reducing after each character. "listen" and "silent" get
   different hashes because the position of each letter matters.
8. **`crt`** solves \( x \equiv 2 \ (\mathrm{mod}\ 3) \), \( x \equiv 3 \ (\mathrm{mod}\ 5) \) and gets 8, the only match found by brute force
   among 0 to 14.

## Practical Examples

**Example 1: "answer modulo \( 10^9 + 7 \)".** A counting problem asks for the number of paths in a grid, which can
have thousands of digits. Adding and multiplying modulo \( 10^9 + 7 \) at every step gives the right remainder with
small numbers. \( 10^9 + 7 \) is prime, so every non-zero number has an inverse, which division needs.

**Example 2: a circular buffer.** A buffer of size \( m \) writes at position `(start + count) % m`, wrapping round
to the start.

**Example 3: binomial coefficients modulo a prime.** \( \binom{n}{k} = \frac{n!}{k!(n-k)!} \). Modulo a prime
\( p \), precompute factorials and multiply by inverses of the two factorials in the denominator. The
[Counting and Combinatorics](topic:foundations.math_for_dsa.combinatorics) lesson builds this.

**Example 4: what day of the week?** 100 days after a Wednesday is \( 100 \bmod 7 = 2 \) days after, a Friday.

## Real-World Applications

- **RSA encryption.** The public key is \( (n, e) \) and the private exponent \( d \) is the inverse of \( e \)
  modulo a number derived from the primes. Encrypting and decrypting are `pow(message, e, n)` and
  `pow(cipher, d, n)`, with numbers of hundreds of digits.
- **Hashing.** Polynomial string hashes and the Rabin–Karp search algorithm work modulo a large prime.
- **Checksums.** ISBN-10 and IBAN check digits are computed modulo 11 and modulo 97.
- **Random number generators.** Linear congruential generators compute \( x_{k+1} = (a x_k + c) \bmod m \).

## Common Mistakes

1. **Assuming `%` is negative for negative numbers.** In Python, `-7 % 3` is 2. Code ported from C often adds `m`
   needlessly, or code written for Python breaks when ported to C.
2. **Dividing modulo \( m \).** `(a // b) % m` is not \( a / b \bmod m \) once \( a \) has been reduced. Multiply by the
   inverse of \( b \).
3. **Using Fermat for a composite modulus.** `pow(a, m - 2, m)` is only the inverse when \( m \) is prime.
4. **Forgetting that an inverse may not exist.** If \( \gcd(a, m) \ne 1 \), there is none. Check before using it.
5. **Reducing only at the end.** `a ** n % m` builds the full power first: for large \( n \) that is millions of
   digits, or more memory than the computer has. Use `pow(a, n, m)`.
6. **Starting fast power at 1.** With \( m = 1 \) every answer is 0. Start from `1 % m`.

## Limitations

- **Python's integers make overflow invisible.** In C++ or Java, \( a \cdot b \) overflows 64 bits once \( a, b \) are
  above about \( 3 \times 10^9 \), even if both are below \( m \). Those languages need care that Python hides.
- **Inverses need a coprime modulus.** Modulo a composite number, many values have no inverse, so division is not
  always possible. This is one reason problems use a prime such as \( 10^9 + 7 \).
- **Fermat is not a proof of primality.** Carmichael numbers pass every coprime base. Use Miller–Rabin for a fast
  test that is wrong with negligible probability, or trial division for small numbers.

## Comparison with Related Concepts

| Task | Method | Cost | Works for |
|---|---|---|---|
| \( a^n \bmod m \) | Repeated squaring, `pow(a, n, m)` | \( O(\log n) \) multiplications | Any \( m \ge 1 \) |
| Inverse of \( a \) | Extended Euclid, `pow(a, -1, m)` | \( O(\log m) \) steps | \( \gcd(a, m) = 1 \) |
| Inverse of \( a \) | Fermat, `pow(a, p - 2, p)` | \( O(\log p) \) multiplications | Prime \( p \) only |
| Combine remainders | Chinese remainder theorem | \( O(\log m) \) | Coprime moduli |

**Fast power and fast recursion.** The halving idea is the same one used in
[Recursion Basics](topic:foundations.recursion.recursion_basics) for exact powers; here every product is reduced, so
the numbers never grow. **Extended Euclid and Euclid** take the same number of steps; the extended version only
carries two extra numbers along.

## Interview Questions

1. **How do you compute \( a^n \bmod m \) for \( n = 10^{18} \)?** Repeated squaring: square the base once per binary
   digit of \( n \), multiply it into the result when the digit is 1, and reduce modulo \( m \) after each
   multiplication. At most \( 2 \lfloor \log_2 n \rfloor + 2 \) multiplications, 84 for this \( 3^{10^{18}} \).
2. **When does \( a \) have an inverse modulo \( m \), and how do you find it?** Exactly when
   \( \gcd(a, m) = 1 \). The extended Euclidean algorithm gives \( x \) with \( ax + my = 1 \), and \( x \bmod m \) is
   the inverse. If \( m \) is prime, `pow(a, m - 2, m)` also works.
3. **Why do so many problems ask for answers modulo \( 10^9 + 7 \)?** It keeps numbers small enough for fixed-size
   integers in other languages, the product of two remainders fits in 64 bits, and it is prime, so every non-zero
   number has an inverse.
4. **What is `-7 % 3` in Python, and in Java?** 2 in Python, which rounds the quotient down to -3. Java rounds towards
   zero and gives -1.

## Mini Assignment

1. Write a recursive `power_mod` that halves the exponent, and check it against `pow` for 1,000 random inputs.
2. Find all Carmichael numbers below 10,000 by testing every composite \( n \) with `pow(a, n - 1, n)` for every
   coprime base \( a \).
3. Build a table of the inverses of 1 to 12 modulo 13 with `ext_gcd`, then again with `pow(a, 11, 13)`, and check
   they agree.
4. Write `count_pairs(nums, k)` that counts pairs with a sum divisible by \( k \), first with two loops, then in one
   pass with a remainder count. Compare them on 2,000 random numbers.

## Summary

- \( a \bmod m \) is the remainder in \( [0, m) \). Python's `%` follows the sign of the divisor, unlike C and Java.
- Addition, subtraction and multiplication can be reduced modulo \( m \) at every step. Division needs an inverse.
- Repeated squaring computes \( a^n \bmod m \) in at most \( 2 \lfloor \log_2 n \rfloor + 2 \) multiplications;
  `pow(a, n, m)` does it for you.
- \( a \) has an inverse modulo \( m \) exactly when \( \gcd(a, m) = 1 \). Find it with the extended Euclidean
  algorithm, or with \( a^{p-2} \) for a prime \( p \).
- Fermat's little theorem, \( a^{p-1} \equiv 1 \ (\mathrm{mod}\ p) \), detects most composites, but Carmichael numbers such as
  561 fool it.
- When only divisibility matters, work with remainders: pairs with a sum divisible by \( k \) take one pass.

## Further Reading

- Donald E. Knuth, *The Art of Computer Programming*, Volume 2, Section 4.6.3 (evaluation of powers) and Section
  4.5.2 (the extended Euclidean algorithm).
- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 3rd
  edition, Chapter 31 (number-theoretic algorithms).
- G. H. Hardy and E. M. Wright, *An Introduction to the Theory of Numbers*, Chapters 5 and 6 (congruences and
  Fermat's theorem).
- The Python documentation for the built-in `pow` (three-argument form and negative exponents) and for `math.fmod`.
