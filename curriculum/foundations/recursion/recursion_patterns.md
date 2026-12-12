---
title: Recursion Patterns
level: beginner
minutes: 50
runtime: 0
prerequisites: foundations.recursion.recursion_basics
visualizations: recursion_stack
exercises: dsa.recp.subsets, dsa.recp.climb_ways, dsa.recp.evaluate
---

## Learning Objectives

By the end of this lesson you will be able to:

- Recognise **linear**, **branching**, **divide-and-conquer** and **mutual** recursion.
- Draw the **recursion tree** of a function and read its number of calls, its depth and its total work from it.
- Explain why plain recursive Fibonacci is exponential, and count its calls exactly.
- Fix repeated work with **memoisation**, by hand with a dictionary or with `functools.lru_cache`.
- Generate every subset of a list by branching on a choice, and parse arithmetic with mutually recursive functions.

## Prerequisites

- [Recursion Basics](topic:foundations.recursion.recursion_basics): base and recursive cases, stack frames, counting
  calls and depth.
- [Recurrences and the Master Theorem](topic:foundations.complexity.recurrences) is helpful but not required: this lesson counts
  calls directly.
- Python dictionaries and nested functions.

## Introduction

Recursive functions differ in **how many** calls each call makes, and **how much smaller** each call's input is.
Those two choices decide the shape of the recursion tree, and the shape decides the cost.

- `digit_sum(n)` makes one call on a number with one digit fewer: a straight chain.
- `fib(n)` makes two calls, on \( n-1 \) and \( n-2 \): a bushy tree that repeats the same work again and again.
- `max_of(nums)` makes two calls on the two halves: a balanced tree only \( \log_2 n \) levels deep.
- `expr`, `term` and `factor` in an expression parser call **each other**, following a grammar.

This lesson looks at each pattern, measures it, and shows how to read its cost from a picture.

## Why This Concept Exists

Most recursive algorithms you will meet are one of a few patterns. Knowing the pattern tells you the cost before you
write a line of code:

- One call on \( n - 1 \) with constant work: \( O(n) \) time and \( O(n) \) depth.
- Two calls on \( n - 1 \) and \( n - 2 \), with no memory of earlier answers: exponential time.
- Two calls on halves with \( O(n) \) work to combine: \( O(n \log n) \), the cost of merge sort.
- A choice made \( n \) times, two ways each: \( 2^n \) outcomes, the cost of brute-force search.

The patterns also show where to improve. A tree with repeated sub-problems needs memoisation; a deep chain may need
a loop; a branching search may need pruning.

## Detailed Explanation

### Linear recursion

Each call makes **at most one** recursive call. The calls form a chain, so the number of calls equals the depth.
`digit_sum(n)` removes the last digit and recurses on the rest:

```python-norun
def digit_sum(n):
    if n < 10:
        return n
    return n % 10 + digit_sum(n // 10)
```

A 30-digit number takes 30 calls. Factorial, summing a list by index and binary search are linear too. Binary search
is short because it halves its range at each call, so its chain is only about \( \log_2 n \) long.

### Branching (tree) recursion

Each call can make **two or more** calls. The calls form a tree. Fibonacci is the standard example:

$$ F(0) = 0, \quad F(1) = 1, \quad F(n) = F(n-1) + F(n-2) $$

The code copies the definition, and it is correct, but slow. `fib(n - 1)` itself calls `fib(n - 2)`, so `fib(n - 2)`
is computed twice, `fib(n - 3)` three times, `fib(n - 4)` five times, and so on. The counts are Fibonacci numbers
themselves: inside `fib(20)`, `fib(10)` is computed 89 times and `fib(1)` 6765 times.

### Memoisation: remember what you computed

If a function always returns the same answer for the same argument, store each answer the first time and look it up
afterwards. This is **memoisation** (from "memo", a note to yourself):

```python-norun
def fib_memo(n, memo=None):
    if memo is None:
        memo = {}
    if n < 2:
        return n
    if n not in memo:
        memo[n] = fib_memo(n - 1, memo) + fib_memo(n - 2, memo)
    return memo[n]
```

Now each value from 2 to \( n \) is computed once. The tree collapses to a chain with short side branches, and the
calls drop from exponential to \( 2n - 1 \). The standard library does the same with a decorator:

```python-norun
from functools import lru_cache

@lru_cache(maxsize=None)
def fib_cached(n):
    return n if n < 2 else fib_cached(n - 1) + fib_cached(n - 2)
```

Memoisation only works when the answer depends on the arguments alone, and the arguments are hashable (numbers,
strings, tuples; not lists). It trades memory for time: the memo holds one entry per distinct argument. Memoised
recursion is the top-down form of **dynamic programming**, covered in depth in a later domain.

### Divide and conquer

Split the input into parts, solve each part recursively, and combine the answers. `max_of` splits a range in half:

```python-norun
def max_of(nums, lo, hi):
    if hi - lo == 1:
        return nums[lo]
    mid = (lo + hi) // 2
    return max(max_of(nums, lo, mid), max_of(nums, mid, hi))
```

The tree has \( n \) leaves (one per item) and every inner node has two children, so it has \( 2n - 1 \) nodes in all.
Its depth is only \( \lceil \log_2 n \rceil + 1 \): 11 levels for 1000 items. Merge sort and quicksort have the same
shape, with more work at each node.

### Branching on a choice

Many search problems make a sequence of yes-or-no decisions. To list every subset of `items`, decide about the first
item: leave it out or take it. Either way, the rest is the same problem on a shorter list:

```python-norun
def subsets(items):
    if not items:
        return [[]]                                   # one subset: the empty one
    rest = subsets(items[1:])
    return rest + [[items[0]] + s for s in rest]      # without the first item, then with it
```

Each item doubles the count, so \( n \) items have \( 2^n \) subsets. This version makes only one recursive call per
level, \( n + 1 \) calls in all, but each level doubles the list it returns, so the work grows with the \( 2^n \)
subsets it builds. A version that makes two calls, one for "leave it" and one for "take it", has a recursion tree
with \( 2^n \) leaves. That form is the start of **backtracking**, which adds the ability to stop exploring a branch
early. Note that the base case returns `[[]]`, a list holding one empty
subset. Returning `[]` would mean "no subsets at all", and every later step would build on nothing.

### Mutual recursion

Two or more functions that call each other. A tiny example is `is_even(n)`, which returns `is_odd(n - 1)`, and
`is_odd(n)`, which returns `is_even(n - 1)`. A useful example is parsing arithmetic. The grammar is recursive:

```text
expr   := term ( ("+" | "-") term )*
term   := factor ( "*" factor )*
factor := number | "(" expr ")"
```

Each rule becomes one function. `factor` calls `expr` when it meets a parenthesis, so `expr` → `term` → `factor` →
`expr` forms a cycle. Precedence comes from the nesting: `*` is handled deeper (in `term`), so it binds tighter.
Left-to-right order for `2 - 3 - 4` comes from the loop in `expr`. Recursing on the right instead
(`term() - expr()`) would compute \( 2 - (3 - 4) = 3 \), which is wrong.

## Intuition

A recursion tree is a family tree of calls. The root is the first call; each call's children are the calls it
makes. Then:

- the **number of nodes** is the number of calls,
- the **height** is the deepest the stack gets,
- the **total work** is the sum of the work done at every node.

A chain is a tall thin tree: many levels, one node each. Fibonacci is a tall bushy tree: \( n \) levels and nodes
multiplying at every level, most of them duplicates. Divide and conquer is a short wide tree: few levels, with the
same total work on each level. Memoisation prunes every duplicate subtree to a single lookup.

## Mathematical Foundation

**Calls made by plain Fibonacci.** Let \( C(n) \) be the calls made by `fib(n)`. A call on 0 or 1 makes no further
calls; any other call makes one call on each of \( n - 1 \) and \( n - 2 \):

$$ C(0) = C(1) = 1, \qquad C(n) = C(n-1) + C(n-2) + 1 $$

**Calls made by divide and conquer.** For `max_of` on \( n \) items:

$$ C(1) = 1, \qquad C(n) = C(\lfloor n/2 \rfloor) + C(\lceil n/2 \rceil) + 1 $$

**Work in a recursion tree.** When each call on size \( n \) does \( f(n) \) work and makes \( a \) calls on size
\( n/b \), level \( k \) of the tree has \( a^k \) nodes of size \( n/b^k \). The total work is

$$ T(n) = \sum_{k=0}^{\log_b n} a^k \, f\left(\frac{n}{b^k}\right) $$

For merge sort, \( a = b = 2 \) and \( f(n) = n \): every level does \( 2^k \cdot n/2^k = n \) work.

**Choices.** Making \( n \) independent choices with \( m \) options each gives \( m^n \) outcomes. Subsets are the case
\( m = 2 \).

## Mathematical Derivation

**Plain Fibonacci makes \( 2F(n+1) - 1 \) calls.** Add 1 to both sides of the recurrence and write
\( D(n) = C(n) + 1 \):

$$ D(n) = C(n-1) + C(n-2) + 2 = D(n-1) + D(n-2), \qquad D(0) = D(1) = 2 $$

\( D \) follows the Fibonacci rule with starting values twice \( F(1) = F(2) = 1 \), so \( D(n) = 2F(n+1) \) and
\( C(n) = 2F(n+1) - 1 \). Since \( F(n) \) grows like \( \varphi^n / \sqrt{5} \) with
\( \varphi = (1 + \sqrt{5})/2 \approx 1.618 \), each step up in \( n \) multiplies the calls by about 1.618. The program
checks the formula for \( n \) = 5 to 25 and prints the ratio of calls for 25 and 24.

**Memoised Fibonacci makes \( 2n - 1 \) calls.** The first call is one call. Each value \( k \) from 2 to \( n \) is
computed exactly once, and computing it makes two calls. Every other call is a base case or a memo lookup that makes
no calls. So the total is \( 1 + 2(n-1) = 2n - 1 \).

**Divide and conquer makes \( 2n - 1 \) calls.** The recursion tree is a full binary tree (every inner node has two
children) with \( n \) leaves. Such a tree has \( n - 1 \) inner nodes, because each inner node joins two subtrees into
one and it takes \( n - 1 \) joins to go from \( n \) leaves to one tree. That gives \( n + (n-1) = 2n - 1 \) nodes.

**Merge-sort work is \( n(\log_2 n + 1) \)** for \( n \) a power of 2: there are \( \log_2 n + 1 \) levels (sizes
\( n, n/2, \dots, 1 \)) and each level does \( n \) work. For \( n = 16 \) that is \( 16 \times 5 = 80 \).

## Diagrams

The recursion tree of plain `fib(5)`. The repeated subtrees are what memoisation removes:

```text
                         fib(5)
                /                    \
           fib(4)                    fib(3)
          /      \                  /      \
      fib(3)     fib(2)         fib(2)    fib(1)
      /    \     /    \         /    \
  fib(2) fib(1) fib(1) fib(0) fib(1) fib(0)
  /    \
fib(1) fib(0)

15 calls: fib(3) twice, fib(2) three times, fib(1) five times.
```

With memoisation, each value is computed once; repeat calls are answered from the memo (marked "memo"):

```text
fib(5) -> fib(4) -> fib(3) -> fib(2) -> fib(1)
                                     -> fib(0)
                           -> fib(1)
                 -> fib(2) memo
       -> fib(3) memo
```

Divide and conquer on 8 items: a short, balanced tree with the same total size on every level:

```text
level 0:                 [0..8)                   size 8
level 1:         [0..4)          [4..8)           sizes 4 + 4
level 2:     [0..2)  [2..4)  [4..6)  [6..8)       sizes 2 + 2 + 2 + 2
level 3:    [0][1]  [2][3]  [4][5]  [6][7]        sizes 1 x 8
```

## Python Implementation

The program measures each pattern: a linear chain, plain Fibonacci against its call formula, how often each argument
is recomputed, memoisation by hand and with `lru_cache`, divide and conquer, the work per level of a merge-sort-shaped
tree, branching over subsets, and a mutually recursive expression evaluator.

```python
from functools import lru_cache

# 1. Linear recursion: one call per level.
calls = 0
def digit_sum(n):
    global calls
    calls += 1
    if n < 10:
        return n
    return n % 10 + digit_sum(n // 10)

for n in (7, 12345, 10 ** 30 - 1):
    calls = 0
    s = digit_sum(n)
    print(f"digit_sum of a {len(str(n))}-digit number = {s}, calls = {calls}")

# 2. Branching recursion: two calls per level. Count the calls made by plain Fibonacci.
calls = 0
def fib(n):
    global calls
    calls += 1
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)

def fib_loop(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a

prev = None
for n in (5, 10, 15, 20, 25):
    calls = 0
    value = fib(n)
    predicted = 2 * fib_loop(n + 1) - 1
    print(f"fib({n:2}) = {value:6} | calls = {calls:6} | 2*F({n + 1}) - 1 = {predicted:6}")

calls = 0; fib(24); c24 = calls
calls = 0; fib(25); c25 = calls
print("calls(25) / calls(24) =", round(c25 / c24, 3), "| golden ratio =", round((1 + 5 ** 0.5) / 2, 3))

# 3. The recursion tree repeats work: how often is each argument computed inside fib(20)?
seen = {}
def fib_count(n):
    seen[n] = seen.get(n, 0) + 1
    if n < 2:
        return n
    return fib_count(n - 1) + fib_count(n - 2)

fib_count(20)
print("inside fib(20):", ", ".join(f"fib({k}) x{seen[k]}" for k in (20, 19, 18, 17, 10, 2, 1)))

# 4. Memoisation: remember each answer, so every argument is computed once.
memo_calls = 0
def fib_memo(n, memo=None):
    global memo_calls
    memo_calls += 1
    if memo is None:
        memo = {}
    if n < 2:
        return n
    if n not in memo:
        memo[n] = fib_memo(n - 1, memo) + fib_memo(n - 2, memo)
    return memo[n]

for n in (20, 100, 500):
    memo_calls = 0
    v = fib_memo(n)
    assert v == fib_loop(n)
    print(f"fib_memo({n}): {len(str(v))} digits, calls = {memo_calls} = 2n - 1: {memo_calls == 2 * n - 1}")

@lru_cache(maxsize=None)
def fib_cached(n):
    return n if n < 2 else fib_cached(n - 1) + fib_cached(n - 2)

print("fib_cached(100) =", fib_cached(100), "| cache misses:", fib_cached.cache_info().misses)

# 5. Divide and conquer: split in half, solve both halves, combine.
calls = deepest = 0
def max_of(nums, lo, hi, depth=1):
    global calls, deepest
    calls += 1
    deepest = max(deepest, depth)
    if hi - lo == 1:
        return nums[lo]
    mid = (lo + hi) // 2
    return max(max_of(nums, lo, mid, depth + 1), max_of(nums, mid, hi, depth + 1))

for n in (8, 100, 1000):
    data = [(7 * i) % n for i in range(n)]
    calls = deepest = 0
    m = max_of(data, 0, n)
    print(f"max_of {n:4} items = {m:3} | calls = {calls:4} (2n - 1 = {2 * n - 1}) | depth = {deepest}")

# 6. Work per level of a recursion tree: T(n) = 2T(n/2) + n, as in merge sort.
work_by_level = {}
def split_work(n, level=0):
    work_by_level[level] = work_by_level.get(level, 0) + n   # n units of work at this node
    if n > 1:
        split_work(n // 2, level + 1)
        split_work(n - n // 2, level + 1)

split_work(16)
print("n = 16, work per level:", [work_by_level[k] for k in sorted(work_by_level)],
      "| total =", sum(work_by_level.values()))

# 7. Branching on a choice: every subset of a list (take the first item or leave it).
def subsets(items):
    if not items:
        return [[]]
    rest = subsets(items[1:])
    return rest + [[items[0]] + s for s in rest]

print("subsets of [1, 2, 3]:", subsets([1, 2, 3]))
print("number of subsets of 10 items:", len(subsets(list(range(10)))))

# 8. Mutual recursion: functions that call each other, following a grammar.
#    expr   := term ('+' term | '-' term)*
#    term   := factor ('*' factor)*
#    factor := number | '(' expr ')'
def evaluate(text):
    tokens = text.replace("(", " ( ").replace(")", " ) ").replace("+", " + ") \
                 .replace("-", " - ").replace("*", " * ").split()
    pos = 0

    def expr():
        nonlocal pos
        value = term()
        while pos < len(tokens) and tokens[pos] in "+-":
            op = tokens[pos]; pos += 1
            value = value + term() if op == "+" else value - term()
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
        tok = tokens[pos]; pos += 1
        if tok == "(":
            value = expr()          # factor calls expr, which calls term, which calls factor
            pos += 1                # skip ")"
            return value
        return int(tok)

    return expr()

for e in ("2 * (3 + 4) + 5", "2 - 3 - 4", "2 * 3 + 4 * 5", "((7))"):
    print(f"{e!r:20} = {evaluate(e)}")
```

Output of this program:

```text
digit_sum of a 1-digit number = 7, calls = 1
digit_sum of a 5-digit number = 15, calls = 5
digit_sum of a 30-digit number = 270, calls = 30
fib( 5) =      5 | calls =     15 | 2*F(6) - 1 =     15
fib(10) =     55 | calls =    177 | 2*F(11) - 1 =    177
fib(15) =    610 | calls =   1973 | 2*F(16) - 1 =   1973
fib(20) =   6765 | calls =  21891 | 2*F(21) - 1 =  21891
fib(25) =  75025 | calls = 242785 | 2*F(26) - 1 = 242785
calls(25) / calls(24) = 1.618 | golden ratio = 1.618
inside fib(20): fib(20) x1, fib(19) x1, fib(18) x2, fib(17) x3, fib(10) x89, fib(2) x4181, fib(1) x6765
fib_memo(20): 4 digits, calls = 39 = 2n - 1: True
fib_memo(100): 21 digits, calls = 199 = 2n - 1: True
fib_memo(500): 105 digits, calls = 999 = 2n - 1: True
fib_cached(100) = 354224848179261915075 | cache misses: 101
max_of    8 items =   7 | calls =   15 (2n - 1 = 15) | depth = 4
max_of  100 items =  99 | calls =  199 (2n - 1 = 199) | depth = 8
max_of 1000 items = 999 | calls = 1999 (2n - 1 = 1999) | depth = 11
n = 16, work per level: [16, 16, 16, 16, 16] | total = 80
subsets of [1, 2, 3]: [[], [3], [2], [2, 3], [1], [1, 3], [1, 2], [1, 2, 3]]
number of subsets of 10 items: 1024
'2 * (3 + 4) + 5'    = 19
'2 - 3 - 4'          = -5
'2 * 3 + 4 * 5'      = 26
'((7))'              = 7
```

## Step-by-Step Code Explanation

1. **`digit_sum`** makes one call per digit: 1 call for a 1-digit number, 5 for 12345 and 30 for a 30-digit number.
2. **`fib`** counts its own calls. For every \( n \) the count equals \( 2F(n+1) - 1 \), with \( F \) computed by a loop.
   The count grows by a factor of 1.618 per step, the golden ratio.
3. **`fib_count`** records how often each argument appears inside `fib(20)`. The top two values appear once, then
   the counts follow the Fibonacci numbers: 2, 3, … , 89 for `fib(10)`, up to 6765 for `fib(1)`.
4. **`fib_memo`** passes one dictionary down the calls. It makes exactly \( 2n - 1 \) calls: 39, 199 and 999 for
   \( n \) = 20, 100 and 500. `fib_memo(500)` has 105 digits and agrees with the loop version.
5. **`fib_cached`** uses `lru_cache`. The cache records 101 misses for `fib_cached(100)`: one per value from 0 to 100,
   each computed once.
6. **`max_of`** splits the range in half. It makes \( 2n - 1 \) calls and reaches depth 4, 8 and 11 for 8, 100 and 1000
   items: \( \lceil \log_2 n \rceil + 1 \).
7. **`split_work`** adds \( n \) units of work at each node of a tree that halves \( n \). For 16 every level totals 16,
   over 5 levels: 80 in all.
8. **`subsets`** returns 8 subsets of `[1, 2, 3]`: first those without 1, then the same ones with 1 in front. Ten
   items give 1024 subsets.
9. **`evaluate`** tokenises the text, then `expr`, `term` and `factor` call each other. It gives 19 for
   `2 * (3 + 4) + 5`, \( -5 \) for `2 - 3 - 4` and 26 for `2 * 3 + 4 * 5`.

## Practical Examples

**Example 1: counting paths in a grid.** The number of ways to walk from the top-left to the bottom-right corner of
a grid, moving only right or down, is the number for the cell to the right plus the number for the cell below. Plain
recursion repeats cells exponentially often; memoising on `(row, col)` computes each cell once.

**Example 2: climbing stairs.** If you can take 1, 2 or 3 steps at a time, the number of ways to climb \( n \) steps
is the sum of the ways for \( n - 1 \), \( n - 2 \) and \( n - 3 \). This is branching recursion with three branches;
with memoisation it is \( O(n) \).

**Example 3: a calculator.** The evaluator in this lesson, extended with `/` and unary minus, is how simple
calculators and many configuration languages read expressions. It is called a **recursive descent parser**.

## Real-World Applications

- **Compilers and interpreters.** Recursive descent parsers read programming languages, JSON and SQL by turning each
  grammar rule into a function.
- **Sorting.** Merge sort and quicksort are divide-and-conquer recursion; Python's own `sorted` uses Timsort, which
  finds sorted runs in the data and merges them.
- **Caching.** `functools.lru_cache` and `functools.cache` memoise expensive functions in real code, such as
  repeated lookups or calculations on the same inputs.
- **Search and puzzles.** Branching on choices generates subsets, permutations and puzzle moves; adding pruning gives
  the backtracking solvers used for Sudoku and scheduling.

## Common Mistakes

1. **Branching without memoisation.** Copying a recurrence such as Fibonacci straight into code gives exponential
   time. If the same arguments come up again and again, memoise.
2. **Memoising a function that is not pure.** If the answer depends on something other than the arguments (a global
   variable, the time, a list that changes), cached answers go stale.
3. **Unhashable arguments.** `lru_cache` needs hashable arguments. Pass a tuple, or the start and end indices,
   instead of a list.
4. **Returning `[]` instead of `[[]]` for the empty input of a subset generator.** The empty list has exactly one
   subset.
5. **Sharing lists between results.** Appending an item to a subset that is also used elsewhere changes both. Build
   a new list (`[x] + s`).
6. **Right recursion for left-associative operators.** Parsing `a - b - c` as `a - (b - c)` gives wrong answers. Use
   a loop for repeated operators at the same level.

## Limitations

- **Depth.** Memoised recursion on \( n \) still goes about \( n \) calls deep, so it hits Python's depth limit for
  large \( n \). The [Recursion Limits and Iteration](topic:foundations.recursion.recursion_limits) lesson shows how to
  compute the same values bottom-up with a loop.
- **Memory for the memo.** A memo keeps one entry per distinct argument. For two or three arguments that can be a lot
  of entries.
- **Exponential output.** Some problems, such as listing all subsets, have \( 2^n \) answers. No pattern makes listing
  them faster than the output size; only counting them or pruning branches helps.

## Comparison with Related Concepts

| Pattern | Calls per call | Input size per call | Calls in total | Depth |
|---|---|---|---|---|
| Linear | 1 | \( n - 1 \) | \( n \) | \( n \) |
| Linear, halving | 1 | \( n/2 \) | \( \log_2 n \) | \( \log_2 n \) |
| Branching (plain Fibonacci) | 2 | \( n-1 \), \( n-2 \) | about \( 1.618^n \) | \( n \) |
| Branching with memo | 2 | \( n-1 \), \( n-2 \) | \( 2n - 1 \) | \( n \) |
| Divide and conquer | 2 | \( n/2 \) | \( 2n - 1 \) | \( \log_2 n \) |
| Choices (take or leave, two calls) | 2 | \( n - 1 \) | \( 2^{n+1} - 1 \) | \( n \) |

**Memoisation and dynamic programming.** Top-down memoised recursion and bottom-up dynamic programming compute the
same table of answers; one fills it on demand, the other in order with a loop. **Divide and conquer and
branching** both make several calls, but divide and conquer splits the input into disjoint parts, so nothing is
solved twice.

## Interview Questions

1. **What is the time complexity of plain recursive Fibonacci, and why?** Exponential: it makes \( 2F(n+1) - 1 \)
   calls, which grows by about 1.618 per step. The two branches recompute the same smaller values many times.
2. **How does memoisation change it?** Each value from 0 to \( n \) is computed once and then looked up, so the time
   becomes \( O(n) \) (with \( 2n - 1 \) calls) and the memo uses \( O(n) \) space.
3. **How many calls does a divide-and-conquer function make on \( n \) items if it always splits down to single
   items?** \( 2n - 1 \): its recursion tree is a full binary tree with \( n \) leaves and \( n - 1 \) inner nodes.
4. **How would you evaluate `"2 * (3 + 4) - 5"` without `eval`?** Tokenise it, then write mutually recursive
   functions for expression, term and factor, with loops for repeated operators so that subtraction works left to
   right.

## Mini Assignment

1. Count the calls of plain `fib(n)` for \( n = 26 \) to 30 and check them against \( 2F(n+1) - 1 \).
2. Write `grid_paths(r, c)`, the number of right-or-down paths from \( (0, 0) \) to \( (r, c) \), first plainly and
   then with `lru_cache`. Count the calls of each for \( r = c = 10 \).
3. Change `subsets` to generate only subsets of size \( k \). How many are there for 10 items and \( k = 3 \)?
4. Extend `evaluate` with integer division `/` at the same level as `*`, and check that `8 / 2 / 2` gives 2.

## Summary

- **Linear** recursion makes one call per level; **branching** recursion makes several; **divide and conquer** splits
  the input into parts; **mutual** recursion has functions calling each other.
- The recursion tree shows the cost: nodes are calls, height is depth, and the sum of node work is the time.
- Plain Fibonacci makes \( 2F(n+1) - 1 \) calls, an exponential number, because it recomputes the same values.
- **Memoisation** stores each answer once; memoised Fibonacci makes \( 2n - 1 \) calls. Use a dictionary or
  `functools.lru_cache`.
- Divide and conquer on \( n \) items makes \( 2n - 1 \) calls with depth about \( \log_2 n \).
- Branching on \( n \) yes-or-no choices gives \( 2^n \) outcomes.

## Further Reading

- Harold Abelson and Gerald Jay Sussman, *Structure and Interpretation of Computer Programs*, 2nd edition, Section
  1.2.2 (tree recursion, with the Fibonacci example).
- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 3rd
  edition, Chapter 4 (divide and conquer and recursion trees) and Chapter 15 (dynamic programming and memoisation).
- The Python documentation, *functools.lru_cache* and *functools.cache*.
- Alfred V. Aho, Monica S. Lam, Ravi Sethi and Jeffrey D. Ullman, *Compilers: Principles, Techniques, and Tools*, 2nd
  edition, Section 4.4 (top-down parsing and recursive descent).
