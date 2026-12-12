---
title: Queues and Deques
level: beginner
minutes: 40
runtime: 0
prerequisites: linear_structures.stacks_queues.stacks, foundations.python_for_dsa.collections_module
exercises: dsa.que.two_stack_queue, dsa.que.count_recent, dsa.que.moving_average
---

## Learning Objectives

By the end of this lesson you will be able to:

- Use `collections.deque` as a queue (`append` and `popleft`) and as a double-ended queue, all in O(1).
- Explain why `list.pop(0)` makes a slow queue, and count the work it does: n(n − 1)/2 item moves for n removals.
- Build a circular buffer from a fixed array with a head index and a size, and grow it by doubling.
- Build a queue from two stacks and show that each item is moved at most once, so every operation is O(1)
  amortised.
- Recognise queue problems: processing in arrival order, round-robin scheduling, and keeping the last k values.

## Prerequisites

- [Stacks](topic:linear_structures.stacks_queues.stacks): push, pop and last in, first out.
- [deque, Counter and defaultdict](topic:foundations.python_for_dsa.collections_module): the `deque` type itself.

## Introduction

A **queue** serves items in the order they arrived: **first in, first out** (FIFO), like people waiting at a ticket
office. Adding at the back is called **enqueue**, removing from the front is called **dequeue**, and looking at the
front item without removing it is called **peek**.

A **deque** (double-ended queue, said "deck") allows adding and removing at both ends. It can act as a stack, a
queue, or both at once.

In Python, use `collections.deque`:

- `q.append(x)` enqueues at the back,
- `q.popleft()` dequeues from the front,
- `q[0]` peeks at the front,
- `q.appendleft(x)`, `q.pop()` and `q.rotate(k)` work at the other ends.

All of these are O(1). `popleft` on an empty deque raises `IndexError`.

## Why This Concept Exists

Many tasks must be handled in the order they arrive: print jobs, network packets, requests to a web server, and the
nodes waiting to be visited in a breadth-first search. A stack would serve the newest first, which is unfair to the
oldest and gives the wrong order for a breadth-first search.

A Python list looks like a queue if you remove with `pop(0)`, but it is not a good one. The list keeps its items in
one block of memory starting at index 0, so removing the front moves every other item one place left. The program
copies that behaviour and counts the moves: 7,998,000 for 4000 removals, against 0 for a deque. The Python
tutorial itself says lists are not efficient for this purpose and recommends `deque`.

## Detailed Explanation

### A deque as a queue

`deque` is built from linked blocks of item slots, so both ends can grow and shrink without moving the items in
between. The program enqueues three jobs with `append`, then dequeues them with `popleft` in the same order.

A deque also supports indexing, but `q[i]` in the middle is O(n), not O(1). Use a deque for its ends.

### Why `list.pop(0)` is slow

After `pop(0)` the item at index 1 must become index 0, index 2 must become index 1, and so on. Removing the front
of a list of length m moves m − 1 items. Emptying a list of n items from the front therefore moves

(n − 1) + (n − 2) + … + 1 + 0 = n(n − 1)/2

items. The program's `ShiftQueue` does exactly this with a loop and counts 45, 4,950, 499,500 and 7,998,000 moves for
n = 10, 100, 1000 and 4000, each equal to n(n − 1)/2. CPython moves the items with a fast memory copy, so a small list
does not feel slow, but the work still grows with the square of n.

### A circular buffer

A **circular buffer** (ring buffer) keeps the items in a fixed array and never moves them. It stores:

- `head`, the index of the front item;
- `size`, the number of items.

The back is at `(head + size) % capacity`. When an index reaches the end of the array, `% capacity` wraps it round
to 0, so the free slots at the start are used again. Dequeuing just moves `head` forward by one, also with
`% capacity`.

In the program, after `a`, `b` and `c` are added and `a` and `b` removed, `d` goes into the last slot and `e` wraps
round to index 0. The buffer is full when `size == capacity` (`h` is refused) and empty when `size == 0`. Keeping a
`size` field avoids the classic puzzle of telling "full" from "empty" when `head` equals the back index.

### Growing a circular buffer

To remove the fixed limit, allocate an array twice as big when the buffer is full and copy the items into it in
queue order, starting at index 0. As with a dynamic array, the copies are rare: for 1000 enqueues the program copies
1023 items in all (1 + 2 + 4 + … + 512), about one per enqueue. This is O(1) amortised per operation.

### A queue from two stacks

A queue can also be built from two stacks, `inbox` and `outbox`:

- **enqueue** pushes onto `inbox`;
- **dequeue** pops from `outbox`. If `outbox` is empty, first pop every item from `inbox` and push it onto `outbox`.
  This reverses them, so the oldest item ends on top.

The program enqueues 1, 2, 3 and dequeues: all three move to `outbox` (now `[3, 2]` after 1 is popped). It then
enqueues 4, which waits in `inbox` until `outbox` is empty again. Each item moves from `inbox` to `outbox` at most
once, so 100,000 items cause 100,000 moves in all. A single dequeue can be slow (it may move everything), but the
average over any sequence of operations is O(1).

### Round-robin scheduling

An operating system shares one processor between several jobs by giving each a short **time slice** in turn. Take
the job at the front, run it for at most one slice, and if it is not finished, put it at the back. With slices of
3 units, jobs A (5 units), B (2), C (7) and D (3) finish at times 5 (B), 11 (D), 13 (A) and 17 (C).

### The last k values

`deque(maxlen=k)` keeps at most k items: appending to a full deque drops one from the other end. It is the natural
way to keep the last k readings, lines or requests, for example for a moving average.

## Intuition

A queue is a line at a shop till. People join at the back and leave from the front, and nobody overtakes.

The list-as-queue problem is a line where, every time the first person leaves, everyone else must take one step
forward. A circular buffer is a round table: the person being served moves round the table instead of everyone
shuffling along. A deque is a line with doors at both ends.

## Mathematical Foundation

Removing the front of a list of length m moves m − 1 items, so emptying n items costs

$$ \sum_{m=1}^{n} (m - 1) = \frac{n(n-1)}{2} \in \Theta(n^2). $$

In a circular buffer of capacity c, the back index is \( (h + s) \bmod c \) for head h and size s, and every
operation is O(1).

When a growing buffer doubles from capacity 1, reaching capacity \( 2^k \) costs

$$ 1 + 2 + 4 + \dots + 2^{k-1} = 2^k - 1 $$

copies, which is less than twice the largest number of items ever stored, so the copies are O(1) amortised per
enqueue.

For the two-stack queue, each item is pushed onto `inbox` once, moved to `outbox` at most once and popped once: at
most 4 list operations per item, so n operations cost O(n) in total.

## Mathematical Derivation

**Shifting.** The first dequeue of n items moves n − 1, the next moves n − 2, and the last moves 0. Pairing the
first and last terms, \( (n-1) + 0 = n - 1 \), the second and second-last, and so on, gives n/2 pairs of n − 1,
which is n(n − 1)/2: 7,998,000 for n = 4000.

**Doubling.** In the program's growing queue the array only grows when it is full, from 1 to 2, 4, …, 1024. Each
growth copies every item in the full array, so the copies add up to 1 + 2 + … + 512 = 1023 for the 1000-enqueue run.
The run with 100,000 enqueues reaches 131,072 slots and copies 131,071 items, 1.31 per enqueue, still a small
constant.

**Two stacks (the accounting view).** Charge each enqueue 3 units instead of 1: one pays for the push onto `inbox`,
and two are saved for the item's later move (a pop from `inbox` and a push onto `outbox`). A dequeue that refills
`outbox` spends exactly the saved units of the items it moves, plus 1 for its own pop, so every operation costs O(1)
on average. The program's count of 100,000 moves for
100,000 items is the "at most one move per item" bound reached.

## Diagrams

Enqueue and dequeue:

```text
enqueue a, b, c:   front [a, b, c] back
dequeue -> a:      front [b, c] back
enqueue d:         front [b, c, d] back
```

A circular buffer of capacity 4 wrapping round (H = head, size = items stored):

```text
index:                 0   1   2   3
add a, b, c, take 2:  [ .   .   c   . ]   H = 2, size 1
add d:                [ .   .   c   d ]   H = 2, size 2
add e:                [ e   .   c   d ]   the back wrapped to index 0, size 3
add f:                [ e   f   c   d ]   full: size 4 = capacity
take c:               [ e   f   .   d ]   H = 3: the front is d, then e, then f
```

A queue from two stacks (top of each stack on the right):

```text
enqueue 1, 2, 3:  inbox [1, 2, 3]   outbox []
dequeue:          inbox []          outbox [3, 2, 1]  -> pop 1
enqueue 4:        inbox [4]         outbox [3, 2]
dequeue x2:       inbox [4]         outbox []          -> 2, 3
dequeue:          inbox []          outbox [4]         -> 4
```

## Python Implementation

The program uses a deque as a queue, counts the moves a list makes as a queue, builds a fixed and a growing circular
buffer, builds a queue from two stacks, runs a round-robin scheduler and keeps a moving average of the last three
readings.

```python
from collections import deque

print("1. collections.deque as a queue: append at the back, popleft from the front")
q = deque()
for job in ("print", "email", "backup"):
    q.append(job)
    print(f"   enqueue {job!r:9} -> {list(q)}")
while q:
    print(f"   front {q[0]!r:9} dequeue {q.popleft()!r:9} -> {list(q)}")
try:
    q.popleft()
except IndexError as e:
    print("   popleft on an empty deque raises IndexError:", e)
d = deque([3, 4])
d.appendleft(2)
d.append(5)
d.rotate(1)
print("   both ends: appendleft(2), append(5), rotate(1) ->", list(d), "| pop() ->", d.pop(), "| popleft() ->", d.popleft())

print()
print("2. Why a list is a poor queue: count the items moved when the front is removed")


class ShiftQueue:
    """Removes from the front of a Python list the way list.pop(0) does: every later item moves one place left."""

    def __init__(self):
        self.items, self.moves = [], 0

    def enqueue(self, x):
        self.items.append(x)

    def dequeue(self):
        front = self.items[0]
        for i in range(1, len(self.items)):       # shift everything after the front one place left
            self.items[i - 1] = self.items[i]
            self.moves += 1
        self.items.pop()
        return front


for n in (10, 100, 1000, 4000):
    sq = ShiftQueue()
    for i in range(n):
        sq.enqueue(i)
    order = [sq.dequeue() for _ in range(n)]
    print(f"   n = {n:5}: {sq.moves:9,} moves, n(n-1)/2 = {n * (n - 1) // 2:9,}, FIFO order kept: {order == list(range(n))}")

print()
print("3. A circular buffer: a fixed array, a head index and a size")


class RingBuffer:
    def __init__(self, capacity):
        self.data = [None] * capacity
        self.head = 0                             # index of the front item
        self.size = 0

    def enqueue(self, x):
        if self.size == len(self.data):
            raise OverflowError("buffer full")
        self.data[(self.head + self.size) % len(self.data)] = x   # the back wraps round to index 0
        self.size += 1

    def dequeue(self):
        if self.size == 0:
            raise IndexError("buffer empty")
        x = self.data[self.head]
        self.data[self.head] = None
        self.head = (self.head + 1) % len(self.data)
        self.size -= 1
        return x


rb = RingBuffer(4)
for step in ("+a", "+b", "+c", "-", "-", "+d", "+e", "+f", "-", "+g", "+h"):
    try:
        if step == "-":
            out = f"dequeue -> {rb.dequeue()!r}"
        else:
            rb.enqueue(step[1])
            out = f"enqueue {step[1]!r}"
    except OverflowError as e:
        out = f"enqueue {step[1]!r} -> {e}"
    print(f"   {out:26} data = {rb.data}  head = {rb.head}  size = {rb.size}")

print()
print("4. A growing circular buffer: double the array when full and count the copies")


class GrowingQueue(RingBuffer):
    copies = 0

    def enqueue(self, x):
        if self.size == len(self.data):           # full: copy the items, in queue order, into an array twice as big
            old = [self.data[(self.head + i) % len(self.data)] for i in range(self.size)]
            GrowingQueue.copies += len(old)
            self.data = old + [None] * len(old)
            self.head = 0
        super().enqueue(x)


for n in (1000, 100000):
    GrowingQueue.copies = 0
    gq = GrowingQueue(1)
    out = []
    for i in range(n):
        gq.enqueue(i)
        if i % 3 == 2:
            out.append(gq.dequeue())              # dequeue now and then, so the front moves and the back wraps
    while gq.size:
        out.append(gq.dequeue())
    print(f"   {n:6} enqueues: {GrowingQueue.copies:6} items copied ({GrowingQueue.copies / n:.2f} per enqueue), "
          f"array size {len(gq.data)}, FIFO order kept: {out == list(range(n))}")

print()
print("5. A queue from two stacks: each item is moved from 'inbox' to 'outbox' at most once")


class TwoStackQueue:
    def __init__(self):
        self.inbox, self.outbox, self.moves = [], [], 0

    def enqueue(self, x):
        self.inbox.append(x)

    def dequeue(self):
        if not self.outbox:                       # refill only when the outbox is empty
            while self.inbox:
                self.outbox.append(self.inbox.pop())   # reversing the stack puts the oldest item on top
                self.moves += 1
        return self.outbox.pop()


tq = TwoStackQueue()
for x in (1, 2, 3):
    tq.enqueue(x)
print("   enqueue 1, 2, 3; dequeue ->", tq.dequeue(), "| inbox", tq.inbox, "outbox", tq.outbox)
tq.enqueue(4)
print("   enqueue 4; dequeue ->", tq.dequeue(), tq.dequeue(), tq.dequeue(), "| moves so far:", tq.moves)
for n in (1000, 100000):
    tq, out, x = TwoStackQueue(), [], 1
    for i in range(n):
        tq.enqueue(i)
        x = (x * 48271) % 2147483647
        if x % 3 == 0 and len(out) < i:           # a fixed, irregular mix of enqueues and dequeues
            out.append(tq.dequeue())
    while len(out) < n:
        out.append(tq.dequeue())
    print(f"   {n:6} items: {tq.moves:6} moves (at most one per item), FIFO order kept: {out == list(range(n))}")

print()
print("6. Round-robin scheduling: each job runs for at most 3 units, then goes to the back")
jobs = deque([("A", 5), ("B", 2), ("C", 7), ("D", 3)])
clock, finished = 0, []
while jobs:
    name, left = jobs.popleft()
    run = min(3, left)
    clock += run
    if left > run:
        jobs.append((name, left - run))          # not finished: back of the queue
    else:
        finished.append((name, clock))
print("   finish times:", finished)

print()
print("7. The last k values with deque(maxlen=k): a moving average of the last 3 readings")
window = deque(maxlen=3)
for reading in (10, 20, 30, 40, 10, 70):
    window.append(reading)                        # when full, the oldest value drops out of the front
    print(f"   add {reading:2}: window {list(window)}, average {sum(window) / len(window):.2f}")
```

Output of this program:

```text
1. collections.deque as a queue: append at the back, popleft from the front
   enqueue 'print'   -> ['print']
   enqueue 'email'   -> ['print', 'email']
   enqueue 'backup'  -> ['print', 'email', 'backup']
   front 'print'   dequeue 'print'   -> ['email', 'backup']
   front 'email'   dequeue 'email'   -> ['backup']
   front 'backup'  dequeue 'backup'  -> []
   popleft on an empty deque raises IndexError: pop from an empty deque
   both ends: appendleft(2), append(5), rotate(1) -> [5, 2, 3, 4] | pop() -> 4 | popleft() -> 5

2. Why a list is a poor queue: count the items moved when the front is removed
   n =    10:        45 moves, n(n-1)/2 =        45, FIFO order kept: True
   n =   100:     4,950 moves, n(n-1)/2 =     4,950, FIFO order kept: True
   n =  1000:   499,500 moves, n(n-1)/2 =   499,500, FIFO order kept: True
   n =  4000: 7,998,000 moves, n(n-1)/2 = 7,998,000, FIFO order kept: True

3. A circular buffer: a fixed array, a head index and a size
   enqueue 'a'                data = ['a', None, None, None]  head = 0  size = 1
   enqueue 'b'                data = ['a', 'b', None, None]  head = 0  size = 2
   enqueue 'c'                data = ['a', 'b', 'c', None]  head = 0  size = 3
   dequeue -> 'a'             data = [None, 'b', 'c', None]  head = 1  size = 2
   dequeue -> 'b'             data = [None, None, 'c', None]  head = 2  size = 1
   enqueue 'd'                data = [None, None, 'c', 'd']  head = 2  size = 2
   enqueue 'e'                data = ['e', None, 'c', 'd']  head = 2  size = 3
   enqueue 'f'                data = ['e', 'f', 'c', 'd']  head = 2  size = 4
   dequeue -> 'c'             data = ['e', 'f', None, 'd']  head = 3  size = 3
   enqueue 'g'                data = ['e', 'f', 'g', 'd']  head = 3  size = 4
   enqueue 'h' -> buffer full data = ['e', 'f', 'g', 'd']  head = 3  size = 4

4. A growing circular buffer: double the array when full and count the copies
     1000 enqueues:   1023 items copied (1.02 per enqueue), array size 1024, FIFO order kept: True
   100000 enqueues: 131071 items copied (1.31 per enqueue), array size 131072, FIFO order kept: True

5. A queue from two stacks: each item is moved from 'inbox' to 'outbox' at most once
   enqueue 1, 2, 3; dequeue -> 1 | inbox [] outbox [3, 2]
   enqueue 4; dequeue -> 2 3 4 | moves so far: 4
     1000 items:   1000 moves (at most one per item), FIFO order kept: True
   100000 items: 100000 moves (at most one per item), FIFO order kept: True

6. Round-robin scheduling: each job runs for at most 3 units, then goes to the back
   finish times: [('B', 5), ('D', 11), ('A', 13), ('C', 17)]

7. The last k values with deque(maxlen=k): a moving average of the last 3 readings
   add 10: window [10], average 10.00
   add 20: window [10, 20], average 15.00
   add 30: window [10, 20, 30], average 20.00
   add 40: window [20, 30, 40], average 30.00
   add 10: window [30, 40, 10], average 26.67
   add 70: window [40, 10, 70], average 40.00
```

## Step-by-Step Code Explanation

1. **deque.** `append` and `popleft` serve the jobs in arrival order. `appendleft`, `append` and `rotate(1)` turn
   `[3, 4]` into `[5, 2, 3, 4]`: rotating right by 1 moves the last item to the front.
2. **ShiftQueue** copies `list.pop(0)`: every item after the front moves one place left. The counted moves equal
   n(n − 1)/2 for every n.
3. **RingBuffer** writes at `(head + size) % capacity` and reads at `head`. The slot of a removed item is set to
   `None`, so you can see the gap; `e` wraps to index 0, and `h` is refused because the buffer is full.
4. **GrowingQueue** doubles the array and copies the items in queue order, so `head` can restart at 0. Every
   third enqueue is followed by a dequeue, which makes the front move and the back wrap. Copies stay a small
   constant per enqueue.
5. **TwoStackQueue** moves items only when `outbox` is empty. For both sizes the number of moves equals the number of
   items, and the output order equals the input order.
6. **Round robin.** Each pass takes the front job, runs it for up to 3 units and puts it back if unfinished.
7. **Moving average.** `deque(maxlen=3)` drops the oldest reading automatically once it holds three.

## Practical Examples

1. **Breadth-first search:** visit a start node, then all nodes 1 step away, then 2 steps away, by keeping the nodes
   still to visit in a queue.
2. **Rate limiting:** keep the times of recent requests in a deque, drop those older than the time window from the
   front, and refuse a new request when too many remain.
3. **Printing or download queues** that serve jobs in the order they were submitted.
4. **Streaming data:** a circular buffer holds the last few seconds of audio or sensor readings in fixed memory.
5. **`tail -n 10`:** `deque(file, maxlen=10)` reads a file and keeps only its last ten lines.

## Real-World Applications

- **Operating systems** use queues of processes waiting for the processor and round-robin scheduling with time
  slices.
- **Network routers and the keyboard driver** buffer packets or key presses in circular buffers.
- **Message queues** between programs (for example in web services) deliver messages in the order they were sent.
- **Python's `queue.Queue`** is a thread-safe FIFO built on `collections.deque`, used to pass work between threads.
- **Audio and video players** buffer the next few seconds of media in a ring buffer.

## Common Mistakes

1. **Using `list.pop(0)` in a loop.** Each call moves every other item: n(n − 1)/2 moves for n removals.
2. **Using `list.insert(0, x)`** to add at the front: the same problem the other way round.
3. **Mixing up the ends of a deque.** `append` with `pop` is a stack; `append` with `popleft` is a queue.
4. **Indexing a deque in the middle** in a loop: `q[i]` is O(n) away from the ends.
5. **Forgetting `% capacity`** in a circular buffer, so the back index runs off the end of the array.
6. **Testing `head == tail` for both full and empty.** The two cases look the same; keep a `size` field (or leave one
   slot always empty).
7. **Refilling `outbox` while it still has items**, in a two-stack queue. That puts newer items above older ones and
   breaks the order.

## Limitations

- **No fast access to the middle.** A queue is for its ends. Searching or removing from the middle is O(n).
- **A fixed circular buffer can fill up.** You must decide what happens then: refuse the item, overwrite the oldest,
  or grow.
- **Two-stack dequeues are only O(1) on average.** One dequeue can move every waiting item, which matters if every
  single operation must be fast.
- **Thread safety.** Single `append` and `popleft` calls on a deque are thread-safe, but a check followed by a
  `popleft` is not. Use `queue.Queue` to share work between threads.

## Comparison with Related Concepts

| Structure | Front removal | Back append | Front append | Middle access | Notes |
|---|---|---|---|---|---|
| `collections.deque` | O(1) | O(1) | O(1) | O(n) | the default queue in Python |
| `list` used as a queue | O(n) | O(1) amortised | O(n) | O(1) | fine only for tiny queues |
| circular buffer (fixed) | O(1) | O(1) until full | O(1) | O(1) by index | fixed memory |
| two-stack queue | O(1) amortised | O(1) | — | — | useful when only stacks are available |
| `queue.Queue` | O(1) | O(1) | — | — | thread-safe, can block when empty |
| stack (list end) | — | O(1) amortised | — | O(1) | last in, first out |

## Interview Questions

1. **Implement a queue using two stacks.** Push to `inbox`; pop from `outbox`, refilling it from `inbox` only when
   empty. O(1) amortised per operation.
2. **Implement a stack using queues.** After each push, rotate the queue so the new item is at the front: O(n) push,
   O(1) pop.
3. **Design a circular buffer** with fixed capacity, `enqueue`, `dequeue`, `is_full` and `is_empty`.
4. **Count the requests in the last 3000 ms** for a stream of increasing times: append each time, drop old ones
   from the front, and return the deque's length.
5. **Why is `list.pop(0)` slow, and what would you use instead?** It moves the other m − 1 items; use
   `collections.deque.popleft`.
6. **Find the first non-repeating character in a stream** after each new character, with a queue of candidates and
   a count of each character.

## Mini Assignment

1. Add `peek()`, `is_full()` and an `overwrite=True` option to `RingBuffer`, where a full buffer drops its oldest
   item to make room.
2. Implement a stack using one `deque` as a queue only (`append` and `popleft`), and count the moves for n pushes.
3. Change `GrowingQueue` so it also shrinks to half size when it is a quarter full. Check with a counter that the
   copies stay O(1) amortised over a long mix of enqueues and dequeues.
4. Simulate a supermarket with three tills: customers arrive at given times and join the shortest queue. Print each
   customer's waiting time.

## Summary

- A queue is first in, first out: enqueue at the back, dequeue from the front.
- In Python use `collections.deque`: `append`, `popleft` and `q[0]` are O(1).
- `list.pop(0)` moves every other item, so emptying n items costs n(n − 1)/2 moves.
- A circular buffer stores `head` and `size` in a fixed array and wraps indices with `% capacity`.
- A queue from two stacks moves each item at most once: O(1) amortised per operation.
- `deque(maxlen=k)` keeps the last k items automatically.

## Further Reading

- Python documentation, [`collections.deque`](https://docs.python.org/3/library/collections.html#collections.deque).
- Python documentation, [Using Lists as Queues](https://docs.python.org/3/tutorial/datastructures.html#using-lists-as-queues).
- Python documentation, [`queue` — A synchronized queue class](https://docs.python.org/3/library/queue.html).
- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 3rd
  edition, MIT Press, Section 10.1 (stacks and queues) and Section 17.2 (the accounting method).
- Robert Sedgewick and Kevin Wayne, *Algorithms*, 4th edition, Addison-Wesley, Section 1.3 (bags, queues and stacks).
