"""Interview questions for the Mathematics for DSA module (foundations.math_for_dsa.*)."""
from exercises.interview_bank import maker

M = maker("math")
NT = "foundations.math_for_dsa.number_theory"
MOD = "foundations.math_for_dsa.modular_arithmetic"
BITS = "foundations.math_for_dsa.bit_manipulation"

QUESTIONS = [
    M("gcd_lcm", "coding", "beginner",
      "Write `gcd(a, b)` without the standard library, then use it to find the least common multiple of a list of "
      "positive numbers. What do both cost?",
      """
**Euclid's algorithm** replaces the pair (a, b) with (b, a % b) until b is 0:

```python
def gcd(a, b):
    while b:
        a, b = b, a % b
    return a

def lcm_all(nums):
    result = 1
    for x in nums:
        result = result // gcd(result, x) * x   # divide first, so the intermediate value stays small
    return result
```

**Why it is correct:** writing a = q*b + r, any number dividing a and b divides r = a - q*b, and any number
dividing b and r divides a. So (a, b) and (b, r) have the same common divisors, and the same greatest one.

**Cost:** two steps at least halve the larger number (if b <= a/2 then r < b <= a/2, otherwise r = a - b < a/2),
so the loop runs O(log min(a, b)) times. Lame's theorem tightens this to at most 5 steps per decimal digit of the
smaller number; consecutive Fibonacci numbers are the worst case. The LCM of n numbers makes n GCD calls.

**Pitfalls to mention:** gcd(a, 0) is a, so the loop must test b, not a % b (that divides by zero). In Python
`a * b // gcd(a, b)` is fine, but in C++ or Java the product can overflow, so divide first. Subtracting the smaller
number instead of taking the remainder is correct but can take a / b steps.
""",
      topics=[NT],
      followups=["How many steps does Euclid take for two consecutive Fibonacci numbers?",
                 "Write gcd recursively. How deep does the recursion go?"],
      practice={"python": "dsa.nt.gcd"}),
    M("count_primes", "comparison", "intermediate",
      "You need the number of primes up to q for 100,000 different values of q, each at most 1,000,000. Compare "
      "the approaches and pick one.",
      """
**Option 1, trial division for every number and every query.** Testing k costs O(sqrt(k)), so counting up to q
costs about O(q sqrt(q)), repeated for each query. Far too slow.

**Option 2, a sieve for every query.** The Sieve of Eratosthenes up to q costs O(q log log q). Repeated 100,000
times, it still does around 10^11 steps.

**Option 3 (the answer): one sieve plus a running count.** Sieve once up to the largest query, then build
`count[k]` = number of primes up to k in one pass. Each query is one lookup.

```python
def prime_counts(queries):
    if not queries:
        return []
    n = max(queries)
    is_prime = [True] * (n + 1)
    is_prime[0] = False
    if n >= 1:
        is_prime[1] = False
    p = 2
    while p * p <= n:
        if is_prime[p]:
            for m in range(p * p, n + 1, p):
                is_prime[m] = False
        p += 1
    count, running = [0] * (n + 1), 0
    for k in range(n + 1):
        running += is_prime[k]
        count[k] = running
    return [count[q] for q in queries]
```

**Cost:** O(n log log n + q) time and O(n) memory, where n is the largest query. Starting at p * p is safe because
smaller multiples of p have a smaller prime factor; stopping at p * p > n is safe for the same reason. Up to 10^6
there are 78498 primes, and the sieve makes about two crossings per number.

**Follow-up on memory:** a `bytearray` uses 1 byte per number instead of an 8-byte list slot, and a segmented
sieve handles ranges too large to hold at once.
""",
      topics=[NT],
      followups=["Why is the sieve O(n log log n) and not O(n log n)?",
                 "How would you factorise every number up to n quickly?"],
      practice={"python": "dsa.nt.prime_counts"}),
    M("power_mod", "coding", "intermediate",
      "Implement `power_mod(a, n, m)` = a^n mod m without `pow` or `**`, for n up to 10^18. What does it cost, and "
      "what edge cases matter?",
      """
**Repeated squaring.** Read n in binary from the lowest digit. Keep `base` = a^(2^i) mod m by squaring it each
step, and multiply it into the result when digit i is 1:

```python
def power_mod(a, n, m):
    result, base = 1 % m, a % m
    while n > 0:
        if n & 1:
            result = result * base % m
        base = base * base % m
        n >>= 1
    return result
```

**Cost:** one squaring per binary digit and one more multiplication per 1 digit, so at most 2 * floor(log2 n) + 2
multiplications: O(log n), about 120 for n = 10^18. Reducing after every multiplication keeps each number below m
squared.

**Edge cases:**

- `m = 1`: every answer is 0, so start from `1 % m`, not 1.
- `n = 0`: the loop does nothing and returns 1 % m.
- `a >= m`: reduce `a % m` first.
- In C++ or Java, `result * base` can overflow 64 bits when m is above about 3 * 10^9; Python integers do not
  overflow.

**Recursive version:** compute `half = power_mod(a, n // 2, m)` **once**, then return `half * half % m`, times a
when n is odd. Calling it twice makes O(n) calls.
""",
      topics=[MOD],
      followups=["How would you compute the inverse of a modulo a prime p with this function?",
                 "Why does `a ** n % m` fail for n = 10^18?"],
      practice={"python": "dsa.mod.power_mod"}),
    M("mod_inverse", "conceptual", "intermediate",
      "What is a modular inverse? When does it exist, and how do you compute it for a modulus that is not prime?",
      """
**Definition:** the inverse of a modulo m is the x in [0, m) with a * x % m == 1. Dividing by a modulo m means
multiplying by it, because ordinary division does not respect remainders.

**When it exists:** exactly when gcd(a, m) = 1. If the gcd is d > 1, then a*x + m*y is always a multiple of d, so
a*x can never be 1 modulo m. Example: 2 has no inverse modulo 4, since 2x is always even; 3 has inverse 7 modulo
10.

**How, for any m: the extended Euclidean algorithm.** It returns x, y with a*x + m*y = gcd(a, m). If the gcd is 1,
x mod m is the inverse:

```python
def mod_inverse(a, m):
    old_r, r = a % m, m
    old_x, x = 1, 0
    while r:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_x, x = x, old_x - q * x
    return old_x % m if old_r == 1 else -1
```

The invariant is that each remainder r equals x * a modulo m. It takes O(log m) steps, like Euclid. The final
`% m` matters, because x can be negative.

**When m is prime:** Fermat's little theorem gives a^(m-1) = 1, so the inverse is `pow(a, m - 2, m)`. That is
wrong for composite m: for a = 3, m = 10 it gives 1, not 7.

**In Python 3.8+:** `pow(a, -1, m)` returns the inverse and raises ValueError when there is none.
""",
      topics=[MOD, NT],
      followups=["Why do contest problems usually use a prime modulus such as 10^9 + 7?",
                 "How would you compute n choose k modulo a prime for many queries?"],
      practice={"python": "dsa.mod.inverse"}),
    M("single_number", "coding", "beginner",
      "Every value in a list appears twice except one. Find the value that appears once in O(n) time and O(1) "
      "extra memory. What changes if every other value appears three times?",
      """
**Twice: XOR everything.**

```python
def single_number(nums):
    acc = 0
    for x in nums:
        acc ^= x
    return acc
```

**Why it works:** XOR is associative and commutative, x ^ x = 0 and x ^ 0 = x. Reordering the list so that equal
values sit together shows every pair cancelling, and only the unpaired value is left. Python integers act as if they
had infinitely many sign bits, so negative values work too.

**Alternatives and their cost:** a set or a Counter is O(n) time but O(n) memory; sorting a copy is O(n log n) time
and O(n) memory, and sorting in place changes the caller's list.

**Three times:** XOR no longer cancels, because x ^ x ^ x = x. Count the 1 bits at each position modulo 3 instead:
the positions where the count is 1 are the bits of the answer. For fixed-width numbers that is 32 or 64 passes, O(n)
time and O(1) memory. With Python's unbounded integers, handle the sign separately or work with an offset.

**Related:** the missing number in 0..n is the XOR of the list with 0..n, for the same reason.
""",
      topics=[BITS],
      followups=["Two values appear once and the rest twice. How do you find both? (Hint: XOR gives a ^ b; split "
                 "the list by its lowest set bit.)",
                 "Why does a sum-based answer for the missing number risk overflow in Java but not in Python?"],
      practice={"python": "dsa.bits.single_number"}),
    M("bit_tricks", "conceptual", "intermediate",
      "Explain what x & (x - 1) and x & -x do, and use them to test for a power of two and to count set bits.",
      """
**x & (x - 1) clears the lowest set bit.** Write x as P 1 0...0: a prefix, the lowest 1, then k zeros.
Subtracting 1 borrows through the zeros, giving P 0 1...1, and the AND leaves P 0 0...0.

- **Power of two:** a positive x has exactly one set bit, so `x > 0 and x & (x - 1) == 0`. Without the `x > 0`
  check, 0 passes too.
- **Counting set bits (Brian Kernighan):**

```python
def popcount(x):
    count = 0
    while x:
        x &= x - 1
        count += 1
    return count
```

It runs once per set bit, where shifting right one place at a time runs once per bit position: 1 pass against 41
for 2^40. In Python 3.10+, `x.bit_count()` does it in C.

**x & -x keeps only the lowest set bit.** In two's complement, -x = ~x + 1 = ~P 1 0...0, and P & ~P is 0, so the
AND is 1 0...0 = 2^k. For 40 (101000) it is 8. Fenwick trees step between nodes with `i += i & -i` and
`i -= i & -i`.

**Uses with subsets:** with a mask as a set of items, `mask & -mask` picks one item, and `mask ^ low` is the same
set without it. Building each subset's value from that smaller subset makes one step per subset instead of n.
""",
      topics=[BITS],
      followups=["How would you round n up to the next power of two?",
                 "What does x | (x + 1) do?"],
      practice={"python": "dsa.bits.subset_sums"}),
]
