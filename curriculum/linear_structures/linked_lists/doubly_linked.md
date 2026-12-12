---
title: Doubly and Circular Linked Lists
level: intermediate
minutes: 45
runtime: 0
prerequisites: linear_structures.linked_lists.singly_linked, linear_structures.hashing.hash_tables
visualizations:
exercises: dsa.dll.browser_history, dsa.dll.lru_cache, dsa.dll.josephus
---

## Learning Objectives

By the end of this lesson you will be able to:

- Describe a doubly linked list, where each node points to the node before it and the node after it.
- Remove a node you already hold in O(1), and explain why a singly linked list cannot.
- Use a sentinel node so that an empty list and the ends of the list need no special cases.
- Build an LRU cache from a dict and a doubly linked list.
- Use a circular linked list, and solve the Josephus problem with one.
- Weigh the extra memory of the second reference against what it buys.

## Prerequisites

- [Singly Linked Lists](topic:linear_structures.linked_lists.singly_linked): nodes, traversal, the dummy node.
- [How Hash Tables Work](topic:linear_structures.hashing.hash_tables): a dict finds a key in O(1) on average.

## Introduction

In a singly linked list every node knows only the node after it. A **doubly linked list** adds a second reference,
`prev`, to the node before it:

```python-norun
class DNode:
    def __init__(self, val=None):
        self.val = val
        self.prev = None
        self.next = None
```

With both links, you can walk the list in either direction, and you can remove any node you hold without searching
for its predecessor: the node itself tells you who its neighbours are.

A **circular** linked list joins the ends: the last node's `next` points back to the first. Circular lists model
things that go round, such as players taking turns, and they combine naturally with a **sentinel** node that marks
where the list starts and ends.

## Why This Concept Exists

Removing a node from a singly linked list means changing the `next` of the node before it, and the only way to find
that node is to walk from the head. The program removes all 1000 nodes of a list in a scrambled order. The singly
linked list walks 212,361 steps to find predecessors; the doubly linked list walks none, because each node holds a
reference to its predecessor.

O(1) removal of a known node is what makes several important structures work. The best known is the **LRU cache**
(least recently used), which keeps the most recently used items and throws away the oldest. A dict finds an item's
node in O(1), and the doubly linked list moves that node to the "most recent" end in O(1). Python's own
`collections.OrderedDict` is built the same way.

## Detailed Explanation

### Inserting

Inserting a new node after a node `node` sets four references:

```python-norun
new.prev, new.next = node, node.next   # the new node points at both neighbours
node.next.prev = new                   # the old next node points back at it
node.next = new                        # the node before points forward at it
```

The order matters for the last two lines: `node.next.prev` must be set while `node.next` still refers to the old
next node.

### Removing a node you hold

```python-norun
node.prev.next = node.next
node.next.prev = node.prev
```

The neighbours now point at each other, and nothing in the list refers to `node`. Setting `node.prev` and
`node.next` to `None` afterwards is good practice, so a removed node cannot be used by mistake.

### Sentinels

Without help, each of these operations has special cases: inserting into an empty list, removing the first node
(there is no `prev`), removing the last node (there is no `next`). A **sentinel** is a node with no value that is
always present. The program uses one sentinel whose `next` is the first real node and whose `prev` is the last, so
the list is really circular. An empty list is the sentinel pointing at itself. Every real node now has real
neighbours, so the four-line insert and two-line remove work everywhere, including at the ends.

Two sentinels, one at each end, are another common choice; the LRU challenge's solution uses that. Either way,
traversal stops when it reaches a sentinel instead of `None`.

### Walking both ways

Forward traversal follows `next` from `sentinel.next`; backward traversal follows `prev` from `sentinel.prev`. Both
stop when they get back to the sentinel. With a sentinel, the last node is `sentinel.prev`, so `pop_back` is O(1),
which a singly linked list cannot offer.

### The LRU cache

The cache keeps a dict from each key to its node and a doubly linked list of nodes in order of use, least recent at
the front.

- `get(key)`: look up the node in the dict, unlink it, and link it at the back. O(1).
- `put(key, value)`: if the key exists, update and move it to the back. Otherwise, if the cache is full, remove the
  node at the front and delete its key from the dict (so the node must store its key), then add the new node at the
  back. O(1).

The program runs 11 operations on a cache of capacity 3 and checks every result and every eviction against an
`OrderedDict` version.

### Circular lists and the Josephus problem

People numbered 1 to \( n \) stand in a circle and every \( k \)-th person leaves until no one is left. A circular
linked list is the natural model: walk \( k - 1 \) links, unlink the next person in O(1), and carry on from there.
Each round follows \( k - 1 \) links, so the whole run follows exactly \( n(k-1) \), and the program checks this
count for four cases. It also checks the last person standing against the known recurrence for the survivor.

### Memory

A doubly linked node stores one more reference than a singly linked one. The program measures 100,000 of each with
`tracemalloc`, and the doubly linked nodes use more memory. That is the price of O(1) removal and backward
traversal.

## Intuition

A singly linked list is a one-way street: to get to the house before yours, you have to drive round from the start.
A doubly linked list is a two-way street, so every house can reach both neighbours directly. If a house is knocked
down, the neighbours on each side just shake hands. A sentinel is a roundabout at the end of the street: you never
fall off the end, you just come back round to it.

## Mathematical Foundation

Costs for a doubly linked list with a sentinel and a size counter:

| Operation | Singly linked (head, tail) | Doubly linked with sentinel |
|---|---|---|
| insert at either end | \( O(1) \) | \( O(1) \) |
| remove the first node | \( O(1) \) | \( O(1) \) |
| remove the last node | \( O(n) \) | \( O(1) \) |
| remove a node you hold | \( O(n) \) | \( O(1) \) |
| insert before a node you hold | \( O(n) \) | \( O(1) \) |
| read position \( i \) | \( O(i) \) | \( O(\min(i, n - i)) \) |

Links followed in the Josephus simulation:

$$ L(n, k) = n\,(k - 1) $$

Josephus survivor, numbering people from 0:

$$ J(1) = 0, \qquad J(m) = \left(J(m - 1) + k\right) \bmod m $$

## Mathematical Derivation

**Josephus links.** Each of the \( n \) rounds walks \( k - 1 \) links to reach the person before the one who
leaves, then unlinks in O(1). So the total is \( n(k-1) \): 14 for \( n = 7, k = 3 \) and 6000 for
\( n = 1000, k = 7 \), as the program counts.

**Josephus recurrence.** After the first person leaves (position \( k - 1 \), counting from 0), \( m - 1 \) people
remain and counting starts at position \( k \bmod m \). That is the same problem on \( m - 1 \) people with every
position shifted by \( k \). If the survivor of the smaller problem is at position \( J(m-1) \) in its own
numbering, it is at \( (J(m-1) + k) \bmod m \) in the original numbering. With one person, the survivor is position
0. For \( n = 41, k = 3 \) this gives person 31, which matches the simulation.

**Removal by search.** In a singly linked list, removing the node at position \( p \) walks \( p - 1 \) links to
find its predecessor. Removing every node in some order costs the sum of the current positions at the time of each
removal. The program's scrambled order adds up to 212,361 steps; a doubly linked list pays nothing for this, because
the predecessor is stored.

## Diagrams

A doubly linked list with one sentinel S holding 10, 20, 30:

```text
      +-------------------------------------------+
      v                                           |
    [ S ] <--> [ 10 ] <--> [ 20 ] <--> [ 30 ] <---+
      ^                                   |
      +-----------------------------------+
   S.next is the first node, S.prev is the last
```

Removing the node holding 20:

```text
before:  [10] <--> [20] <--> [30]
after:   [10] <------------> [30]      10.next = 30, 30.prev = 10
```

The LRU cache after `put a, put b, put c, get a` with capacity 3:

```text
dict:  a -> node a, b -> node b, c -> node c
list:  front (least recent)  [b] <--> [c] <--> [a]  back (most recent)
put d: evict the front (b), then add d at the back -> [c] <--> [a] <--> [d]
```

A circular list of 7 people, every 3rd leaves:

```text
1 -> 2 -> 3 -> 4 -> 5 -> 6 -> 7 -> back to 1
leaving order: 3, 6, 2, 7, 5, 1, 4
```

## Python Implementation

The program builds a doubly linked list with one sentinel, compares removing known nodes from singly and doubly
linked lists, builds an LRU cache and checks it against `OrderedDict`, simulates the Josephus problem on a circular
list, and compares node memory with `tracemalloc`.

```python
import tracemalloc
from collections import OrderedDict


class DNode:
    __slots__ = ("val", "prev", "next")

    def __init__(self, val=None):
        self.val = val
        self.prev = self.next = None


class DoublyLinkedList:
    """A doubly linked list with one sentinel node. The sentinel's next is the first node and its prev is the last,
    so an empty list is the sentinel pointing at itself and no operation needs a special case."""

    def __init__(self, values=()):
        self.sentinel = DNode()
        self.sentinel.prev = self.sentinel.next = self.sentinel
        self.size = 0
        for v in values:
            self.push_back(v)

    def _insert_after(self, node, val):
        new = DNode(val)
        new.prev, new.next = node, node.next      # 1, 2: the new node points at both neighbours
        node.next.prev = new                      # 3: the old next points back at it
        node.next = new                           # 4: the node before points at it
        self.size += 1
        return new

    def push_front(self, val):
        return self._insert_after(self.sentinel, val)

    def push_back(self, val):
        return self._insert_after(self.sentinel.prev, val)

    def insert_before(self, node, val):
        return self._insert_after(node.prev, val)

    def remove(self, node):
        """Unlink a node you hold, in O(1): its neighbours point at each other."""
        node.prev.next = node.next
        node.next.prev = node.prev
        node.prev = node.next = None              # so a removed node cannot be used by mistake
        self.size -= 1
        return node.val

    def pop_back(self):
        return self.remove(self.sentinel.prev)

    def forward(self):
        out, cur = [], self.sentinel.next
        while cur is not self.sentinel:
            out.append(cur.val)
            cur = cur.next
        return out

    def backward(self):
        out, cur = [], self.sentinel.prev
        while cur is not self.sentinel:
            out.append(cur.val)
            cur = cur.prev
        return out


print("1. Links in both directions, one sentinel")
dll = DoublyLinkedList([10, 20, 30])
print("   forward :", dll.forward())
print("   backward:", dll.backward())
node20 = dll.sentinel.next.next
dll.insert_before(node20, 15)
dll.push_front(5)
print("   insert 15 before 20, push 5 at the front:", dll.forward(), "| size", dll.size)
print("   pop_back:", dll.pop_back(), "->", dll.forward())
empty = DoublyLinkedList()
print("   empty list: sentinel points at itself:", empty.sentinel.next is empty.sentinel, "| forward:", empty.forward())

print()
print("2. Removing a node you already hold")


class SNode:
    __slots__ = ("val", "next")

    def __init__(self, val, next=None):
        self.val = val
        self.next = next


def singly_remove(head, node):
    """A singly linked list has to find the node before `node` by walking from the head."""
    steps = 0
    if head is node:
        return head.next, steps
    prev = head
    while prev.next is not node:
        prev = prev.next
        steps += 1
    prev.next = node.next
    return head, steps


n = 1000
order = [(7 * i) % n for i in range(n)]          # remove the nodes in a scrambled but fixed order (7 and 1000 coprime)
snodes = [SNode(i) for i in range(n)]
for a, b in zip(snodes, snodes[1:]):
    a.next = b
head, singly_steps = snodes[0], 0
for i in order:
    head, steps = singly_remove(head, snodes[i])
    singly_steps += steps
dll = DoublyLinkedList()
dnodes = [dll.push_back(i) for i in range(n)]
for i in order:
    dll.remove(dnodes[i])                          # no walk at all
print(f"   removing all {n} nodes in a scrambled order: singly walks {singly_steps} steps, doubly walks 0")
print("   both lists empty afterwards:", head is None, dll.size == 0, dll.forward() == [])

print()
print("3. An LRU cache: a dict finds the node, the list keeps the order of use")


class LRUCache:
    def __init__(self, capacity):
        self.capacity = capacity
        self.order = DoublyLinkedList()           # most recently used at the back
        self.where = {}                           # key -> node holding (key, value)
        self.evicted = []

    def get(self, key):
        if key not in self.where:
            return -1
        node = self.where[key]
        k, v = node.val
        self.order.remove(node)
        self.where[key] = self.order.push_back((k, v))
        return v

    def put(self, key, value):
        if key in self.where:
            self.order.remove(self.where[key])
        elif len(self.where) == self.capacity:
            oldest = self.order.sentinel.next     # least recently used is at the front
            old_key, _ = self.order.remove(oldest)
            del self.where[old_key]
            self.evicted.append(old_key)
        self.where[key] = self.order.push_back((key, value))


class LRUOrdered:
    """The same cache with OrderedDict, which is itself a dict plus a doubly linked list."""

    def __init__(self, capacity):
        self.capacity, self.data, self.evicted = capacity, OrderedDict(), []

    def get(self, key):
        if key not in self.data:
            return -1
        self.data.move_to_end(key)
        return self.data[key]

    def put(self, key, value):
        if key in self.data:
            self.data.move_to_end(key)
        elif len(self.data) == self.capacity:
            self.evicted.append(self.data.popitem(last=False)[0])
        self.data[key] = value


ops = [("put", "a", 1), ("put", "b", 2), ("put", "c", 3), ("get", "a"), ("put", "d", 4), ("get", "b"),
       ("put", "c", 30), ("put", "e", 5), ("get", "a"), ("get", "c"), ("get", "d")]
mine, ref = LRUCache(3), LRUOrdered(3)
results_mine, results_ref = [], []
for op in ops:
    if op[0] == "put":
        mine.put(op[1], op[2])
        ref.put(op[1], op[2])
    else:
        results_mine.append(mine.get(op[1]))
        results_ref.append(ref.get(op[1]))
print("   gets returned:", results_mine)
print("   evicted, oldest first:", mine.evicted)
print("   order of use now:", [k for k, _ in mine.order.forward()])
print("   same as OrderedDict:", results_mine == results_ref and mine.evicted == ref.evicted)

print()
print("4. A circular list: the Josephus problem")


def josephus_order(n, k):
    """People 1..n stand in a circle; every k-th one leaves. Returns the order they leave and the links followed."""
    nodes = [SNode(i) for i in range(1, n + 1)]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    nodes[-1].next = nodes[0]                     # close the circle
    prev, out, links = nodes[-1], [], 0
    while len(out) < n:
        for _ in range(k - 1):
            prev = prev.next
            links += 1
        gone = prev.next
        out.append(gone.val)
        prev.next = gone.next
    return out, links


def josephus_survivor(n, k):
    """The recurrence J(1) = 0, J(m) = (J(m - 1) + k) mod m, numbered from 0."""
    j = 0
    for m in range(2, n + 1):
        j = (j + k) % m
    return j + 1


out, links = josephus_order(7, 3)
print("   n = 7, k = 3, leaving order:", out, "| links followed:", links)
for n, k in ((7, 3), (10, 2), (41, 3), (1000, 7)):
    order, links = josephus_order(n, k)
    print(f"   n = {n}, k = {k}: survivor {order[-1]}, recurrence says {josephus_survivor(n, k)}, "
          f"links followed {links} = n(k - 1) = {n * (k - 1)}")

print()
print("5. Memory: a doubly linked node holds one more reference")
n = 100000
tracemalloc.start()
start = tracemalloc.get_traced_memory()[0]
s_nodes = [SNode(i) for i in range(n)]
mid = tracemalloc.get_traced_memory()[0]
d_nodes = [DNode(i) for i in range(n)]
end = tracemalloc.get_traced_memory()[0]
tracemalloc.stop()
print(f"   {n} doubly linked nodes use more memory than {n} singly linked nodes: {end - mid > mid - start}")
```

Output of this program:

```text
1. Links in both directions, one sentinel
   forward : [10, 20, 30]
   backward: [30, 20, 10]
   insert 15 before 20, push 5 at the front: [5, 10, 15, 20, 30] | size 5
   pop_back: 30 -> [5, 10, 15, 20]
   empty list: sentinel points at itself: True | forward: []

2. Removing a node you already hold
   removing all 1000 nodes in a scrambled order: singly walks 212361 steps, doubly walks 0
   both lists empty afterwards: True True True

3. An LRU cache: a dict finds the node, the list keeps the order of use
   gets returned: [1, -1, -1, 30, 4]
   evicted, oldest first: ['b', 'a']
   order of use now: ['e', 'c', 'd']
   same as OrderedDict: True

4. A circular list: the Josephus problem
   n = 7, k = 3, leaving order: [3, 6, 2, 7, 5, 1, 4] | links followed: 14
   n = 7, k = 3: survivor 4, recurrence says 4, links followed 14 = n(k - 1) = 14
   n = 10, k = 2: survivor 5, recurrence says 5, links followed 10 = n(k - 1) = 10
   n = 41, k = 3: survivor 31, recurrence says 31, links followed 82 = n(k - 1) = 82
   n = 1000, k = 7: survivor 404, recurrence says 404, links followed 6000 = n(k - 1) = 6000

5. Memory: a doubly linked node holds one more reference
   100000 doubly linked nodes use more memory than 100000 singly linked nodes: True
```

## Step-by-Step Code Explanation

1. **The list.** `DoublyLinkedList` keeps one sentinel. `_insert_after` sets four references, and `push_front`,
   `push_back` and `insert_before` all call it, so there is one insertion routine and no special cases. `remove`
   makes the neighbours point at each other. Forward and backward walks give the same values in opposite orders,
   and an empty list is the sentinel pointing at itself.
2. **Removing known nodes.** The 1000 nodes are removed in the order \( 7i \bmod 1000 \), which visits every
   position once because 7 and 1000 share no factor. `singly_remove` must walk to the predecessor each time, 212,361
   steps in total. The doubly linked list removes each node directly. Both end empty.
3. **LRU cache.** The dict maps keys to nodes; the list keeps the order of use. `get` moves the node to the back.
   `put` evicts from the front when full, using the key stored in the node to delete it from the dict. The results
   `[1, -1, -1, 30, 4]` and the evictions `b` then `a` match the `OrderedDict` version.
4. **Josephus.** The circle is a singly linked list whose last node points to the first. Each round walks
   \( k - 1 \) links and unlinks one person. The survivors match the recurrence and the link counts equal
   \( n(k-1) \).
5. **Memory.** `tracemalloc` shows that 100,000 doubly linked nodes take more memory than 100,000 singly linked
   ones.

## Practical Examples

1. **Browser history.** Back and forward move along `prev` and `next`; visiting a new page cuts off the forward
   pages. This is the first challenge.
2. **Text editors.** A list of lines, or of text chunks, where inserting or deleting at the cursor is O(1).
3. **Music playlists.** Next and previous track, and a circular list for repeat-all.
4. **Turn order in games.** A circular list of players, where a player who leaves is unlinked in O(1).
5. **Undo and redo.** A doubly linked list of states, moving one way to undo and the other to redo.

## Real-World Applications

- **Caches.** LRU caches in databases, operating systems and web servers use a hash map plus a doubly linked list.
  Python's `functools.lru_cache` keeps its entries in a circular doubly linked list.
- **Python's `OrderedDict`.** A dict plus a doubly linked list of keys, which is why `move_to_end` and
  `popitem(last=False)` are O(1).
- **Python's `deque`.** A doubly linked list of fixed-size blocks, giving O(1) work at both ends.
- **Operating systems.** The Linux kernel's `list_head` is a circular doubly linked list with a sentinel, used for
  run queues and many other lists.
- **Round-robin scheduling.** A circular list of tasks, each getting a time slice in turn.

## Common Mistakes

1. **Updating references in the wrong order.** Changing `node.next` before `node.next.prev` loses the old next node.
   Write the four insert lines in the order shown above.
2. **Forgetting one of the two directions.** Every insert and remove changes both `next` and `prev` links; fixing
   only one leaves the list correct forwards and broken backwards. Test both walks.
3. **Not storing the key in an LRU node.** Eviction then cannot remove the key from the dict.
4. **Refreshing on `put` but not on `get`,** or evicting when updating a key that is already in a full cache.
5. **Infinite loops in circular lists.** A walk that waits for `None` never stops; stop when you reach the start or
   the sentinel again.
6. **Using a removed node.** Its `prev` and `next` still point into the list unless you clear them.

## Limitations

- **Memory.** Each node stores two references plus its value, more than a singly linked node and far more than a
  list slot.
- **More to get wrong.** Every change touches twice as many references, so bugs that break one direction are easy
  to make and hard to see.
- **Still no random access.** Reaching the middle walks \( n/2 \) links even if you start from the nearer end.
- **You must hold the node.** O(1) removal needs a reference to the node, which is why it is paired with a dict that
  maps keys to nodes. Removing by value is still an O(n) search.

## Comparison with Related Concepts

| Need | Good choice | Why |
|---|---|---|
| queue or deque in Python | `collections.deque` | O(1) at both ends, written in C |
| order of insertion plus O(1) lookup | `dict` | keeps insertion order since Python 3.7 |
| move a key to the end, pop the oldest | `OrderedDict` | dict plus doubly linked list |
| memoise a function | `functools.lru_cache` | ready-made LRU cache |
| custom cache or editor buffer | your own doubly linked list plus a dict | O(1) moves and removals at known nodes |
| repeated rounds over a group | circular list or `deque.rotate` | no end to fall off |

## Interview Questions

1. **Why can a doubly linked list delete a given node in O(1) but a singly linked list cannot?** The node stores its
   predecessor, so its neighbours can be joined directly; a singly linked list must walk from the head to find the
   predecessor.
2. **Design an LRU cache with O(1) `get` and `put`.** A dict from key to node and a doubly linked list in order of
   use; move a node to the back on each use and evict from the front, using the key stored in the node.
3. **What is a sentinel node for?** It is always present, so an empty list and the first and last nodes need no
   special cases.
4. **How does `OrderedDict` make `move_to_end` O(1)?** It keeps a doubly linked list of its keys alongside the hash
   table, and the table maps each key to its link.
5. **Solve the Josephus problem.** Simulate with a circular linked list in O(nk), or compute only the survivor with
   \( J(m) = (J(m-1) + k) \bmod m \) in O(n).

## Mini Assignment

1. Add `reverse()` to `DoublyLinkedList` that swaps `prev` and `next` in every node, including the sentinel, and
   check both walks afterwards.
2. Write `move_to_front(node)` for the list and use it to build a move-to-front list: count how many steps a search
   for each item in a skewed sequence of requests takes before and after.
3. Extend the LRU cache with a `peek(key)` that returns the value without counting as a use.
4. Solve the Josephus problem with `collections.deque.rotate` and check it against the linked list version for every
   \( n \le 30 \) and \( k \le 5 \).

## Summary

- A doubly linked list stores `prev` and `next` in every node, so it can walk both ways and remove a held node in
  O(1).
- A sentinel node removes the special cases for an empty list and the two ends.
- An LRU cache is a dict from keys to nodes plus a doubly linked list in order of use; `OrderedDict` works the same
  way.
- A circular list has no end; the Josephus simulation follows \( n(k-1) \) links.
- The extra reference costs memory and doubles the number of links to keep correct.

## Further Reading

- Python documentation, [collections.OrderedDict](https://docs.python.org/3/library/collections.html#collections.OrderedDict).
- Python documentation, [functools.lru_cache](https://docs.python.org/3/library/functools.html#functools.lru_cache).
- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 4th
  edition, MIT Press, Chapter 10 (linked lists with sentinels).
- Ronald L. Graham, Donald E. Knuth and Oren Patashnik, *Concrete Mathematics*, 2nd edition, Addison-Wesley,
  Section 1.3 (the Josephus problem).
