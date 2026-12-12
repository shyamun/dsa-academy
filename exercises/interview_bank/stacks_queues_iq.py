"""Interview questions for Stacks and Queues (linear_structures.stacks_queues.*)."""
from exercises.interview_bank import maker

S = maker("stacks_queues")
STK = "linear_structures.stacks_queues.stacks"
QUE = "linear_structures.stacks_queues.queues"
MST = "linear_structures.stacks_queues.monotonic_stack"
MQU = "linear_structures.stacks_queues.monotonic_queue"

QUESTIONS = [
    S("valid_brackets", "coding", "beginner",
      "Given a string containing `()`, `[]` and `{}` (and possibly other characters), decide whether every bracket "
      "is closed by the right kind of bracket in the right order. Give the time and space.",
      """
Push each opening bracket. A closing bracket must match the opener on **top** of the stack; if the stack is empty
or the top is a different kind, the string is not balanced. At the end the stack must be empty.

```python-norun
def is_valid(s):
    pairs = {")": "(", "]": "[", "}": "{"}
    stack = []
    for ch in s:
        if ch in "([{":
            stack.append(ch)
        elif ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
    return not stack
```

- **Why a stack:** the bracket that must be closed next is always the one opened most recently.
- **Why not counting:** `([)]` has equal numbers of each kind but the brackets cross.
- **The final check matters:** `((` never fails inside the loop.

**Cost.** Each character is pushed and popped at most once: O(n) time and O(n) space in the worst case (all
openers). A loop with a list handles any depth; a recursive version fails at about 1000 levels in Python.
""",
      topics=[STK],
      followups=["How would you report the position of the first problem?",
                 "Find the length of the longest balanced run of '(' and ')' in a string.",
                 "What is the smallest number of brackets to add to make the string balanced?"],
      practice={"python": "dsa.stk.decode_string"}),
    S("min_stack", "coding", "beginner",
      "Design a stack with `push`, `pop`, `top` and `get_min`, all in O(1) time. Values can repeat.",
      """
Keep a second stack, `mins`, whose top is always the minimum of everything on the main stack.

```python-norun
class MinStack:
    def __init__(self):
        self.items, self.mins = [], []

    def push(self, x):
        self.items.append(x)
        if not self.mins or x <= self.mins[-1]:
            self.mins.append(x)

    def pop(self):
        x = self.items.pop()
        if x == self.mins[-1]:
            self.mins.pop()
        return x

    def top(self):
        return self.items[-1]

    def get_min(self):
        return self.mins[-1]
```

- The minimum only changes when a smaller item arrives or the current minimum leaves. Items leave in reverse order,
  so the previous minimum is always just below on `mins`.
- **Use `<=`, not `<`.** After pushing 2 and 2, popping one 2 must leave the minimum at 2; with `<` only one copy is
  recorded and it is removed too early.
- An equally good design stores a pair `(value, minimum so far)` for every item. It uses more memory when the
  minimum rarely changes, but it is simpler.

**Cost.** O(1) per operation and up to n extra items. Computing `min(items)` on demand is O(n) per call.
""",
      topics=[STK],
      followups=["How would you also support get_max?",
                 "Can you do it with O(1) extra space by storing differences from the minimum?",
                 "How would you build a queue that reports its minimum in O(1) amortised time?"],
      practice={"python": "dsa.stk.min_stack"}),
    S("queue_two_stacks", "coding", "beginner",
      "Implement a first in, first out queue using only two stacks, with `push`, `pop`, `peek` and `empty`. What is "
      "the cost of each operation?",
      """
Keep new items in `inbox` and older items in `outbox`. Move items across only when `outbox` is empty:

```python-norun
class MyQueue:
    def __init__(self):
        self.inbox, self.outbox = [], []

    def push(self, x):
        self.inbox.append(x)

    def _refill(self):
        if not self.outbox:
            while self.inbox:
                self.outbox.append(self.inbox.pop())

    def pop(self):
        self._refill()
        return self.outbox.pop()

    def peek(self):
        self._refill()
        return self.outbox[-1]

    def empty(self):
        return not self.inbox and not self.outbox
```

- Pouring `inbox` into `outbox` reverses it, so the oldest item ends on top.
- Refilling while `outbox` still has items would put newer items above older ones and break the order.
- `empty` must check both stacks.

**Cost.** Each item is pushed once, moved once and popped once, so n operations cost O(n): **O(1) amortised** per
operation. A single `pop` can be O(n) when it pours. If every operation must be O(1) in the worst case, use a
`collections.deque` or a circular buffer instead.
""",
      topics=[QUE],
      followups=["How would you implement a stack using one or two queues, and what does each operation cost?",
                 "Explain amortised O(1) with the accounting method for this queue.",
                 "How would you add get_min in O(1) amortised?"],
      practice={"python": "dsa.que.two_stack_queue"}),
    S("list_vs_deque", "comparison", "beginner",
      "A colleague's breadth-first search uses a Python list with `queue.pop(0)`. It is fine on small graphs but very "
      "slow on a graph with a million nodes. Explain why and compare the options.",
      """
**`list.pop(0)`** removes the front of a block of memory, so every remaining item moves one place left: O(m) for a
list of length m. Emptying a queue of n items costs n(n - 1)/2 moves, O(n^2). For n = 4000 that is 7,998,000 moves.

| Option | Dequeue | Enqueue | Notes |
|---|---|---|---|
| `list` with `pop(0)` | O(n) | O(1) amortised | quadratic overall |
| `list` with a moving front index | O(1) | O(1) amortised | never frees the front; memory grows |
| `collections.deque` | O(1) | O(1) | the standard choice |
| circular buffer | O(1) | O(1) (amortised if it grows) | fixed memory if the size is bounded |
| `queue.Queue` | O(1) | O(1) | thread-safe and blocking, slower for one thread |

**Fix:** `from collections import deque`, then `queue = deque([start])`, `queue.append(v)` and `queue.popleft()`. The
search becomes O(V + E) as intended.
""",
      topics=[QUE],
      followups=["When would a plain list with a head index be acceptable?",
                 "Why is indexing a deque in the middle O(n)?",
                 "What changes if several threads add work to the queue?"],
      practice={"python": "dsa.que.count_recent"}),
    S("next_greater", "coding", "intermediate",
      "For each value in an array, find the first value to its right that is strictly greater (or -1). Do it in "
      "O(n) and explain why the nested loop is not O(n^2).",
      """
Keep a stack of **indices** still waiting for an answer. Their values never increase from bottom to top.

```python-norun
def next_greater(a):
    out = [-1] * len(a)
    stack = []
    for i, x in enumerate(a):
        while stack and a[stack[-1]] < x:
            out[stack.pop()] = x      # x is the first greater value for this index
        stack.append(i)
    return out
```

**Why O(n).** Count the comparisons, not the loops. A true comparison pops an index, and each index is pushed once,
so there are at most n - 1 pops. A false comparison ends the inner loop, at most once per value. So there are at most
2n - 2 comparisons in all. Brute force looks right from every value: n(n - 1)/2 comparisons on a decreasing array.

**Variants.** Pop with `>` for next smaller; scan from the right and read the top after popping for previous or next
answers; store indices to return distances (days until a warmer day); loop `2n` times with `i % n` for a circular
array, pushing only on the first lap.
""",
      topics=[MST],
      followups=["How do you handle equal values if the question asks for greater or equal?",
                 "How would you find the next greater element in a circular array?",
                 "How would you count, for each value, how many subarrays have it as their minimum?"],
      practice={"python": "dsa.mono.days_until_warmer"}),
    S("largest_rectangle", "coding", "advanced",
      "Given bar heights of a histogram with bars of width 1, find the area of the largest rectangle under it in "
      "O(n).",
      """
The best rectangle has the height of its lowest bar j and stretches to the nearest lower bars on each side. An
**increasing** stack of bar indices finds both sides as bars are popped:

```python-norun
def largest_rectangle(h):
    best, stack = 0, []
    for i in range(len(h) + 1):
        x = h[i] if i < len(h) else 0          # a final 0 empties the stack
        while stack and h[stack[-1]] >= x:
            j = stack.pop()
            left = stack[-1] + 1 if stack else 0
            best = max(best, h[j] * (i - left))
        stack.append(i)
    return best
```

- Bar i is the right boundary of every bar it pops; the new top after a pop is the left boundary.
- With equal heights the first bar of a run gets too narrow a width, but the last bar of the run gets the full
  width, so the maximum is correct.
- Each bar is pushed and popped once: **O(n)** time, O(n) space. Brute force over all pairs of ends is O(n^2).

For `[2, 1, 5, 6, 2, 3]` the answer is 10 (height 5 over the bars 5 and 6).
""",
      topics=[MST],
      followups=["Use this to find the largest rectangle of 1s in a binary matrix.",
                 "How would you solve trapping rain water with a stack?",
                 "Can you find the left and right boundaries in two separate passes instead?"],
      practice={"python": "dsa.mono.largest_rectangle"}),
    S("longest_within_limit", "coding", "advanced",
      "Given a list of integers and a limit, find the length of the longest contiguous run in which the largest value "
      "minus the smallest value is at most the limit. Do it in O(n).",
      """
Use two pointers, and keep the window's maximum and minimum with **two monotonic deques** of indices: one whose
values fall from front to back (maximum at the front) and one whose values rise (minimum at the front).

```python-norun
from collections import deque

def longest_within(nums, limit):
    maxq, minq = deque(), deque()
    left = best = 0
    for right, x in enumerate(nums):
        while maxq and nums[maxq[-1]] <= x:
            maxq.pop()
        maxq.append(right)
        while minq and nums[minq[-1]] >= x:
            minq.pop()
        minq.append(right)
        while nums[maxq[0]] - nums[minq[0]] > limit:
            left += 1                       # shrink from the left
            if maxq[0] < left:
                maxq.popleft()
            if minq[0] < left:
                minq.popleft()
        best = max(best, right - left + 1)
    return best
```

- Both pointers only move forward, and each index enters and leaves each deque once: **O(n)** time, O(n) space in the
  worst case.
- Calling `max` and `min` on the window after every move is O(n) per step, O(n^2) in all; a sorted container gives
  O(n log n).
- For `[10, 1, 2, 4, 7, 2]` and limit 5 the answer is 4, the run `[2, 4, 7, 2]`.
""",
      topics=[MQU],
      followups=["Why is it enough to compare the two fronts after every move?",
                 "How would you return the run itself?",
                 "What changes if the limit applies to the sum instead of the spread?"],
      practice={"python": "dsa.mq.longest_within_limit"}),
    S("shortest_subarray_at_least", "coding", "advanced",
      "Given a list of integers that may be negative and a positive target T, find the length of the shortest "
      "non-empty contiguous run with sum at least T, or 0 if there is none. Why does the usual sliding window fail?",
      """
The grow-and-shrink window assumes that adding a value never lowers the sum. Negative values break that, so use
**prefix sums**: with p[0] = 0, the sum of `nums[i:j]` is p[j] - p[i]. Scan j and keep a deque of candidate starts
whose prefix values increase from front to back.

```python-norun
from collections import deque

def shortest_at_least(nums, t):
    p = [0]
    for x in nums:
        p.append(p[-1] + x)
    best, dq = len(nums) + 1, deque()
    for j in range(len(p)):
        while dq and p[j] - p[dq[0]] >= t:
            best = min(best, j - dq.popleft())   # later ends from this start are only longer
        while dq and p[dq[-1]] >= p[j]:
            dq.pop()                             # j is a later start with a sum at least as large
        dq.append(j)
    return best if best <= len(nums) else 0
```

- **Front pop is safe:** once start i reaches T at end j, any later end gives a longer run from i.
- **Back pop is safe:** if p[b] >= p[j] with b < j, then for every later end m, start j gives a sum at least as
  large over a shorter run.
- Each prefix index enters and leaves once: **O(n)** time and O(n) space, against O(n^2) for every start and end.

For `[2, -1, 2]` and T = 3 the answer is 3; for `[-5, 1, 6]` and T = 6 it is 1; for `[1, 2]` and T = 4 it is 0.
""",
      topics=[MQU],
      followups=["How does the answer change if every value is positive?",
                 "How would you return the run itself, not just its length?",
                 "How would you find the longest run with sum at most T instead?"],
      practice={"python": "dsa.mq.shortest_at_least"}),
]
