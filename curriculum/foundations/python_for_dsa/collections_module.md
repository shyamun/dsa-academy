---
title: deque, Counter and defaultdict
level: beginner
minutes: 40
runtime: 0
prerequisites: foundations.python_for_dsa.builtin_costs
visualizations:
exercises: dsa.coll.window_max, dsa.coll.group_anagrams, dsa.coll.top_k_words
---

## Learning Objectives

By the end of this lesson you will be able to:

- Use `collections.deque` as a queue, a stack and a fixed-size window, and state which of its operations are
  \( O(1) \) and which are \( O(n) \).
- Count items in one pass with `Counter`, read the most frequent ones with `most_common`, and combine counts with
  `+`, `-`, `&` and `|`.
- Group and build adjacency lists with `defaultdict`, and avoid its one trap: reading a missing key inserts it.
- Replace hand-written "check, then insert" code with the right container, and explain the cost difference.
- Recognise the classic interview patterns these containers power: BFS queues, sliding windows, frequency counts
  and grouping by a key.

## Prerequisites

- [Time Cost of Python Built-ins](topic:foundations.python_for_dsa.builtin_costs): why `list.pop(0)` and
  `list.count` are \( O(n) \), and why dict lookups are \( O(1) \) on average.
- Basic Python: lists, dictionaries, `for` loops and `import`.

## Introduction

The `collections` module in the standard library adds containers for jobs that plain lists and dicts do badly or
verbosely. Three of them appear in a large share of interview solutions:

- **`deque`** (say "deck"): a double-ended queue with \( O(1) \) appends and pops at **both** ends.
- **`Counter`**: a dict that counts things.
- **`defaultdict`**: a dict that creates a default value the first time you touch a missing key.

They change costs, not just syntax. In this lesson's program, building a word-frequency dict with `text.count(w)` for
each of 4000 words makes **15,920,000** equality checks. `Counter(text)` makes **0**, and only **4000** hashes.
Emptying a queue of 50,000 items with `list.pop(0)` is more than 10 times slower than with `deque.popleft()`.

## Why This Concept Exists

Plain lists are arrays: cheap at the end, expensive at the front. Many algorithms need the front. Breadth-first
search takes the oldest node, a sliding window drops its oldest item, and a task scheduler serves requests in arrival
order. Doing that with `list.pop(0)` makes each step \( O(n) \). A deque does it in \( O(1) \).

Counting and grouping are just as common. Without the right container, code fills up with this pattern:

```python-norun
if key not in d:
    d[key] = []
d[key].append(value)
```

It is correct but noisy, and the noise invites mistakes such as `d.get(key, []).append(value)`, which appends to a
temporary list and loses the value. `defaultdict(list)` and `Counter` remove the pattern and the bug together.

## Detailed Explanation

### deque: a double-ended queue

CPython stores a deque as a doubly linked list of fixed-size blocks (64 references each). Adding or removing at
either end touches only the end block, so:

| Operation | Cost |
|---|---|
| `append(x)`, `appendleft(x)`, `pop()`, `popleft()` | \( O(1) \) |
| `len(d)`, `d[0]`, `d[-1]` | \( O(1) \) |
| `d[i]` for \( i \) in the middle | \( O(n) \): it walks block by block from the nearer end |
| `extend(it)`, `extendleft(it)` | \( O(k) \) for \( k \) items |
| `rotate(k)` | \( O(k) \) |
| `x in d`, `d.remove(x)`, `d.count(x)` | \( O(n) \) |

So a deque is the right choice for queues and for work at both ends, and the wrong choice for random access. Our
program reads the middle of a 1,000,000-item deque 2000 times and finds it more than 10 times slower than the same
reads on a list.

Three features beyond a queue:

- **`appendleft` and `popleft`** make the left end as cheap as the right. The program builds `[1, 2, 3, 4, 5, 6]`
  from `[3, 4, 5]` by appending at both ends.
- **`rotate(k)`** moves the last \( k \) items to the front (\( k > 0 \)) or the first \( |k| \) items to the back
  (\( k < 0 \)). `[2, 3, 4, 5]` rotated by 1 is `[5, 2, 3, 4]`.
- **`maxlen`**: `deque(maxlen=3)` keeps at most 3 items. Appending a fourth silently drops the oldest one from the
  other end. That makes a "last \( k \) items" window in one line. After the readings 12, 15, 11, 18, 20, 9 it holds
  `[18, 20, 9]`, whose average is 15.67.

### Counter: counting made explicit

`Counter(iterable)` counts each distinct item in one pass. It is a `dict` subclass, so lookups are \( O(1) \) on
average, and it adds:

- **Missing keys count as 0.** `counts["dog"]` returns 0 and does **not** insert `"dog"`.
- **`most_common(k)`** returns the \( k \) highest counts with their items. With a \( k \) it uses a heap,
  \( O(n \log k) \) for \( n \) distinct items; without \( k \) it sorts all of them, \( O(n \log n) \). Equal counts come out
  in the order the items were first seen, not alphabetically.
- **Arithmetic.** `a + b` adds counts, `a - b` subtracts and drops results that are 0 or less, `a & b` keeps the
  minimum of each count and `a | b` the maximum. The program computes `Counter("mississippi") - Counter("misp")`:
  `{'i': 3, 'p': 1, 's': 3}`. The single `m` cancels and disappears.
- **Equality.** Two Counters are equal when every item has the same count, so `Counter("listen") == Counter("silent")`
  is an anagram test in \( O(n) \).
- **`update(iterable)`** adds more counts in place; `elements()` repeats each item by its count; `total()` (Python
  3.10 and later) sums the counts.

The cost difference with the naive approach is the reason to use it. `{w: text.count(w) for w in text}` calls
`count` once per word, and each `count` compares the word with all 4000 words of `text`. Python skips `__eq__` when
it compares an object with itself, so the program measures \( 4000 \times 4000 - 4000 \times 20 = 15{,}920{,}000 \)
calls: each of the 200 distinct objects appears 20 times. `Counter(text)` hashes each word once and finds its slot,
4000 hashes and no `__eq__` calls at all.

### defaultdict: a dict that fills its own gaps

`defaultdict(factory)` behaves like a dict, except that reading a missing key calls `factory()`, stores the result
under that key, and returns it. Common factories:

- `defaultdict(list)` for **grouping**: `groups[key].append(item)`.
- `defaultdict(int)` for **counting** or sums: `totals[key] += amount` (a `Counter` is usually clearer).
- `defaultdict(set)` for **unique** neighbours or tags.
- `defaultdict(lambda: float("inf"))` for "best so far" values, such as shortest distances.

The program groups `["eat", "tea", "tan", "ate", "nat", "bat"]` by their sorted letters and builds an undirected
adjacency list from three edges. Both are one line inside the loop.

The trap: **reading** a missing key also inserts it. The program reads `seen["x"]` from an empty `defaultdict(int)`,
gets 0, and finds `"x"` among the keys afterwards. That can grow a dict you only meant to inspect, change `len(d)`, or
raise `RuntimeError` if it happens while you iterate over the dict. Use `key in d` or `d.get(key)` to look without
inserting; `seen.get("y")` returns `None` and adds nothing.

### Which container for which job

- Need FIFO order or both ends: **deque**.
- Need only one end (a stack): a plain **list** with `append` and `pop()` is fine and supports indexing.
- Need counts, the most frequent items, or multiset comparisons: **Counter**.
- Need to collect several values per key: **defaultdict(list)** or **defaultdict(set)**.
- Need ordered keys with reordering (an LRU cache): **`OrderedDict`** with `move_to_end` and `popitem(last=False)`,
  both \( O(1) \).

## Intuition

- A **list** is a row of seats in a cinema. Someone leaving from the aisle end is easy; someone leaving from the far
  end means everyone shuffles along.
- A **deque** is a train you can couple carriages to at either end. Finding the passenger in carriage 500 still means
  walking through the carriages.
- A **Counter** is a tally sheet: one mark next to each name as it passes, rather than recounting the whole crowd
  every time someone asks "how many Alices?".
- A **defaultdict** is a filing cabinet that makes a new empty folder the moment you ask for a label it does not
  have, even if you only wanted to peek.

## Mathematical Foundation

A **queue** supports `enqueue` at the back and `dequeue` at the front in first-in, first-out (FIFO) order. A deque
(double-ended queue) supports both operations at both ends. With \( n \) items in a list, `pop(0)` costs \( n - 1 \)
reference moves; in a deque it costs a constant number of pointer updates.

A **multiset** is a set in which items may repeat. `Counter` represents a multiset \( A \) by its multiplicity
function \( m_A(x) \), the number of copies of \( x \). The Counter operators are the standard multiset operations:

$$m_{A+B}(x) = m_A(x) + m_B(x), \quad m_{A-B}(x) = \max(m_A(x) - m_B(x), 0)$$

$$m_{A \cap B}(x) = \min(m_A(x), m_B(x)), \quad m_{A \cup B}(x) = \max(m_A(x), m_B(x))$$

Two words are anagrams exactly when their letter multisets are equal: \( m_u(c) = m_v(c) \) for every letter \( c \).

## Mathematical Derivation

**Queue with `pop(0)` versus `popleft()`.** Emptying a list of \( n \) items from the front moves
\( (n - 1) + (n - 2) + \cdots + 0 = n(n-1)/2 \) references. For \( n = 50{,}000 \) that is 1,249,975,000 moves; `popleft`
needs \( n \) constant-time steps.

**Naive counting.** For a text of \( N \) words, `{w: text.count(w) for w in text}` calls `count` \( N \) times, and each
call compares with all \( N \) words. Comparisons of an object with itself skip `__eq__`. If each of \( d \) distinct
objects appears \( N/d \) times, each `count` call meets its own object \( N/d \) times, so the number of `__eq__` calls
is

$$N \cdot N - N \cdot \frac{N}{d} = 4000^2 - 4000 \cdot 20 = 15{,}920{,}000$$

for \( N = 4000 \) and \( d = 200 \), as measured. `Counter` makes \( N \) hashes and, because it always finds the same
object in the slot, no `__eq__` calls.

**Sliding-window maximum with a deque.** The first coding challenge keeps indices in decreasing order of value. Each
index is appended once and removed at most once, so over \( n \) items there are at most \( 2n \) deque operations:
\( O(n) \) in total, independent of the window size \( k \). The naive `max` over every window is \( (n - k + 1) \cdot k \)
comparisons, which is largest when \( k \) is about \( n/2 \).

## Diagrams

A deque's blocks. Both ends have room, so both ends are \( O(1) \):

```text
            left end                                      right end
               v                                              v
 [ . . . 1 2 3 ] <-> [ 4 5 6 ... 67 ] <-> [ 68 69 70 . . . ]
   block of 64         block of 64           block of 64
```

`deque(maxlen=3)` as a sliding window:

```text
append 12:  [12]
append 15:  [12, 15]
append 11:  [12, 15, 11]
append 18:  [15, 11, 18]      12 dropped from the left
append 20:  [11, 18, 20]
append  9:  [18, 20, 9]       average 15.67
```

Grouping with `defaultdict(list)`. Each word goes straight to its key:

```text
"eat" -> key "aet" -> ["eat"]
"tea" -> key "aet" -> ["eat", "tea"]
"tan" -> key "ant" -> ["tan"]
"ate" -> key "aet" -> ["eat", "tea", "ate"]
"nat" -> key "ant" -> ["tan", "nat"]
"bat" -> key "abt" -> ["bat"]
```

## Python Implementation

The program demonstrates each container, times the deque against a list where the gap is wide, and counts equality
checks and hashes to show what `Counter` saves. Times are printed only as comparisons, because they change between
machines.

```python
import time
from collections import Counter, defaultdict, deque

def seconds(fn, repeat=3):
    best = float("inf")
    for _ in range(repeat):
        start = time.perf_counter()
        fn()
        best = min(best, time.perf_counter() - start)
    return best

# 1. deque: O(1) at both ends.
d = deque([3, 4, 5])
d.appendleft(2)
d.append(6)
d.appendleft(1)
print("deque after appends at both ends:", list(d))
print("popleft:", d.popleft(), "| pop:", d.pop(), "| left now:", list(d))
d.rotate(1)
print("rotate(1):", list(d))
d.rotate(-2)
print("rotate(-2):", list(d))

def queue_with_list(k):
    q = list(range(k))
    while q:
        q.pop(0)

def queue_with_deque(k):
    q = deque(range(k))
    while q:
        q.popleft()

k = 50_000
print(f"empty a queue of {k}: list.pop(0) over 10 times slower than deque.popleft(): "
      f"{seconds(lambda: queue_with_list(k)) > 10 * seconds(lambda: queue_with_deque(k))}")

# Indexing the middle of a deque walks from the nearer end.
big_list = list(range(1_000_000))
big_deque = deque(big_list)
mid = len(big_list) // 2
def read_middle(seq):
    for _ in range(2000):
        seq[mid]
print("read the middle item 2000 times: deque over 10 times slower than list: "
      f"{seconds(lambda: read_middle(big_deque)) > 10 * seconds(lambda: read_middle(big_list))}")

# maxlen keeps only the newest items: a fixed-size window.
recent = deque(maxlen=3)
for reading in [12, 15, 11, 18, 20, 9]:
    recent.append(reading)
print("last 3 readings:", list(recent), "| moving average:", round(sum(recent) / len(recent), 2))

# 2. Counter: counting in one pass.
words = "the cat and the hat and the bat".split()
counts = Counter(words)
print("Counter:", dict(counts))
print("most_common(2):", counts.most_common(2))
print("count of a missing word:", counts["dog"], "| still missing:", "dog" not in counts)
a, b = Counter("mississippi"), Counter("misp")
print("mississippi - misp:", dict(sorted((a - b).items())))
print("letters of 'listen' match 'silent':", Counter("listen") == Counter("silent"))

class Word:
    """A string wrapper that counts __eq__ and __hash__ calls."""
    eq = hashes = 0
    def __init__(self, s):
        self.s = s
    def __eq__(self, other):
        Word.eq += 1
        return self.s == other.s
    def __hash__(self):
        Word.hashes += 1
        return hash(self.s)

vocab = [Word(f"w{i}") for i in range(200)]
text = [vocab[(i * 37) % 200] for i in range(4000)]      # 4000 words, 200 distinct objects
Word.eq = Word.hashes = 0
slow = {w: text.count(w) for w in text}
print(f"dict of text.count(w) over 4000 words: {Word.eq} __eq__ calls, {Word.hashes} hashes")
Word.eq = Word.hashes = 0
fast = Counter(text)
print(f"Counter(text): {Word.eq} __eq__ calls, {Word.hashes} hashes")
assert slow == dict(fast)

# 3. defaultdict: grouping without key checks.
groups = defaultdict(list)
for w in ["eat", "tea", "tan", "ate", "nat", "bat"]:
    groups["".join(sorted(w))].append(w)
print("anagram groups:", list(groups.values()))

graph = defaultdict(list)
for u, v in [(1, 2), (1, 3), (2, 4)]:
    graph[u].append(v)
    graph[v].append(u)
print("adjacency:", dict(graph))

seen = defaultdict(int)
print("reading seen['x']:", seen["x"], "| keys now:", list(seen))   # a read inserts the key
print("get() does not insert:", seen.get("y"), "| keys now:", list(seen))
```

Output of this program:

```text
deque after appends at both ends: [1, 2, 3, 4, 5, 6]
popleft: 1 | pop: 6 | left now: [2, 3, 4, 5]
rotate(1): [5, 2, 3, 4]
rotate(-2): [3, 4, 5, 2]
empty a queue of 50000: list.pop(0) over 10 times slower than deque.popleft(): True
read the middle item 2000 times: deque over 10 times slower than list: True
last 3 readings: [18, 20, 9] | moving average: 15.67
Counter: {'the': 3, 'cat': 1, 'and': 2, 'hat': 1, 'bat': 1}
most_common(2): [('the', 3), ('and', 2)]
count of a missing word: 0 | still missing: True
mississippi - misp: {'i': 3, 'p': 1, 's': 3}
letters of 'listen' match 'silent': True
dict of text.count(w) over 4000 words: 15920000 __eq__ calls, 4000 hashes
Counter(text): 0 __eq__ calls, 4000 hashes
anagram groups: [['eat', 'tea', 'ate'], ['tan', 'nat'], ['bat']]
adjacency: {1: [2, 3], 2: [1, 4], 3: [1], 4: [2]}
reading seen['x']: 0 | keys now: ['x']
get() does not insert: None | keys now: ['x']
```

## Step-by-Step Code Explanation

1. **Both ends.** `appendleft(2)`, `append(6)` and `appendleft(1)` turn `[3, 4, 5]` into `[1, 2, 3, 4, 5, 6]`. Then
   `popleft()` returns 1 and `pop()` returns 6.
2. **`rotate`.** `rotate(1)` on `[2, 3, 4, 5]` moves the last item to the front: `[5, 2, 3, 4]`. `rotate(-2)` moves
   the first two items to the back: `[3, 4, 5, 2]`.
3. **Queue timing.** `queue_with_list` empties a list with `pop(0)`, which shifts every remaining item each time.
   `queue_with_deque` uses `popleft`. `seconds` keeps the best of three runs to reduce noise from other programs.
4. **Middle access.** `read_middle` reads index 500,000 two thousand times. The list computes an address; the deque
   walks about 7,800 blocks from the nearer end each time.
5. **`maxlen`.** Appending to a full `deque(maxlen=3)` drops the item at the opposite end, so `recent` always holds the
   three newest readings.
6. **`Counter` basics.** Counting the eight words gives `the: 3, and: 2` and 1 for the rest. `most_common(2)` returns
   the two largest counts. Reading `counts["dog"]` returns 0 without adding the key.
7. **Counter arithmetic.** `Counter("mississippi") - Counter("misp")` subtracts letter counts and drops the letters
   that reach 0, here `m`. Comparing `Counter("listen")` with `Counter("silent")` tests for anagrams.
8. **Counting the cost.** `Word` counts its `__eq__` and `__hash__` calls. `text` holds 4000 references to 200
   distinct `Word` objects. The dict comprehension with `text.count` makes 15,920,000 `__eq__` calls; `Counter` makes
   4000 hashes and none. The `assert` checks that both give the same counts.
9. **`defaultdict`.** The anagram groups and the adjacency list need no "is the key there yet?" checks. The last two
   lines show that `seen["x"]` inserts `"x"` while `seen.get("y")` does not.

## Practical Examples

**Example 1: breadth-first search.** The queue is the heart of BFS, and `popleft` keeps it \( O(n + m) \):

```python-norun
from collections import deque

def bfs_order(graph, start):
    seen, order, queue = {start}, [], deque([start])
    while queue:
        node = queue.popleft()
        order.append(node)
        for nxt in graph[node]:
            if nxt not in seen:
                seen.add(nxt)
                queue.append(nxt)
    return order
```

**Example 2: valid anagram.** `Counter(s) == Counter(t)` is \( O(n) \), against \( O(n \log n) \) for
`sorted(s) == sorted(t)`.

**Example 3: first unique character.** Count once, then scan once:

```python-norun
from collections import Counter

def first_unique(s):
    counts = Counter(s)
    for i, ch in enumerate(s):
        if counts[ch] == 1:
            return i
    return -1
```

**Example 4: sliding-window maximum.** A deque of indices with decreasing values answers every window in \( O(n) \)
total. The first coding challenge asks for it.

**Example 5: an LRU cache.** `OrderedDict.move_to_end(key)` marks a key as recently used and
`popitem(last=False)` evicts the oldest, both in \( O(1) \). `functools.lru_cache` is built on the same idea.

## Real-World Applications

- **Job and message queues.** Producer-consumer code in Python uses `deque` (or `queue.Queue`, which wraps one with
  locks) to hand work from one part of a program to another in arrival order.
- **Rolling statistics.** Moving averages of sensor readings, recent request latencies and "last \( k \) events" logs
  use `deque(maxlen=k)`.
- **Text analysis.** Word frequencies, character histograms and n-gram counts are `Counter`s; search engines and
  spell checkers start from such counts.
- **Inventory and multisets.** Subtracting an order's `Counter` from the stock's `Counter` shows what is left, and
  `&` shows what can be fulfilled.
- **Graphs and indexes.** Adjacency lists, reverse indexes (word to documents) and grouping records by a field are
  `defaultdict(list)` or `defaultdict(set)`.

## Common Mistakes

- **Using a list as a queue.** `pop(0)` and `insert(0, x)` are \( O(n) \). Use `deque.popleft()` and `appendleft()`.
- **Indexing a deque in a loop.** `d[i]` is \( O(n) \) in the middle, so `for i in range(len(d)): d[i]` is
  \( O(n^2) \). Iterate directly (`for x in d`) or use a list when you need random access.
- **Expecting alphabetical ties from `most_common`.** It orders equal counts by first appearance. Sort with a key such
  as `(-count, word)` when the tie rule matters, as in the third coding challenge.
- **Inspecting a defaultdict with `d[key]`.** It inserts the key. Use `in` or `get`.
- **`d.get(key, []).append(x)` on a plain dict.** It appends to a temporary list that is thrown away. Use
  `setdefault(key, []).append(x)` or a `defaultdict(list)`.
- **Passing a value instead of a factory.** `defaultdict([])` raises `TypeError`; the argument must be callable, such
  as `list` or `lambda: 0`.
- **Forgetting that `Counter` subtraction drops non-positive counts.** Use `a.subtract(b)` if you need negative
  counts kept.

## Limitations

- **A deque has no fast middle.** Inserting, deleting or reading in the middle is \( O(n) \), and it cannot be sliced
  (`d[1:3]` raises `TypeError`).
- **Counter and defaultdict are still hash tables.** Keys must be hashable, average \( O(1) \) is not worst case, and
  memory is higher than for a list of the same items.
- **`most_common` breaks ties by insertion order**, which depends on input order, not on the items.
- **Thread safety is limited.** Single `append` and `popleft` calls on a deque are atomic in CPython, but sequences of
  operations are not; use `queue.Queue` for producer-consumer code across threads.
- **Hidden inserts.** A defaultdict can grow without any visible assignment, which makes some bugs hard to find.

## Comparison with Related Concepts

| Job | Plain choice | Cost | Collections choice | Cost |
|---|---|---|---|---|
| Take from the front | `list.pop(0)` | \( O(n) \) | `deque.popleft()` | \( O(1) \) |
| Add to the front | `list.insert(0, x)` | \( O(n) \) | `deque.appendleft(x)` | \( O(1) \) |
| Read item \( i \) | `list[i]` | \( O(1) \) | `deque[i]` | \( O(n) \) in the middle |
| Keep the last \( k \) items | slice or `pop(0)` | \( O(k) \) per step | `deque(maxlen=k)` | \( O(1) \) per step |
| Count items | `nums.count(x)` per item | \( O(n) \) each | `Counter(nums)` | \( O(n) \) total |
| Group values by key | `if key not in d` | \( O(1) \) but verbose | `defaultdict(list)` | \( O(1) \) |
| Top \( k \) by count | sort everything | \( O(n \log n) \) | `most_common(k)` | \( O(n \log k) \) |

[heapq and bisect](topic:foundations.python_for_dsa.heapq_bisect) covers priority queues, which take the smallest
item rather than the oldest.

## Interview Questions

1. **Why use `collections.deque` instead of a list for a queue?** A list is an array, so removing the first item shifts
   all the others: \( O(n) \). A deque is a linked list of blocks with \( O(1) \) operations at both ends.
2. **What is the cost of `d[i]` on a deque?** \( O(1) \) at the ends but \( O(n) \) in the middle, because it walks block by
   block from the nearer end. Use a list when you need random access.
3. **What does `defaultdict(list)["missing"]` do?** It calls `list()`, stores the empty list under `"missing"`, and
   returns it. Reading a missing key inserts it.
4. **How do you find the \( k \) most frequent elements?** Count with a `Counter` in \( O(n) \), then take
   `most_common(k)` (\( O(d \log k) \) for \( d \) distinct values), or bucket the values by count for \( O(n) \). State
   the tie rule, because `most_common` breaks ties by first appearance.

## Mini Assignment

1. Write `is_palindrome(s)` with a deque: push the letters, then compare `popleft()` with `pop()` until one or no
   letter is left. Compare its cost with `s == s[::-1]`.
2. Use `deque(maxlen=k)` to print the moving average of every window of 5 in
   `[3, 8, 2, 7, 4, 9, 1, 6, 5, 10]`. Then rewrite it to keep a running sum, so each step is \( O(1) \) instead of
   \( O(k) \).
3. Given two strings, return the letters you must add to the first to be able to spell the second, with counts, using
   Counter subtraction.
4. Build `index = defaultdict(set)` that maps each word to the line numbers it appears on in a short paragraph. Print
   the words that appear on more than one line, in alphabetical order.

## Summary

- `deque` gives \( O(1) \) appends and pops at both ends, `rotate`, and fixed-size windows with `maxlen`. Its middle is
  \( O(n) \).
- `Counter` counts in one pass, treats missing keys as 0 without inserting them, ranks with `most_common`, and supports
  multiset arithmetic.
- `defaultdict` creates missing values with a factory, which makes grouping and adjacency lists one line, but a read
  of a missing key inserts it.
- Choosing these containers turns common \( O(n^2) \) patterns, such as queues on lists and counting with `count`, into
  \( O(n) \).

## Further Reading

- The Python documentation, *collections: Container datatypes*, with the sections on `deque`, `Counter`,
  `defaultdict` and `OrderedDict`, including their recipes.
- Raymond Hettinger's comments in the CPython source file `Modules/_collectionsmodule.c`, which describe the block
  layout of `deque`.
- Luciano Ramalho, *Fluent Python*, 2nd edition, Chapter 3 (dictionaries, `defaultdict` and `Counter`) and
  Chapter 2 (sequences, including `deque`).
- Brett Slatkin, *Effective Python*, 2nd edition, the items on `deque` for queues and on `defaultdict` for missing
  dictionary keys.
