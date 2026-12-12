---
title: Fast and Slow Pointers
level: intermediate
minutes: 45
runtime: 0
prerequisites: linear_structures.linked_lists.singly_linked
visualizations:
exercises: dsa.fs.kth_from_end, dsa.fs.cycle_start, dsa.fs.find_duplicate
---

## Learning Objectives

By the end of this lesson you will be able to:

- Find the middle node of a linked list in one pass with a slow and a fast pointer.
- Find the k-th node from the end with two pointers a fixed gap apart.
- Detect a cycle with Floyd's algorithm in O(1) extra space.
- Find where a cycle starts and how long it is, and explain why the method works.
- Recognise the same pattern in problems that are not linked lists at all, such as a repeated number or a repeating
  sequence of numbers.

## Prerequisites

- [Singly Linked Lists](topic:linear_structures.linked_lists.singly_linked): nodes, `next` and traversal.
- [Two Pointers](topic:linear_structures.arrays_strings.two_pointers) uses the same idea on arrays.

## Introduction

Many linked list questions ask about a position you cannot reach directly: the middle, the k-th node from the end,
or the place where a list loops back on itself. A singly linked list only lets you move forward, one node at a
time, and you do not know its length in advance.

The trick is to send **two pointers** through the list at once, moving at different speeds or with a fixed gap
between them. Their relative position tells you what you want, in one pass and with only two references of extra
memory:

- **slow moves 1, fast moves 2:** when fast reaches the end, slow is in the middle;
- **lead starts k ahead:** when lead reaches the end, trail is k nodes from it;
- **slow moves 1, fast moves 2, in a cycle:** fast catches up with slow, which proves there is a cycle.

## Why This Concept Exists

The obvious way to detect a cycle is to remember every node you have seen in a set and stop when one comes up
again. That works, but the set grows with the list. For a list with 100 nodes before a cycle of 37, the program's
set stores 137 nodes. Floyd's algorithm finds the same cycle start keeping just two pointers, whatever the size.

The same goes for the middle node or the k-th from the end: you could copy the nodes into a Python list and index
it, but that uses O(n) memory. The two-pointer versions use O(1). This matters in interviews, where O(1) space is
often the stated requirement, and in real systems such as garbage collectors and random number generators, where
the sequence may be huge or produced on the fly.

## Detailed Explanation

### The middle node

```python-norun
slow = fast = head
while fast is not None and fast.next is not None:
    slow = slow.next
    fast = fast.next.next
return slow
```

Each round, fast moves two nodes and slow one, so slow has always covered half the distance. When fast cannot move
two more nodes, slow is in the middle. For an even length there are two middle nodes; this loop returns the second
(4 for the values 1 to 6). Changing the condition to `fast.next is not None and fast.next.next is not None` returns
the first.

The loop runs \( \lfloor n/2 \rfloor \) rounds: 500 for 1000 nodes. Counting the length first and then walking to
the middle follows 1500 links. Both are O(n); the gain is one pass, which matters when the list is streamed or
each step is costly.

### The k-th node from the end

Move a `lead` pointer k nodes ahead, then move `lead` and `trail` together. The gap stays k, so when `lead` becomes
`None`, `trail` is the k-th node from the end. If `lead` runs out before it has moved k times, the list is shorter
than k; the program returns `None` for k = 6 on a 5-node list.

### Detecting a cycle

If the list ends, fast reaches `None` and there is no cycle. If there is a cycle, both pointers eventually enter it.
Inside the cycle, fast gains exactly one node on slow every round, so the distance between them shrinks by one each
round until it is zero: they meet. They cannot jump over each other, because the gap closes by exactly one.

Call the number of nodes before the cycle \( \mu \) (mu) and the cycle's length \( \lambda \) (lambda). The program
counts the rounds until the pointers meet for seven pairs: the count is always the first multiple of \( \lambda \)
that is at least \( \max(\mu, 1) \), and so never more than \( \mu + \lambda \).

### Finding the start of the cycle

When the pointers meet after \( t \) rounds, slow has walked \( t \) nodes and fast \( 2t \). Both are at the same
node, so fast's extra \( t \) nodes are whole laps of the cycle: \( t \) is a multiple of \( \lambda \). Now move
one pointer back to the head and advance both one node at a time. After \( \mu \) steps the first is at the cycle
start. The second has walked \( t + \mu \) nodes from the head in total, which is the cycle start plus whole laps,
so it is at the cycle start too. They meet there.

Walking once round the cycle from the start, counting nodes, gives \( \lambda \). The program finds the right start
and length for five lists.

### The same idea without a list

Any rule that turns a value into the next value, \( x \to f(x) \), defines a sequence that behaves like a linked
list. If the values come from a finite set, the sequence must eventually repeat, which is a cycle.

- **The repeated number.** A list of \( n + 1 \) values in 1 to \( n \) contains a repeat. Treat index \( i \) as a
  node whose next is `nums[i]`. Two indices point at the repeated value, so that value is where the path from index
  0 first loops back, the start of the cycle. Floyd's algorithm finds it without changing the list.
- **Happy numbers.** Replace a number by the sum of the squares of its digits, again and again. Some numbers reach
  1; the others loop for ever (2 goes 4, 16, 37, 58, 89, 145, 42, 20, 4). Fast and slow pointers tell the two apart
  without storing the sequence.

## Intuition

Two runners on a track, one twice as fast as the other. If the track is a straight road, the fast runner reaches
the end and that is that. If the road leads onto a circular track, the fast runner laps the slow one sooner or
later, and they meet. On a straight road, when the fast runner finishes, the slow runner is exactly halfway: the
middle node.

## Mathematical Foundation

With \( \mu \) nodes before the cycle and a cycle of length \( \lambda \), the pointers first meet after

$$ t = \lambda \left\lceil \frac{\max(\mu, 1)}{\lambda} \right\rceil \le \mu + \lambda $$

rounds. Meeting means fast's extra distance is whole laps:

$$ 2t - t = t \equiv 0 \; (\mathrm{mod}\ \lambda) $$

so after a further \( \mu \) steps from the meeting point,

$$ t + \mu \equiv \mu \; (\mathrm{mod}\ \lambda) $$

which is the cycle start. For a straight list of \( n \) nodes, the middle-node loop runs \( \lfloor n/2 \rfloor \)
rounds.

## Mathematical Derivation

**When they meet.** Slow is at node \( t \) of the walk after \( t \) rounds and fast at node \( 2t \). For
\( t \ge \mu \), both are in the cycle, and they are at the same node exactly when \( 2t - t = t \) is a multiple of
\( \lambda \). The first such \( t \) that is at least \( \mu \) (and at least 1, since both start at the head) is
the smallest multiple of \( \lambda \) not below \( \max(\mu, 1) \). That multiple is less than
\( \max(\mu, 1) + \lambda \), so \( t \le \mu + \lambda \). For \( \mu = 10, \lambda = 3 \) this gives 12, and for
\( \mu = 100, \lambda = 37 \) it gives \( 37 \cdot 3 = 111 \), the program's counts.

**Why phase 2 finds the start.** Position \( p \ge \mu \) on the walk is the node \( (p - \mu) \bmod \lambda \)
places past the cycle start. The pointer that restarts at the head reaches position \( \mu \), the start, after
\( \mu \) steps. The other pointer starts at position \( t \) and reaches \( t + \mu \). Since \( t \) is a multiple
of \( \lambda \), \( (t + \mu - \mu) \bmod \lambda = 0 \), so it is also at the start. Before that, the two pointers
are at different nodes (one is still on the tail), so the first meeting is the start.

**The middle.** Fast moves two nodes per round from node 0, so the loop stops after \( r \) rounds when fast is at
node \( 2r \) and either it or its next is past the end: \( r = \lfloor n/2 \rfloor \), and slow is at node
\( \lfloor n/2 \rfloor \), the second middle for even \( n \).

## Diagrams

The middle of 1 to 5:

```text
round 0:  slow,fast at 1
round 1:  slow at 2, fast at 3
round 2:  slow at 3, fast at 5    fast.next is None -> stop, middle = 3
```

The k-th from the end with k = 2:

```text
10 -> 20 -> 30 -> 40 -> 50 -> None
start:  trail at 10, lead moved 2 ahead to 30
move both one node at a time until lead is None:
        trail at 40, lead at None   -> the answer is 40
```

A list with a tail of 3 and a cycle of 4 (mu = 3, lambda = 4):

```text
0 -> 1 -> 2 -> 3 -> 4
               ^    |
               |    v
               6 <- 5
slow and fast meet after 4 rounds (at node 4)
phase 2: one pointer from 0, one from the meeting point; both move 1 -> they meet at node 3, the start
```

The repeated number as a linked list, nums = [1, 3, 4, 2, 2]:

```text
index 0 -> 1 -> 3 -> 2 -> 4 -> 2 -> 4 ...
                      ^---------'       the cycle starts at 2, the repeated value
```

## Python Implementation

The program finds middles and k-th nodes from the end, detects cycles and checks the number of rounds against the
formula, finds cycle starts and lengths (and compares with a set), and applies the same method to the repeated
number problem and to happy numbers.

```python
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


def with_cycle(mu, lam):
    """A list of mu + lam nodes valued 0, 1, ...: the first mu form a tail, then the last node links back to node mu,
    making a cycle of length lam."""
    nodes = [Node(i) for i in range(mu + lam)]
    for a, b in zip(nodes, nodes[1:]):
        a.next = b
    nodes[-1].next = nodes[mu]
    return nodes[0]


print("1. The middle node: slow moves 1, fast moves 2")


def middle(head):
    slow = fast = head
    moves = 0
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        moves += 1
    return slow, moves


def middle_two_pass(head):
    n, cur, links = 0, head, 0
    while cur is not None:
        n += 1
        cur = cur.next
        links += 1
    cur = head
    for _ in range(n // 2):
        cur = cur.next
        links += 1
    return cur, links


for n in (1, 2, 5, 6):
    node, _ = middle(from_list(range(1, n + 1)))
    print(f"   n = {n}: values 1..{n}, middle = {node.val}")
n = 1000
node, moves = middle(from_list(range(n)))
node2, links = middle_two_pass(from_list(range(n)))
print(f"   n = {n}: fast/slow middle = {node.val} after {moves} rounds; count-then-walk middle = {node2.val} "
      f"after {links} link steps")

print()
print("2. The k-th node from the end: keep a gap of k")


def kth_from_end(head, k):
    lead = trail = head
    for _ in range(k):                 # move lead k nodes ahead
        if lead is None:
            return None                # fewer than k nodes
        lead = lead.next
    while lead is not None:
        lead = lead.next
        trail = trail.next
    return trail


head = from_list([10, 20, 30, 40, 50])
for k in (1, 2, 5, 6):
    node = kth_from_end(head, k)
    print(f"   k = {k}: {None if node is None else node.val}")

print()
print("3. Floyd's cycle detection")


def has_cycle(head):
    slow = fast = head
    steps = 0
    while fast is not None and fast.next is not None:
        slow = slow.next
        fast = fast.next.next
        steps += 1
        if slow is fast:
            return True, steps
    return False, steps


print("   straight list of 10:", has_cycle(from_list(range(10))))
print("   mu  lam  meets after  first multiple of lam >= max(mu, 1)  mu + lam")
for mu, lam in ((0, 1), (0, 7), (3, 4), (5, 1), (10, 3), (100, 37), (1000, 1000)):
    found, steps = has_cycle(with_cycle(mu, lam))
    first = lam * -(-max(mu, 1) // lam)            # ceiling division
    print(f"   {mu:4} {lam:4} {steps:12} {first:38} {mu + lam:9}")

print()
print("4. Finding where the cycle starts, and its length")


def cycle_start(head):
    slow = fast = head
    while fast is not None and fast.next is not None:
        slow, fast = slow.next, fast.next.next
        if slow is fast:
            break
    else:
        return None, 0
    slow = head                        # phase 2: one pointer from the head, one from the meeting point
    while slow is not fast:
        slow, fast = slow.next, fast.next
    length, cur = 1, slow.next         # phase 3: walk once round the cycle
    while cur is not slow:
        cur = cur.next
        length += 1
    return slow, length


for mu, lam in ((0, 7), (3, 4), (5, 1), (10, 3), (100, 37)):
    start, length = cycle_start(with_cycle(mu, lam))
    print(f"   mu = {mu}, lam = {lam}: cycle starts at node {start.val}, length {length}")


def cycle_start_set(head):
    seen = set()
    cur = head
    while cur is not None:
        if cur in seen:
            return cur, len(seen)
        seen.add(cur)
        cur = cur.next
    return None, len(seen)


start, stored = cycle_start_set(with_cycle(100, 37))
print(f"   with a set instead: starts at node {start.val}, but the set stored {stored} nodes; Floyd keeps 2 pointers")

print()
print("5. The same idea on any function x -> f(x): find the repeated number")


def find_duplicate(nums):
    """nums has n + 1 values, each in 1..n, so some value repeats. Treat i -> nums[i] as a linked list from index 0."""
    slow = fast = 0
    while True:
        slow = nums[slow]
        fast = nums[nums[fast]]
        if slow == fast:
            break
    slow = 0
    while slow != fast:
        slow, fast = nums[slow], nums[fast]
    return slow


for nums in ([1, 3, 4, 2, 2], [3, 1, 3, 4, 2], [2, 2, 2, 2, 2], [1, 4, 6, 2, 6, 3, 5]):
    print(f"   {nums}: repeated value {find_duplicate(nums)} | check: "
          f"{[v for v in set(nums) if nums.count(v) > 1] == [find_duplicate(nums)]}")


def digit_square_sum(x):
    return sum(int(d) ** 2 for d in str(x))


def is_happy(x):
    """Repeatedly replace x by the sum of the squares of its digits. Happy numbers reach 1; the rest loop."""
    slow, fast = x, digit_square_sum(x)
    while fast != 1 and slow != fast:
        slow = digit_square_sum(slow)
        fast = digit_square_sum(digit_square_sum(fast))
    return fast == 1


print("   happy numbers up to 50:", [x for x in range(1, 51) if is_happy(x)])
x, seq = 2, [2]
while len(seq) < 10:
    x = digit_square_sum(x)
    seq.append(x)
print("   2 is not happy, its sequence loops:", seq)
```

Output of this program:

```text
1. The middle node: slow moves 1, fast moves 2
   n = 1: values 1..1, middle = 1
   n = 2: values 1..2, middle = 2
   n = 5: values 1..5, middle = 3
   n = 6: values 1..6, middle = 4
   n = 1000: fast/slow middle = 500 after 500 rounds; count-then-walk middle = 500 after 1500 link steps

2. The k-th node from the end: keep a gap of k
   k = 1: 50
   k = 2: 40
   k = 5: 10
   k = 6: None

3. Floyd's cycle detection
   straight list of 10: (False, 5)
   mu  lam  meets after  first multiple of lam >= max(mu, 1)  mu + lam
      0    1            1                                      1         1
      0    7            7                                      7         7
      3    4            4                                      4         7
      5    1            5                                      5         6
     10    3           12                                     12        13
    100   37          111                                    111       137
   1000 1000         1000                                   1000      2000

4. Finding where the cycle starts, and its length
   mu = 0, lam = 7: cycle starts at node 0, length 7
   mu = 3, lam = 4: cycle starts at node 3, length 4
   mu = 5, lam = 1: cycle starts at node 5, length 1
   mu = 10, lam = 3: cycle starts at node 10, length 3
   mu = 100, lam = 37: cycle starts at node 100, length 37
   with a set instead: starts at node 100, but the set stored 137 nodes; Floyd keeps 2 pointers

5. The same idea on any function x -> f(x): find the repeated number
   [1, 3, 4, 2, 2]: repeated value 2 | check: True
   [3, 1, 3, 4, 2]: repeated value 3 | check: True
   [2, 2, 2, 2, 2]: repeated value 2 | check: True
   [1, 4, 6, 2, 6, 3, 5]: repeated value 6 | check: True
   happy numbers up to 50: [1, 7, 10, 13, 19, 23, 28, 31, 32, 44, 49]
   2 is not happy, its sequence loops: [2, 4, 16, 37, 58, 89, 145, 42, 20, 4]
```

## Step-by-Step Code Explanation

1. **Middle.** For 1, 2, 5 and 6 nodes the loop returns 1, 2, 3 and 4: the second middle for even lengths. On 1000
   nodes it takes 500 rounds, against 1500 link steps for counting and walking.
2. **K-th from the end.** `lead` moves k ahead, then both move together. k = 5 gives the head, and k = 6 returns
   `None` because `lead` runs out early.
3. **Cycle detection.** A straight list of 10 ends after 5 rounds with no meeting. For each \( (\mu, \lambda) \),
   `with_cycle` builds the list and the measured rounds equal the formula's first multiple of \( \lambda \), never
   above \( \mu + \lambda \).
4. **Cycle start.** Phase 2 restarts one pointer at the head; both move one node at a time and meet at node
   \( \mu \). Phase 3 walks the cycle once to measure \( \lambda \). The set version finds the same start but
   stores all 137 nodes it passes.
5. **Beyond lists.** `find_duplicate` runs the same two phases on indices, following `nums[i]`, and each answer is
   checked against counting. `is_happy` runs fast and slow pointers on the digit-square sequence; the happy numbers
   up to 50 are printed, and the sequence from 2 shows its loop back to 4.

## Practical Examples

1. **Splitting a list in half,** as merge sort on a linked list does: find the middle, cut after it.
2. **Removing the n-th node from the end** in one pass, with the gap method and a dummy node.
3. **Checking a palindrome list:** find the middle, reverse the second half, compare (next lesson).
4. **Validating linked data** received from elsewhere: a corrupt list with a cycle would make a plain traversal run
   for ever.
5. **Detecting repeats in iterated functions,** such as the repeated number or happy numbers.

## Real-World Applications

- **Random number generators.** A generator with finite state must eventually repeat; Floyd's method (and Brent's
  improvement) measure the period without storing the sequence.
- **Pollard's rho algorithm.** A classic method for factoring integers walks a sequence \( x \to x^2 + c \bmod n \)
  and uses cycle detection to find a factor.
- **Cryptanalysis.** Finding collisions of hash functions with little memory uses the same cycle-finding idea.
- **Memory and data structure checks.** Debugging tools check linked structures for accidental cycles.
- **Streaming data.** One-pass, constant-memory methods like these suit data that can be read only once.

## Common Mistakes

1. **Wrong loop condition.** Checking only `fast.next` crashes when `fast` is `None`; check `fast is not None and
   fast.next is not None`, in that order.
2. **Comparing values instead of nodes.** Two different nodes can hold the same value. Use `slow is fast`.
3. **Returning the meeting point as the cycle start.** They usually differ; phase 2 is needed.
4. **Off-by-one gaps.** For the k-th from the end, `lead` must be exactly k nodes ahead of `trail`; a loop that
   stops at `lead.next is None` returns the (k + 1)-th instead.
5. **Starting phase 2 from the wrong place.** Both pointers must move from the head and the meeting point at the
   same time, one node per step.
6. **Forgetting the short-list case.** k larger than the length, an empty list, or a single node with no cycle.

## Limitations

- **Only for sequences where each element has one successor.** It works on linked lists and functions
  \( x \to f(x) \), not on general graphs, where a node can have several neighbours (use depth-first search there).
- **Speed.** A set visits each node once. Floyd's pointers make three moves per round for up to
  \( \mu + \lambda \) rounds, plus the second phase, so they do more steps in exchange for O(1) memory. Pick by
  what is scarce.
- **It finds a repeat, not all repeats.** The repeated number method assumes exactly one value repeats.
- **Destructive alternatives exist.** Marking visited nodes (for example, negating `nums[i]`) also uses O(1) extra
  space but changes the input, which is often not allowed.

## Comparison with Related Concepts

| Task | Fast and slow pointers | Alternative |
|---|---|---|
| middle node | one pass, \( O(1) \) space | count then walk: two passes, \( O(1) \) space |
| k-th from the end | one pass, \( O(1) \) space | copy to a list: \( O(n) \) space |
| detect a cycle | \( O(\mu + \lambda) \) time, \( O(1) \) space | set of seen nodes: \( O(\mu + \lambda) \) space |
| cycle start and length | three phases, \( O(1) \) space | set or dict of seen nodes with positions |
| repeated number in 1..n | \( O(n) \), list unchanged | set \( O(n) \) space; sort changes or copies the list |

## Interview Questions

1. **Detect a cycle in a linked list using O(1) extra space.** Floyd's algorithm: slow moves 1, fast moves 2; they
   meet if and only if there is a cycle.
2. **Find where the cycle begins and prove it.** After the meeting, restart one pointer at the head and move both by
   one; the meeting time \( t \) is a multiple of the cycle length, so both reach the start after \( \mu \) steps.
3. **Find the middle node in one pass.** Slow and fast pointers; say which middle you return for even lengths.
4. **Remove the n-th node from the end.** Put `lead` n + 1 nodes ahead of a dummy, move both, and unlink
   `trail.next`.
5. **Find the duplicate in an array of n + 1 values in 1..n without changing it, in O(1) space.** Treat
   `i -> nums[i]` as a linked list and find the start of its cycle.

## Mini Assignment

1. Write `middle_first(head)` that returns the first middle for even lengths, and test lengths 1 to 6.
2. Write `cycle_length(head)` that returns 0 for a list without a cycle, using only the meeting point.
3. Implement Brent's cycle detection (the fast pointer teleports to the slow one at powers of two) and count its
   steps against Floyd's for the program's \( (\mu, \lambda) \) pairs.
4. Use `find_duplicate`'s idea to prove that every sequence \( x \to f(x) \) on the values 0 to 99 starting from any
   value enters a cycle within 100 steps.

## Summary

- Two pointers at different speeds or a fixed gap answer position questions in one pass with O(1) extra space.
- Slow 1 and fast 2: the middle when fast ends, a meeting when there is a cycle.
- A gap of k gives the k-th node from the end.
- Floyd's algorithm: meet inside the cycle, restart one pointer at the head, and the next meeting is the start.
- Any sequence \( x \to f(x) \) on a finite set is a linked list with a cycle, so the same method finds repeats.

## Further Reading

- Donald E. Knuth, *The Art of Computer Programming*, Volume 2: Seminumerical Algorithms, 3rd edition,
  Addison-Wesley, Section 3.1 (Floyd's cycle-finding method, Exercise 6).
- Richard P. Brent, "An improved Monte Carlo factorization algorithm", *BIT Numerical Mathematics* 20 (1980).
- Robert Sedgewick and Kevin Wayne, *Algorithms*, 4th edition, Addison-Wesley, Section 1.3 (linked lists).
