"""Interview questions for the Recursion module (foundations.recursion.*)."""
from exercises.interview_bank import maker

BT = maker("backtracking")
BASICS = "foundations.recursion.recursion_basics"
PATTERNS = "foundations.recursion.recursion_patterns"
DP = maker("dp")

QUESTIONS = [
    BT("recursion_cost", "analysis", "beginner",
       "Here is a recursive function that sums a list. Is it correct, and what does it cost in time and memory? "
       "`def sum_list(nums):\\n    if not nums:\\n        return 0\\n    return nums[0] + sum_list(nums[1:])`",
       """
**It is correct, but it costs O(n^2) time.** The base case is the empty list, and each call removes one item, so it
stops and adds every item once.

The cost hides in `nums[1:]`. A slice is a new list, so the call on k items copies k - 1 of them. Over the whole run
that is (n - 1) + (n - 2) + ... + 0 = n(n - 1)/2 copies: 4950 for 100 items, and four times as many each time n
doubles.

Memory has two parts. The recursion goes n + 1 calls deep, so the stack holds O(n) frames at its deepest point. At
that moment the slices still referenced by waiting frames hold n - 1, n - 2, ... items, which is O(n^2) items alive
at once.

**Fix:** pass a start index, so nothing is copied. That gives O(n) time and O(n) stack space:

```python
def sum_from(nums, i=0):
    if i == len(nums):
        return 0
    return nums[i] + sum_from(nums, i + 1)
```

In production Python, `sum(nums)` is the answer: O(n) time and O(1) extra space, with no recursion depth limit.
""",
       topics=[BASICS, "foundations.python_for_dsa.builtin_costs"],
       followups=["How deep can this recursion go before Python stops it?",
                  "Rewrite the function with a loop. What changes in its space complexity?"],
       practice={"python": "dsa.recb.palindrome"}),
    BT("fast_power", "coding", "intermediate",
       "Implement `power(x, n)` for a whole number n >= 0 using only multiplication, in O(log n) multiplications. "
       "Explain how many multiplications it does.",
       """
Halve the exponent at each call, and make the recursive call **once**:

```python
def power(x, n):
    if n == 0:
        return 1
    half = power(x, n // 2)
    result = half * half
    if n % 2:
        result = result * x
    return result
```

**Why it is correct:** for even n, x^n = (x^(n/2))^2; for odd n, x^n = (x^((n-1)/2))^2 * x, and (n - 1)/2 = n // 2.
By induction on n, each call returns x^n if the smaller call does.

**Count:** each call with n > 0 removes the last binary digit of n, so there are b such calls, where b is the bit
length of n. Each does one squaring, and the calls whose digit is 1 do one more multiplication. The total is
b + (number of 1 digits) <= 2b. For n = 900 (binary 1110000100) that is 10 + 4 = 14, against 900 for the
one-at-a-time version.

**The common bug:** `return power(x, n // 2) * power(x, n // 2)` gives the right answer but makes two calls per level.
The calls double at each of the log2 n levels, so the total grows back to between 2n and 4n calls: 4095 for
n = 1024.

Using only `*` means the same code raises matrices to a power, which computes Fibonacci numbers in O(log n) matrix
multiplications. Python's built-in `pow(x, n, m)` does the same repeated squaring modulo m.
""",
       topics=[BASICS],
       followups=["Write the same algorithm with a loop over the binary digits of n.",
                  "How would you use it to compute the nth Fibonacci number in O(log n) steps?"],
       practice={"python": "dsa.recb.power"}),
    DP("memoise_fibonacci", "analysis", "beginner",
       "What is the time complexity of `def fib(n): return n if n < 2 else fib(n - 1) + fib(n - 2)`? How would you "
       "make it fast, and what does your fix cost?",
       """
**Exponential.** Each call makes two calls, and they recompute the same values. The exact count is
C(n) = C(n - 1) + C(n - 2) + 1 with C(0) = C(1) = 1, which solves to C(n) = 2F(n + 1) - 1: 177 calls for n = 10,
21,891 for n = 20, and about 1.618 times more for every step after that. Inside fib(20), fib(1) alone is computed
6765 times.

**Fix with memoisation:** store each answer the first time it is computed.

```python
from functools import lru_cache

@lru_cache(maxsize=None)
def fib(n):
    return n if n < 2 else fib(n - 1) + fib(n - 2)
```

Each value from 0 to n is now computed once, so the time is O(n) (2n - 1 calls with a hand-written memo) and the
cache uses O(n) memory. The recursion is still about n calls deep, so a very large n can hit Python's recursion limit.

**Fix bottom-up:** the loop `a, b = b, a + b` repeated n times gives O(n) time and O(1) space, with no recursion.
For huge n, raising the matrix [[1, 1], [1, 0]] to the nth power by repeated squaring takes O(log n)
multiplications.
""",
       topics=[PATTERNS],
       followups=["When is memoisation not safe to use?",
                  "How would you count the ways to climb n stairs taking 1, 2 or 3 steps at a time?"],
       practice={"python": "dsa.recp.climb_ways"}),
    BT("recursive_descent", "coding", "intermediate",
       "Evaluate an arithmetic expression string containing non-negative integers, `+`, `-`, `*` and parentheses, "
       "without using `eval`. `*` binds tighter, and `2 - 3 - 4` must give -5.",
       """
Write a small **recursive descent parser**: one function per grammar rule, with the functions calling each other.

```text
expr   := term ( ("+" | "-") term )*
term   := factor ( "*" factor )*
factor := number | "(" expr ")"
```

```python
def evaluate(text):
    for ch in "()+-*":
        text = text.replace(ch, f" {ch} ")
    tokens, pos = text.split(), 0

    def expr():
        nonlocal pos
        value = term()
        while pos < len(tokens) and tokens[pos] in ("+", "-"):
            op = tokens[pos]
            pos += 1
            right = term()
            value = value + right if op == "+" else value - right
        return value

    def term():
        nonlocal pos
        value = factor()
        while pos < len(tokens) and tokens[pos] == "*":
            pos += 1
            value *= factor()
        return value

    def factor():
        nonlocal pos
        token = tokens[pos]
        pos += 1
        if token == "(":
            value = expr()
            pos += 1          # skip ")"
            return value
        return int(token)

    return expr()
```

- **Precedence** comes from the nesting: `*` is handled in `term`, below `expr`, so it is applied first.
- **Left to right:** the loops apply each operator to the running value. Recursing on the right side instead
  (`term() - expr()`) computes 2 - (3 - 4) = 3.
- **Cost:** every token is read once, so O(length) time. The recursion depth grows with the nesting of
  parentheses, so 200 nested pairs need a few hundred frames.

The alternative is the two-stack (shunting-yard) algorithm, which avoids recursion and suits very deep nesting.
""",
       topics=[PATTERNS],
       followups=["How would you add unary minus, as in `-(2 + 3)`?",
                  "How would you report a helpful error for `2 + * 3`?"],
       practice={"python": "dsa.recp.evaluate"}),
]
