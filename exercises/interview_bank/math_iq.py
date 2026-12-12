"""Interview questions for the Mathematics for DSA module (foundations.math_for_dsa.*)."""
from exercises.interview_bank import maker

M = maker("math")
NT = "foundations.math_for_dsa.number_theory"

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
]
