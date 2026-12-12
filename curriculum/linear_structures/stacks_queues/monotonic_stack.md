---
title: Monotonic Stacks
level: intermediate
minutes: 45
runtime: 0
prerequisites: linear_structures.stacks_queues.stacks, foundations.complexity.amortized_analysis
exercises: dsa.mono.days_until_warmer, dsa.mono.largest_rectangle, dsa.mono.stock_spanner
---

## Learning Objectives

By the end of this lesson you will be able to:

- Find the next greater (or smaller) element of every value in an array in O(n) with a stack whose values only
  decrease (or increase) from bottom to top.
- Explain with an amortised count why the nested `while` loop still does at most 2n − 2 comparisons in all.
- Adapt the pattern to the four variants (previous or next, greater or smaller), to daily temperatures and to
  stock spans.
- Find the largest rectangle in a histogram in O(n), and remove k digits to make the smallest number.
- Handle circular arrays by going round twice.

## Prerequisites

- [Stacks](topic:linear_structures.stacks_queues.stacks): push, pop and peek with a Python list.
- [Amortised Analysis](topic:foundations.complexity.amortized_analysis): why a loop inside a loop can still be
  O(n) overall.

## Introduction

A **monotonic stack** is an ordinary stack with one rule: the values on it, read from bottom to top, are always in
sorted order. In a **decreasing** stack each value is smaller than the one below it; in an **increasing** stack
each value is larger.

Before pushing a new value, pop every value on top that would break the rule. The popped values are exactly the
ones for which the new value is the answer to a question like "what is the first bigger value to my right?". That
single idea solves a family of problems that look as if they need two nested loops.

## Why This Concept Exists

The obvious way to find the next greater element is to look to the right of each value until something bigger
appears. For a decreasing array that never happens, so every value looks at everything after it: n(n − 1)/2
comparisons. The program counts 1,999,000 for 2000 values. The monotonic stack answers the same question with
1,999 comparisons, because no value is ever looked at again after it has been answered.

The same pattern gives O(n) solutions to problems that are hard to see in O(n) otherwise: the largest rectangle in
a histogram, trapping rain water, the number of days until a warmer day, and the span of a stock price.

## Detailed Explanation

### Next greater element

Read the values from left to right and keep, on a stack, the **indices** of values that are still waiting for a
bigger value. When a new value x arrives:

1. While the value on top of the stack is smaller than x, pop it: x is its next greater element.
2. Push x's index. It now waits for its own answer.

Values left on the stack at the end have no bigger value to their right, so their answer is −1.

Why is the stack decreasing? A value is only pushed after every smaller value on top has been popped, so it always
sits on something at least as big. In the program, reading `6` pops `4` and `5` (both answered by 6), and then
reading `8` pops `6` and `7`.

Storing indices rather than values lets you write the answer into the right place, and also gives distances, such
as how many days until a warmer day.

### Counting the work

The `while` loop sits inside the `for` loop, which looks like O(n²). Count instead what each comparison does:

- a comparison that is **true** pops an index, and each index is pushed once, so it can be popped at most once;
- a comparison that is **false** ends the `while` loop, which happens at most once per value.

So the total is at most (n − 1) pops plus (n − 1) failed comparisons: 2n − 2. The first value meets an empty
stack and compares nothing, and the last value is never popped. The program's counts stay under this bound for
every input: 1,999 for 2000 decreasing values, and 3,962 for a zigzag of 2000.

### Four variants

Two choices give four problems: look to the right (next) or to the left (previous), and look for a greater or a
smaller value. The program's `nearest` function handles all four the same way: scan starting from the side you are
asking about, pop every value on top that can never be an answer again, and read the answer from the top.

| Question | Scan from | Pop while the top is | Answer | Stack, bottom to top |
|---|---|---|---|---|
| next greater | the right | not greater than x | the top after popping | decreasing |
| next smaller | the right | not smaller than x | the top after popping | increasing |
| previous greater | the left | not greater than x | the top after popping | decreasing |
| previous smaller | the left | not smaller than x | the top after popping | increasing |

Next greater can also be found scanning from the left, as in section 1 of the program, where each value is answered
when it is popped. Both are O(n). Whether equal values are popped decides whether a tie counts as an answer, so read
the question carefully.

### Daily temperatures and stock spans

- **Days until a warmer day** is next greater element, but the answer is the distance `i − j` between indices.
  For `[73, 74, 75, 71, 69, 72, 76, 73]` it is `[1, 1, 4, 2, 1, 1, 0, 0]`.
- **Stock span** is the number of consecutive days, ending today, with a price at most today's. It is the distance
  to the previous greater price. The program stores `(price, span)` pairs and adds up the spans of the days it pops,
  so `[100, 80, 60, 70, 60, 75, 85]` gives `[1, 1, 1, 2, 1, 4, 6]`.

### Largest rectangle in a histogram

Bars of width 1 stand side by side. The largest rectangle under them has the height of some bar j, and it stretches
left and right until a lower bar stops it. So for each bar we need the previous smaller and the next smaller bar:
the rectangle of height `h[j]` spans the bars between them.

An **increasing** stack finds both at once. When bar i is lower than or equal to the bar on top, the top bar j cannot
reach past i, so i is its right boundary. After popping j, the new top is the previous smaller bar, the left
boundary. The width is `i − left`. A final bar of height 0 empties the stack at the end. For
`[2, 1, 5, 6, 2, 3]` the best is height 5 over the bars 5 and 6: area 10.

Brute force tries every pair of ends, O(n²). The stack visits each bar once: for 3000 random bars the program counts
5986 comparisons on heights.

### Removing k digits

To make the smallest number by deleting k digits from a string of digits, keep the digits **increasing** from left
to right: whenever a digit is bigger than the next one, deleting it makes the number smaller. Pop bigger digits
while deletions remain, then remove any remaining deletions from the end, and strip leading zeros. Deleting 3 digits
from `1432219` leaves `1219`.

### Circular arrays

If the array wraps round, the next greater element of a value near the end may be near the start. Go round twice
(index `i % n` for i up to 2n − 1) but push indices only on the first lap. For `[1, 2, 1]` the last 1 finds the 2 at
the start, so the answer is `[2, -1, 2]`.

## Intuition

Picture people standing in a row, all facing right, each wanting to know who is the first person taller than them
on their right. Walk along the row. Everyone waiting is shorter than the person waiting before them, otherwise that
earlier person would already have their answer. When a tall person arrives, everyone shorter at the end of the
waiting line turns round, sees them and leaves with their answer. Nobody ever needs to look again.

## Mathematical Foundation

For n values, the monotonic stack does exactly one push per value, at most one pop per value, and at most one
failed comparison per value. With \( P \) pops and \( F \) failed comparisons,

$$ C = P + F \le (n - 1) + (n - 1) = 2n - 2. $$

So every algorithm in this lesson is O(n) time and O(n) extra space, against

$$ \sum_{i=1}^{n} (n - i) = \frac{n(n-1)}{2} $$

comparisons for the brute-force next greater element on a decreasing array.

For the histogram, the area for bar j is

$$ A_j = h_j \cdot (r_j - l_j - 1), $$

where \( l_j \) and \( r_j \) are the indices of the previous and next lower bars (−1 and n if there are none), and the
answer is \( \max_j A_j \).

## Mathematical Derivation

**At most 2n − 2 comparisons.** Every true comparison pops one index. Indices are pushed once each, and at least
one index (the last one pushed) is still on the stack at the end, so \( P \le n - 1 \). A false comparison ends
the `while` loop for the current value; the first value meets an empty stack and makes no comparison, so
\( F \le n - 1 \). Hence \( C \le 2n - 2 \). For a decreasing array \( P = 0 \) and \( F = n - 1 \), and the
program prints 99 and 1,999. For an increasing array every value pops one and then meets an empty stack, so
\( P = n - 1 \), \( F = 0 \).

**Why the histogram rectangle is right.** Take the best rectangle. Its height equals the lowest bar inside it, say
bar j, otherwise it could be taller. It cannot extend past the nearest lower bar on either side, and if it stopped
earlier it could be wider. So it is exactly \( A_j \) for that j. When bar j is popped at index i, all bars between
the new top and i are at least \( h_j \) (any lower one would have popped j earlier or would lie below it on the
stack), so the program's `i − left` is \( r_j - l_j - 1 \) for the first lower-or-equal bar. With equal heights the
first of them may get too small a width, but the last one of a run of equal bars gets the full width, so the
maximum is still correct.

## Diagrams

Next greater element of `[2, 7, 3, 5, 4, 6, 8, 1]` (stack shown as values, top on the right):

```text
read 2   stack [2]
read 7   pop 2 (answer 7)              stack [7]
read 3                                 stack [7, 3]
read 5   pop 3 (answer 5)              stack [7, 5]
read 4                                 stack [7, 5, 4]
read 6   pop 4, 5 (answer 6)           stack [7, 6]
read 8   pop 6, 7 (answer 8)           stack [8]
read 1                                 stack [8, 1]   -> 8 and 1 have no answer: -1
```

Largest rectangle for `[2, 1, 5, 6, 2, 3]`:

```text
height 6          #
height 5        # #
height 4        # #
height 3        # #   #
height 2    #   # # # #
height 1    # # # # # #
index       0 1 2 3 4 5

bar 4 (height 2) pops bar 3 (height 6, width 1, area 6) and bar 2 (height 5, width 2, area 10)
the final 0 pops bar 5 (area 3), bar 4 (bars 2..5 at height 2, area 8) and bar 1 (all six at height 1, area 6)
best = 10
```

## Python Implementation

The program counts comparisons with an `int` subclass, compares brute force with the stack for next greater
element, writes the four variants with one function, and solves daily temperatures, stock spans, the largest
rectangle, removing k digits and the circular next greater element.

```python
class Num(int):
    """An int that counts order comparisons, so the program can count the work each method does."""
    compares = 0

    def __lt__(self, other):
        Num.compares += 1
        return int.__lt__(self, other)

    def __le__(self, other):
        Num.compares += 1
        return int.__le__(self, other)

    def __gt__(self, other):
        Num.compares += 1
        return int.__gt__(self, other)

    def __ge__(self, other):
        Num.compares += 1
        return int.__ge__(self, other)


def next_greater_brute(a):
    out = []
    for i in range(len(a)):
        nxt = -1
        for j in range(i + 1, len(a)):          # look right until something bigger appears
            if a[j] > a[i]:
                nxt = a[j]
                break
        out.append(nxt)
    return out


def next_greater(a):
    out = [-1] * len(a)
    stack = []                                   # indices still waiting for a bigger value; values decrease upwards
    for i, x in enumerate(a):
        while stack and a[stack[-1]] < x:        # x is the answer for every smaller value on top
            out[stack.pop()] = x
        stack.append(i)
    return out


print("1. Next greater element: for each value, the first bigger value to its right (-1 if none)")
a = [2, 7, 3, 5, 4, 6, 8, 1]
print("   values      :", a)
print("   brute force :", next_greater_brute(a))
print("   stack       :", next_greater(a))
print("   the stack after each step (indices -> values):")
stack = []
for i, x in enumerate(a):
    popped = []
    while stack and a[stack[-1]] < x:
        popped.append(a[stack.pop()])
    stack.append(i)
    print(f"     read {x}: popped {popped!s:9} stack values {[a[j] for j in stack]}")

print()
print("2. Counting comparisons: the stack does at most 2n - 2, brute force up to n(n-1)/2")
for name, data in (("decreasing", lambda n: list(range(n, 0, -1))),
                   ("increasing", lambda n: list(range(n))),
                   ("zigzag", lambda n: [(i * 7919) % n for i in range(n)])):
    for n in (100, 2000):
        nums = [Num(v) for v in data(n)]
        Num.compares = 0
        r1 = next_greater_brute(nums)
        brute = Num.compares
        Num.compares = 0
        r2 = next_greater(nums)
        print(f"   {name:10} n = {n:4}: brute force {brute:9,}  stack {Num.compares:5,}  "
              f"(2n - 2 = {2 * n - 2:5,})  same answer: {r1 == r2}")

print()
print("3. Four variants: change the comparison and the direction")


def nearest(a, better, from_left):
    """For each index, the nearest value on one side that is `better` than it, or None."""
    out, stack = [None] * len(a), []
    order = range(len(a)) if from_left else range(len(a) - 1, -1, -1)
    for i in order:
        while stack and not better(a[stack[-1]], a[i]):   # pop values that can never answer anyone again
            stack.pop()
        out[i] = a[stack[-1]] if stack else None
        stack.append(i)
    return out


b = [4, 1, 3, 5, 2, 6]
print("   values             :", b)
print("   previous greater   :", nearest(b, lambda s, x: s > x, True))
print("   previous smaller   :", nearest(b, lambda s, x: s < x, True))
print("   next greater       :", nearest(b, lambda s, x: s > x, False))
print("   next smaller       :", nearest(b, lambda s, x: s < x, False))

print()
print("4. Daily temperatures: how many days until a warmer day (0 if none)")


def days_until_warmer(temps):
    out, stack = [0] * len(temps), []
    for i, t in enumerate(temps):
        while stack and temps[stack[-1]] < t:
            j = stack.pop()
            out[j] = i - j
        stack.append(i)
    return out


temps = [73, 74, 75, 71, 69, 72, 76, 73]
print("   temperatures:", temps)
print("   wait        :", days_until_warmer(temps))

print()
print("5. Stock span: how many days in a row, ending today, the price was at most today's")


def spans(prices):
    out, stack = [], []                          # stack of (price, span), prices strictly decreasing upwards
    for p in prices:
        span = 1
        while stack and stack[-1][0] <= p:       # absorb the spans of cheaper or equal days
            span += stack.pop()[1]
        stack.append((p, span))
        out.append(span)
    return out


prices = [100, 80, 60, 70, 60, 75, 85]
print("   prices:", prices)
print("   spans :", spans(prices))

print()
print("6. Largest rectangle in a histogram")


def largest_rectangle_brute(h):
    best = 0
    for i in range(len(h)):
        low = h[i]
        for j in range(i, len(h)):               # every pair (i, j): height is the lowest bar between them
            low = min(low, h[j])
            best = max(best, low * (j - i + 1))
    return best


def largest_rectangle(h):
    best, stack = 0, []                          # indices of bars, heights increasing upwards
    for i, x in enumerate(h + [0]):              # a final bar of height 0 empties the stack
        start = i
        while stack and h[stack[-1]] >= x:       # the bar on top cannot reach past i
            j = stack.pop()
            left = stack[-1] + 1 if stack else 0  # it reaches left to just after the next lower bar
            best = max(best, h[j] * (i - left))
            start = j
        stack.append(i)
    return best


for h in ([2, 1, 5, 6, 2, 3], [2, 4], [6, 2, 5, 4, 5, 1, 6], [3, 3, 3, 3], [5, 4, 3, 2, 1], []):
    print(f"   {h!s:22} brute force {largest_rectangle_brute(h):3}   stack {largest_rectangle(h):3}")
x, hs = 11, []
for _ in range(3000):
    x = (x * 1103515245 + 12345) % 2147483648
    hs.append(Num((x >> 12) % 1000))
Num.compares = 0
fast = largest_rectangle(hs)
print(f"   3000 random bars: stack answer {fast}, {Num.compares} comparisons on heights "
      f"(each bar pushed once and popped once)")

print()
print("7. Smallest number after removing k digits: keep the digits increasing")


def remove_k_digits(num, k):
    stack = []
    for d in num:
        while k and stack and stack[-1] > d:     # a bigger digit before a smaller one: drop it
            stack.pop()
            k -= 1
        stack.append(d)
    stack = stack[:len(stack) - k]               # still digits to remove: take them from the end
    return "".join(stack).lstrip("0") or "0"


for num, k in (("1432219", 3), ("10200", 1), ("10", 2), ("123456", 2), ("765028321", 5)):
    print(f"   remove {k} from {num:10} -> {remove_k_digits(num, k)}")

print()
print("8. Next greater in a circular list: go round twice")


def next_greater_circular(a):
    n = len(a)
    out, stack = [-1] * n, []
    for i in range(2 * n):
        x = a[i % n]
        while stack and a[stack[-1]] < x:
            out[stack.pop()] = x
        if i < n:                                # push each index only on the first lap
            stack.append(i)
    return out


for c in ([1, 2, 1], [5, 4, 3, 2, 1], [3, 8, 4, 1, 2]):
    print(f"   {c!s:17} -> {next_greater_circular(c)}")
```

Output of this program:

```text
1. Next greater element: for each value, the first bigger value to its right (-1 if none)
   values      : [2, 7, 3, 5, 4, 6, 8, 1]
   brute force : [7, 8, 5, 6, 6, 8, -1, -1]
   stack       : [7, 8, 5, 6, 6, 8, -1, -1]
   the stack after each step (indices -> values):
     read 2: popped []        stack values [2]
     read 7: popped [2]       stack values [7]
     read 3: popped []        stack values [7, 3]
     read 5: popped [3]       stack values [7, 5]
     read 4: popped []        stack values [7, 5, 4]
     read 6: popped [4, 5]    stack values [7, 6]
     read 8: popped [6, 7]    stack values [8]
     read 1: popped []        stack values [8, 1]

2. Counting comparisons: the stack does at most 2n - 2, brute force up to n(n-1)/2
   decreasing n =  100: brute force     4,950  stack    99  (2n - 2 =   198)  same answer: True
   decreasing n = 2000: brute force 1,999,000  stack 1,999  (2n - 2 = 3,998)  same answer: True
   increasing n =  100: brute force        99  stack    99  (2n - 2 =   198)  same answer: True
   increasing n = 2000: brute force     1,999  stack 1,999  (2n - 2 = 3,998)  same answer: True
   zigzag     n =  100: brute force       414  stack   186  (2n - 2 =   198)  same answer: True
   zigzag     n = 2000: brute force    32,530  stack 3,962  (2n - 2 = 3,998)  same answer: True

3. Four variants: change the comparison and the direction
   values             : [4, 1, 3, 5, 2, 6]
   previous greater   : [None, 4, 4, None, 5, None]
   previous smaller   : [None, None, 1, 3, 1, 2]
   next greater       : [5, 3, 5, 6, 6, None]
   next smaller       : [1, None, 2, 2, None, None]

4. Daily temperatures: how many days until a warmer day (0 if none)
   temperatures: [73, 74, 75, 71, 69, 72, 76, 73]
   wait        : [1, 1, 4, 2, 1, 1, 0, 0]

5. Stock span: how many days in a row, ending today, the price was at most today's
   prices: [100, 80, 60, 70, 60, 75, 85]
   spans : [1, 1, 1, 2, 1, 4, 6]

6. Largest rectangle in a histogram
   [2, 1, 5, 6, 2, 3]     brute force  10   stack  10
   [2, 4]                 brute force   4   stack   4
   [6, 2, 5, 4, 5, 1, 6]  brute force  12   stack  12
   [3, 3, 3, 3]           brute force  12   stack  12
   [5, 4, 3, 2, 1]        brute force   9   stack   9
   []                     brute force   0   stack   0
   3000 random bars: stack answer 9150, 5986 comparisons on heights (each bar pushed once and popped once)

7. Smallest number after removing k digits: keep the digits increasing
   remove 3 from 1432219    -> 1219
   remove 1 from 10200      -> 200
   remove 2 from 10         -> 0
   remove 2 from 123456     -> 1234
   remove 5 from 765028321  -> 221

8. Next greater in a circular list: go round twice
   [1, 2, 1]         -> [2, -1, 2]
   [5, 4, 3, 2, 1]   -> [-1, 5, 5, 5, 5]
   [3, 8, 4, 1, 2]   -> [8, -1, 8, 2, 3]
```

## Step-by-Step Code Explanation

1. **Next greater element.** Brute force and the stack agree. The trace shows the stack's values decreasing from
   bottom to top after every step, and which values each new value answers.
2. **Counting.** On a decreasing array brute force does n(n − 1)/2 comparisons and the stack n − 1. On every input
   the stack stays within 2n − 2.
3. **Four variants.** `nearest` takes the comparison and the direction as arguments. For `[4, 1, 3, 5, 2, 6]` the
   previous greater of 2 is 5 and its next smaller does not exist.
4. **Days until warmer** stores indices and writes `i − j` when j is popped.
5. **Stock span** pops every day with a price at most today's and adds up their spans, so each day is popped once.
6. **Largest rectangle.** The stack keeps bars in increasing order of height; popping bar j gives its right
   boundary i and its left boundary (the new top). Brute force agrees on every test, including an empty list.
7. **Removing k digits** keeps the digits increasing, then trims the end and leading zeros: `10200` with one
   deletion is `200`.
8. **Circular.** The second lap answers the values that were still waiting; indices are pushed only on the first.

## Practical Examples

1. **Trapping rain water:** a decreasing stack of bar indices; when a taller bar arrives, the water above each popped
   bar is bounded by the new top and the new bar.
2. **Sum of subarray minimums:** for each value, the previous and next smaller elements give how many subarrays have
   it as their minimum.
3. **Maximal rectangle of 1s in a binary matrix:** treat each row as the base of a histogram and run the largest
   rectangle algorithm row by row.
4. **Building views:** which buildings can see the sunset (no taller building to their right) is the set of values
   left on a decreasing stack scanned from the left.
5. **Removing duplicate letters** to get the smallest string in which every letter appears once uses the same "pop
   bigger letters while they appear again later" idea as removing k digits.

## Real-World Applications

- **Trading and finance:** stock span and "days since the price was last this high" are computed with this pattern
  over long price histories.
- **Weather and monitoring:** days until a warmer reading, or until a sensor next exceeds a threshold.
- **Image processing:** the largest all-white rectangle in a black-and-white image is the maximal rectangle problem.
- **Compilers and parsers:** operator-precedence parsing keeps operators on a stack in order of precedence, which is
  a monotonic stack of precedences.
- **Skyline and terrain analysis:** which points are visible from a viewpoint along a line.

## Common Mistakes

1. **Storing values instead of indices** when the answer is a distance or must be written to a position.
2. **Using `<` where `<=` is needed**, or the other way round. Ties decide whether equal values answer each other;
   for stock span, days with an equal price must be absorbed (`<=`).
3. **Forgetting the values left on the stack.** They have no answer; initialise the output to −1 or 0.
4. **Forgetting the final flush** in the histogram problem. Append a bar of height 0 or handle the remaining stack
   after the loop.
5. **Wrong width in the histogram.** The left boundary is the new top after popping, not the popped index.
6. **Calling it O(n²)** because of the nested loops. Count pops: each index is popped at most once.
7. **Removing k digits without trimming:** if the digits are already increasing, deletions must come from the end,
   and leading zeros must be stripped (but an empty result is `"0"`).

## Limitations

- **Only nearest answers.** A monotonic stack finds the nearest greater or smaller element. It does not answer "the
  second greater element" or "the greatest element in a range" directly; those need other structures, such as
  a sparse table, a segment tree or a monotonic queue for sliding windows.
- **Offline over one array.** The classic form processes a whole array. Streaming versions work for "previous"
  questions (stock span), but "next" questions must wait for the future.
- **Extra memory.** The stack can hold all n indices, for example on a decreasing array.
- **Ties need thought.** Each problem has its own rule for equal values, and getting it wrong gives answers that
  are right on most tests and wrong on a few.

## Comparison with Related Concepts

| Technique | Answers | Time | Typical problems |
|---|---|---|---|
| brute force scan | nearest greater or smaller | O(n²) | small inputs |
| monotonic stack | nearest greater or smaller on one side | O(n) | next greater, spans, histogram |
| monotonic queue (deque) | maximum or minimum of a sliding window | O(n) | sliding window maximum |
| sorting with indices | rank-based questions | O(n log n) | offline queries |
| segment tree | minimum or maximum of any range | O(log n) per query | many range queries |

## Interview Questions

1. **Next greater element for every value.** Decreasing stack of indices: O(n) time, O(n) space.
2. **Daily temperatures.** The same, writing the distance between indices.
3. **Online stock span.** A stack of (price, span) pairs; pop days with price at most today's and add their spans:
   O(1) amortised per day.
4. **Largest rectangle in a histogram.** Increasing stack, right boundary is the bar that pops you, left boundary is
   the new top: O(n).
5. **Remove k digits to make the smallest number.** Increasing stack of digits, trim the end and leading zeros.
6. **Next greater element in a circular array.** Go round twice and push only on the first lap.

## Mini Assignment

1. Write `trap(heights)` for the trapping rain water problem with a monotonic stack, and check it against a brute force
   that adds `min(max left, max right) − height` for every bar.
2. Write `sum_subarray_mins(a)` using the previous smaller and next smaller elements, and check it against summing
   `min` over every subarray for small random inputs. Decide carefully how ties are handled.
3. Count the comparisons that `largest_rectangle` makes on increasing, decreasing and equal heights for n = 1000,
   and explain each count.
4. Write `maximal_rectangle(matrix)` for a grid of 0s and 1s using `largest_rectangle` on each row's histogram.

## Summary

- A monotonic stack keeps its values sorted from bottom to top by popping before each push.
- The popped values are answered by the value that pops them: next greater for a decreasing stack, next smaller for
  an increasing one.
- Each index is pushed once and popped at most once, so the work is at most 2n − 2 comparisons: O(n).
- Store indices when you need distances or positions; choose `<` or `<=` to match the problem's rule for ties.
- The same idea gives daily temperatures, stock spans, the largest rectangle in a histogram and removing k digits.

## Further Reading

- Robert Sedgewick and Kevin Wayne, *Algorithms*, 4th edition, Addison-Wesley, Section 1.3 (stacks) and Section 1.4
  (analysis of algorithms).
- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 3rd
  edition, MIT Press, Chapter 17 (amortised analysis), which proves the same "each item is popped at most once" bound
  for a stack with a multipop operation.
- Python documentation, [Using Lists as Stacks](https://docs.python.org/3/tutorial/datastructures.html#using-lists-as-stacks).
