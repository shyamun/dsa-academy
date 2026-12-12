---
title: Singly Linked Lists
level: beginner
minutes: 45
runtime: 0
prerequisites: linear_structures.arrays_strings.arrays, foundations.complexity.time_complexity
visualizations: linked_list
exercises: dsa.ll.remove_all, dsa.ll.insert_sorted, dsa.ll.linked_list_class
---

## Learning Objectives

By the end of this lesson you will be able to:

- Describe a linked list as nodes that each hold a value and a reference to the next node.
- Traverse a list, and insert or delete a node by changing references.
- Use a dummy node so that changes at the head need no special case.
- Keep a tail pointer and a size so that appending and `len` are O(1).
- Explain why a linked list has no O(1) indexing and why it uses more memory than a Python list.
- Decide when a linked list is the right choice and when a list or `collections.deque` is better.

## Prerequisites

- [Arrays and Dynamic Arrays](topic:linear_structures.arrays_strings.arrays): a list is an array of references.
- [Analysing Running Time](topic:foundations.complexity.time_complexity): reading O(1), O(n) and O(n^2).
- [Recursion Limits and Iteration](topic:foundations.recursion.recursion_limits) helps with one of the common mistakes.

## Introduction

A Python list keeps its items side by side in one block of memory, so it can jump straight to any position. A
**linked list** does the opposite. Each item lives in its own small object, a **node**, and each node holds a
reference to the next one. The list itself only remembers the first node, the **head**. The last node's `next` is
`None`.

```python-norun
class Node:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next
```

Because the nodes are joined only by references, you can add or remove a node anywhere by changing one or two
references, without moving any other item. The price is that you can no longer jump to position \( i \): you have
to follow \( i \) links from the head.

## Why This Concept Exists

Inserting at the front of an array means moving every item one place to make room. The program builds the same
sequence of 4000 values both ways: the array moves 7,998,000 items in total, the linked list sets 8000 references,
and both end in the same order. Linked lists exist for this kind of work, where items are added and removed at
known places much more often than they are looked up by position.

They also matter because so many other structures are built from the same idea of nodes joined by references:
stacks and queues, hash table chains, trees and graphs. Interviewers like linked list questions because they test
whether you can change references carefully without losing part of the structure.

## Detailed Explanation

### Traversal

To visit every value, start at the head and follow `next` until you reach `None`:

```python-norun
cur = head
while cur is not None:
    print(cur.val)
    cur = cur.next
```

This is O(n). Almost every linked list operation starts with a walk like this, so the first question to ask about
any operation is: how far does it have to walk?

### Inserting

- **At the head:** make a new node whose `next` is the old head, and make it the head. Two references, O(1).
- **After a node you already hold:** `node.next = Node(val, node.next)`. Also O(1).
- **At the tail:** you must walk to the last node first, O(n), unless the list keeps a **tail pointer**. With one,
  appending is O(1). The program appends 1000 values both ways: walking takes 498,501 node steps, the tail pointer
  takes none.
- **At position \( i \):** walk to the node before position \( i \), O(i), then link the new node in.

### Deleting

To remove a node you change the `next` of the node **before** it: `prev.next = prev.next.next`. The removed node is
no longer reachable, and Python frees it when nothing else refers to it. The catch is that you need the previous
node, and a singly linked list cannot walk backwards. So deletion code walks with `prev` one step behind, looking at
`prev.next`.

### The dummy node

Removing or inserting at the head is a special case: there is no node before the head. The usual fix is a **dummy**
(or sentinel) node placed in front of the head at the start of the function:

```python-norun
dummy = Node(None, head)
prev = dummy
...                      # every real node now has a node before it
return dummy.next        # the head may have changed
```

The dummy is never part of the answer; it only removes the special case. All three challenges in this lesson are
easiest with one.

### No indexing

`node_at(head, i)` follows \( i \) links. Reading every position by index from the head therefore costs
\( 0 + 1 + \dots + (n-1) = n(n-1)/2 \) steps: 499,500 for 1000 nodes in the program, against 999 for one
traversal. Code that uses `for i in range(n): node_at(head, i)` on a linked list is quietly O(n^2).

### Size

Counting the nodes is a walk, O(n). A linked list class keeps a `size` counter and updates it on every insert and
delete, so `len` is O(1).

### Memory

Each node is a separate Python object with its own header, the value reference and the next reference. A list
stores one reference per item, 8 bytes on a 64-bit Python. The program measures this with `tracemalloc`: even with
`__slots__`, 100,000 nodes use more than four times the memory of a list of the same 100,000 values.

## Intuition

A Python list is a row of numbered lockers: you can walk straight to locker 37. A linked list is a treasure hunt:
each clue tells you where the next clue is hidden. Adding a new clue in the middle is easy, because you only rewrite
the clue before it. But to reach the 37th clue you have to follow the first 36.

## Mathematical Foundation

Cost of the basic operations on a singly linked list with \( n \) nodes, a head pointer, a tail pointer and a size:

| Operation | Cost |
|---|---|
| read or write position \( i \) | \( O(i) \) |
| insert or delete at the head | \( O(1) \) |
| append at the tail | \( O(1) \) |
| delete the tail | \( O(n) \), the node before it must be found |
| insert after a known node | \( O(1) \) |
| search for a value | \( O(n) \) |
| length | \( O(1) \) with a counter |

Total steps to read every position by index:

$$ \sum_{i=0}^{n-1} i = \frac{n(n-1)}{2} $$

Total item moves for \( n \) front insertions into an array that starts empty:

$$ \sum_{k=0}^{n-1} k = \frac{n(n-1)}{2} $$

A linked list makes the same \( n \) front insertions with \( 2n \) reference writes.

## Mathematical Derivation

**Reading by index.** Reaching position \( i \) from the head follows \( i \) links. Doing this for
\( i = 0, 1, \dots, n-1 \) costs \( \sum i = n(n-1)/2 \). For \( n = 1000 \) that is 499,500, the number the
program counts.

**Appending by walking.** Appending the \( k \)-th value (counting from 0) walks over the \( k - 1 \) links between
the head and the last node, for \( k \ge 1 \). Summing for \( k = 1, \dots, n-1 \) gives
\( \sum_{j=0}^{n-2} j = (n-1)(n-2)/2 \). For \( n = 1000 \) that is \( 999 \cdot 998 / 2 = 498501 \), matching the
program.

**Front insertion.** Inserting at the front of an array that holds \( k \) items moves all \( k \). Over \( n \)
insertions the array holds \( 0, 1, \dots, n-1 \) items, so the moves total \( n(n-1)/2 \): 499,500 for 1000,
1,999,000 for 2000 and 7,998,000 for 4000. Doubling \( n \) roughly quadruples the work, the sign of O(n^2). The
linked list sets two references per insertion, \( 2n \), which doubles when \( n \) doubles.

## Diagrams

A list holding 3, 1, 4:

```text
head
 |
 v
+---+---+    +---+---+    +---+---+
| 3 | o-+--->| 1 | o-+--->| 4 | / |
+---+---+    +---+---+    +---+---+
 val next                       next is None
```

Inserting 2 after the node holding 1 (two references change, nothing moves):

```text
before:  1 ---------> 4
after:   1 --> 2 --> 4        new = Node(2, one.next); one.next = new
```

Deleting the node holding 1 with a dummy in front:

```text
dummy --> 3 --> 1 --> 4
          ^prev
prev.next = prev.next.next
dummy --> 3 ---------> 4      the node holding 1 is no longer reachable
```

Head and tail pointers:

```text
head                     tail
 |                        |
 v                        v
[10] --> [20] --> [30] --> [40] --> None
append 50: tail.next = Node(50); tail = tail.next
```

## Python Implementation

The program builds lists from nodes, compares appending with and without a tail pointer, inserts and deletes with a
dummy node, counts the cost of indexing, compares front insertion in an array model and a linked list, and measures
memory with `tracemalloc`. Every count it prints is counted by the code itself.

```python
import tracemalloc


class Node:
    __slots__ = ("val", "next")

    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def from_list(values):
    dummy = Node(None)
    tail = dummy
    for v in values:
        tail.next = Node(v)
        tail = tail.next
    return dummy.next


def to_list(head):
    out = []
    while head is not None:
        out.append(head.val)
        head = head.next
    return out


def show(head):
    return " -> ".join(str(v) for v in to_list(head)) + " -> None"


print("1. Nodes and traversal")
head = from_list([3, 1, 4, 1, 5])
print("  ", show(head))
print("   head.val =", head.val, "| head.next.val =", head.next.val, "| last node's next:", head.next.next.next.next.next)

print()
print("2. Inserting: the head is O(1), the tail needs a walk unless you keep a tail pointer")
visits = 0


def push_back_walk(head, val):
    """Walk to the last node, then link a new one after it."""
    global visits
    node = Node(val)
    if head is None:
        return node
    cur = head
    while cur.next is not None:
        visits += 1
        cur = cur.next
    cur.next = node
    return head


head = None
for v in range(1000):
    head = push_back_walk(head, v)
print("   1000 appends by walking to the end:", visits, "node steps")


class LinkedList:
    def __init__(self):
        self.head = self.tail = None
        self.size = 0

    def push_front(self, val):
        self.head = Node(val, self.head)
        if self.tail is None:
            self.tail = self.head
        self.size += 1

    def push_back(self, val):
        node = Node(val)
        if self.tail is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1


ll = LinkedList()
visits = 0
for v in range(1000):
    ll.push_back(v)                         # links after self.tail, never walks
print("   1000 appends with a tail pointer:", visits, "node steps | size", ll.size, "| last value", ll.tail.val)
ll.push_front(-1)
print("   push_front(-1): first values", to_list(ll.head)[:3])

print()
print("3. Inserting and deleting in the middle")
head = from_list([10, 20, 40])
node20 = head.next
node20.next = Node(30, node20.next)          # insert after a node you already hold: two pointer changes
print("   insert 30 after 20:", show(head))


def delete_value(head, val):
    """Remove the first node holding val. The dummy node makes removing the head the same as any other node."""
    dummy = Node(None, head)
    prev = dummy
    while prev.next is not None:
        if prev.next.val == val:
            prev.next = prev.next.next
            break
        prev = prev.next
    return dummy.next


head = delete_value(head, 10)
print("   delete 10 (the head):", show(head))
head = delete_value(head, 30)
print("   delete 30:", show(head))
head = delete_value(head, 99)
print("   delete 99 (absent):", show(head))

print()
print("4. No indexing: reaching position i walks i nodes")


def node_at(head, i):
    global visits
    cur = head
    for _ in range(i):
        visits += 1
        cur = cur.next
    return cur


n = 1000
head = from_list(range(n))
visits = 0
total = sum(node_at(head, i).val for i in range(n))
print(f"   reading every position by index, n = {n}: {visits} node steps (n(n-1)/2 = {n * (n - 1) // 2})")
steps = 0
cur, total2 = head, 0
while cur.next is not None:                 # one pass: follow each link once
    total2 += cur.val
    steps += 1
    cur = cur.next
total2 += cur.val
print(f"   one traversal instead: {steps} node steps, same sum: {total == total2}")

print()
print("5. Front insertion: an array shifts every item, a linked list changes two pointers")


class ArrayList:
    """A fixed array that keeps its items packed at the front, like a Python list does inside."""

    def __init__(self, capacity):
        self.slots = [None] * capacity
        self.size = 0
        self.moves = 0

    def insert_front(self, val):
        for i in range(self.size, 0, -1):    # move every item one place right to free slot 0
            self.slots[i] = self.slots[i - 1]
            self.moves += 1
        self.slots[0] = val
        self.size += 1


class CountingList:
    """A singly linked list that counts the pointers it sets."""

    def __init__(self):
        self.head = None
        self.pointer_writes = 0

    def insert_front(self, val):
        node = Node(val)
        node.next = self.head                 # 1: the new node points at the old head
        self.head = node                      # 2: the head points at the new node
        self.pointer_writes += 2


for size in (1000, 2000, 4000):
    arr, lst = ArrayList(size), CountingList()
    for v in range(size):
        arr.insert_front(v)
        lst.insert_front(v)
    same = arr.slots[:arr.size] == to_list(lst.head)
    print(f"   {size} front insertions: array moves {arr.moves} items, linked list sets "
          f"{lst.pointer_writes} pointers, same order: {same}")

print()
print("6. Memory: every node is a separate object")
n = 100000
tracemalloc.start()
base = tracemalloc.get_traced_memory()[0]
values = list(range(n))
after_values = tracemalloc.get_traced_memory()[0]
as_list = list(values)
after_list = tracemalloc.get_traced_memory()[0]
as_linked = from_list(values)
after_linked = tracemalloc.get_traced_memory()[0]
tracemalloc.stop()
list_bytes = after_list - after_values
node_bytes = after_linked - after_list
print(f"   {n} references in a list: about {round(list_bytes / n)} bytes each")
print(f"   linked list nodes (with __slots__) use more than 4 times the list's memory: {node_bytes > 4 * list_bytes}")
```

Output of this program:

```text
1. Nodes and traversal
   3 -> 1 -> 4 -> 1 -> 5 -> None
   head.val = 3 | head.next.val = 1 | last node's next: None

2. Inserting: the head is O(1), the tail needs a walk unless you keep a tail pointer
   1000 appends by walking to the end: 498501 node steps
   1000 appends with a tail pointer: 0 node steps | size 1000 | last value 999
   push_front(-1): first values [-1, 0, 1]

3. Inserting and deleting in the middle
   insert 30 after 20: 10 -> 20 -> 30 -> 40 -> None
   delete 10 (the head): 20 -> 30 -> 40 -> None
   delete 30: 20 -> 40 -> None
   delete 99 (absent): 20 -> 40 -> None

4. No indexing: reaching position i walks i nodes
   reading every position by index, n = 1000: 499500 node steps (n(n-1)/2 = 499500)
   one traversal instead: 999 node steps, same sum: True

5. Front insertion: an array shifts every item, a linked list changes two pointers
   1000 front insertions: array moves 499500 items, linked list sets 2000 pointers, same order: True
   2000 front insertions: array moves 1999000 items, linked list sets 4000 pointers, same order: True
   4000 front insertions: array moves 7998000 items, linked list sets 8000 pointers, same order: True

6. Memory: every node is a separate object
   100000 references in a list: about 8 bytes each
   linked list nodes (with __slots__) use more than 4 times the list's memory: True
```

## Step-by-Step Code Explanation

1. **Nodes and traversal.** `Node` uses `__slots__` to save memory. `from_list` builds a list using a dummy node and
   a moving tail, and `to_list` walks it. The last node's `next` is `None`.
2. **Appending.** `push_back_walk` walks to the end each time: 498,501 steps for 1000 appends, which is O(n^2) in
   total. `LinkedList.push_back` links after `self.tail` and never walks. `push_front` makes the new node the head.
3. **Middle operations.** Inserting after a node you hold changes two references. `delete_value` walks with `prev`
   one step behind, starting from a dummy, so deleting the head (10) is the same code as deleting 30. Deleting a
   missing value leaves the list unchanged.
4. **Indexing.** `node_at` walks \( i \) links, so reading every position costs 499,500 steps for 1000 nodes, exactly
   \( n(n-1)/2 \). One traversal follows 999 links and gives the same sum.
5. **Front insertion.** `ArrayList` keeps its items packed at the front of a fixed array, as a Python list does
   inside, so `insert_front` moves every item right. Its moves quadruple each time the size doubles. The linked list
   sets two references per insertion, and both end with the same order.
6. **Memory.** `tracemalloc` measures the bytes allocated for a list of 100,000 references (about 8 each) and for
   100,000 nodes. The nodes use more than four times as much.

## Practical Examples

1. **Undo history with a cap.** Adding at the head and dropping old entries from a known node are both cheap.
2. **Hash table chains.** In separate chaining, each slot holds a short linked list of the keys that collided.
3. **Free lists.** Memory allocators keep unused blocks in a linked list, so taking or returning a block is O(1).
4. **Polynomials and sparse data.** Storing only the non-zero terms as linked nodes in order of exponent.
5. **Streams.** A producer appends at the tail while a consumer removes from the head, the idea behind a queue.

## Real-World Applications

- **Operating systems.** The Linux kernel uses linked lists (its `list_head` structure) for process lists, timers
  and many other queues.
- **Python itself.** `collections.deque` is built from linked blocks of items, which gives O(1) appends and pops at
  both ends.
- **LRU caches.** A hash map plus a doubly linked list moves a used item to the front in O(1), as in the next
  lesson.
- **Functional languages.** Lisp, Haskell and Scala use immutable singly linked lists, where adding at the front
  shares the rest of the list.
- **Blockchains and version control.** Each block or commit refers to its parent, forming a chain of nodes.

## Common Mistakes

1. **Losing the rest of the list.** Writing `node.next = new` before `new.next = node.next` makes the rest of the
   list unreachable. Link the new node to the rest first.
2. **Forgetting the head case.** Deleting or inserting at the head needs care unless you use a dummy node.
3. **Moving on after a deletion.** When removing every match, stay on `prev` after unlinking, or you skip a match
   that follows directly.
4. **Not updating the tail.** Deleting the last node must move the tail pointer back, or the next append links to a
   node that is no longer in the list.
5. **Indexing in a loop.** `node_at(head, i)` inside a loop over `i` turns a linear task into a quadratic one.
6. **Recursion on long lists.** A recursive walk uses one stack frame per node and raises `RecursionError` for
   lists longer than about 1000 nodes in CPython. Use a loop.
7. **Checking `cur.next` when `cur` may be `None`.** Test `cur is not None` first, or the walk raises
   `AttributeError` at the end.

## Limitations

- **No random access.** Reaching position \( i \) is O(i); binary search and many sorting methods lose their speed.
- **Memory.** Each node is an object, several times larger than one list slot.
- **Cache behaviour.** Nodes are scattered in memory, so walking a linked list is slower in practice than walking
  an array of the same length, even though both are O(n).
- **One direction.** A singly linked list cannot step backwards, so deleting the tail or a node you hold (without
  its predecessor) is O(n). A doubly linked list fixes this.
- **In Python, usually not needed.** For a stack use a list, for a queue or deque use `collections.deque`. Write
  your own linked list when you need O(1) insertion and deletion at nodes you keep references to.

## Comparison with Related Concepts

| Operation | Python `list` | Singly linked list | `collections.deque` |
|---|---|---|---|
| index \( i \) | \( O(1) \) | \( O(i) \) | \( O(\min(i, n - i)) \) |
| add or remove at the front | \( O(n) \) | \( O(1) \) | \( O(1) \) |
| add at the end | \( O(1) \) amortised | \( O(1) \) with a tail | \( O(1) \) |
| remove at the end | \( O(1) \) | \( O(n) \) | \( O(1) \) |
| insert after a known item | \( O(n) \) | \( O(1) \) | \( O(n) \) |
| memory per item | one reference | one object | about one reference |

## Interview Questions

1. **What is the time to access the \( k \)-th element of a linked list?** O(k), because you must follow \( k \)
   links from the head.
2. **Why use a dummy node?** It gives the head a predecessor, so inserting or deleting at the head needs no special
   case; return `dummy.next`.
3. **How do you make appending O(1)?** Keep a tail pointer and update it on append, and when the last node is
   deleted.
4. **Remove all nodes with a given value.** Walk from a dummy with `prev`; if `prev.next` matches, unlink it and stay,
   otherwise move on. O(n) time, O(1) space.
5. **When would you choose a linked list over an array?** When you insert and delete at nodes you already hold far
   more often than you index, and you do not need to search by position.

## Mini Assignment

1. Write `length(head)` iteratively, then explain why a recursive version fails on a list of 100,000 nodes.
2. Write `remove_at(head, i)` that deletes position \( i \) and returns the new head, using a dummy node.
3. Add `pop_front` and `pop_back` to the `LinkedList` class from the program, keeping `head`, `tail` and `size`
   correct, and test the case where the list becomes empty.
4. Count the node steps of `contains(head, x)` for a hit at position \( i \) and for a miss, and check the counts
   against your formula.

## Summary

- A linked list is a chain of nodes, each holding a value and a reference to the next; the list keeps the head.
- Inserting or deleting next to a node you hold is O(1); reaching position \( i \) is O(i).
- Delete by changing the `next` of the previous node; a dummy node removes the head special case.
- A tail pointer makes appending O(1), and a size counter makes `len` O(1).
- Linked lists use more memory and lose random access, so in Python prefer `list` or `deque` unless you need cheap
  changes at known nodes.

## Further Reading

- Python documentation, [collections.deque](https://docs.python.org/3/library/collections.html#collections.deque).
- Python documentation, [tracemalloc](https://docs.python.org/3/library/tracemalloc.html).
- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 4th
  edition, MIT Press, Chapter 10 (elementary data structures).
- Robert Sedgewick and Kevin Wayne, *Algorithms*, 4th edition, Addison-Wesley, Section 1.3 (bags, queues and stacks).
