---
title: Amortized Analysis
level: intermediate
minutes: 50
runtime: 0
prerequisites: foundations.complexity.time_complexity, foundations.complexity.space_complexity
visualizations:
exercises: dsa.amort.resize_copies, dsa.amort.counter_flips, dsa.amort.two_stack_queue
---

## Learning Objectives

By the end of this lesson you will be able to:

- Explain why appending to a Python list is **O(1) amortised** even though a single append can cost O(n).
- Use the **aggregate method**: add up the cost of a whole sequence of operations and divide by its length.
- Use the **accounting method**: overcharge cheap operations and save the surplus to pay for expensive ones.
- Use the **potential method**: define a potential function \( \Phi \) and show that every operation's amortised cost is
  bounded.
- Tell amortised cost from **average-case** cost, and recognise designs that break amortisation, such as growing by
  a constant or shrinking too eagerly.

## Prerequisites

- [Analysing Running Time](topic:foundations.complexity.time_complexity): summing loop costs, and the geometric sum
  \( 1 + 2 + 4 + \cdots + 2^{k-1} = 2^k - 1 \).
- [Space Complexity](topic:foundations.complexity.space_complexity): spare capacity is extra memory.
- Python lists, `append` and `pop`.

## Introduction

Some operations are usually cheap and occasionally expensive. A Python list keeps spare slots. Most appends just
write into the next free slot. When the slots run out, the list allocates a bigger block and **copies every element**
across. That one append costs O(n).

If you only looked at the worst single append, you would conclude that \( n \) appends cost \( O(n^2) \). That is true
but badly pessimistic. Our program's dynamic array performs 10,000 appends with only **16,383** element copies in
total, fewer than two per append. The expensive appends are rare enough that, spread over the whole sequence, each
append costs \( O(1) \).

**Amortised analysis** makes this precise. It bounds the total cost of any sequence of \( n \) operations, and divides
by \( n \). It is a **worst-case** guarantee about sequences, not a probability statement.

## Why This Concept Exists

Worst-case analysis per operation gives the wrong answer for many important data structures:

- Dynamic arrays (Python `list`, C++ `vector`, Java `ArrayList`) resize occasionally.
- Hash tables (Python `dict` and `set`) rehash every entry when they grow.
- A queue built from two stacks moves a whole stack now and then.
- Union-find with path compression, splay trees and Fibonacci heaps all have expensive steps that pay for many cheap
  ones later.

Without amortised analysis you could not justify the complexities everyone quotes: "`list.append` is O(1)", "dict
insert is O(1)". You also could not explain why some designs fail. Our program shows that growing by a fixed 100
slots instead of doubling makes 10,000 appends copy **495,100** elements, about 50 per append, and the gap keeps
growing with \( n \).

## Detailed Explanation

### The dynamic array

A dynamic array has a **size** (elements in use) and a **capacity** (slots allocated). Appending when
`size < capacity` costs 1. Appending when `size == capacity` allocates a block of twice the capacity, copies the
`size` elements, then writes the new one: cost `size + 1`.

Starting from capacity 1, our program prints the cost of the first 17 appends:

```text
1, 2, 3, 1, 5, 1, 1, 1, 9, 1, 1, 1, 1, 1, 1, 1, 17
```

The expensive appends happen when the size reaches 1, 2, 4, 8 and 16. After 17 appends the capacity is 32, there
have been 5 resizes and 31 copies.

### Method 1: aggregate analysis

Add up the total cost of \( n \) operations, then divide by \( n \).

With doubling, the copies happen at sizes \( 1, 2, 4, \ldots, 2^{k-1} \), where \( 2^{k-1} < n \). Their sum is
\( 2^k - 1 < 2n \). Adding the \( n \) writes, the total is less than \( 3n \), so the **amortised cost per append is
less than 3**: O(1).

Our table confirms it: 1023 copies for 1000 appends and 16,383 for 10,000. The ratio stays below 2 copies per append.

### Method 2: the accounting method

Charge every append a fixed price, larger than its usual actual cost, and put the difference in a bank. An expensive
operation is paid from the bank. If the bank never goes negative, the total actual cost is at most the total charged.

For doubling, a charge of **3** works. Each append pays 1 for writing itself and saves 2. When the array of capacity
\( c \) fills up, the \( c/2 \) elements added since the last resize have saved \( 2 \cdot c/2 = c \) coins, exactly enough
to copy all \( c \) elements. Our program checks it over 10,000 appends: the balance never goes negative. With a charge
of 2 the bank first goes into debt at the fifth append.

### Method 3: the potential method

Instead of coins attached to elements, define a **potential** \( \Phi \) for the whole data structure: stored-up work
that later operations can spend. The amortised cost of operation \( i \) is

$$\hat{c}_i = c_i + \Phi_i - \Phi_{i-1}$$

the actual cost plus the change in potential. For the doubling array, take \( \Phi = 2 \cdot \mathrm{size} - \mathrm{capacity} \).

- A cheap append raises size by 1: \( \hat{c} = 1 + 2 = 3 \).
- An append that resizes from capacity \( s \) to \( 2s \) (with size \( s \)): actual cost \( s + 1 \); \( \Phi \) goes from
  \( 2s - s = s \) to \( 2(s+1) - 2s = 2 \), a change of \( 2 - s \). So \( \hat{c} = s + 1 + 2 - s = 3 \).

Every append has amortised cost exactly 3. Our program computes \( \hat{c} \) for all 10,000 appends and finds only one
distinct value: 3.

### Amortised is not average

Average-case analysis assumes the inputs are random and gives an expected cost. Amortised analysis assumes nothing
about the inputs: it holds for **every** sequence of operations, including one chosen by an adversary. The individual
operation can still be slow; what is guaranteed is the total.

### When amortisation breaks

- **Growing by a constant.** Adding 100 slots at a time means a resize every 100 appends, each copying the whole array.
  The copies sum to \( 100 + 200 + \cdots \approx n^2 / 200 \): quadratic. Our run: 495,100 copies for 10,000 appends.
  Adding 1 slot is worse still: 49,995,000 copies.
- **Any constant growth factor above 1 works.** Growing by 1.5 times makes 24,284 copies for 10,000 appends, a little
  more than doubling but still linear. CPython's lists grow by about 1.125 times plus a small constant. Our program
  only checks that the allocation changed fewer than 100 times in 10,000 appends, because the exact pattern depends on
  the Python version.
- **Shrinking too eagerly.** If the array halves its capacity as soon as it is half empty, a sequence that alternates
  one push and one pop at the boundary resizes on every operation. Our program counts 8,000 copies for 1,000 such
  operations on an array of 8. Shrinking only when the array is a **quarter** full needs 8 copies in total.

### Other classic examples

- **Binary counter.** Incrementing a counter flips the trailing 1s to 0 and one 0 to 1. Incrementing 1023 to 1024
  flips 11 bits. But bit \( j \) flips only every \( 2^j \) increments, so \( n \) increments flip fewer than \( 2n \) bits
  in total: exactly \( 2n - \mathrm{popcount}(n) \), which is 2047 for \( n = 1024 \).
- **Queue from two stacks.** Push onto an `inbox` stack. To pop, if the `outbox` is empty, move every element from
  `inbox` to `outbox` (reversing their order), then pop from `outbox`. A single pop can move many elements, but each
  element is moved **at most once**, so \( n \) operations do at most \( n \) moves. Our run of 100,000 pushes did 88,572
  moves.

## Intuition

Think of a monthly train pass versus buying a ticket every day. On the day you buy the pass it looks expensive. Spread
over the month, it costs less per trip than the tickets would.

The accounting method is a savings jar: every cheap append drops two coins in the jar, and when the array has to move
house, the jar holds exactly enough to pay the movers.

Doubling works because each move is to a house twice as big. After moving, the next move is far away: you have to
fill as many new slots as you just copied before you move again. Growing by a fixed amount moves you into a house only
slightly bigger, so you are moving again almost at once, and each move is more expensive than the last.

## Mathematical Foundation

For a sequence of \( n \) operations with actual costs \( c_1, \ldots, c_n \):

**Aggregate:** if \( \sum_{i=1}^{n} c_i \le T(n) \) for every sequence, the amortised cost per operation is \( T(n)/n \).

**Accounting:** assign charges \( \hat{c}_i \). If the bank never goes negative,

$$\sum_{i=1}^{k} \hat{c}_i \ge \sum_{i=1}^{k} c_i \quad \mathrm{for\ every\ } k$$

so the charges bound the actual total.

**Potential:** choose \( \Phi \) with \( \Phi_n \ge \Phi_0 \). With \( \hat{c}_i = c_i + \Phi_i - \Phi_{i-1} \), the sum
telescopes:

$$\sum_{i=1}^{n} \hat{c}_i = \sum_{i=1}^{n} c_i + \Phi_n - \Phi_0 \ge \sum_{i=1}^{n} c_i$$

Two sums from earlier lessons do most of the work:

$$\sum_{j=0}^{k-1} 2^j = 2^k - 1 \qquad \sum_{j=1}^{m} j = \frac{m(m+1)}{2}$$

## Mathematical Derivation

**Doubling copies.** With capacity starting at 1, a resize happens when the size reaches \( 1, 2, 4, \ldots \). For
\( n \) appends with \( 2^{k-1} < n \le 2^k \), the resizes copy \( 1 + 2 + \cdots + 2^{k-1} = 2^k - 1 \) elements.

- \( n = 1000 \): \( 2^9 = 512 < 1000 \le 1024 = 2^{10} \), so \( k = 10 \) and the copies are \( 2^{10} - 1 = 1023 \).
- \( n = 10{,}000 \): \( 8192 < 10{,}000 \le 16{,}384 \), so the copies are \( 16{,}383 \). Divided by 10,000: 1.64.

Since \( 2^{k-1} < n \), the copies \( 2^k - 1 < 2n \). The ratio is largest just after a resize and smallest just before.

**Growing by a constant \( d \).** Starting from capacity 1, the resizes happen at sizes \( 1, 1 + d, 1 + 2d, \ldots \).
With \( m \) resizes the copies are

$$\sum_{k=0}^{m-1} (1 + dk) = m + d \cdot \frac{m(m-1)}{2}$$

For \( d = 100 \) and \( n = 10{,}000 \) there are \( m = 100 \) resizes (at sizes 1, 101, …, 9901), so the copies are
\( 100 + 100 \cdot 4950 = 495{,}100 \), as printed. That is about \( n^2 / (2d) = 500{,}000 \). The amortised cost per
append is \( \Theta(n/d) \), not \( O(1) \).

**Binary counter.** Starting from 0, bit \( j \) changes once every \( 2^j \) increments, so over \( n \) increments it
changes \( \lfloor n / 2^j \rfloor \) times. The total is

$$\sum_{j \ge 0} \left\lfloor \frac{n}{2^j} \right\rfloor = 2n - \mathrm{popcount}(n) < 2n$$

For \( n = 1000 \) (binary 1111101000, six 1s): \( 2000 - 6 = 1994 \), as printed.

**Potential for the two-stack queue.** Let \( \Phi = 2 \cdot |\mathrm{inbox}| \). A push costs 1 and adds 2 to \( \Phi \):
amortised 3. A pop that moves \( m \) elements costs \( m + 1 \) and lowers \( \Phi \) by \( 2m \): amortised
\( m + 1 - 2m \le 1 \). Every operation is O(1) amortised.

## Diagrams

Cost of each append in a doubling array. The tall bars are the resizes, and they get rarer as they get taller:

```text
 cost
 17 |                                                  #
  9 |                          #                       #
  5 |              #           #                       #
  3 |        #     #           #                       #
  2 |     #  #     #           #                       #
  1 |  #  #  #  #  #  #  #  #  #  #  #  #  #  #  #  #  #
    +---------------------------------------------------
       1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16 17   append number
```

The accounting view. Each append deposits 2 coins; a resize spends them:

```text
 capacity 8, full:  [a b c d e f g h]     coins saved since last resize: e f g h -> 4 x 2 = 8
 append i:          copy 8 elements (pay 8 coins), write i (pay 1)
 capacity 16:       [a b c d e f g h i . . . . . . .]   i's 2 spare coins start the next savings
```

Two-stack queue, after pushing 1 to 6, popping once, then pushing 7:

```text
 inbox  (bottom -> top)  [7]
 outbox (bottom -> top)  [6, 5, 4, 3, 2]      next pop returns 2
```

## Python Implementation

The program builds a dynamic array that counts its own copies, then checks all three methods of analysis against
those counts. It also runs the binary counter, the two-stack queue and the shrinking policies.

```python
import sys

# 1. A dynamic array that doubles its capacity when full. We count element copies.
class DynamicArray:
    def __init__(self, grow):
        self.capacity, self.size = 1, 0
        self.slots = [None]
        self.grow = grow              # function: old capacity -> new capacity
        self.copies = 0               # elements moved during resizes
        self.resizes = 0

    def append(self, x):
        cost = 1                      # writing x itself
        if self.size == self.capacity:
            new_capacity = self.grow(self.capacity)
            new_slots = [None] * new_capacity
            for i in range(self.size):            # move every element
                new_slots[i] = self.slots[i]
            cost += self.size
            self.copies += self.size
            self.resizes += 1
            self.slots, self.capacity = new_slots, new_capacity
        self.slots[self.size] = x
        self.size += 1
        return cost

arr = DynamicArray(lambda c: 2 * c)
costs = [arr.append(i) for i in range(17)]
print("cost of each of the first 17 appends:", costs)
print("capacity after 17 appends:", arr.capacity, "| resizes:", arr.resizes, "| copies:", arr.copies)

# 2. Aggregate method: total cost of n appends for different growth rules.
rules = [("double (x2)", lambda c: 2 * c),
         ("x1.5", lambda c: max(c + 1, c * 3 // 2)),
         ("add 100", lambda c: c + 100),
         ("add 1", lambda c: c + 1)]
print(f"{'growth rule':<12} {'n':>7} {'copies':>12} {'copies/n':>9} {'resizes':>8}")
for name, rule in rules:
    for n in (1000, 10_000):
        a = DynamicArray(rule)
        for i in range(n):
            a.append(i)
        print(f"{name:<12} {n:>7} {a.copies:>12} {a.copies / n:>9.2f} {a.resizes:>8}")

# 3. Accounting method: charge 3 per append and keep the change in a bank.
a = DynamicArray(lambda c: 2 * c)
bank, lowest = 0, 0
for i in range(10_000):
    bank += 3 - a.append(i)
    lowest = min(lowest, bank)
print("accounting with a charge of 3: lowest bank balance =", lowest, "| final balance =", bank)
a = DynamicArray(lambda c: 2 * c)
bank, first_debt = 0, None
for i in range(10_000):
    bank += 2 - a.append(i)
    if bank < 0 and first_debt is None:
        first_debt = i + 1
print("accounting with a charge of 2: first goes negative at append number", first_debt)

# 4. Potential method: phi = 2 * size - capacity. Amortised cost = actual + change in phi.
a = DynamicArray(lambda c: 2 * c)
phi = lambda arr: 2 * arr.size - arr.capacity
amortised = set()
for i in range(10_000):
    before = phi(a)
    actual = a.append(i)
    amortised.add(actual + phi(a) - before)
    assert phi(a) >= 0
print("potential method: distinct amortised costs over 10000 appends =", sorted(amortised))

# 5. A binary counter: how many bits flip in total over n increments?
def increment(bits):
    flips, i = 0, 0
    while i < len(bits) and bits[i] == 1:
        bits[i] = 0                   # carry: 1 -> 0
        flips += 1
        i += 1
    if i == len(bits):
        bits.append(1)
    else:
        bits[i] = 1
    return flips + 1

for n in (16, 1024, 1000):
    bits, total, worst = [0], 0, 0
    for _ in range(n):
        f = increment(bits)
        total += f
        worst = max(worst, f)
    print(f"binary counter, {n} increments: total flips {total}, worst single increment {worst},"
          f" 2n - popcount(n) = {2 * n - bin(n).count('1')}")

# 6. A queue built from two stacks: each element is moved at most once.
class TwoStackQueue:
    def __init__(self):
        self.inbox, self.outbox, self.moves = [], [], 0
    def push(self, x):
        self.inbox.append(x)
    def pop(self):
        if not self.outbox:
            while self.inbox:
                self.outbox.append(self.inbox.pop())
                self.moves += 1
        return self.outbox.pop()

q, out = TwoStackQueue(), []
for i in range(1, 7):
    q.push(i)
out.append(q.pop())
q.push(7)
while len(out) < 7:
    out.append(q.pop())
print("two-stack queue order:", out, "| moves:", q.moves)
q = TwoStackQueue()
for i in range(100_000):
    q.push(i)
    if i % 3 == 2:
        q.pop()
print("100000 pushes with a pop after every third: moves =", q.moves)

# 7. Shrinking: halving at 1/2 full can thrash; halving at 1/4 full cannot.
def thrash(shrink_at, ops):
    capacity, size, copies = 8, 8, 0
    for k in range(ops):
        if k % 2 == 0:                       # push
            if size == capacity:
                copies += size
                capacity *= 2
            size += 1
        else:                                # pop
            size -= 1
            if size > 0 and size <= capacity * shrink_at:
                copies += size
                capacity //= 2
    return copies

print("1000 alternating push/pop at a full array of 8: copies when shrinking at 1/2 =", thrash(1 / 2, 1000),
      "| at 1/4 =", thrash(1 / 4, 1000))

# 8. CPython lists over-allocate too: count how often the allocated size actually changes.
lst, changes, last = [], 0, sys.getsizeof([])
for i in range(10_000):
    lst.append(i)
    now = sys.getsizeof(lst)
    if now != last:
        changes += 1
        last = now
print("CPython list, 10000 appends: the allocation changed fewer than 100 times:", changes < 100)
```

Output of this program:

```text
cost of each of the first 17 appends: [1, 2, 3, 1, 5, 1, 1, 1, 9, 1, 1, 1, 1, 1, 1, 1, 17]
capacity after 17 appends: 32 | resizes: 5 | copies: 31
growth rule        n       copies  copies/n  resizes
double (x2)     1000         1023      1.02       10
double (x2)    10000        16383      1.64       14
x1.5            1000         2137      2.14       17
x1.5           10000        24284      2.43       23
add 100         1000         4510      4.51       10
add 100        10000       495100     49.51      100
add 1           1000       499500    499.50      999
add 1          10000     49995000   4999.50     9999
accounting with a charge of 3: lowest bank balance = 0 | final balance = 3617
accounting with a charge of 2: first goes negative at append number 5
potential method: distinct amortised costs over 10000 appends = [3]
binary counter, 16 increments: total flips 31, worst single increment 5, 2n - popcount(n) = 31
binary counter, 1024 increments: total flips 2047, worst single increment 11, 2n - popcount(n) = 2047
binary counter, 1000 increments: total flips 1994, worst single increment 10, 2n - popcount(n) = 1994
two-stack queue order: [1, 2, 3, 4, 5, 6, 7] | moves: 7
100000 pushes with a pop after every third: moves = 88572
1000 alternating push/pop at a full array of 8: copies when shrinking at 1/2 = 8000 | at 1/4 = 8
CPython list, 10000 appends: the allocation changed fewer than 100 times: True
```

## Step-by-Step Code Explanation

1. **`DynamicArray`** stores a Python list `slots` of fixed length as its memory block. `append` returns its own
   actual cost: 1 for the write, plus `size` when it has to move everything to a new block of `grow(capacity)` slots.
2. **The first 17 costs** show the pattern 1, 2, 3, 1, 5, …, 17: a resize at sizes 1, 2, 4, 8 and 16.
3. **The growth-rule table** runs \( n \) appends under four rules. Doubling and 1.5 times stay near a constant number of
   copies per append. Adding 100 or adding 1 grows linearly per append, so quadratically in total.
4. **Accounting.** `bank += 3 - a.append(i)` deposits the charge and withdraws the actual cost. The lowest balance is
   0, so a charge of 3 always suffices. A charge of 2 runs out at the fifth append. The final balance, 3617, is
   \( 3 \cdot 10{,}000 \) minus the actual total \( 10{,}000 + 16{,}383 \).
5. **Potential.** `phi` is \( 2 \cdot \mathrm{size} - \mathrm{capacity} \). The loop adds `actual + phi(after) - phi(before)` to a
   set, and the set ends up as `{3}`. It starts at \( \Phi_0 = -1 \) (empty array, capacity 1); every later value is at
   least 0, so \( \Phi_n \ge \Phi_0 \) and the bound holds.
6. **`increment`** flips trailing 1s to 0 (the carries), then one 0 to 1, and returns the number of flips. The worst
   single increment for 1024 steps flips 11 bits (from 1023 to 1024), yet the total is only 2047.
7. **`TwoStackQueue`** moves elements from `inbox` to `outbox` only when `outbox` is empty. The order check shows it
   is still first in, first out, and the move counter shows each element moved at most once.
8. **`thrash`** simulates capacities only. With `shrink_at = 1/2`, the push that fills the array doubles it, and the
   next pop halves it again, so every operation copies about 8 elements. With `1/4` the array stays at capacity 16.
9. **The last block** watches `sys.getsizeof` of a real list. It prints only a comparison, because CPython's exact
   growth pattern varies between versions.

## Practical Examples

**Example 1: pre-allocating when the size is known.** `out = [0] * n` then filling `out[i]` avoids resizes
completely. Appending is still O(1) amortised, so the gain is a constant factor, not a change in class.

**Example 2: `list.insert(0, x)` is not amortised O(1).** Inserting at the front shifts every element every time:
O(n) per call, with no cheap calls to average against. Use `collections.deque.appendleft`, which is O(1).

**Example 3: string building.** `"".join(parts)` computes the final length once. Repeated `s += piece` may copy the
whole string every time: total \( O(L^2) \). A list of pieces plus `join` is the amortised-friendly pattern.

**Example 4: a queue in an interview.** "Implement a queue using only stacks" expects the two-stack design and the
answer "push O(1); pop O(1) amortised, O(n) worst case". The third coding challenge asks you to build it.

## Real-World Applications

- **Every dynamic array in every language.** Python lists, C++ `std::vector`, Java `ArrayList`, Go slices and Rust
  `Vec` all grow geometrically. The growth factors differ (about 1.125 in CPython, between 1.25 and 2 elsewhere), and all of
  them give O(1) amortised appends.
- **Hash tables.** Python dictionaries and sets resize when they get too full and re-insert every key. Insertion is
  O(1) amortised (and on average, because of hashing).
- **Garbage collectors and memory allocators** often batch work: collect when the heap doubles, so the cost of each
  collection is spread over the allocations since the last one.
- **Databases and file systems.** Log-structured storage engines (LSM trees) write cheaply and merge occasionally; the
  merges are analysed amortised.
- **Union-find** with path compression runs in nearly constant amortised time per operation, which makes Kruskal's
  minimum spanning tree fast. See [Union-Find](topic:graphs.graph_algorithms.union_find).

## Common Mistakes

- **Saying amortised means average.** Amortised bounds hold for every sequence. Average-case bounds depend on a
  probability distribution of inputs.
- **Applying amortised bounds to one operation.** "Append is O(1)" does not mean every append is fast. A real-time
  system that cannot tolerate one slow step needs a worst-case O(1) structure, such as one that copies a few elements
  per append in the background.
- **Growing by a constant amount.** It feels economical but makes appends \( \Theta(n) \) amortised. Grow by a factor.
- **Shrinking at the same threshold as growing.** Halve when a quarter full, not when half full, or alternating
  operations at the boundary cost O(n) each.
- **Forgetting that the potential must not end below where it started.** The potential method needs
  \( \Phi_n \ge \Phi_0 \). A potential that can drop below its start lets you "prove" false bounds.
- **Treating `pop(0)` like `pop()`.** `list.pop()` from the end is O(1). `list.pop(0)` shifts everything: O(n) every time.

## Limitations

- **No per-operation guarantee.** Latency-sensitive code (games, audio, trading) may care about the worst single
  operation more than the total.
- **Persistence breaks amortisation.** If an old version of a structure can be reused, an expensive operation can be
  repeated from the same state again and again, and the saved-up credit is spent many times. Amortised bounds assume a
  single sequence of operations.
- **Memory overhead.** Geometric growth keeps up to half the capacity (for doubling) empty. That is a constant factor
  of extra space, but it can matter for very large arrays.
- **Finding the potential function is an art.** The aggregate method is easiest when costs follow a clean pattern; the
  potential method handles complex structures but needs insight to choose \( \Phi \).

## Comparison with Related Concepts

| Kind of bound | Statement | Holds for | Example |
|---|---|---|---|
| Worst case per operation | Every single operation costs at most \( f(n) \) | Every operation | `list.append`: \( O(n) \) |
| Amortised | Any \( n \) operations cost at most \( n \cdot f \) | Every sequence | `list.append`: \( O(1) \) |
| Average case | Expected cost over random inputs is \( f \) | Random inputs | Quick sort: \( O(n \log n) \) |
| Expected (randomised) | Expected cost over the algorithm's coin flips is \( f \) | Every input | Randomised quick sort |

| Method | Bookkeeping | Best for |
|---|---|---|
| Aggregate | Total cost of the sequence | Uniform operations with a clean total, like doubling |
| Accounting | Coins on individual items | Arguments where each element pays for its own future work |
| Potential | One function of the whole state | Complex structures with several operation types |

## Interview Questions

1. **Why is `list.append` O(1) if the list sometimes copies everything?** Capacity grows geometrically, so the copies
   for \( n \) appends sum to less than \( 2n \) (for doubling). Spread over \( n \) appends that is O(1) each, amortised;
   a single append can still be O(n).
2. **What goes wrong if a dynamic array grows by 10 slots each time?** Resizes happen every 10 appends and copy the
   whole array, so the total is \( \Theta(n^2/10) \): \( \Theta(n) \) amortised per append.
3. **Implement a queue with two stacks. What are the costs?** Push to `inbox`; pop from `outbox`, refilling it from
   `inbox` only when it is empty. Each element moves at most once: O(1) amortised per operation, O(n) worst case for
   one pop.
4. **Is amortised O(1) the same as average O(1)?** No. Amortised is a worst-case bound on the total of any sequence;
   average assumes random inputs.

## Mini Assignment

1. Change `DynamicArray` to start with capacity 8 instead of 1. Predict the number of copies for 1000 appends, then
   check.
2. Add a `pop` method that halves the capacity when the array is a quarter full. Use the potential
   \( \Phi = |2 \cdot \mathrm{size} - \mathrm{capacity}| \) and check numerically that every operation has amortised cost at
   most 3 over a long random sequence of pushes and pops.
3. Extend the binary counter with a `decrement` operation. Show a sequence of \( n \) operations that costs
   \( \Theta(n \log n) \) bit flips. Why does the amortised argument fail now?
4. Measure (with counters, not timings) the number of element moves of the two-stack queue for a sequence that
   alternates one push and one pop, and for one that pushes everything first. Explain both totals.

## Summary

- A single expensive operation can be rare enough that the **total** cost of a sequence is small. Amortised analysis
  bounds that total for every sequence.
- **Aggregate:** doubling copies \( 2^k - 1 < 2n \) elements over \( n \) appends: 1023 for 1000, 16,383 for 10,000.
- **Accounting:** charge 3 per append; the bank never goes negative, while a charge of 2 fails at the fifth append.
- **Potential:** with \( \Phi = 2 \cdot \mathrm{size} - \mathrm{capacity} \), every append costs exactly 3 amortised.
- Grow by a **factor**, not a constant: adding 100 slots made 10,000 appends copy 495,100 elements. Shrink at a
  quarter full, not half: 8 copies instead of 8,000 in the thrashing test.
- Binary counters (fewer than \( 2n \) flips) and two-stack queues (each element moved once) are the other standard
  examples. Amortised is a worst-case guarantee, not an average.

## Further Reading

- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 4th
  edition, MIT Press, 2022. Chapter 16, "Amortized Analysis": aggregate, accounting and potential methods, the binary
  counter and dynamic tables.
- Robert E. Tarjan, "Amortized computational complexity", *SIAM Journal on Algebraic and Discrete Methods* 6(2),
  1985.
- Robert Sedgewick and Kevin Wayne, *Algorithms*, 4th edition, Addison-Wesley, 2011. Section 1.3, resizing-array
  stacks, and Section 1.4, amortised analysis.
- Python wiki, *TimeComplexity*: [wiki.python.org/moin/TimeComplexity](https://wiki.python.org/moin/TimeComplexity)
