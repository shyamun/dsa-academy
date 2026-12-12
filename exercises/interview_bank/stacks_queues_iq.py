"""Interview questions for Stacks and Queues (linear_structures.stacks_queues.*)."""
from exercises.interview_bank import maker

S = maker("stacks_queues")
STK = "linear_structures.stacks_queues.stacks"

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
]
