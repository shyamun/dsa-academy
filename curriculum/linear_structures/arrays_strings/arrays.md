---
title: Arrays and Dynamic Arrays
level: beginner
minutes: 45
runtime: 0
prerequisites: foundations.complexity.amortized_analysis, foundations.python_for_dsa.builtin_costs
visualizations:
exercises: dsa.arr.merge_into, dsa.arr.product_except_self, dsa.arr.first_missing_positive
---

## Learning Objectives

By the end of this lesson you will be able to:

- Explain why an array gives \( O(1) \) access by index, from the address formula.
- Count the element moves that an insert or a delete costs at the end, in the middle and at the front.
- Describe how a dynamic array such as Python's `list` grows, and why appending is amortised \( O(1) \).
- Choose between a `list` and `array.array`, and know what each one stores.
- Avoid the classic list traps: `[[0] * 3] * 3`, slice copies and rebinding a parameter.
- Work in place: fill an array from the back, and replace a nested loop with a prefix pass and a suffix pass.

## Prerequisites

- [Amortised Analysis](topic:foundations.complexity.amortized_analysis): why doubling capacity makes appends
  cheap on average.
- [Costs of Python's Built-ins](topic:foundations.python_for_dsa.builtin_costs): which list operations are
  \( O(1) \) and which are \( O(n) \).
- Python lists, slicing and `for` loops.

## Introduction

An array is a row of equal-sized slots in one block of memory. Because every slot has the same size and the block
has no gaps, the computer can find slot \( i \) with one multiplication and one addition, however long the array
is. That single property, constant-time access by position, is why arrays sit underneath almost every other data
structure: hash tables, heaps, matrices, strings and stacks are all arrays with rules on top.

The price is paid when the row has to change shape. Putting a value into the middle means sliding everything after
it one place to the right, and a full array cannot grow where it stands. A **dynamic array** solves the second
problem by keeping spare room at the end and moving to a bigger block when the room runs out. Python's `list` is a
dynamic array.

## Why This Concept Exists

Memory is addressed by number. If the values of a sequence are scattered, finding the 1000th one means following
999 links, which is what a linked list does. If they sit side by side at a fixed size, the 1000th is at a known
offset from the start. Arrays exist to make "give me item \( i \)" as cheap as the hardware allows.

Contiguous storage has a second, quieter benefit. Processors fetch memory in blocks of 64 bytes or so, and they
prefetch the next block when they see you reading in order. A loop over an array reads memory in order, so it runs
much faster than a loop that chases pointers around the heap, even when both are \( O(n) \).

The dynamic array exists because programs rarely know their sizes in advance. A fixed array of 100 slots is too
small for 101 items. Growing by a constant factor keeps the benefits of contiguity while letting the size change.

## Detailed Explanation

### The address formula

If the array starts at address `base` and each slot takes `size` bytes, slot \( i \) starts at
`base + i * size`. Indexing does not look at any other slot, so it costs the same for \( i = 0 \) and
\( i = 10^6 \). This is also why arrays are indexed from 0: index 0 is the start itself.

Python's `array` module stores raw values this way. `array('q', ...)` holds signed 8-byte integers, and the
program below reads the bytes back to show that `a[3]` sits at bytes 24 to 31.

### What a Python list stores

A `list` is an array too, but its slots hold **references**, 8-byte addresses on a 64-bit machine, not the values.
Each integer is a separate object elsewhere in memory, with its own header. So `lst[i]` is still \( O(1) \), but a
list of a million integers takes several times the memory of an `array('q')` with the same values, and reading the
values means jumping from the slot to the object. The upside is that a list can hold anything, mixed types
included.

### Inserting and deleting

To insert at index \( i \) in an array holding \( n \) values, the values at \( i, i+1, \dots, n-1 \) each move one
place right, starting from the end so nothing is overwritten. That is \( n - i \) moves. Deleting at \( i \) moves
the \( n - i - 1 \) values after it one place left.

| Operation | Moves | Cost |
|---|---|---|
| read or write `a[i]` | 0 | \( O(1) \) |
| insert or delete at the end | 0 | \( O(1) \), amortised when growing |
| insert or delete at index \( i \) | \( n - i \) or \( n - i - 1 \) | \( O(n - i) \) |
| insert or delete at the front | \( n \) or \( n - 1 \) | \( O(n) \) |
| search for a value (unsorted) | 0 | \( O(n) \) |

In Python, `append` and `pop()` work at the end and are cheap. `insert(0, x)`, `pop(0)` and `del lst[0]` shift the
whole list. If you need cheap work at both ends, use `collections.deque`.

### How a dynamic array grows

A dynamic array keeps two numbers: its **size** (how many values it holds) and its **capacity** (how many slots it
has). An append into spare capacity is one write. When size reaches capacity, the array asks for a bigger block,
copies every value across and frees the old block. That one append costs \( O(n) \).

If the capacity grows by a constant factor \( r > 1 \) each time, the copies add up to less than
\( \frac{r}{r-1} \) per append on average (derived below), so appends are amortised \( O(1) \). If the capacity
grew by a fixed amount instead, say 100 slots, the copies would add up to \( O(n^2) \) over \( n \) appends.

CPython grows a list by about 12.5% plus a few slots each time. The exact sizes are an implementation detail, and
they have changed between Python versions, so the program only checks that resizes are rare and each one grows the
allocation by at least 10%.

### Working in place

Many array problems ask for \( O(1) \) extra memory. Two ideas cover most of them.

- **Fill from the back.** When the free space is at the end, as when merging a sorted list into the spare tail of
  another, write the largest value into the last free slot. The slot you write is never one you still need to read.
- **Prefix and suffix passes.** An answer that depends on "everything to the left" and "everything to the right"
  can be built with one pass in each direction, carrying a running value, instead of a nested loop.

## Intuition

Think of a row of numbered lockers in a corridor. To reach locker 700 you do not open the first 699; you walk to the
known position. That is indexing.

Now suppose the lockers must stay in alphabetical order by owner, and a new owner called "B" arrives. Everyone from
"B" onwards has to move one locker along, starting with the last so nobody is pushed into an occupied locker. That
is insertion, and it is why inserting at the front is the worst case.

A dynamic array is a school that rents a bigger corridor when the lockers run out, and moves everyone across at
once. The move is expensive, but if each new corridor is, say, twice the size of the last, moves become rarer as
the school grows, and the cost spread over every new pupil stays small.

## Mathematical Foundation

The address of element \( i \) with base address \( B \) and element size \( s \):

$$ \mathrm{addr}(i) = B + i \cdot s $$

The moves to insert at index \( i \) into an array of \( n \) values, and to delete at index \( i \):

$$ \mathrm{ins}(i) = n - i, \qquad \mathrm{del}(i) = n - 1 - i $$

For a dynamic array whose capacity is multiplied by \( r > 1 \) at each resize, the values copied over \( n \)
appends satisfy

$$ \mathrm{copies}(n) < \frac{r}{r - 1} \cdot n $$

## Mathematical Derivation

**Average cost of an insert.** If the insert position \( i \) is equally likely to be any of \( 0, 1, \dots, n \),
the average number of moves is

$$ \frac{1}{n+1} \sum_{i=0}^{n} (n - i) = \frac{1}{n+1} \cdot \frac{n(n+1)}{2} = \frac{n}{2} $$

So a random insert moves half the array: \( O(n) \).

**Building an array by inserting at the front.** The \( k \)-th insert (counting from 0) moves the \( k \) values
already there, so \( n \) inserts cost \( 0 + 1 + \dots + (n-1) = n(n-1)/2 \) moves. For \( n = 1000 \) that is
499500, the number the program prints. Inserting at the middle moves \( \lceil k/2 \rceil \) values on the
\( k \)-th insert, about \( n^2/4 \) in total: 250000 for \( n = 1000 \).

**Total copies with geometric growth.** Suppose the last resize before reaching \( n \) values copied \( c \)
values, with \( c < n \). The resize before that copied at most \( c/r \), the one before at most \( c/r^2 \), and
so on. The total is at most

$$ c \left( 1 + \frac{1}{r} + \frac{1}{r^2} + \cdots \right) = c \cdot \frac{r}{r-1} < \frac{r}{r-1} \cdot n $$

For doubling, \( r = 2 \), that is fewer than \( 2n \) copies. For CPython's factor of about 1.125 it is fewer
than \( 9n \), still linear, so each append costs \( O(1) \) on average.

**Fixed-step growth is quadratic.** Growing by a constant \( d \) slots resizes at sizes \( d, 2d, 3d, \dots \),
copying \( d + 2d + \cdots + (n/d)\,d \approx n^2/(2d) \) values: \( O(n) \) per append on average.

## Diagrams

An `array('q')` of five values in memory, with the byte offset of each slot:

```text
offset:   0        8        16       24       32       40
          +--------+--------+--------+--------+--------+
          |   10   |   20   |   30   |   40   |   50   |
          +--------+--------+--------+--------+--------+
index:        0        1        2        3        4
a[3] is at base + 3 * 8 = base + 24
```

A `list` of the same values holds references to separate int objects:

```text
          +----+----+----+----+----+
  list:   | *  | *  | *  | *  | *  |      each slot is an 8-byte reference
          +-|--+-|--+-|--+-|--+-|--+
            v    v    v    v    v
           10   20   30   40   50         int objects elsewhere in memory
```

Inserting `z` at index 1: the tail moves right, starting from the end.

```text
before:  [ a | b | c | d | _ | _ ]      size 4, capacity 6
step 1:  [ a | b | c | d | d | _ ]      d moves to 4
step 2:  [ a | b | c | c | d | _ ]      c moves to 3
step 3:  [ a | b | b | c | d | _ ]      b moves to 2
after:   [ a | z | b | c | d | _ ]      write z at 1: 3 moves
```

Merging `[2, 3, 10]` into `[1, 4, 7, 9, _, _, _]` from the back:

```text
[1, 4, 7, 9, _, _, _]  compare 9 and 10 -> write 10 at 6
[1, 4, 7, 9, _, _,10]  compare 9 and 3  -> write 9 at 5
[1, 4, 7, 9, _, 9,10]  compare 7 and 3  -> write 7 at 4
[1, 4, 7, 9, 7, 9,10]  compare 4 and 3  -> write 4 at 3
[1, 4, 7, 4, 7, 9,10]  compare 1 and 3  -> write 3 at 2
[1, 4, 3, 4, 7, 9,10]  compare 1 and 2  -> write 2 at 1
[1, 2, 3, 4, 7, 9,10]  b is used up: stop, 1 is already in place
```

## Python Implementation

The program reads the bytes of an `array('q')` to show the address formula, counts the moves of inserts and
deletes in a fixed-capacity array, watches a real list resize, compares the memory of a list and an array, shows the
aliasing and slicing traps, and finishes with two in-place techniques: merging from the back and the
prefix and suffix product. Every number is computed by the code.

```python
import sys
import tracemalloc
from array import array

# 1. Contiguous storage: element i lives at base + i * itemsize, so indexing is one multiplication and one addition.
a = array("q", [10, 20, 30, 40, 50])          # 'q' = signed 64-bit integers, stored as raw values
view = memoryview(a)
print("itemsize:", a.itemsize, "bytes | strides:", view.strides, "| a[3] =", a[3])
raw = view.cast("B")                          # the same memory, seen as single bytes
for i in (0, 3):
    start = i * a.itemsize                    # base + i * itemsize, measured from the base
    value = int.from_bytes(raw[start:start + a.itemsize], sys.byteorder, signed=True)
    print(f"bytes {start} to {start + a.itemsize - 1} hold {value} = a[{i}]")
print("total bytes:", len(raw), "= 5 elements x 8")

# 2. A fixed-capacity array with explicit shifting, to count the cost of inserting and deleting.
class FixedArray:
    def __init__(self, capacity):
        self.slots = [None] * capacity
        self.size = 0
        self.moves = 0

    def insert(self, i, x):
        if self.size == len(self.slots):
            raise OverflowError("full")
        for j in range(self.size, i, -1):     # shift the tail one place right, from the end
            self.slots[j] = self.slots[j - 1]
            self.moves += 1
        self.slots[i] = x
        self.size += 1

    def delete(self, i):
        x = self.slots[i]
        for j in range(i, self.size - 1):     # shift the tail one place left
            self.slots[j] = self.slots[j + 1]
            self.moves += 1
        self.size -= 1
        self.slots[self.size] = None
        return x

n = 1000
for where, pos in (("end", lambda k: k), ("middle", lambda k: k // 2), ("front", lambda k: 0)):
    fa = FixedArray(n)
    for k in range(n):
        fa.insert(pos(k), k)
    print(f"{n} inserts at the {where}: {fa.moves} element moves")
fa = FixedArray(8)
for x in "abcdef":
    fa.insert(fa.size, x)
fa.delete(1)
fa.insert(0, "z")
print("after deleting index 1 and inserting z at 0:", fa.slots, "| moves:", fa.moves)

# 3. CPython's list over-allocates: sys.getsizeof only changes when the list is resized.
lst, sizes, resizes = [], [sys.getsizeof([])], 0
for k in range(100_000):
    lst.append(k)
    s = sys.getsizeof(lst)
    if s != sizes[-1]:
        resizes += 1
        sizes.append(s)
print(f"100000 appends: the list was resized fewer than 1000 times: {resizes < 1000}")
print("each resize grows the allocation by at least 10%:",
      all(b >= a * 1.1 for a, b in zip(sizes[5:], sizes[6:])))

# 4. A list stores references to int objects; array('q') stores the raw 8-byte values.
def peak_bytes(make):
    tracemalloc.start()
    obj = make()
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    del obj
    return peak

n = 100_000
list_peak = peak_bytes(lambda: [10**6 + k for k in range(n)])
array_peak = peak_bytes(lambda: array("q", range(10**6, 10**6 + n)))
print(f"{n} ints: array('q') uses under half the memory of a list: {array_peak * 2 < list_peak}")
print(f"bytes per item, array('q'): about 8: {7 <= array_peak / n <= 12}")

# 5. Aliasing: [[0] * 3] * 3 repeats one inner list three times.
bad = [[0] * 3] * 3
bad[0][0] = 1
good = [[0] * 3 for _ in range(3)]
good[0][0] = 1
print("[[0] * 3] * 3 after bad[0][0] = 1:", bad)
print("comprehension after good[0][0] = 1:", good)
print("rows that are the same object:", sum(bad[0] is r for r in bad), "and", sum(good[0] is r for r in good))

# 6. Slicing copies; assigning to a slice changes the list in place.
nums = [1, 2, 3, 4, 5]
part = nums[1:4]
part[0] = 99
print("after changing a slice copy:", nums, "| the copy:", part)
alias = nums
nums[1:4] = [7, 8]
print("slice assignment in place:", nums, "| the alias sees it:", alias)

# 7. Merge two sorted runs inside one array from the back: no extra list, each element written once.
def merge_into(a, m, b):
    i, j, w = m - 1, len(b) - 1, m + len(b) - 1
    writes = 0
    while j >= 0:
        if i >= 0 and a[i] > b[j]:
            a[w] = a[i]
            i -= 1
        else:
            a[w] = b[j]
            j -= 1
        w -= 1
        writes += 1
    return writes

a = [1, 4, 7, 9, 0, 0, 0]
print("merge [1, 4, 7, 9] and [2, 3, 10]:", end=" ")
writes = merge_into(a, 4, [2, 3, 10])
print(a, "| writes:", writes)

# 8. Two passes instead of a nested loop: product of all other elements, without division.
def product_except_self(nums):
    n = len(nums)
    out = [1] * n
    left = 1
    for i in range(n):            # out[i] = product of everything left of i
        out[i] = left
        left *= nums[i]
    right = 1
    for i in range(n - 1, -1, -1):  # times the product of everything right of i
        out[i] *= right
        right *= nums[i]
    return out

print("product of the others for [2, 3, 0, 4]:", product_except_self([2, 3, 0, 4]),
      "| for [1, 2, 3, 4]:", product_except_self([1, 2, 3, 4]))
```

Output of this program:

```text
itemsize: 8 bytes | strides: (8,) | a[3] = 40
bytes 0 to 7 hold 10 = a[0]
bytes 24 to 31 hold 40 = a[3]
total bytes: 40 = 5 elements x 8
1000 inserts at the end: 0 element moves
1000 inserts at the middle: 250000 element moves
1000 inserts at the front: 499500 element moves
after deleting index 1 and inserting z at 0: ['z', 'a', 'c', 'd', 'e', 'f', None, None] | moves: 9
100000 appends: the list was resized fewer than 1000 times: True
each resize grows the allocation by at least 10%: True
100000 ints: array('q') uses under half the memory of a list: True
bytes per item, array('q'): about 8: True
[[0] * 3] * 3 after bad[0][0] = 1: [[1, 0, 0], [1, 0, 0], [1, 0, 0]]
comprehension after good[0][0] = 1: [[1, 0, 0], [0, 0, 0], [0, 0, 0]]
rows that are the same object: 3 and 1
after changing a slice copy: [1, 2, 3, 4, 5] | the copy: [99, 3, 4]
slice assignment in place: [1, 7, 8, 5] | the alias sees it: [1, 7, 8, 5]
merge [1, 4, 7, 9] and [2, 3, 10]: [1, 2, 3, 4, 7, 9, 10] | writes: 6
product of the others for [2, 3, 0, 4]: [0, 0, 24, 0] | for [1, 2, 3, 4]: [24, 12, 8, 6]
```

## Step-by-Step Code Explanation

1. **The address formula.** `array('q', ...)` stores five 8-byte integers in one block. `memoryview(a).strides` is
   `(8,)`: one step of the index moves 8 bytes. Casting the view to bytes and decoding bytes `i * 8` to
   `i * 8 + 7` gives back `a[i]`, which is the address formula at work. The block is exactly 40 bytes: no gaps and
   no per-item headers.
2. **Counting moves.** `FixedArray` keeps a fixed list of slots and a size, and shifts the tail by hand in
   `insert` and `delete`, counting each move. A thousand inserts at the end move nothing; at the middle they move
   250000 values and at the front 499500, matching the sums derived above. The last line deletes index 1 of
   `a b c d e f` (4 moves) and inserts `z` at index 0 (5 moves), for 9 in total.
3. **A real list resizing.** `sys.getsizeof` reports the bytes a list has allocated, which only changes when the
   list is resized. Over 100000 appends it changes fewer than 1000 times, and each change grows the allocation by at
   least 10%. The program prints comparisons, not sizes, because the exact sizes depend on the Python version.
4. **References against raw values.** `tracemalloc` measures the peak memory of building each container. The list
   needs a reference per slot plus a separate int object per value; `array('q')` needs about 8 bytes per value and
   uses less than half the memory.
5. **Aliasing.** `[[0] * 3] * 3` makes a list of three references to *the same* inner list, so changing
   `bad[0][0]` changes every row. The comprehension builds three separate rows. Counting rows that are the same
   object as row 0 gives 3 and 1.
6. **Slices.** `nums[1:4]` is a new list, so changing it leaves `nums` alone. Assigning to a slice,
   `nums[1:4] = [7, 8]`, changes the list itself, and it may change its length; any other name for the list sees
   the change.
7. **Merging from the back.** `merge_into` walks three indices backwards and writes the larger of the two current
   values into slot `w`. It stops as soon as `b` is used up, because what is left of `a` is already in place. Six
   values are written for a merge into seven slots.
8. **Prefix and suffix products.** The first pass stores in `out[i]` the product of everything left of `i`. The
   second pass multiplies in the product of everything right of `i`. No division is used, so a zero in the input
   needs no special case: for `[2, 3, 0, 4]` only the zero's position gets a non-zero answer, 24.

## Practical Examples

1. **Appending against inserting at the front.** Building a list of \( n \) items with `append` is \( O(n) \).
   Building it with `insert(0, x)` is \( O(n^2) \): 499500 moves for 1000 items, as the program counted. If you
   need the items reversed, append and then call `reverse()`, or use a `deque` with `appendleft`.
2. **A grid of zeros.** Write `grid = [[0] * cols for _ in range(rows)]`. The shortcut `[[0] * cols] * rows`
   creates one row shared by every index, which is a common bug in grid and dynamic programming code.
3. **Removing values while iterating.** Deleting from a list inside `for x in lst` skips the next element,
   because the indices shift under the loop. Build a new list with a comprehension, or use the write-pointer
   pattern: copy each kept value to `lst[w]`, advance `w`, and finish with `del lst[w:]`.
4. **Large numeric data.** For a million floats, `array('d')` or a NumPy array stores 8 bytes per value, while a
   list stores a reference plus a float object per value. Use the compact form when memory matters and you do not
   need mixed types.

## Real-World Applications

- **Every dynamic array in practice.** Python's `list`, C++'s `std::vector`, Java's `ArrayList` and Go's slices all
  use contiguous storage with geometric growth.
- **Numeric computing.** NumPy, image buffers and audio samples are flat arrays of fixed-size values, which is why
  they can be processed quickly and handed to C code without conversion.
- **Database pages and file formats.** Fixed-size records in a page are found by offset, the address formula again.
- **Hash tables, heaps and strings.** A hash table is an array of buckets, a binary heap is an array where node
  \( i \) has children at \( 2i + 1 \) and \( 2i + 2 \), and a string is an array of characters.
- **Buffers.** Network and file buffers are arrays reused in place to avoid allocating memory for every message.

## Common Mistakes

1. **Assuming `insert` and `pop(0)` are cheap.** Both shift every later element. A queue built on `list.pop(0)` is
   \( O(n) \) per dequeue; use `collections.deque`.
2. **Sharing rows with `*`.** `[[0] * 3] * 3` repeats one row object three times, so a write to one row appears in
   all of them.
3. **Rebinding instead of changing in place.** Inside a function, `a = sorted(a)` makes the local name point to a
   new list and leaves the caller's list unchanged. `a[:] = ...` or `a.sort()` changes the caller's list.
4. **Forgetting that slices copy.** `nums[1:4]` copies three references, \( O(k) \) time and memory. Slicing inside
   a loop, for example `lst[1:]` in a recursion, turns an \( O(n) \) algorithm into \( O(n^2) \).
5. **Off-by-one at the boundaries.** Valid indices are 0 to \( n - 1 \), and a slice end is exclusive. When filling
   from the back, the last slot is `len(a) - 1`.
6. **Changing a list while looping over it.** Removing items during `for x in lst` skips elements; adding items can
   loop forever.

## Limitations

- **Insertion and deletion in the middle cost \( O(n) \).** If a program edits the middle of a long sequence often,
  consider a linked list, a balanced tree or a gap buffer.
- **Growth needs a bigger contiguous block.** A resize copies everything, so one append can be slow even though the
  average is fast. Real-time code sometimes reserves capacity up front to avoid the pause.
- **Spare capacity wastes memory.** A dynamic array may hold noticeably more slots than values just after a resize.
- **Python lists store references.** Values are separate objects, so a list of numbers is much larger than the
  numbers themselves, and reading them jumps around memory.
- **Searching an unsorted array is \( O(n) \).** Fast lookup by value needs sorting (then binary search) or a hash
  table.

## Comparison with Related Concepts

| Structure | Access by index | Insert or delete at the end | At the front | In the middle | Memory |
|---|---|---|---|---|---|
| Fixed array | \( O(1) \) | \( O(1) \) until full | \( O(n) \) | \( O(n) \) | exactly \( n \) slots |
| Dynamic array (`list`) | \( O(1) \) | \( O(1) \) amortised | \( O(n) \) | \( O(n) \) | up to a constant factor more |
| `collections.deque` | \( O(n) \) in the middle | \( O(1) \) | \( O(1) \) | \( O(n) \) | blocks of slots |
| Linked list | \( O(n) \) | \( O(1) \) with a tail pointer | \( O(1) \) | \( O(1) \) at a known node | one node per value |
| `array.array` | \( O(1) \) | \( O(1) \) amortised | \( O(n) \) | \( O(n) \) | raw values, one type |

Choose a `list` by default. Use `deque` for a queue, `array` or NumPy for large uniform numbers, and a linked
structure only when you edit at known positions much more often than you index.

## Interview Questions

1. **Why is array access \( O(1) \)?** The address of element \( i \) is `base + i * size`, one multiplication and
   one addition, whatever \( i \) is.
2. **Why is `list.append` amortised \( O(1) \) when a resize copies the whole list?** The capacity grows by a
   constant factor, so resizes get rarer as the list grows and the total copying over \( n \) appends is
   \( O(n) \).
3. **Merge a sorted list `b` into the spare tail of a sorted list `a` without extra memory.** Fill from the back:
   write the larger of the two last values into the last free slot, and stop when `b` is used up.
4. **Return the product of all elements except self without division.** One pass from the left stores prefix
   products; one pass from the right multiplies in suffix products. \( O(n) \) time, \( O(1) \) memory besides the
   output.
5. **What does `[[0] * 3] * 3` create?** A list of three references to one inner list, so all rows change together.

## Mini Assignment

1. Add a `grow` method to `FixedArray` that doubles the capacity and counts the copies. Append 10000 values and
   check that the copies stay below \( 2n \). Then grow by a fixed 100 slots instead and compare the counts.
2. Write `remove_all(lst, x)` that removes every `x` in place with a write pointer, in \( O(n) \) time, and check it
   against a comprehension on random lists.
3. Write `rotate_right(a, k)` that rotates a list by \( k \) places in place with three reversals, and count the
   swaps it makes.
4. Use `tracemalloc` to compare the peak memory of `[0.5] * 10**6`, `[0.5 + i for i in range(10**6)]` and
   `array('d', ...)` with the same values, and explain the three results.

## Summary

- An array stores equal-sized values side by side, so element \( i \) is at `base + i * size` and indexing is
  \( O(1) \).
- Inserting or deleting at index \( i \) moves \( n - i \) values; the front is the worst case and the end the best.
- A dynamic array keeps spare capacity and grows by a constant factor, so appends are amortised \( O(1) \); fixed-step
  growth would make them \( O(n) \).
- A Python `list` stores references; `array.array` stores raw values of one type and uses far less memory.
- Watch for shared rows from `*`, slices that copy, and rebinding a parameter instead of changing it.
- In-place techniques: fill from the back when the free space is at the end, and replace nested loops with prefix and
  suffix passes.

## Further Reading

- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 3rd
  edition, Section 17.4 (dynamic tables).
- Python documentation, [array: efficient arrays of numeric values](https://docs.python.org/3/library/array.html).
- Python documentation, [More on lists](https://docs.python.org/3/tutorial/datastructures.html#more-on-lists).
- Python documentation, [collections.deque](https://docs.python.org/3/library/collections.html#collections.deque).
