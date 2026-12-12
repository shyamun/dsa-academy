---
title: Recursion Basics
level: beginner
minutes: 45
runtime: 0
prerequisites: foundations.complexity.time_complexity, foundations.python_for_dsa.builtin_costs
visualizations: recursion_stack
exercises: dsa.recb.power, dsa.recb.flatten, dsa.recb.palindrome
---

## Learning Objectives

By the end of this lesson you will be able to:

- Write a recursive function with a **base case** and a **recursive case** that moves towards it.
- Trace a recursive call by hand and explain how the **call stack** holds one frame per active call.
- Count the calls and the depth of a recursive function, and turn the count into a time and space cost.
- Spot the hidden cost of slicing in recursive code, and pass indices instead.
- Halve the problem instead of shrinking it by one, and see how much work that saves.

## Prerequisites

- [Analysing Running Time](topic:foundations.complexity.time_complexity): counting the work done by loops and
  function calls.
- [Time Cost of Python Built-ins](topic:foundations.python_for_dsa.builtin_costs): a slice such as `nums[1:]` copies
  the items it covers.
- Python functions, `return` and `if` statements.

## Introduction

A function is **recursive** when it calls itself. That sounds circular, but it works when each call solves a smaller
version of the same problem and the smallest version is answered directly.

Factorial is the classic example. \( 5! = 5 \times 4! \), and \( 4! = 4 \times 3! \), and so on down to \( 1! = 1 \).
The definition refers to itself, and so does the code:

```python-norun
def factorial(n):
    if n <= 1:                     # base case
        return 1
    return n * factorial(n - 1)    # recursive case
```

Recursion is the natural way to work with data that contains smaller copies of itself: a nested list, a folder of
folders, a tree, an expression such as `(2 + 3) * (4 - 1)`. Later modules build binary search, merge sort, tree
traversals, depth-first search and backtracking on the ideas in this lesson.

## Why This Concept Exists

Some problems are easy to state in terms of smaller versions of themselves and awkward to state any other way.

- **Self-similar data.** A nested list holds values and further nested lists. A loop handles one level; recursion
  handles any depth with the same few lines.
- **Divide and conquer.** Sort each half of a list, then merge the halves. Each half is sorted the same way.
- **Exploring choices.** To list every subset of a set, decide whether to take the first item, then solve the rest.

Every recursive function can be rewritten as a loop with an explicit stack, and sometimes that is the better choice
(the [Recursion Limits and Iteration](topic:foundations.recursion.recursion_limits) lesson shows how). Recursion
exists because, for these problems, the recursive version is shorter and much easier to check.

## Detailed Explanation

### The two parts of every recursive function

1. **Base case.** An input small enough to answer directly, with no further call. For factorial, \( n \le 1 \).
2. **Recursive case.** Reduce the problem to one or more smaller problems of the same kind, call the function on
   them, and combine the answers. For factorial, multiply \( n \) by `factorial(n - 1)`.

The recursive case must move every input closer to a base case. If it does not, the calls never stop. `factorial(-3)`
with the base case `n == 1` would call `factorial(-4)`, `factorial(-5)` and so on. Writing `n <= 1` covers it.

### The call stack

When a function calls another function, Python pauses the caller and remembers where it was. It keeps a **stack
frame** for every call that has started and not yet returned. A frame holds that call's local variables and the
point to resume from.

A recursive call is an ordinary call. `factorial(4)` pauses at `4 * factorial(3)` and waits. `factorial(3)` pauses
and waits for `factorial(2)`, which waits for `factorial(1)`. That call hits the base case and returns 1. Then the
waiting calls resume one at a time, newest first, each finishing its multiplication. The program below prints this
order, and also counts the frames on the stack at the base case.

Each frame has its **own** `n`. When `factorial(3)` sets `n = 3`, the `n = 4` in the frame below it is untouched.

### Counting calls and depth

Two numbers describe the cost of a recursive function:

- **Calls**: how many times the function runs. With constant work per call, this is the running time.
- **Depth**: the most calls waiting on the stack at once. Each waiting call holds a frame, so this is the extra
  memory used.

`sum_to(n)`, which returns \( n + (n-1) + \dots + 0 \), makes \( n + 1 \) calls in one chain, so its depth is also
\( n + 1 \). It uses \( O(n) \) time and \( O(n) \) stack space. A loop would need only \( O(1) \) space.

### Recursion on lists: indices, not slices

A first attempt at summing a list recursively often looks like this:

```python-norun
def sum_list(nums):
    if not nums:
        return 0
    return nums[0] + sum_list(nums[1:])
```

It is correct, but `nums[1:]` builds a new list with all but one item, on every call. For \( n \) items the copies
add up to \( (n-1) + (n-2) + \dots + 1 = n(n-1)/2 \) items, so the function is \( O(n^2) \). Passing a start index
instead copies nothing and keeps it \( O(n) \):

```python-norun
def sum_from(nums, i=0):
    if i == len(nums):
        return 0
    return nums[i] + sum_from(nums, i + 1)
```

### Halving instead of shrinking by one

The size of each step decides the number of calls. Computing \( x^n \) as \( x \cdot x^{n-1} \) takes \( n \) calls
and \( n \) multiplications. Using

$$ x^n = \left(x^{\lfloor n/2 \rfloor}\right)^2 \cdot x^{\,n \bmod 2} $$

halves the exponent at each call. Only about \( \log_2 n \) calls are needed. The important detail is to make the
recursive call **once**, store the result, and square it. Writing `power(x, n // 2) * power(x, n // 2)` makes two
calls at every level, and the number of calls grows back to \( O(n) \).

### Recursion on structure

A nested list is either a plain value or a list of nested lists. The recursive function follows the same shape:

```python-norun
def nested_sum(item):
    if isinstance(item, list):                    # recursive case: a list
        return sum(nested_sum(x) for x in item)
    return item                                   # base case: a plain value
```

Here the base case is defined by the **kind** of input, not by its size. An empty list needs no special case: the
sum of no items is 0.

## Intuition

Think of a queue of people passing a question back. The person at the front is asked "how many people are in this
queue?". They cannot see the whole queue, so they ask the person behind them the same question and wait. This repeats
until the last person, who sees nobody behind them and answers "1" (the base case). Each person then adds 1 to the
answer they receive and passes it forward. Nobody needs to see the whole queue; each person trusts that the smaller
question will be answered correctly.

That trust is the key habit. When writing the recursive case, **assume** the call on the smaller input returns the
right answer, and only ask: how do I build my answer from it? Then check the base case separately.

## Mathematical Foundation

A recursive definition and an inductive proof have the same shape. To prove a statement \( P(n) \) for every
\( n \ge 0 \), prove \( P(0) \) (the base case), then prove that \( P(n-1) \) implies \( P(n) \) (the inductive
step).

To show that `factorial` is correct, take \( P(n) \): "`factorial(n)` returns \( n! \)".

- **Base case.** `factorial(0)` and `factorial(1)` return 1, and \( 0! = 1! = 1 \).
- **Inductive step.** For \( n \ge 2 \), assume `factorial(n - 1)` returns \( (n-1)! \). Then `factorial(n)` returns
  \( n \cdot (n-1)! = n! \).

To show that a recursive function **terminates**, find a whole-number measure that is never negative and goes down
at every call. For factorial the measure is \( n \). For the nested sum it is the depth of nesting. For `sum_from` it
is `len(nums) - i`.

The number of calls follows a **recurrence**. Let \( C(n) \) be the calls made by `sum_to(n)`:

$$ C(0) = 1, \qquad C(n) = C(n-1) + 1 $$

which gives \( C(n) = n + 1 \). The [Recurrences and the Master Theorem](topic:foundations.complexity.recurrences) lesson solves
recurrences of this kind in general.

## Mathematical Derivation

**Copies made by slicing.** A call on a list of length \( k \ge 1 \) copies \( k - 1 \) items into `nums[1:]`, then
recurses on that list. Starting from \( n \) items, the total is

$$ \sum_{k=1}^{n} (k-1) = \frac{n(n-1)}{2} $$

which is 4950 for \( n = 100 \). Doubling \( n \) roughly quadruples the copies: 19,900 for 200 and 79,800 for 400.

**Multiplications made by fast power.** Write \( b \) for the number of binary digits of \( n \) and \( s \) for the
number of 1 digits. Each call with \( n > 0 \) removes the last binary digit of \( n \) (\( n \to \lfloor n/2 \rfloor \)), so
there are exactly \( b \) such calls, plus one call with \( n = 0 \). Each of those \( b \) calls does one squaring,
and the calls whose digit is 1 do one extra multiplication by \( x \). The total is

$$ M(n) = b + s \le 2b = 2 \lfloor \log_2 n \rfloor + 2 $$

For \( n = 900 \), binary 1110000100, \( b = 10 \) and \( s = 4 \), so \( M = 14 \). The slow version needs 900.

## Diagrams

The call stack while `factorial(4)` runs, at the moment the base case is reached. The newest frame is on top:

```text
+---------------------------+
| factorial(1)  n=1         |  base case: returns 1
+---------------------------+
| factorial(2)  n=2         |  waiting at 2 * factorial(1)
+---------------------------+
| factorial(3)  n=3         |  waiting at 3 * factorial(2)
+---------------------------+
| factorial(4)  n=4         |  waiting at 4 * factorial(3)
+---------------------------+
| <module>                  |  waiting for factorial(4)
+---------------------------+
```

The calls go down, then the answers come back up:

```text
factorial(4) --calls--> factorial(3) --calls--> factorial(2) --calls--> factorial(1)
     24     <--4*6---       6       <--3*2---       2       <--2*1---       1
```

Shrinking by one against halving, for \( x^{13} \) (13 is 1101 in binary):

```text
shrink by one:  13 -> 12 -> 11 -> 10 -> 9 -> 8 -> 7 -> 6 -> 5 -> 4 -> 3 -> 2 -> 1 -> 0   (14 calls)
halving:        13 -> 6 -> 3 -> 1 -> 0                                                  (5 calls)
```

## Python Implementation

The program writes factorial, traces its calls, counts the stack frames at the base case, counts calls and depth for
`sum_to`, measures the copies made by slicing, compares slow and fast power by counting multiplications, sums a
nested list, and shows what happens without a base case. Every count is computed by the code.

```python
import inspect

# 1. Base case and recursive case.
def factorial(n):
    if n <= 1:                       # base case: answer known directly
        return 1
    return n * factorial(n - 1)      # recursive case: a smaller problem of the same kind

print("factorial(5) =", factorial(5), "| factorial(20) =", factorial(20))

# 2. Tracing the calls: each call waits for the one it made.
def traced_factorial(n, depth=0):
    pad = "  " * depth
    print(f"{pad}call factorial({n})")
    result = 1 if n <= 1 else n * traced_factorial(n - 1, depth + 1)
    print(f"{pad}return {result}")
    return result

traced_factorial(4)

# 3. Every active call has its own stack frame with its own local variables.
def frames_at_base(n, top=None):
    size = len(inspect.stack(0))      # frames on the call stack right now
    if top is None:
        top = size                    # the size when the first call started
    if n == 0:
        return size - top + 1
    return frames_at_base(n - 1, top)

print("frames_at_base(10): calls waiting on the stack at the base case:", frames_at_base(10))

# 4. Counting calls and the deepest point reached.
calls = depth = deepest = 0
def sum_to(n):
    global calls, depth, deepest
    calls += 1
    depth += 1
    deepest = max(deepest, depth)
    result = 0 if n == 0 else n + sum_to(n - 1)
    depth -= 1
    return result

print("sum_to(100) =", sum_to(100), "| calls:", calls, "| deepest:", deepest)

# 5. The hidden cost of slicing: sum_list(nums[1:]) copies the rest of the list on every call.
copied = 0
def sum_slices(nums):
    global copied
    if not nums:
        return 0
    rest = nums[1:]
    copied += len(rest)
    return nums[0] + sum_slices(rest)

def sum_from(nums, i=0):             # pass an index instead: no copies
    if i == len(nums):
        return 0
    return nums[i] + sum_from(nums, i + 1)

for n in (100, 200, 400):
    copied = 0
    data = list(range(n))
    assert sum_slices(data) == sum_from(data) == sum(data)
    print(f"n = {n}: slicing copies {copied} items, n(n-1)/2 = {n * (n - 1) // 2}; the index version copies 0")

# 6. Halving instead of shrinking by one: fast exponentiation.
mults = 0
def power_slow(x, n):
    global mults
    if n == 0:
        return 1
    mults += 1
    return x * power_slow(x, n - 1)

def power_fast(x, n):
    global mults
    if n == 0:
        return 1
    half = power_fast(x, n // 2)     # one recursive call, on half the exponent
    mults += 1
    result = half * half
    if n % 2:
        mults += 1
        result *= x
    return result

for n in (10, 100, 900):
    mults = 0; a = power_slow(3, n); slow = mults
    mults = 0; b = power_fast(3, n); fast = mults
    assert a == b == 3 ** n
    print(f"3^{n}: one-at-a-time {slow} multiplications, halving {fast} "
          f"= bit length {n.bit_length()} + set bits {bin(n).count('1')}")

# 7. Recursion on structure: a nested list is a list of items or nested lists.
def nested_sum(item):
    if isinstance(item, list):
        return sum(nested_sum(x) for x in item)
    return item

print("nested_sum([1, [2, [3, 4], []], 5]) =", nested_sum([1, [2, [3, 4], []], 5]))

# 8. A missing base case never stops.
def countdown(n):
    return countdown(n - 1)          # no base case

try:
    countdown(5)
except RecursionError:
    print("countdown(5) without a base case: RecursionError")
```

Output of this program:

```text
factorial(5) = 120 | factorial(20) = 2432902008176640000
call factorial(4)
  call factorial(3)
    call factorial(2)
      call factorial(1)
      return 1
    return 2
  return 6
return 24
frames_at_base(10): calls waiting on the stack at the base case: 11
sum_to(100) = 5050 | calls: 101 | deepest: 101
n = 100: slicing copies 4950 items, n(n-1)/2 = 4950; the index version copies 0
n = 200: slicing copies 19900 items, n(n-1)/2 = 19900; the index version copies 0
n = 400: slicing copies 79800 items, n(n-1)/2 = 79800; the index version copies 0
3^10: one-at-a-time 10 multiplications, halving 6 = bit length 4 + set bits 2
3^100: one-at-a-time 100 multiplications, halving 10 = bit length 7 + set bits 3
3^900: one-at-a-time 900 multiplications, halving 14 = bit length 10 + set bits 4
nested_sum([1, [2, [3, 4], []], 5]) = 15
countdown(5) without a base case: RecursionError
```

## Step-by-Step Code Explanation

1. **`factorial`** has a base case (\( n \le 1 \)) and a recursive case (\( n \cdot (n-1)! \)). Python integers have no
   fixed size, so `factorial(20)` is exact.
2. **`traced_factorial`** prints a line when each call starts and when it returns, indented by its depth. All four
   calls start before any of them returns, and they return in the reverse order, newest first.
3. **`frames_at_base`** uses `inspect.stack(0)` to count the frames on the call stack. It records the count when the
   first call starts, and returns how many more there are at the base case. For `frames_at_base(10)` that is 11: the
   calls for 10, 9, …, 1 and 0 are all active at once.
4. **`sum_to`** counts every call and tracks the current depth with a counter that goes up on entry and down on exit.
   For \( n = 100 \) it makes 101 calls and reaches depth 101, as \( C(n) = n + 1 \) predicts.
5. **`sum_slices` and `sum_from`** give the same totals. The slicing version copies \( n(n-1)/2 \) items, which the
   program checks against the formula for 100, 200 and 400 items. The index version copies nothing.
6. **`power_slow` and `power_fast`** agree with `3 ** n`. The slow version does \( n \) multiplications. The fast
   version does bit length plus set bits: 6 for \( n = 10 \), 10 for \( n = 100 \) and 14 for \( n = 900 \).
7. **`nested_sum`** recurses on the shape of the data and returns 15 for `[1, [2, [3, 4], []], 5]`.
8. **`countdown`** has no base case. Python stops it with a `RecursionError` once the stack reaches its depth limit.

## Practical Examples

**Example 1: counting files in nested folders.** A folder holds files and other folders. The count for a folder is
its number of files plus the counts of its sub-folders: the same shape as `nested_sum`. `os.walk` in the standard
library does this walk for you, but writing it once makes the shape clear.

**Example 2: measuring how deeply a JSON document is nested.** A JSON document is a value, a list of documents or
a dictionary of documents. A recursive function that measures the nesting depth of a document follows that
definition case by case.

**Example 3: binary search.** Search the middle item; if the target is smaller, search the left half, otherwise the
right half. Each call halves the range, so it makes about \( \log_2 n \) calls, the same pattern as fast power. The
[Binary Search](topic:searching_sorting.searching.binary_search) lesson writes it both recursively and with a loop.

## Real-World Applications

- **File systems and documents.** Folder trees, HTML and XML documents, and JSON data are processed recursively.
- **Compilers and calculators.** An expression such as `2 * (3 + 4)` is parsed into a tree, and evaluated by
  evaluating the sub-expressions first.
- **Sorting and searching.** Merge sort, quicksort and binary search are recursive at heart.
- **Cryptography.** Public-key systems such as RSA raise numbers to huge powers modulo \( m \) with repeated
  squaring, the halving idea from fast power. Python's `pow(x, n, m)` does this for you.

## Common Mistakes

1. **No base case, or one that is never reached.** `factorial(-1)` with the test `n == 1` never stops. Check every
   input path reaches a base case.
2. **Forgetting `return` on the recursive call.** Writing `factorial(n - 1)` on its own line computes the value and
   throws it away; the function then returns `None`.
3. **Slicing in every call.** `f(nums[1:])` copies the list each time and turns \( O(n) \) into \( O(n^2) \). Pass an
   index.
4. **Making the same call twice.** `power(x, n // 2) * power(x, n // 2)` is correct but makes \( O(n) \) calls.
   Store the result in a variable.
5. **A mutable default argument.** `def collect(item, out=[])` shares one list between all top-level calls. Use
   `out=None` and create the list inside, or return new lists.
6. **Not trusting the recursion.** Trying to trace every level in your head is slow and error-prone. Prove the base
   case, then assume the smaller call is right and check one step.

## Limitations

- **Stack depth.** Every waiting call holds a frame, and Python limits how deep the stack may grow. A chain of
  recursive calls as long as the input fails on large inputs. The
  [Recursion Limits and Iteration](topic:foundations.recursion.recursion_limits) lesson covers the limit and how to
  rewrite recursion as a loop.
- **Call overhead.** A Python function call costs more than a loop step, so a recursive version with the same
  complexity is usually slower than the loop.
- **Repeated work.** Branching recursion can solve the same smaller problem many times. The
  [Recursion Patterns](topic:foundations.recursion.recursion_patterns) lesson measures this, and memoisation fixes it.

## Comparison with Related Concepts

| | Recursion | Loop (iteration) |
|---|---|---|
| State between steps | Local variables in each frame | Variables updated in place |
| Extra memory | One frame per waiting call | Usually \( O(1) \) |
| Natural fit | Nested data, divide and conquer, choices | Sequences, counting, simple repetition |
| Failure mode | `RecursionError` on deep inputs | Infinite loop |

**Recursion and induction** are the same idea: a recursive function is correct by induction on the measure that
shrinks at each call. **Recursion and the explicit stack**: the call stack is a stack data structure managed by
Python, so any recursion can be turned into a loop that pushes and pops its own stack.

## Interview Questions

1. **What are the two parts of a recursive function, and what goes wrong without each?** The base case answers small
   inputs directly; without it the calls never stop and Python raises `RecursionError`. The recursive case reduces
   the problem; if it does not move towards the base case, the same thing happens.
2. **What is the space complexity of a recursive function that makes one call per level, \( n \) levels deep?**
   \( O(n) \), for the \( n \) stack frames waiting at the deepest point, even if each frame stores only a few
   variables.
3. **Why is `return nums[0] + sum_list(nums[1:])` slow?** The slice copies \( n - 1 \), then \( n - 2 \), … items:
   \( n(n-1)/2 \) copies in total, so \( O(n^2) \) time and \( O(n^2) \) memory allocated over the run. Pass an index.
4. **How do you compute \( x^n \) in \( O(\log n) \) multiplications?** Recursively compute \( y = x^{\lfloor n/2 \rfloor} \)
   once, return \( y^2 \), times \( x \) when \( n \) is odd. That is at most \( 2 \lfloor \log_2 n \rfloor + 2 \)
   multiplications.

## Mini Assignment

1. Write a recursive `count_digits(n)` for \( n \ge 0 \) (`count_digits(0)` is 1). Count its calls for \( n = 10^k \)
   for \( k = 1 \) to 6 and explain the pattern.
2. Write a recursive `reverse(s)` for a string using indices, not slices. Measure with `tracemalloc` how much memory
   the slicing version `reverse(s[1:]) + s[0]` allocates for a string of 500 characters, compared with yours.
3. Add a depth counter to `nested_sum` and return the deepest nesting level of `[1, [2, [3, [4]]]]`.
4. Change `power_fast` to count calls instead of multiplications. Check that the count is the bit length of \( n \)
   plus 1 for \( n \) from 1 to 1000.

## Summary

- A recursive function has a **base case** answered directly and a **recursive case** that calls itself on a smaller
  input and moves towards the base case.
- Each active call has its own **stack frame**. Calls go down the chain, then return in reverse order.
- The **number of calls** gives the time; the **depth** gives the extra memory.
- Prove recursive code correct by induction: check the base case, then assume the smaller call is right.
- Slicing in every call costs \( n(n-1)/2 \) copies; pass indices instead.
- Halving the input instead of shrinking it by one turns \( n \) calls into about \( \log_2 n \).

## Further Reading

- Harold Abelson and Gerald Jay Sussman, *Structure and Interpretation of Computer Programs*, 2nd edition, Section
  1.2.1 (linear recursion and iteration) and Section 1.2.4 (exponentiation by successive squaring).
- Allen B. Downey, *Think Python*, 2nd edition, Chapter 5 (conditionals and recursion) and Chapter 6 (fruitful
  functions).
- Donald E. Knuth, *The Art of Computer Programming*, Volume 2, Section 4.6.3 (evaluation of powers).
- The Python documentation, *inspect: Inspect live objects*, for `inspect.stack`.
