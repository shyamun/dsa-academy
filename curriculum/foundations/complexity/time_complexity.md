---
title: Analysing Running Time
level: beginner
minutes: 50
runtime: 0
prerequisites: foundations.complexity.asymptotic_notation
visualizations: growth_curves
exercises: dsa.time.halving_steps, dsa.time.doubling_work, dsa.time.equal_pairs
---

## Learning Objectives

By the end of this lesson you will be able to:

- Read the running time of code from its loop structure: **sequential** loops add, **nested** loops multiply.
- Recognise **logarithmic** loops, where a variable is halved or doubled each step, and **square-root** loops.
- Analyse nested loops whose inner bound depends on the outer variable, such as `range(i + 1, n)` or a doubling
  outer loop, by **summing** the inner work instead of multiplying worst cases.
- Spot **hidden costs**: a slice, `sum`, `in` on a list or a function call inside a loop can each cost O(n).
- Check an analysis with a **doubling experiment** on operation counts.

## Prerequisites

- [Big-O, Big-Ω and Big-Θ](topic:foundations.complexity.asymptotic_notation): the notation and the rule "keep the
  dominant term, drop constants".
- [What Is an Algorithm?](topic:foundations.complexity.algorithms_intro): counting basic operations.
- Sums you have met before: \( 1 + 2 + \cdots + n = n(n+1)/2 \), and logarithms base 2.

## Introduction

The previous lesson gave us the vocabulary: \( \Theta(n) \), \( \Theta(n^2) \), \( \Theta(\log n) \). This lesson is about
**reading** those classes off real code, quickly and reliably.

Most code is built from a few shapes:

- a loop over the input;
- a loop after another loop;
- a loop inside a loop;
- a loop whose variable halves or doubles;
- a call to a function, written by you or built into Python, inside one of those loops.

Each shape has a cost rule. Learn the rules, apply them from the inside out, and you can analyse most functions in
a minute. Our program counts how often the innermost line of each shape runs. For example, a full double loop at
\( n = 1024 \) runs its body **1,048,576** times, while a halving loop at the same \( n \) runs only **11** times.

## Why This Concept Exists

You cannot run your code on every input size before you ship it. Analysis lets you **predict** behaviour on input
sizes you have never tried. It also lets you **compare designs on paper**, before you write them.

The stakes are real because the shapes differ so much. In our run, building prefix sums by slicing and summing
inside a loop copies **500,500** elements for \( n = 1000 \), while keeping a running total does **1,000** steps. The
two functions return identical lists. Only an analysis of the loop body, or a measurement, reveals the difference,
and the gap grows as \( n \) grows.

Interviewers also expect it: after you write a solution, the next question is almost always "what is its time
complexity, and can you do better?"

## Detailed Explanation

### Rule 1: simple statements cost O(1)

Assignments, arithmetic on small numbers, comparisons, indexing `nums[i]`, `len(nums)`, and appending to a list
(amortised; see [Amortized Analysis](topic:foundations.complexity.amortized_analysis)) each cost a constant amount
of time, whatever the input size.

### Rule 2: sequential blocks add

Two loops one after the other, each of \( n \) iterations, cost \( n + n = 2n = \Theta(n) \). In general
\( O(f) + O(g) = O(\max(f, g)) \): a sequence costs as much as its most expensive part. A \( \Theta(n^2) \) step
followed by a \( \Theta(n) \) step is \( \Theta(n^2) \).

### Rule 3: nested loops multiply, when the bounds are independent

A loop of \( n \) iterations whose body costs \( O(g) \) costs \( O(n \cdot g) \). Two full nested loops over the same
input give \( n \times n = n^2 \): our run counts 64 for \( n = 8 \) and 1,048,576 for \( n = 1024 \). Over **two
different** inputs of sizes \( n \) and \( m \) the cost is \( n \cdot m \): 3000 for 1000 and 3 items. Do not write
that as \( O(n^2) \).

### Rule 4: dependent nested loops need a sum

When the inner bound depends on the outer variable, add up the inner lengths.

- `for i in range(n): for j in range(i + 1, n)` runs \( (n-1) + (n-2) + \cdots + 0 = n(n-1)/2 \) times: 28 for
  \( n = 8 \). That is about half of \( n^2 \), and still \( \Theta(n^2) \).
- A doubling outer loop `i = 1, 2, 4, …` with an inner loop of length `i` runs \( 1 + 2 + 4 + \cdots \). That sum is
  less than \( 2n \), so the code is \( \Theta(n) \) even though it has two nested loops. Our run counts 1023 for
  \( n = 1024 \).

Multiplying the worst cases, "the outer loop runs \( \log n \) times and the inner loop up to \( n \) times, so
\( O(n \log n) \)", gives a true upper bound here, but it is not tight. Summing gives the exact answer.

### Rule 5: halving and doubling give logarithms

```python-norun
while n > 0:
    n //= 2          # n: 1000, 500, 250, 125, 62, 31, 15, 7, 3, 1, 0
```

Each step removes one binary digit of \( n \), so the loop runs once per binary digit:
\( \lfloor \log_2 n \rfloor + 1 \) times for \( n \ge 1 \). Our run prints 10 steps for 1000, 20 for one million and
30 for one billion. **A thousandfold increase in \( n \) adds only about 10 steps.** The same holds for a variable
that doubles up to \( n \), and for any loop that cuts the remaining work by a constant **fraction** each step, as
binary search does.

### Rule 6: other stopping conditions

`while i * i <= n: i += 1` stops once \( i \) passes \( \sqrt{n} \), so it runs \( \lfloor \sqrt{n} \rfloor \) times:
1000 times for \( n = 10^6 \). This shape appears in prime testing by trial division.

### Rule 7: a function call costs what its body costs

A call is not one step. `sum(part)`, `max(nums)`, `sorted(nums)`, `nums[:k]`, `x in some_list`,
`some_list.index(x)`, `some_list.insert(0, x)` and `"".join(parts)` all do work proportional to the size of what
they touch. Inside a loop, that cost is multiplied by the number of iterations:

- **Slicing** `nums[:i + 1]` copies \( i + 1 \) elements. Inside a loop over \( i \) it copies
  \( 1 + 2 + \cdots + n = n(n+1)/2 \) elements in total: 500,500 for \( n = 1000 \).
- **`x in seen`** on a **list** scans it. Removing duplicates from 1000 distinct values with a list of seen values
  makes 499,500 comparisons. A `set` makes the same test O(1) on average.

The same applies to your own functions: if `is_prime(k)` costs \( O(\sqrt{k}) \), calling it for every \( k \le n \)
costs \( O(n \sqrt{n}) \). Recursive functions need a recurrence; see
[Recurrences and the Master Theorem](topic:foundations.complexity.recurrences).

### Rule 8: check with a doubling experiment

Count (or time) the work at \( n \) and at \( 2n \) and look at the ratio:

| Ratio when n doubles | Suggests |
|---|---|
| about 1, plus a constant | \( \Theta(\log n) \) |
| about 2 | \( \Theta(n) \) |
| a bit more than 2 | \( \Theta(n \log n) \) |
| about 4 | \( \Theta(n^2) \) |
| about 8 | \( \Theta(n^3) \) |

Our run from \( n = 1024 \) to \( 2048 \) gives ratios of 2.00 for the linear shapes, 4.00 for both quadratic shapes,
1.09 for halving (11 steps to 12) and 2.18 for \( n \) times halving.

## Intuition

Picture each loop as a machine that runs its body a certain number of times.

- **Two machines in a row** run one after the other. The total is the sum, and the bigger one dominates.
- **A machine inside a machine** runs completely, once per turn of the outer machine. The total is the product.
- **A halving machine** is like the guessing game "I'm thinking of a number from 1 to 1000; higher or lower?". Each
  answer throws away half the possibilities, so 10 questions always suffice. Doubling the range adds just one
  question.

For dependent loops, imagine stacking the work in rows. The triangle loop `j > i` fills half a square: rows of
length \( n-1, n-2, \ldots, 0 \). The doubling loop fills rows of length 1, 2, 4, 8, …, and the last row alone is
about as long as all the previous rows put together. So the total is at most about twice the last row, which is
less than \( 2n \).

## Mathematical Foundation

Write \( T(n) \) for the number of times the innermost statement runs.

**Sequential:** \( T(n) = T_1(n) + T_2(n) = \Theta(\max(T_1(n), T_2(n))) \).

**Independent nesting:** an outer loop of \( a(n) \) iterations with an inner loop of \( b(n) \) iterations gives
\( T(n) = a(n) \cdot b(n) \).

**Dependent nesting:** if iteration \( i \) of the outer loop runs the inner loop \( b_i \) times, then
\( T(n) = \sum_i b_i \).

Three sums cover most cases:

$$\sum_{i=1}^{n} i = \frac{n(n+1)}{2} = \Theta(n^2)$$

$$\sum_{i=0}^{k-1} 2^i = 2^k - 1$$

$$\sum_{i=1}^{n} \log_2 i = \log_2 (n!) = \Theta(n \log n)$$

**Halving:** the loop `while n > 0: n //= 2` runs \( \lfloor \log_2 n \rfloor + 1 \) times for \( n \ge 1 \). In Python
this is `n.bit_length()`.

**Square root:** the loop `i = 1; while i * i <= n: i += 1` runs \( \lfloor \sqrt{n} \rfloor \) times, which is
`math.isqrt(n)`.

## Mathematical Derivation

**Halving loop.** Let \( n \ge 1 \) have \( d \) binary digits, so \( 2^{d-1} \le n < 2^d \). Integer division by 2 drops
the last binary digit. After \( d \) steps no digits are left and \( n = 0 \), so the loop runs exactly \( d \) times.
Taking \( \log_2 \) of \( 2^{d-1} \le n < 2^d \) gives \( d - 1 \le \log_2 n < d \), so
\( d = \lfloor \log_2 n \rfloor + 1 \). Check with the run: \( n = 1024 = 2^{10} \) has 11 binary digits, and the loop
runs 11 times; \( n = 1023 \) would give 10.

**Doubling outer loop.** The outer loop takes \( i = 1, 2, 4, \ldots, 2^{k-1} \), where \( 2^{k-1} < n \le 2^k \) (for
\( n \ge 2 \)). The inner loop runs \( i \) times, so

$$T(n) = 1 + 2 + 4 + \cdots + 2^{k-1} = 2^k - 1 < 2n$$

because \( 2^{k-1} < n \) means \( 2^k < 2n \). For \( n = 1024 = 2^{10} \): \( k = 10 \) and \( T = 2^{10} - 1 = 1023 \).
For \( n = 2048 \): \( T = 2047 \). The second coding challenge asks for this count for any \( n \).

**Linear times halving.** The inner halving loop always starts from \( n \), so it runs \( \lfloor \log_2 n \rfloor + 1 \)
times on each of the \( n \) outer iterations:

$$T(n) = n(\lfloor \log_2 n \rfloor + 1) = \Theta(n \log n)$$

For \( n = 1024 \) that is \( 1024 \cdot 11 = 11264 \), as printed. Doubling \( n \) gives
\( 2048 \cdot 12 / (1024 \cdot 11) = 24/11 \approx 2.18 \): a little more than 2, the signature of \( n \log n \).

**Slice inside a loop.** Iteration \( i \) (from 0) copies \( i + 1 \) elements:

$$\sum_{i=0}^{n-1} (i + 1) = \frac{n(n+1)}{2}$$

For \( n = 1000 \) that is 500,500. For \( n = 10 \) it is 55. Both values match the run.

## Diagrams

The shapes, with the count of the innermost line and the growth class:

```text
 for i in range(n):              n                       Theta(n)
     work

 for i in range(n): work         n + n = 2n              Theta(n)
 for j in range(n): work

 for i in range(n):              n * n                   Theta(n^2)
     for j in range(n): work

 for i in range(n):              (n-1) + ... + 1 + 0     Theta(n^2)
     for j in range(i+1, n):     = n(n-1)/2
         work

 while n > 0:                    floor(log2 n) + 1       Theta(log n)
     n //= 2; work

 i = 1                           1 + 2 + 4 + ... < 2n    Theta(n)
 while i < n:
     for j in range(i): work
     i *= 2
```

Rows of work for the doubling loop at \( n = 16 \). The last row is longer than all the earlier rows together:

```text
 i = 1   #
 i = 2   ##
 i = 4   ####
 i = 8   ########
         ---------------
 total   15 = 2^4 - 1  <  2 * 16
```

Rows of work for the triangle loop at \( n = 5 \) (half a square):

```text
 i = 0   ####      4
 i = 1   ###       3
 i = 2   ##        2
 i = 3   #         1
 i = 4             0
         ---------------
 total   10 = 5 * 4 / 2
```

## Python Implementation

Each function below returns how many times its innermost line runs, so the counts can be compared with the formulas.
The program also checks the formulas for every \( n \) from 1 to 299 and measures two hidden costs.

```python
import math

# Each function returns how many times its innermost line ("the work") runs for input size n.

def single_loop(n):
    count = 0
    for i in range(n):
        count += 1
    return count

def two_loops_in_sequence(n):
    count = 0
    for i in range(n):
        count += 1
    for j in range(n):
        count += 1
    return count

def nested_full(n):
    count = 0
    for i in range(n):
        for j in range(n):
            count += 1
    return count

def nested_triangle(n):
    count = 0
    for i in range(n):
        for j in range(i + 1, n):
            count += 1
    return count

def halving(n):
    count = 0
    while n > 0:
        n //= 2
        count += 1
    return count

def linear_times_halving(n):
    count = 0
    for i in range(n):
        k = n
        while k > 0:
            k //= 2
            count += 1
    return count

def doubling_outer(n):
    """The inner loop grows, but the total is still linear."""
    count = 0
    i = 1
    while i < n:
        for j in range(i):
            count += 1
        i *= 2
    return count

patterns = [("single loop", single_loop, "n"),
            ("two loops in sequence", two_loops_in_sequence, "2n"),
            ("nested, full", nested_full, "n^2"),
            ("nested, j > i", nested_triangle, "n(n-1)/2"),
            ("halving", halving, "floor(log2 n) + 1"),
            ("n times halving", linear_times_halving, "n(floor(log2 n) + 1)"),
            ("doubling outer", doubling_outer, "< 2n")]

print(f"{'pattern':<22} {'n=8':>6} {'n=1024':>9} {'n=2048':>9} {'ratio':>6}   formula")
for name, fn, formula in patterns:
    a, b, c = fn(8), fn(1024), fn(2048)
    print(f"{name:<22} {a:>6} {b:>9} {c:>9} {c / b:>6.2f}   {formula}")

# Check the formulas exactly for many sizes.
for n in range(1, 300):
    assert nested_triangle(n) == n * (n - 1) // 2
    assert halving(n) == math.floor(math.log2(n)) + 1 == n.bit_length()
    assert linear_times_halving(n) == n * n.bit_length()
    assert doubling_outer(n) < 2 * n
print("formulas hold for n = 1..299")

# Hidden costs: a slice and a sum inside a loop.
def prefix_sums_slow(nums, counter):
    out = []
    for i in range(len(nums)):
        part = nums[:i + 1]           # copies i + 1 elements
        counter[0] += len(part)
        out.append(sum(part))         # sum touches them again; we count the copy only
    return out

def prefix_sums_fast(nums, counter):
    out, running = [], 0
    for x in nums:
        counter[0] += 1
        running += x
        out.append(running)
    return out

for n in (10, 1000):
    nums = list(range(n))
    slow, fast = [0], [0]
    assert prefix_sums_slow(nums, slow) == prefix_sums_fast(nums, fast)
    print(f"prefix sums, n = {n}: slice-and-sum copies {slow[0]} elements, running total does {fast[0]} steps")

# Hidden costs: 'in' on a list scans it.
def dedupe_with_list(nums, counter):
    seen = []
    for x in nums:
        for y in seen:                # what "x in seen" does for a list
            counter[0] += 1
            if y == x:
                break
        else:
            seen.append(x)
    return seen

c = [0]
dedupe_with_list(list(range(1000)), c)
print("dedupe 1000 distinct values with a list: comparisons =", c[0])

# Other shapes: a loop that stops at the square root, and two different input sizes.
def up_to_square_root(n):
    count, i = 0, 1
    while i * i <= n:
        count += 1
        i += 1
    return count

def two_inputs(a, b):
    count = 0
    for x in a:
        for y in b:
            count += 1
    return count

for n in (100, 10**6):
    assert up_to_square_root(n) == math.isqrt(n)
    print(f"square-root loop, n = {n}: {up_to_square_root(n)} iterations")
print("nested loops over 1000 and 3 items:", two_inputs(range(1000), range(3)), "iterations")

# Logarithms: how many times can you halve before reaching 0?
for n in (1, 2, 3, 1000, 10**6, 10**9):
    print(f"halving steps for n = {n}: {halving(n)}")
print("halving steps for n = 1023:", halving(1023))

# Numbers used in the lesson's diagrams and examples.
n, trail = 1000, [1000]
while n > 0:
    n //= 2
    trail.append(n)
print("halving 1000:", trail)
print("doubling loop at n = 16:", doubling_outer(16), "| triangle loop at n = 5:", nested_triangle(5))
big = 2**53 - 1
print("2**53 - 1: float log2 gives", int(math.log2(big)) + 1, "digits, bit_length gives", big.bit_length())
n = 10**5
print(f"n = 10^5: n^2 = {n * n:.0e}, n*log2(n) = {n * math.log2(n):.2e}")
```

Output of this program:

```text
pattern                   n=8    n=1024    n=2048  ratio   formula
single loop                 8      1024      2048   2.00   n
two loops in sequence      16      2048      4096   2.00   2n
nested, full               64   1048576   4194304   4.00   n^2
nested, j > i              28    523776   2096128   4.00   n(n-1)/2
halving                     4        11        12   1.09   floor(log2 n) + 1
n times halving            32     11264     24576   2.18   n(floor(log2 n) + 1)
doubling outer              7      1023      2047   2.00   < 2n
formulas hold for n = 1..299
prefix sums, n = 10: slice-and-sum copies 55 elements, running total does 10 steps
prefix sums, n = 1000: slice-and-sum copies 500500 elements, running total does 1000 steps
dedupe 1000 distinct values with a list: comparisons = 499500
square-root loop, n = 100: 10 iterations
square-root loop, n = 1000000: 1000 iterations
nested loops over 1000 and 3 items: 3000 iterations
halving steps for n = 1: 1
halving steps for n = 2: 2
halving steps for n = 3: 2
halving steps for n = 1000: 10
halving steps for n = 1000000: 20
halving steps for n = 1000000000: 30
halving steps for n = 1023: 10
halving 1000: [1000, 500, 250, 125, 62, 31, 15, 7, 3, 1, 0]
doubling loop at n = 16: 15 | triangle loop at n = 5: 10
2**53 - 1: float log2 gives 54 digits, bit_length gives 53
n = 10^5: n^2 = 1e+10, n*log2(n) = 1.66e+06
```

## Step-by-Step Code Explanation

1. **Counting functions.** Each pattern function increments `count` exactly where the "work" would be, and returns
   it. Counting instead of timing makes the results exact and identical on every machine.
2. **The table** calls each function at \( n = 8 \), 1024 and 2048. The `ratio` column divides the 2048 count by the
   1024 count: the doubling experiment from Rule 8.
3. **`nested_triangle`** uses `range(i + 1, n)`, so iteration \( i \) runs \( n - 1 - i \) times. The counts 28 and
   523,776 equal \( n(n-1)/2 \) for \( n = 8 \) and 1024.
4. **`halving`** changes its own copy of `n`; the caller's variable is not affected, because integers are immutable
   and `n //= 2` rebinds the local name.
5. **`linear_times_halving`** resets `k = n` on every outer iteration. Forgetting that reset (halving `n` itself)
   would change the cost completely: the inner loop would only run in the first outer iteration.
6. **`doubling_outer`** looks like an \( n \log n \) shape, but the assertions show `doubling_outer(n) < 2 * n` for
   every tested \( n \).
7. **The `for n in range(1, 300)` block** checks each closed formula against the counted value, including
   `n.bit_length()` for the halving loop. Assertions stop the program with an error if a formula is wrong.
8. **`prefix_sums_slow`** builds `nums[:i + 1]` on every iteration. The counter adds the length of each copy. It
   does not even count the work of `sum`, which roughly doubles the cost again.
9. **`prefix_sums_fast`** keeps a running total, so each element is touched once. Both functions return the same
   list, as the `assert` checks.
10. **`dedupe_with_list`** writes out the scan that `x in seen` performs on a list, so the comparisons can be counted.
    The `for ... else` clause runs only when the inner loop did not `break`, which means `x` was not found.
11. **`up_to_square_root`** and **`two_inputs`** show the last two shapes. The assertion compares the square-root loop
    with `math.isqrt`.

## Practical Examples

**Example 1: analyse from the inside out.**

```python-norun
def count_common(a, b):          # len(a) = n, len(b) = m
    common = 0
    for x in a:                  # n iterations
        if x in b:               # b is a list: scans up to m elements
            common += 1
    return common
```

The body costs \( O(m) \) and runs \( n \) times, so the total is \( O(n \cdot m) \). Converting `b` to a set once costs
\( O(m) \). After that each membership test is \( O(1) \) on average, so the total becomes \( O(n + m) \).

**Example 2: a loop that looks quadratic but is not.**

```python-norun
i = 0
while i < len(nums):
    j = i
    while j < len(nums) and nums[j] == nums[i]:
        j += 1
    # nums[i:j] is one run of equal values
    i = j
```

The inner loop advances `j`, and the outer loop jumps `i` to `j`. Each index is visited by `j` exactly once over the
whole run, so the total work is \( \Theta(n) \). This is the idea behind the two-pointer technique. When the inner
loop never moves backwards, count the total movement, not the product of the loop lengths.

**Example 3: hidden quadratic string building.**

```python-norun
s = ""
for word in words:
    s = s + word + " "     # may copy the whole string so far
```

Strings are immutable, so `s + word` can create a new string by copying everything built so far, which totals
\( O(L^2) \) for a final length \( L \). CPython sometimes optimises this pattern in place, but the language does not
guarantee it. `" ".join(words)` is guaranteed \( O(L) \).

**Example 4: the doubling experiment.** If you cannot see the shape, count or time the function at \( n \), \( 2n \)
and \( 4n \). Ratios near 4 point to quadratic growth. The lesson
[Measuring Performance](topic:foundations.python_for_dsa.benchmarking) does this with real timings.

## Real-World Applications

- **Code review.** Spotting `x in some_list` or `list.insert(0, x)` inside a loop is one of the most common
  performance fixes in real code. Replacing the list with a set or a `collections.deque` turns \( O(n^2) \) into
  \( O(n) \).
- **Database queries.** The "N+1 query" problem is a loop that runs one query per item, a hidden cost inside a loop.
  The fix is one query that fetches everything.
- **Data processing.** Pipelines that are fine on a sample and then crawl on the full data set usually hide a nested
  loop. A quick doubling experiment on growing samples exposes the problem early.
- **Interviews.** Every solution is followed by "what is the complexity?" The rules in this lesson answer it, and
  Rule 7 is where most candidates slip.
- **Choosing an approach before coding.** If \( n = 10^5 \), an \( O(n^2) \) algorithm means about \( 10^{10} \) steps,
  which is far too slow in Python. \( O(n \log n) \) means a few million steps, which is fine. Estimating that tells you
  what to write before you write it.

## Common Mistakes

- **Treating every nested loop as \( n^2 \).** The doubling loop above is \( \Theta(n) \). The two-pointer loop is
  \( \Theta(n) \). Always ask how many times the inner body runs **in total**.
- **Treating library calls as one step.** `sum`, `max`, `sorted`, slicing, `in` on a list, `list.index`,
  `list.remove`, `list.insert(0, …)` and `list.pop(0)` are all linear or worse.
- **Writing \( O(n^2) \) for two different inputs.** Nested loops over lists of sizes \( n \) and \( m \) cost \( O(nm) \).
  If \( m \) is always 3, that is \( O(n) \).
- **Forgetting that the loop variable may change inside the loop.** In `while i < n`, check what happens to `i`
  (and to `n`) in every branch, including the `continue` paths.
- **Off-by-one in logarithmic counts.** The halving loop runs \( \lfloor \log_2 n \rfloor + 1 \) times, not
  \( \log_2 n \) times. For Big-O the difference does not matter; for an exact count, as in the first coding
  challenge, it does.
- **Computing exact logarithms with floats.** `int(math.log2(n)) + 1` is wrong for some large integers, such as
  \( 2^{53} - 1 \), because the floating-point result rounds up. Use `n.bit_length()`.
- **Ignoring the cost of building the input.** Building a set from a list costs \( O(n) \) once. That is usually
  worth it, but it is not free.

## Limitations

- **Counts are not times.** A \( \Theta(n) \) loop in pure Python is many times slower than a \( \Theta(n) \) built-in
  written in C, such as `sum`. Analysis gives the growth; measurement gives the constant.
- **Average-case costs hide spikes.** Set and dictionary operations are O(1) on average, with a worst case of O(n).
  List appends are O(1) amortised, but an individual append can take O(n) when the list grows.
- **Python's own costs are implementation details.** The Python wiki's *TimeComplexity* page documents CPython. Other
  implementations, and future versions, may differ.
- **Not every loop has a simple formula.** Loops whose stopping point depends on the data, such as the Collatz
  process, may need a different kind of argument, or may have no known bound at all.
- **Recursion needs more tools.** A function that calls itself is analysed with recurrences, which is the topic of a
  later lesson.

## Comparison with Related Concepts

| Approach | What it gives | Strength | Weakness |
|---|---|---|---|
| Loop-structure analysis (this lesson) | Growth class, often an exact count | Fast, works before the code exists | Misses constants and hidden costs unless you look carefully |
| Counting with instrumentation | Exact counts for chosen inputs | Checks an analysis precisely | You must decide what to count |
| Timing (benchmarks) | Real seconds on one machine | Includes every real cost | Noisy; machine-specific |
| Recurrences | Cost of recursive algorithms | Handles divide and conquer | Needs solving techniques |
| Amortised analysis | Average cost per operation over a sequence | Explains cheap appends | Says nothing about one single operation |

- **Time versus space.** This lesson counts steps. [Space Complexity](topic:foundations.complexity.space_complexity)
  counts memory with the same notation. The slicing example costs extra memory as well as time.
- **Exact counts versus growth classes.** Both the full nested loop (\( n^2 \)) and the triangle loop (\( n(n-1)/2 \)) are
  \( \Theta(n^2) \). The exact count tells you the triangle does about half the work.

## Interview Questions

1. **What is the time complexity of two nested loops where the inner loop runs from `i + 1` to `n`?**
   \( \Theta(n^2) \): the inner loop runs \( n(n-1)/2 \) times in total, about half of \( n^2 \), and constants are
   dropped.
2. **A loop halves `n` until it reaches 0. How many iterations?** \( \lfloor \log_2 n \rfloor + 1 \) for \( n \ge 1 \),
   so \( \Theta(\log n) \). For one billion that is 30.
3. **Why can `if x in items` inside a loop make a function quadratic?** If `items` is a list, `in` scans it, which
   costs \( O(n) \), so a loop of \( n \) iterations costs \( O(n^2) \). Convert the list to a set first for \( O(1) \)
   average lookups.
4. **What is the complexity of a loop that doubles `i` while an inner loop runs `i` times?** \( \Theta(n) \), because
   \( 1 + 2 + 4 + \cdots \) up to below \( n \) sums to less than \( 2n \).

## Mini Assignment

1. Write the exact count and the growth class for each of these loops, then confirm them by adding a counter:
   (a) `for i in range(n): for j in range(i): ...`;
   (b) `for i in range(n): for j in range(0, n, 2): ...`;
   (c) `i = n; while i > 1: i = i // 3`;
   (d) `for i in range(1, n + 1): j = 1; while j < i: j *= 2`.
2. Write `has_pair_with_sum(nums, target)` twice: once with two nested loops, and once with a set of the values seen
   so far. Count the comparisons or set lookups each version makes for `nums = list(range(n))` and a target that is
   not reachable, for \( n = 1000 \) and \( 2000 \). Compute the doubling ratios.
3. Rewrite `prefix_sums_slow` so that it still uses `sum` but makes only \( O(n) \) total work. Explain why it is now
   linear.
4. Find a function in code you have written that calls `in`, `index`, `remove` or `insert(0, …)` on a list inside a
   loop. Estimate its cost before and after switching to a better data structure.

## Summary

- Simple statements are \( O(1) \). Sequential blocks **add**, and the largest one dominates. Independent nested loops
  **multiply**.
- Dependent nested loops need a **sum**. The triangle loop is \( n(n-1)/2 \), 523,776 at \( n = 1024 \). The doubling
  loop sums to \( 2^k - 1 < 2n \), 1023 at \( n = 1024 \).
- Halving or doubling gives \( \lfloor \log_2 n \rfloor + 1 \) steps: 10, 20 and 30 for a thousand, a million and a
  billion.
- A loop that stops at \( \sqrt{n} \) runs \( \lfloor \sqrt{n} \rfloor \) times: 1000 for one million.
- Function calls cost what their bodies cost. Slicing inside a loop copied 500,500 elements for \( n = 1000 \), against
  1000 steps for a running total. `in` on a list made 499,500 comparisons for 1000 distinct values.
- A doubling experiment checks an analysis: ratios near 2 mean linear, a bit above 2 means \( n \log n \), near 4
  means quadratic.

## Further Reading

- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 4th
  edition, MIT Press, 2022. Section 2.2, "Analyzing algorithms", and Appendix A, "Summations".
- Robert Sedgewick and Kevin Wayne, *Algorithms*, 4th edition, Addison-Wesley, 2011. Section 1.4, "Analysis of
  Algorithms": tilde notation, cost models and doubling ratios.
- Jon Bentley, *Programming Pearls*, 2nd edition, Addison-Wesley, 1999. Column 8, "Algorithm Design Techniques",
  improves one problem from cubic to linear time.
- Python wiki, *TimeComplexity*: [wiki.python.org/moin/TimeComplexity](https://wiki.python.org/moin/TimeComplexity)
- Python documentation, `int.bit_length`:
  [docs.python.org/3/library/stdtypes.html#int.bit_length](https://docs.python.org/3/library/stdtypes.html#int.bit_length)
