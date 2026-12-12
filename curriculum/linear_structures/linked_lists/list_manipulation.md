---
title: Reversing and Merging Lists
level: intermediate
minutes: 50
runtime: 0
prerequisites: linear_structures.linked_lists.singly_linked, linear_structures.linked_lists.fast_slow_pointers
visualizations: linked_list
exercises: dsa.lm.reverse_between, dsa.lm.merge_k, dsa.lm.reorder
---

## Learning Objectives

By the end of this lesson you will be able to:

- Reverse a singly linked list in place with three pointers, and explain why the recursive version is risky in
  Python.
- Reverse one part of a list, or every group of k nodes, using a dummy node to avoid special cases.
- Merge two sorted lists by relinking their nodes, stably and with at most m + n − 1 comparisons.
- Merge k sorted lists in O(N log k) with a heap or by merging in pairs, and explain why merging one list at a time
  costs O(Nk).
- Combine the middle node, reversal and merging to reorder a list or test whether it is a palindrome in O(1) extra
  space.

## Prerequisites

- [Singly Linked Lists](topic:linear_structures.linked_lists.singly_linked): nodes, `next`, traversal and the dummy
  node.
- [Fast and Slow Pointers](topic:linear_structures.linked_lists.fast_slow_pointers): finding the middle node.
- [heapq and bisect](topic:foundations.python_for_dsa.heapq_bisect) for the k-way merge.

## Introduction

The earlier lessons changed one or two references at a time: insert a node, unlink a node. This lesson changes many
references in one pass. Every task here rewires the existing nodes and creates no new ones:

- **Reverse** a list, or part of it, by turning each `next` arrow round.
- **Merge** sorted lists by choosing, at each step, which node comes next.
- **Reorder** a list by cutting it, reversing one half and weaving the halves together.

These are the classic linked list interview questions, and they all depend on one habit: before you overwrite a
`next` field, save what it pointed to, or the rest of the list is lost.

## Why This Concept Exists

You could solve every task here by copying the values into a Python list, working on that and building new nodes.
That takes O(n) extra memory and breaks every outside reference to the old nodes. Rewiring in place takes O(1)
extra memory and keeps the node objects, which matters when other code holds references to them, as in an LRU
cache or an operating system's lists of processes.

Merging matters for speed too. Merge sort on a linked list, external sorting of files too big for memory, and
databases that combine sorted runs all rely on merging. Choosing how to merge many lists changes the cost a lot:
for 256 lists of 20 values, merging them one after another took 628,394 comparisons in the program, and merging in
pairs took 40,469.

## Detailed Explanation

### Reversing a whole list

Walk the list once with three references: `prev` (the part already reversed), `cur` (the node being turned round)
and `nxt` (the rest of the list, saved before it is lost).

```python-norun
prev, cur = None, head
while cur is not None:
    nxt = cur.next      # 1. save the rest
    cur.next = prev     # 2. turn the arrow round
    prev, cur = cur, nxt  # 3. step forward
return prev             # the old tail is the new head
```

Each node's `next` field is written exactly once, so reversing n nodes writes n fields: 1000 for 1000 nodes in the
program. The old head ends with `next = None`, as the new tail.

The **recursive** version reverses the rest of the list first and then points the node after `head` back at
`head`. It is short, but it uses one stack frame per node. On 2000 nodes it raises `RecursionError` under Python's
default limit of 1000, so prefer the loop in Python.

### Reversing part of a list

To reverse positions `left` to `right` (counting from 1), walk to the node *before* position `left`, reverse
`right − left + 1` nodes with the same loop, then reconnect both ends:

- the node before the section now points at the section's new first node (the old node at `right`);
- the section's new last node (the old node at `left`) points at the node after the section.

When `left` is 1 there is no node before the section. A **dummy node** placed in front of the head removes that
special case: the program reverses positions 1 to 7 of 1..7 with the same code as positions 2 to 5.

### Reversing in groups of k

Repeat the same step on each group of k nodes: check that k more nodes exist, reverse them, reconnect, and move the
"node before" pointer to the end of the group just reversed. A short last group stays as it is. For 1..8 and
k = 3 the result is 3, 2, 1, 6, 5, 4, 7, 8.

### Merging two sorted lists

Keep a `tail` pointer at the end of the merged list, starting at a dummy node. At each step compare the two front
nodes, attach the smaller one to `tail` and advance in that list. When one list runs out, attach the whole rest of
the other in one step.

- **Stability.** Taking from the first list on a tie (`<=`) keeps equal values in their original order. In the
  program the three 3s come out as `3a, 3a, 3b`.
- **Comparisons.** Every comparison places one node, and the last node of the list that runs out last is never
  compared, so at most m + n − 1 comparisons. The program uses 1999 for the odds and evens up to 2000. When the
  lists do not overlap it can be far fewer: merging 1..5 with 10..999 needs 5, because the long list is attached
  in one step.

### Merging k sorted lists

With k lists and N nodes in total, there are three common ways.

1. **One after another.** Merge list 1 with list 2, then the result with list 3, and so on. The merged list grows,
   and every node in it is compared again at each later step. For k lists of length L this costs about
   \( Lk^2/2 \) comparisons: 628,394 for k = 256 and L = 20, against \( 20 \cdot 256^2 / 2 = 655{,}360 \).
2. **In pairs.** Merge lists 1 and 2, 3 and 4, and so on, then merge the results in pairs again. There are
   \( \log_2 k \) rounds and each round compares at most N times, so at most \( N \log_2 k \): 40,469 against
   40,960 for k = 256.
3. **With a heap.** Keep the front node of every list in a min-heap. Pop the smallest, attach it, and push its
   successor. Each of the N nodes costs one push and one pop, each O(log k), so O(N log k) time and O(k) extra
   memory. Store `(value, list number, node)` in the heap: the list number breaks ties, so Python never has to
   compare two nodes, which would raise `TypeError`.

### Reordering and palindromes

Two harder tasks are three earlier steps in a row:

- **Reorder** L0, L1, …, Ln into L0, Ln, L1, Ln−1, …: find the middle with fast and slow pointers, cut the list
  there, reverse the second half, then weave the two halves together, one node from each in turn.
- **Palindrome test:** find the middle, reverse the second half and compare it with the first half. Then reverse it
  again and reconnect it, so the caller's list is unchanged. The program prints each list after the test to show it
  was restored.

Both use O(n) time and O(1) extra space.

## Intuition

Reversing a list is like turning round a queue of people who each have one hand on the shoulder of the person in
front. You walk down the line, and each person in turn takes their hand off and puts it on the person behind
instead. Before you move a hand, you must remember who was in front, or you lose the rest of the line.

Merging is two sorted piles of exam papers turned into one: look at the top paper of each pile, take the lower
mark, and repeat. When one pile is empty, put the whole other pile on top without looking at it.

## Mathematical Foundation

Reversing n nodes writes n `next` fields and uses O(1) extra space. Merging lists of lengths m and n needs

$$ \min(m, n) \le C \le m + n - 1 $$

comparisons when both are non-empty. For k lists of length L each (N = kL nodes), merging one after another costs
at most

$$ \sum_{i=2}^{k} (iL - 1) = L\left(\frac{k(k+1)}{2} - 1\right) - (k - 1) $$

comparisons, which grows like \( Lk^2/2 = Nk/2 \). Merging in pairs costs at most

$$ N \lceil \log_2 k \rceil $$

comparisons, and the heap method is \( O(N \log k) \) time with \( O(k) \) extra space.

## Mathematical Derivation

**Merging two lists.** Each comparison moves one node to the output. The loop stops when one list is empty, and at
that moment at least one node (the rest of the other list) is still unplaced, so there are at most m + n − 1
comparisons. If every value of one list is smaller than every value of the other, the loop stops after the shorter
side is used up, which is min(m, n) comparisons when the smaller values sit in the shorter list (5 for 1..5 and
10..999).

**One after another.** At step i the merged list has (i − 1)L nodes and the new list has L, so that merge costs at
most iL − 1 comparisons. Adding steps 2 to k gives the sum above. For k = 8 and L = 20 the bound is
\( 20 \cdot 35 - 7 = 693 \), and the program measured 671.

**In pairs.** In each round every node takes part in at most one merge, so a round costs at most N comparisons.
The number of lists halves each round (rounding up), so there are \( \lceil \log_2 k \rceil \) rounds. For k = 64
the bound is \( 1280 \cdot 6 = 7680 \) and the program measured 7548.

**Heap.** A heap of at most k items does a push or a pop in \( O(\log k) \) comparisons, and each node is pushed and
popped once (the k front nodes are heapified in O(k)). So the total is \( O(N \log k) \), the same order as merging
in pairs. The program checks that the heap stays within \( 2N\log_2 k + N \) comparisons for each k.

## Diagrams

[[viz:linked_list|Step through insert, delete, reverse and merge, one reference change at a time]]

Reversing 1 → 2 → 3, one step at a time:

```text
start:   prev = None   cur = 1 -> 2 -> 3 -> None
step 1:  None <- 1     cur = 2 -> 3 -> None      (saved nxt = 2 before writing 1.next)
step 2:  None <- 1 <- 2     cur = 3 -> None
step 3:  None <- 1 <- 2 <- 3     cur = None   -> return prev = 3
```

Reversing positions 2..5 of 1..7 with a dummy node D:

```text
D -> 1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 7
     ^before  ^start          ^cur after the loop = 6
reverse 2..5:   2 <- 3 <- 4 <- 5    (prev = 5)
reconnect:      before.next = 5,  start.next = 6
result:  1 -> 5 -> 4 -> 3 -> 2 -> 6 -> 7
```

Merging two sorted lists into a dummy node:

```text
a: 1 -> 3 -> 7          b: 2 -> 3 -> 8
D -> 1 -> 2 -> 3(a) -> 3(b) -> 7 -> 8      (on the tie 3 <= 3, take from a first)
```

Merging 8 lists in pairs takes 3 rounds:

```text
round 1:  [1 2] [3 4] [5 6] [7 8]   ->  4 lists
round 2:  [12 34] [56 78]           ->  2 lists
round 3:  [1234 5678]               ->  1 list
```

Reordering 0..5:

```text
0 -> 1 -> 2 -> 3 -> 4 -> 5
cut after the first middle:  0 -> 1 -> 2      3 -> 4 -> 5
reverse the second half:     0 -> 1 -> 2      5 -> 4 -> 3
weave:                       0 -> 5 -> 1 -> 4 -> 2 -> 3
```

## Python Implementation

The program reverses whole lists, parts and groups; merges two lists while counting comparisons; compares three ways
of merging k lists; and uses middle + reverse + merge to reorder a list and to test for palindromes.

```python
import heapq


class Node:
    __slots__ = ("val", "next")

    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def from_list(values):
    dummy = tail = Node(None)
    for v in values:
        tail.next = Node(v)
        tail = tail.next
    return dummy.next


def to_list(head, limit=10_000_000):
    out = []
    while head is not None and len(out) < limit:
        out.append(head.val)
        head = head.next
    return out


print("1. Reversing a whole list in place")


def reverse(head):
    prev, cur, writes = None, head, 0
    while cur is not None:
        nxt = cur.next                 # remember the rest of the list
        cur.next = prev                # turn this node's arrow round
        writes += 1
        prev, cur = cur, nxt           # step forward
    return prev, writes


head = from_list([1, 2, 3, 4, 5, 6])
first = head
head, writes = reverse(head)
print("   1..6 reversed:", to_list(head), "| next fields written:", writes)
print("   the old head is now the tail:", first.next is None, "| same node objects reused:", head.next.next.next.next.next is first)
for n in (0, 1, 1000):
    h, writes = reverse(from_list(range(n)))
    print(f"   n = {n}: next fields written = {writes}, first values = {to_list(h)[:3]}")


def reverse_recursive(head):
    if head is None or head.next is None:
        return head
    new_head = reverse_recursive(head.next)
    head.next.next = head              # the node after head now points back at head
    head.next = None
    return new_head


print("   recursive version on 1..6:", to_list(reverse_recursive(from_list(range(1, 7)))))
try:
    reverse_recursive(from_list(range(2000)))
    print("   recursive version on 2000 nodes: finished")
except RecursionError:
    print("   recursive version on 2000 nodes: RecursionError (one frame per node, limit 1000)")

print()
print("2. Reversing part of a list: positions left..right, with a dummy node")


def reverse_between(head, left, right):
    dummy = Node(None, head)
    before = dummy
    for _ in range(left - 1):          # stop on the node before position left
        before = before.next
    start = before.next                # becomes the last node of the reversed part
    prev, cur = None, start
    for _ in range(right - left + 1):
        nxt = cur.next
        cur.next = prev
        prev, cur = cur, nxt
    before.next = prev                 # connect the front to the new first node
    start.next = cur                   # connect the new last node to the rest
    return dummy.next


for left, right in ((2, 5), (1, 7), (1, 1), (6, 7)):
    print(f"   1..7, positions {left}..{right}:", to_list(reverse_between(from_list(range(1, 8)), left, right)))

print()
print("3. Reversing in groups of k (a short last group stays as it is)")


def reverse_k_group(head, k):
    dummy = Node(None, head)
    before = dummy
    while True:
        probe = before
        for _ in range(k):             # are there k more nodes?
            probe = probe.next
            if probe is None:
                return dummy.next
        start = before.next
        prev, cur = None, start
        for _ in range(k):
            nxt = cur.next
            cur.next = prev
            prev, cur = cur, nxt
        before.next = prev
        start.next = cur
        before = start


for k in (1, 2, 3, 8, 9):
    print(f"   1..8, k = {k}:", to_list(reverse_k_group(from_list(range(1, 9)), k)))

print()
print("4. Merging two sorted lists by relinking nodes")


class Key:
    """A number that counts how many times it is compared."""
    count = 0

    def __init__(self, v, tag=""):
        self.v, self.tag = v, tag

    def __le__(self, other):
        Key.count += 1
        return self.v <= other.v

    def __lt__(self, other):
        Key.count += 1
        return self.v < other.v

    def __repr__(self):
        return f"{self.v}{self.tag}"


def merge(a, b):
    dummy = tail = Node(None)
    while a is not None and b is not None:
        if a.val <= b.val:             # <= takes from a on a tie, so the merge is stable
            tail.next, a = a, a.next
        else:
            tail.next, b = b, b.next
        tail = tail.next
    tail.next = a if a is not None else b   # one list is empty: attach the rest of the other
    return dummy.next


Key.count = 0
a = from_list([Key(1, "a"), Key(3, "a"), Key(3, "a"), Key(7, "a")])
b = from_list([Key(2, "b"), Key(3, "b"), Key(8, "b"), Key(9, "b"), Key(10, "b")])
print("   merged:", to_list(merge(a, b)), "| comparisons:", Key.count, "(at most 4 + 5 - 1 = 8)")
Key.count = 0
merge(from_list([Key(v) for v in range(1, 6)]), from_list([Key(v) for v in range(10, 1000)]))
print("   [1..5] with [10..999]: comparisons =", Key.count, "(the rest of the long list is attached in one step)")
Key.count = 0
merge(from_list([Key(v) for v in range(1, 2000, 2)]), from_list([Key(v) for v in range(2, 2001, 2)]))
print("   odds and evens up to 2000: comparisons =", Key.count, "(interleaved values: m + n - 1)")

print()
print("5. Merging k sorted lists: one after another, in pairs, or with a heap")


def make_lists(k, length):
    """k sorted lists of the given length from a fixed linear congruential generator, so every run is the same."""
    x, lists = 12345, []
    for _ in range(k):
        vals = []
        for _ in range(length):
            x = (1103515245 * x + 12345) % 2 ** 31
            vals.append(x % 100000)
        lists.append(from_list([Key(v) for v in sorted(vals)]))
    return lists


def merge_one_by_one(lists):
    out = None
    for h in lists:
        out = merge(out, h)
    return out


def merge_in_pairs(lists):
    lists = list(lists)
    while len(lists) > 1:
        lists = [merge(lists[i], lists[i + 1]) if i + 1 < len(lists) else lists[i] for i in range(0, len(lists), 2)]
    return lists[0] if lists else None


def merge_heap(lists):
    heap = [(h.val, i, h) for i, h in enumerate(lists) if h is not None]
    heapq.heapify(heap)
    dummy = tail = Node(None)
    while heap:
        _, i, node = heapq.heappop(heap)
        tail.next = node
        tail = node
        if node.next is not None:
            heapq.heappush(heap, (node.next.val, i, node.next))
    return dummy.next


print("     k   N = 20k   one by one   20*k*k/2   in pairs   N*log2(k)   heap within 2*N*log2(k) + N")
for k in (2, 8, 64, 256):
    n_total = 20 * k
    results = []
    for fn in (merge_one_by_one, merge_in_pairs, merge_heap):
        lists = make_lists(k, 20)
        Key.count = 0
        merged = to_list(fn(lists))
        results.append((Key.count, [x.v for x in merged]))
    same = results[0][1] == results[1][1] == results[2][1] == sorted(results[0][1])
    log2k = k.bit_length() - 1
    print(f"   {k:3} {n_total:9} {results[0][0]:12} {20 * k * k // 2:10} {results[1][0]:10} {n_total * log2k:11}   "
          f"{results[2][0] <= 2 * n_total * log2k + n_total}   (all three sorted and equal: {same})")

print()
print("6. Reordering: L0, Ln, L1, Ln-1, ... with middle + reverse + merge")


def reorder(head):
    if head is None or head.next is None:
        return head
    slow = fast = head
    while fast.next is not None and fast.next.next is not None:
        slow, fast = slow.next, fast.next.next
    second, slow.next = slow.next, None          # cut after the first middle
    second, _ = reverse(second)
    first = head
    while second is not None:                    # weave: one from each half in turn
        nxt1, nxt2 = first.next, second.next
        first.next, second.next = second, nxt1
        first, second = nxt1, nxt2
    return head


for n in (1, 2, 5, 6):
    print(f"   0..{n - 1}:", to_list(reorder(from_list(range(n)))))

print()
print("7. Is a list a palindrome? Reverse the second half, compare, then restore it")


def is_palindrome(head):
    if head is None or head.next is None:
        return True
    slow = fast = head
    while fast.next is not None and fast.next.next is not None:
        slow, fast = slow.next, fast.next.next
    second, _ = reverse(slow.next)
    p, q, ok = head, second, True
    while q is not None:
        if p.val != q.val:
            ok = False
            break
        p, q = p.next, q.next
    slow.next, _ = reverse(second)                # put the list back as it was
    return ok


for values in ([1, 2, 3, 2, 1], [1, 2, 2, 1], [1, 2, 3, 1], [7], []):
    h = from_list(values)
    print(f"   {values}: palindrome = {is_palindrome(h)}, list afterwards = {to_list(h)}")
```

Output of this program:

```text
1. Reversing a whole list in place
   1..6 reversed: [6, 5, 4, 3, 2, 1] | next fields written: 6
   the old head is now the tail: True | same node objects reused: True
   n = 0: next fields written = 0, first values = []
   n = 1: next fields written = 1, first values = [0]
   n = 1000: next fields written = 1000, first values = [999, 998, 997]
   recursive version on 1..6: [6, 5, 4, 3, 2, 1]
   recursive version on 2000 nodes: RecursionError (one frame per node, limit 1000)

2. Reversing part of a list: positions left..right, with a dummy node
   1..7, positions 2..5: [1, 5, 4, 3, 2, 6, 7]
   1..7, positions 1..7: [7, 6, 5, 4, 3, 2, 1]
   1..7, positions 1..1: [1, 2, 3, 4, 5, 6, 7]
   1..7, positions 6..7: [1, 2, 3, 4, 5, 7, 6]

3. Reversing in groups of k (a short last group stays as it is)
   1..8, k = 1: [1, 2, 3, 4, 5, 6, 7, 8]
   1..8, k = 2: [2, 1, 4, 3, 6, 5, 8, 7]
   1..8, k = 3: [3, 2, 1, 6, 5, 4, 7, 8]
   1..8, k = 8: [8, 7, 6, 5, 4, 3, 2, 1]
   1..8, k = 9: [1, 2, 3, 4, 5, 6, 7, 8]

4. Merging two sorted lists by relinking nodes
   merged: [1a, 2b, 3a, 3a, 3b, 7a, 8b, 9b, 10b] | comparisons: 6 (at most 4 + 5 - 1 = 8)
   [1..5] with [10..999]: comparisons = 5 (the rest of the long list is attached in one step)
   odds and evens up to 2000: comparisons = 1999 (interleaved values: m + n - 1)

5. Merging k sorted lists: one after another, in pairs, or with a heap
     k   N = 20k   one by one   20*k*k/2   in pairs   N*log2(k)   heap within 2*N*log2(k) + N
     2        40           39         40         39          40   True   (all three sorted and equal: True)
     8       160          671        640        468         480   True   (all three sorted and equal: True)
    64      1280        39494      40960       7548        7680   True   (all three sorted and equal: True)
   256      5120       628394     655360      40469       40960   True   (all three sorted and equal: True)

6. Reordering: L0, Ln, L1, Ln-1, ... with middle + reverse + merge
   0..0: [0]
   0..1: [0, 1]
   0..4: [0, 4, 1, 3, 2]
   0..5: [0, 5, 1, 4, 2, 3]

7. Is a list a palindrome? Reverse the second half, compare, then restore it
   [1, 2, 3, 2, 1]: palindrome = True, list afterwards = [1, 2, 3, 2, 1]
   [1, 2, 2, 1]: palindrome = True, list afterwards = [1, 2, 2, 1]
   [1, 2, 3, 1]: palindrome = False, list afterwards = [1, 2, 3, 1]
   [7]: palindrome = True, list afterwards = [7]
   []: palindrome = True, list afterwards = []
```

## Step-by-Step Code Explanation

1. **Whole reversal.** `reverse` writes one `next` field per node: 6 for 1..6 and 1000 for 1000 nodes. The checks
   show that the old head is now the tail and that the same node objects were reused. The recursive version works
   on six nodes but raises `RecursionError` on 2000.
2. **Part of a list.** `reverse_between` walks a dummy node to the node before position `left`, reverses the
   section with the same loop and reconnects both ends. Positions 1..7 and 1..1 need no special code.
3. **Groups of k.** `reverse_k_group` first checks that k nodes remain, so the short last group is left alone: k = 3
   leaves 7, 8 and k = 9 leaves the list unchanged.
4. **Two-list merge.** `Key` counts comparisons. Six comparisons merge lists of 4 and 5 values, ties keep the first
   list's 3s first, non-overlapping lists need only 5, and fully interleaved ones need m + n − 1 = 1999.
5. **k lists.** For each k, the same lists are merged three ways. One after another grows with \( k^2 \) (628,394
   for k = 256), in pairs stays under \( N \log_2 k \), and the heap stays within its bound. All three produce the
   same sorted values.
6. **Reorder.** For 0..5 the result is 0, 5, 1, 4, 2, 3; for odd lengths the middle value ends last.
7. **Palindrome.** The test reverses the second half, compares, and reverses it back; every list prints unchanged
   afterwards.

## Practical Examples

1. **Merge sort on a linked list.** Split at the middle, sort both halves, merge them: O(n log n) time and no
   O(n) array, unlike merge sort on a Python list.
2. **Combining sorted log files** by time stamp, each file read as a sorted stream, with a heap of k front lines.
3. **Undo and redo stacks** built as linked lists can be reversed in place when an operation flips their order.
4. **Adding two large numbers** stored as digit lists: reverse both, add from the least significant digit, reverse
   the result.
5. **Rotating a list** by k places: connect the tail to the head, walk to the new tail, and cut.

## Real-World Applications

- **External sorting.** Databases and tools like GNU `sort` sort chunks that fit in memory, write them as sorted
  runs, then merge the runs with a heap.
- **Python's own `heapq.merge`** lazily merges any number of sorted iterables with a heap, the same idea as the
  k-way merge here.
- **Log-structured storage.** Key-value stores built on log-structured merge trees merge sorted files in the
  background.
- **Operating systems** keep processes, free memory blocks and timers in linked lists and splice them without
  copying.
- **Version control and search engines** merge sorted lists of line numbers or document ids.

## Common Mistakes

1. **Overwriting `next` before saving it.** `cur.next = prev` first loses the rest of the list. Save `nxt` first.
2. **Returning `head` after reversing.** The new head is `prev`; the old head is now the tail.
3. **Forgetting to reconnect a reversed section.** Both ends need a write: `before.next` and `start.next`.
   Missing the second leaves the tail cut off or, worse, a cycle.
4. **Special-casing the head.** Without a dummy node, reversing from position 1 or merging needs extra branches
   that are easy to get wrong.
5. **Using `<` in a merge.** It still sorts, but equal values from the second list come first, so the merge is no
   longer stable.
6. **Putting nodes in the heap without a tie-breaker.** Two equal values make Python compare the nodes, which
   raises `TypeError`. Add the list number to each tuple.
7. **Not cutting the list before reordering.** If the first half still points into the second, the weave creates a
   cycle.
8. **Recursion on long lists.** A recursive reverse or merge uses one frame per node and fails beyond about 1000
   nodes in Python.

## Limitations

- **Rewiring destroys the old order.** Anyone else holding the head now sees a different list. Copy first if the
  original must stay, or restore it afterwards as the palindrome test does.
- **No random access.** Reversing positions `left..right` still walks from the head to `left`, O(right) time.
- **Constant factors.** Each step follows a reference to an object elsewhere in memory, which is slower than
  working on a Python list. For plain values, `sorted(a + b)` or `heapq.merge` is often faster in practice.
- **The heap needs O(k) memory** and comparisons of tuples; merging in pairs needs no extra structure but visits
  every node \( \log_2 k \) times.

## Comparison with Related Concepts

| Task | In place on a linked list | With a Python list |
|---|---|---|
| reverse | O(n) time, O(1) space, n writes | `lst.reverse()` O(n), or `lst[::-1]` with an O(n) copy |
| reverse a section | O(right) to reach it, then O(right − left) | `lst[l:r] = lst[l:r][::-1]` with an O(r − l) copy |
| merge two sorted | O(m + n), O(1) space, stable with `<=` | `sorted(a + b)` O((m + n) log(m + n)), or `heapq.merge` |
| merge k sorted | heap or pairs: O(N log k) | `heapq.merge(*lists)` O(N log k) |
| palindrome | O(n) time, O(1) space, restore afterwards | `vals == vals[::-1]` with O(n) space |

## Interview Questions

1. **Reverse a linked list, iteratively and recursively.** Three pointers in a loop; the recursive version uses
   O(n) stack.
2. **Reverse the nodes between positions left and right in one pass.** Dummy node, walk to the node before
   `left`, reverse the section, reconnect both ends.
3. **Merge two sorted lists.** Dummy node and a tail pointer; attach the remainder at the end.
4. **Merge k sorted lists and give the complexity.** Heap of front nodes with a tie-breaker, or merge in pairs:
   O(N log k). Explain why one-at-a-time is O(Nk).
5. **Reorder a list as L0, Ln, L1, Ln−1, … in place.** Middle, cut, reverse the second half, weave.
6. **Check whether a list is a palindrome in O(1) extra space.** Reverse the second half, compare, restore.

## Mini Assignment

1. Write `rotate_right(head, k)` that moves the last k nodes to the front, for any k (including k larger than the
   length), in O(n) time and O(1) space.
2. Write `merge_sort(head)` for a linked list using the middle node and `merge`. Count its comparisons for n = 1024
   random values and compare with \( n \log_2 n \).
3. Write `swap_pairs(head)` that swaps every two adjacent nodes by relinking, not by swapping values.
4. Write `add_lists(a, b)` for two numbers stored most significant digit first, without converting to `int`.

## Summary

- Reversal: save `next`, turn the arrow, step forward. n writes, O(1) space; return `prev`.
- A dummy node in front of the head makes reversing a section or merging free of special cases.
- Merging two sorted lists takes at most m + n − 1 comparisons and is stable with `<=`.
- Merging k lists one after another costs O(Nk); in pairs or with a heap it costs O(N log k).
- Middle + reverse + merge reorders a list or tests a palindrome in O(1) extra space.

## Further Reading

- Python documentation, [`heapq` — Heap queue algorithm](https://docs.python.org/3/library/heapq.html), including
  `heapq.merge`.
- Donald E. Knuth, *The Art of Computer Programming*, Volume 3: Sorting and Searching, 2nd edition,
  Addison-Wesley, Section 5.4.1 (multiway merging and replacement selection).
- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 3rd
  edition, MIT Press, Section 10.2 (linked lists) and Exercise 6.5-9 (merging k sorted lists).
- Robert Sedgewick and Kevin Wayne, *Algorithms*, 4th edition, Addison-Wesley, Section 1.3 (linked lists).
