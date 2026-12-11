---
title: What Is an Algorithm?
level: beginner
minutes: 40
runtime: 0
prerequisites:
visualizations:
exercises: dsa.intro.max_index, dsa.intro.count_pair_sums
---

## Learning Objectives

By the end of this lesson you will be able to:

- Tell a **problem** (what must be computed) apart from an **algorithm** (one exact way to compute it) and a
  **program** (an algorithm written in a real language).
- State the input and output of a problem precisely, including the edge cases such as an empty list.
- Explain the two promises every algorithm must keep: it **terminates**, and its answer is **correct** for every
  valid input.
- Argue that a simple loop is correct by using a **loop invariant**.
- Count the **basic operations** an algorithm performs and use that count, not a stopwatch, to compare two
  algorithms for the same problem.

## Prerequisites

This is the first lesson of the course, so it needs no other lesson. You should be able to read short Python:

- variables, `if`, `for` and `while` loops;
- functions with `def` and `return`;
- lists, indexing such as `nums[0]` and slicing such as `nums[1:]`.

If `for i in range(len(nums))` and `for x in nums` both look familiar, you are ready.

## Introduction

A recipe tells a cook exactly what to do, in order, with a fixed set of ingredients, and it ends with a dish. An
**algorithm** is the same idea for a computer: a finite list of precise steps that turns an **input** into an
**output**.

Take a small task. You are given the list `[3, 9, 2, 9, 4]` and must report the largest value. You probably saw the
answer, 9, at a glance. A computer cannot glance. It needs a method that works for a list of five numbers and for a
list of five million:

1. Remember the first value as the best so far.
2. Look at each remaining value once. If it is larger than the best so far, remember it instead.
3. When no values are left, report the best so far.

That method is an algorithm. It is precise (each step is clear), finite (it is three steps long), and it always ends
with the right answer. This lesson is about those three properties, and about how to compare two algorithms that
solve the same problem.

## Why This Concept Exists

Most problems can be solved in many ways, and the ways differ enormously in cost. Our own run below checks a list
of 2000 distinct numbers for a repeated value in two ways. One way makes **1,999,000** comparisons. The other
makes **1,999** after sorting. Both give the same answer, but the work differs by a factor of a thousand, and the
gap keeps widening as the list grows.

We need a vocabulary for three questions that come up for every piece of code:

- **Is it right?** A fast answer that is sometimes wrong is useless. We need a way to argue correctness that covers
  every input, not only the ones we tested.
- **Does it finish?** A loop whose stopping condition is never reached hangs the program.
- **How much work does it do as the input grows?** This decides whether code that is fine on 100 items survives
  1,000,000.

Algorithms are the unit we reason about to answer those questions. The rest of this course builds on them: data
structures exist to make certain algorithms cheap, and techniques such as divide and conquer or dynamic programming
are recipes for designing algorithms.

## Detailed Explanation

### Problem, algorithm, program

A **problem** describes a relationship between inputs and outputs, and says nothing about how to compute it.

> **Maximum.** Input: a non-empty list of numbers. Output: a value of the list that is at least as large as every
> other value.

An **algorithm** is a finite sequence of unambiguous steps that, for every valid input, stops and produces the
required output. The three-step method in the introduction is an algorithm for *Maximum*.

A **program** is an algorithm written in a specific language, with that language's details. `find_max` in the
Python Implementation is one program for that algorithm. The same algorithm could be written in C or Java, and
it would still be the same algorithm.

One problem usually has many algorithms. *Does this list contain a repeated value?* can be solved by comparing every
pair, by sorting and comparing neighbours, or by putting values into a set. Choosing among them is the main skill
this course teaches.

### Inputs and outputs, stated precisely

Most bugs start with an unclear specification. Before writing code, settle:

- **What inputs are valid?** Can the list be empty? Can it contain negative numbers, or `None`? Is it sorted?
- **What exactly is returned?** A value or an index? If the maximum appears twice, which index: the first or the
  last? What is returned for an empty list: an error, `None` or `-1`?
- **May the input be changed?** Sorting a caller's list in place is a side effect they may not expect.

Each of these questions shows up again in the coding challenges for this lesson.

### Correctness

An algorithm is **correct** if, for every valid input, it terminates and returns a right output. "It worked on my
three examples" is evidence, not proof. Two tools give real confidence:

1. **A loop invariant.** This is a statement that is true before the loop starts and stays true after every
   iteration. For `find_max` the invariant is: *`best` is the largest of the values examined so far.* It holds at the
   start because only `nums[0]` has been examined. Each iteration keeps it true: if the new value is larger, `best`
   becomes that value; otherwise `best` was already at least as large. When the loop ends every value has been
   examined, so `best` is the maximum of the whole list.
2. **Exhaustive testing on small inputs.** Small inputs are where edge cases live. Our run checks `find_max`
   against Python's `max` on **every** list of length 1 to 5 with values 0 to 3, which is **1364** lists. That is not
   a proof for long lists, but it catches off-by-one errors and wrong starting values very reliably.

### Termination

Every loop needs a reason to stop. For a `for` loop over a list the reason is built in: the list is finite. For a
`while` loop you must find a quantity that changes in one direction every iteration and cannot change forever, for
example "`hi - lo` gets smaller every iteration and never drops below 0".

Termination can be hard. The **Collatz process** halves an even number and maps an odd number `n` to `3n + 1`,
stopping at 1. Our run shows that 27 takes **111** steps and that, among the starting values 1 to 10000, 6171 takes
the longest: **261** steps. Nobody has proved that the process reaches 1 for every starting value; this is the
open Collatz conjecture. So `collatz_steps` is a procedure that has stopped on every input anyone has tried, but
nobody can yet promise that it is an algorithm in the strict sense.

### Counting basic operations

To compare algorithms we count **basic operations**: steps whose cost does not depend on the input size, such as
one comparison, one addition or one list index. We then express the count as a function of the input size `n`.

- `find_max` makes exactly `n - 1` comparisons for a list of length `n`: one per element after the first.
- Checking every pair for a duplicate makes, in the worst case, one comparison per pair:
  \( n(n-1)/2 \).
- Sorting and then comparing neighbours makes `n - 1` neighbour comparisons, **plus** the cost of sorting.

Counts like these depend only on the algorithm and the input, never on the computer. That is the property a
stopwatch lacks.

## Intuition

Think of finding the tallest person in a queue. You stand at the front holding a card with the tallest height seen
so far. Each person steps up, you compare, and you replace the card when they are taller. Every person is looked at
once and you only ever hold one card. That is `find_max`, and its invariant is simply "the card shows the tallest
person who has walked past".

Now think of checking whether any two people in a room share a birthday. The slow way: every person asks every
other person. With 10 people that is 45 conversations; with 1000 people it is 499,500. The fast way: everyone
lines up in birthday order, and each person only checks the person next to them. Lining up has a cost, but once
in order only 999 neighbour checks remain. Same question, same answer, very different effort. This is the core of
algorithm design: **organise the data so that less work is needed**.

## Mathematical Foundation

Let the input size be \( n \). For each algorithm we define a **cost function** \( T(n) \), the number of basic
operations performed on an input of size \( n \).

When the work depends on the input's contents and not only its size, we name the case:

- **Worst case** \( T_{\mathrm{worst}}(n) \): the largest count over all inputs of size \( n \).
- **Best case** \( T_{\mathrm{best}}(n) \): the smallest count over all inputs of size \( n \).

For `find_max` both are the same: every element after the first is compared once.

$$T_{\max}(n) = n - 1$$

For the pairwise duplicate check, the worst case is a list with no duplicates. Then every pair \( (i, j) \) with
\( i < j \) is compared once, and the number of such pairs is "n choose 2".

$$T_{\mathrm{pairs}}(n) = \binom{n}{2} = \frac{n(n-1)}{2}$$

The best case is a list whose first two values are equal: one comparison, and the function returns `True`.

The neighbour scan after sorting makes \( n - 1 \) comparisons in the worst case. Sorting \( n \) items by comparing
them needs on the order of \( n \log_2 n \) comparisons, which you will meet in the sorting lessons. So the sorted
approach costs roughly \( n \log_2 n + n \) comparisons, far fewer than \( n^2/2 \) for large \( n \).

## Mathematical Derivation

**Why the pairwise check makes \( n(n-1)/2 \) comparisons.** The outer loop runs with \( i = 0, 1, \ldots, n-1 \).
For a fixed \( i \) the inner loop runs \( j = i+1, \ldots, n-1 \), which is \( n - 1 - i \) values. Adding over all
\( i \):

$$\sum_{i=0}^{n-1} (n-1-i) = (n-1) + (n-2) + \cdots + 1 + 0$$

Write the sum \( S = 1 + 2 + \cdots + (n-1) \) forwards and backwards and add the two lines term by term. Each column
adds to \( n \), and there are \( n - 1 \) columns.

$$2S = (n-1) \cdot n \quad \Rightarrow \quad S = \frac{n(n-1)}{2}$$

Check against our run: for \( n = 10 \) the formula gives \( 10 \cdot 9 / 2 = 45 \), and for \( n = 2000 \) it gives
\( 2000 \cdot 1999 / 2 = 1999000 \). Both match the printed counts.

**How the two counts compare as \( n \) grows.** Divide the pairwise count by the neighbour-scan count:

$$\frac{n(n-1)/2}{n-1} = \frac{n}{2}$$

So the ratio itself grows with \( n \). At \( n = 2000 \) the pairwise check makes 1000 times more comparisons than the
scan (1999000 versus 1999). No constant speed-up of the slow method, such as a faster computer, can keep pace with a
ratio that grows without limit.

## Diagrams

Tracing `find_max([3, 9, 2, 9, 4])`. Each row is one comparison; the invariant "`best` = largest value seen so far"
holds on every row.

```text
step  element  compare      best after   values seen
 -       3     (start)          3        [3]
 1       9     9 > 3 ? yes      9        [3, 9]
 2       2     2 > 9 ? no       9        [3, 9, 2]
 3       9     9 > 9 ? no       9        [3, 9, 2, 9]
 4       4     4 > 9 ? no       9        [3, 9, 2, 9, 4]
                                 -> 4 comparisons for n = 5, as n - 1 predicts
```

Which pairs the pairwise duplicate check compares for \( n = 5 \). Each `x` is one comparison; only the upper
triangle (i < j) is visited, so there are 4 + 3 + 2 + 1 = 10.

```text
        j=0  j=1  j=2  j=3  j=4
 i=0     .    x    x    x    x     4
 i=1     .    .    x    x    x     3
 i=2     .    .    .    x    x     2
 i=3     .    .    .    .    x     1
 i=4     .    .    .    .    .     0
                                  --
                                  10 = 5 * 4 / 2
```

From problem to running code:

```text
 PROBLEM                ALGORITHM                     PROGRAM
 "largest value     ->  1. best = first value     ->  def find_max(nums):
  of a non-empty        2. for each other value:          best = nums[0]
  list"                    keep it if larger              for x in nums[1:]: ...
                        3. report best
 (what)                 (how, language-free)          (how, in Python)
```

## Python Implementation

The program below builds every result quoted in this lesson. Each function takes a `counter` list and adds one to
`counter[0]` per basic operation, so we can count work exactly.

```python
from itertools import product

# 1. An algorithm for the "maximum" problem, written so we can count its work.
def find_max(nums, counter):
    """Return the largest value in a non-empty list. counter[0] counts comparisons."""
    best = nums[0]
    for x in nums[1:]:
        counter[0] += 1          # one comparison per remaining element
        if x > best:
            best = x
    return best

c = [0]
print("max of [3, 9, 2, 9, 4] =", find_max([3, 9, 2, 9, 4], c), "using", c[0], "comparisons")

# 2. Check correctness exhaustively on every small input (lengths 1..5, values 0..3).
checked = 0
for length in range(1, 6):
    for nums in product(range(4), repeat=length):
        assert find_max(list(nums), [0]) == max(nums)
        checked += 1
print("find_max agrees with max() on", checked, "small inputs")

# 3. One problem, two algorithms: does a list contain a repeated value?
def has_duplicate_pairs(nums, counter):
    n = len(nums)
    for i in range(n):
        for j in range(i + 1, n):
            counter[0] += 1      # compare nums[i] with nums[j]
            if nums[i] == nums[j]:
                return True
    return False

def has_duplicate_sorted(nums, counter):
    s = sorted(nums)             # sorting is real work too; we count only the scan
    for i in range(len(s) - 1):
        counter[0] += 1          # compare neighbours
        if s[i] == s[i + 1]:
            return True
    return False

for nums in ([], [7], [1, 2, 3, 2], [5, 1, 4, 2, 3]):
    assert has_duplicate_pairs(nums, [0]) == has_duplicate_sorted(nums, [0]) == (len(set(nums)) < len(nums))
print("both duplicate checks agree on the sample inputs")

print("\nWorst case (no duplicates): comparisons counted")
print(f"{'n':>6} {'pairs':>10} {'sorted scan':>12}")
for n in (10, 100, 1000, 2000):
    nums = list(range(n))        # all distinct, so neither algorithm can stop early
    a, b = [0], [0]
    has_duplicate_pairs(nums, a)
    has_duplicate_sorted(nums, b)
    print(f"{n:>6} {a[0]:>10} {b[0]:>12}")
print("ratio at n = 2000:", a[0] // b[0])

# Worked examples from the lesson.
c = [0]
has_duplicate_pairs([4, 1, 7, 1], c)
print("pairwise check on [4, 1, 7, 1] stops after", c[0], "comparisons")
for n in (5, 10_000_000):
    print(f"worst-case pairwise comparisons for n = {n}: {n * (n - 1) // 2:.3g}")

# 4. Termination is not automatic: the Collatz process.
def collatz_steps(n):
    steps = 0
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        steps += 1
    return steps

print("\nCollatz steps:", {n: collatz_steps(n) for n in (1, 6, 7, 27)})
longest = max(range(1, 10_001), key=collatz_steps)
print("longest below 10001 starts at", longest, "with", collatz_steps(longest), "steps")
```

Output of this program:

```text
max of [3, 9, 2, 9, 4] = 9 using 4 comparisons
find_max agrees with max() on 1364 small inputs
both duplicate checks agree on the sample inputs

Worst case (no duplicates): comparisons counted
     n      pairs  sorted scan
    10         45            9
   100       4950           99
  1000     499500          999
  2000    1999000         1999
ratio at n = 2000: 1000
pairwise check on [4, 1, 7, 1] stops after 5 comparisons
worst-case pairwise comparisons for n = 5: 10
worst-case pairwise comparisons for n = 10000000: 5e+13

Collatz steps: {1: 0, 6: 8, 7: 16, 27: 111}
longest below 10001 starts at 6171 with 261 steps
```

## Step-by-Step Code Explanation

1. **`find_max`** starts `best` at `nums[0]`, not at `0`. Starting at `0` would be wrong for a list of negative
   numbers such as `[-5, -2]`, which would return `0`, a value that is not even in the list. The loop runs over
   `nums[1:]`, so it makes exactly `n - 1` comparisons. Note that `nums[1:]` builds a copy of the list: that costs
   extra memory but not extra comparisons, which is what we count here.
2. **The counter** is a one-element list, `[0]`. A function can change the contents of a list it was given, so the
   caller sees the updated count. A plain integer argument would not work, because `counter += 1` inside the
   function would only rebind a local name.
3. **Exhaustive check.** `product(range(4), repeat=length)` generates every tuple of that length with values 0 to 3.
   For lengths 1 to 5 that is \( 4 + 16 + 64 + 256 + 1024 = 1364 \) lists, the number printed. Every one is compared
   with Python's `max`.
4. **`has_duplicate_pairs`** uses `range(i + 1, n)` for the inner loop. This skips comparing an element with itself
   (`j == i`, always equal) and skips comparing a pair twice (`(2, 5)` and `(5, 2)`). It returns as soon as it finds
   a match, so its best case is a single comparison.
5. **`has_duplicate_sorted`** sorts a *copy* with `sorted`, so the caller's list is unchanged. In a sorted list equal
   values sit next to each other, so checking neighbours is enough. The loop stops at `len(s) - 2`, because
   `s[i + 1]` must exist. Its counter deliberately ignores the comparisons made inside `sorted`; the lesson on sorting
   counts those.
6. **The table** uses `list(range(n))`, which has no duplicates. That forces the worst case for both functions, so
   the counts follow the formulas exactly: \( n(n-1)/2 \) and \( n - 1 \).
7. **`collatz_steps`** has a `while` loop with no obvious decreasing quantity. Its value can rise (7 becomes 22) before
   it falls. That is exactly why its termination is hard to prove. `max(range(1, 10_001), key=collatz_steps)` returns
   the first starting value with the most steps.

## Practical Examples

**Example 1: writing a precise specification.** "Find the position of the largest value" sounds clear but is not.
A precise version: *Input: a list of numbers, possibly empty. Output: the smallest index `i` such that `nums[i]` is
at least every other value, or `-1` if the list is empty.* This settles three questions before coding: empty input,
ties (first index) and the return type (an index, not a value). The first coding challenge of this lesson asks for
exactly this function.

**Example 2: counting by hand before running.** How many comparisons does the pairwise duplicate check make on
`[4, 1, 7, 1]`? Pairs are visited in the order (0,1), (0,2), (0,3), (1,2), (1,3). The pair (1,3) holds 1 and 1, so the
function stops after **5** comparisons, instead of the worst-case \( 4 \cdot 3 / 2 = 6 \).

**Example 3: choosing an algorithm by the size of the input.** A form validates that 5 entered email addresses are
distinct. The pairwise check makes at most 10 comparisons, so it is perfectly fine. A data pipeline must check 10
million customer ids. The pairwise check would need about \( 5 \times 10^{13} \) comparisons. Sorting first, or using a
set, is the only reasonable choice. The same problem has different best answers at different scales.

## Real-World Applications

- **Route planning.** A navigation app solves the problem "shortest route from A to B" with graph algorithms (later
  in this course). The specification matters: shortest in distance or in time, with or without tolls?
- **Search engines and databases** answer queries over billions of records. They rely on algorithms whose work
  grows slowly with the data, such as binary search over sorted indexes.
- **Spreadsheets and data tools.** "Remove duplicates" is the duplicate-detection problem from this lesson, and
  real tools use sorting or hashing to solve it, never pairwise comparison.
- **Compilers and interpreters** are full of algorithms: parsing text, resolving names and allocating registers.
- **Interviews.** Technical interviews ask you to state a problem precisely, propose an algorithm, argue it is
  correct, and count its cost. This lesson's four ideas are exactly that sequence.

## Common Mistakes

- **Starting a running maximum at 0.** Wrong for all-negative lists. Start from the first element, or from
  `float("-inf")` if the list may be empty and you handle that case separately.
- **Ignoring the empty input.** `nums[0]` raises `IndexError` on `[]`. Decide what an empty list should return
  before writing the loop.
- **Comparing an element with itself.** In pairwise loops, `range(n)` for both `i` and `j` compares `nums[i]` with
  itself and finds a "duplicate" in every non-empty list. Use `range(i + 1, n)`.
- **Counting each pair twice.** Looping `j` over all indices except `i` visits `(i, j)` and `(j, i)`, doubling the
  count.
- **Judging an algorithm by a single timing.** One run on one machine mixes the algorithm's cost with the computer's
  speed, other running programs and the size of that one input. Count operations, or time several input sizes.
- **Trusting a handful of hand-picked tests.** Most bugs sit at the edges: empty lists, one element, all values equal,
  the answer at the first or last position. Test those on purpose.

## Limitations

- **Operation counts hide constant costs.** One comparison of two integers and one comparison of two long strings
  are both "one comparison", but the string comparison can take much longer. Counting is a model, and we choose
  what to count.
- **Counting is not the whole cost.** Memory use, reading from disk and network delays can dominate the real time
  of a program. The lesson on space complexity treats memory.
- **Worst case may be rare.** An algorithm with a bad worst case can still be the best practical choice when that
  case almost never happens. Quicksort is the famous example, covered in the sorting lessons.
- **Exhaustive testing only covers small inputs.** It finds many bugs, but it cannot replace an argument such as a
  loop invariant for inputs of any size.
- **Some problems have no algorithm at all.** Turing proved that no algorithm can decide, for every program and
  input, whether that program stops (the halting problem). This course deals with problems that do have
  algorithms, but the limit is real.

## Comparison with Related Concepts

| Idea | What it is | Example from this lesson |
|---|---|---|
| Problem | The input-output relationship to achieve | "Does the list contain a repeated value?" |
| Algorithm | A finite, exact method that always stops with a correct answer | Sort, then compare neighbours |
| Program | An algorithm written in a particular language | `has_duplicate_sorted` in Python |
| Heuristic | A method that is usually good but not guaranteed correct or optimal | Guessing "no duplicates" after checking 100 random pairs |
| Procedure that may not stop | Exact steps without a proof of termination | `collatz_steps` |

Two more distinctions:

- **Algorithm versus data structure.** An algorithm is a method. A data structure is a way of organising data so
  that some methods are cheap. Sorting the list first, so that duplicates become neighbours, is a first taste of
  how organisation reduces work.
- **Counting operations versus measuring time.** Operation counts are exact and machine-independent but ignore
  constant factors. Timings include every real cost but change from machine to machine and run to run. The lesson
  [Measuring Performance](topic:foundations.python_for_dsa.benchmarking) shows how to use both together.

## Interview Questions

1. **What is the difference between an algorithm and a program?** An algorithm is a language-independent, finite,
   exact method that solves a problem for every valid input. A program is one implementation of it in a specific
   language, with that language's details such as types and library calls.
2. **How would you convince me your loop is correct?** State a loop invariant, show it holds before the loop, show
   each iteration keeps it, and show that when the loop stops the invariant gives the answer. Then mention edge
   cases you tested: empty input, one element, all equal.
3. **Why do we compare algorithms by counting operations instead of timing them?** Counts depend only on the
   algorithm and the input, so they predict behaviour on any machine and for larger inputs. A timing depends on
   hardware, load and the chosen input. Timings are still useful to confirm a prediction.
4. **How many comparisons does checking every pair of `n` items make?** \( n(n-1)/2 \), because the inner loop runs
   \( n-1, n-2, \ldots, 0 \) times. For 1000 items that is 499,500.

More practice questions are in the Interview Preparation section under *Complexity*.

## Mini Assignment

1. Write `find_min(nums, counter)` in the style of `find_max`, and check it exhaustively on every list of length 1
   to 5 with values 0 to 3. How many comparisons does it make for a list of length `n`?
2. Write `find_min_and_max(nums, counter)` that returns both values. First do it with two separate scans and count
   the comparisons (you should get \( 2(n-1) \)). Then process the elements **in pairs**: compare the two elements of
   a pair with each other, then the smaller with the current minimum and the larger with the current maximum.
   Count the comparisons for `n` = 10, 100 and 1000, and compare the counts with \( 2(n-1) \).
3. For `has_duplicate_pairs`, find an input of length 6 that makes exactly 1 comparison, and one that makes exactly
   15. Explain why no input of length 6 needs more than 15.
4. Write a precise specification (input, output, edge cases) for "return the second largest value". Decide what
   happens for `[5, 5, 3]` and for `[7]`, and say why.

## Summary

- A **problem** says what to compute; an **algorithm** is a finite, exact method that always stops with a correct
  answer; a **program** writes an algorithm in a real language.
- Precise specifications settle empty inputs, ties and return values before any code is written.
- **Correctness** is argued with a loop invariant and supported by exhaustive tests on small inputs: `find_max`
  agreed with `max` on all 1364 lists we tried.
- **Termination** needs a reason. The Collatz process has stopped on every value tried (27 takes 111 steps), but nobody
  has proved that it always stops.
- We compare algorithms by **counting basic operations** as a function of the input size `n`. For 2000 distinct
  values, checking every pair made 1,999,000 comparisons; sorting then scanning neighbours made 1,999 plus the
  cost of sorting.
- The next lesson, [Big-O, Big-Ω and Big-Θ](topic:foundations.complexity.asymptotic_notation), gives the notation
  for describing how such counts grow.

## Further Reading

- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 4th
  edition, MIT Press, 2022. Chapter 1 (the role of algorithms) and Section 2.1 (loop invariants and insertion sort).
- Donald E. Knuth, *The Art of Computer Programming, Volume 1: Fundamental Algorithms*, 3rd edition,
  Addison-Wesley, 1997. Section 1.1 defines an algorithm by five properties: finiteness, definiteness, input,
  output and effectiveness.
- Jeff Lagarias, "The 3x+1 Problem and Its Generalizations", *American Mathematical Monthly* 92(1), 1985. A survey of
  the Collatz problem.
- Python documentation, `itertools.product`:
  [docs.python.org/3/library/itertools.html#itertools.product](https://docs.python.org/3/library/itertools.html#itertools.product)
