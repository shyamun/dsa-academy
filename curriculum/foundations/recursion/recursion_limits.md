---
title: Recursion Limits and Iteration
level: intermediate
minutes: 50
runtime: 0
prerequisites: foundations.recursion.recursion_basics, foundations.recursion.recursion_patterns
visualizations: recursion_stack
exercises: dsa.recl.flatten_deep, dsa.recl.height, dsa.recl.postorder
---

## Learning Objectives

By the end of this lesson you will be able to:

- Explain Python's **recursion limit**, what `RecursionError` means, and why raising the limit is only a patch.
- Explain why Python does not eliminate **tail calls**, and turn a tail-recursive function into a loop.
- Replace the call stack with an **explicit stack**, keeping the same visiting order.
- Simulate work that happens **after** the recursive calls (post-order) with a marker on the stack.
- Replace deep memoised recursion with a **bottom-up** loop.

## Prerequisites

- [Recursion Basics](topic:foundations.recursion.recursion_basics): the call stack and one frame per active call.
- [Recursion Patterns](topic:foundations.recursion.recursion_patterns): linear and branching recursion, and
  memoisation.
- Python lists used as stacks: `append` pushes and `pop()` removes the last item, both \( O(1) \).

## Introduction

Recursion uses the call stack to remember unfinished work. Python keeps that stack small on purpose: a chain of
recursive calls that goes too deep stops with `RecursionError`. Inputs from the real world are often deep enough to
hit it: a linked list of 10,000 nodes, a tree that has become a long path, a nested document produced by another
program.

This lesson shows where the limit is, why a tail call does not help in Python, and the standard ways to remove
recursion: a loop for tail calls, an explicit stack for everything else, and a bottom-up table for memoised
recursion.

## Why This Concept Exists

Every active call needs a frame, and frames take memory. Without a limit, a function with a missing base case would
use memory until the program crashed. Python's limit turns that crash into an exception you can see and handle.

The price is that correct recursive code can fail on large but legitimate inputs. A recursive function whose depth
grows with the input size, such as walking a list one item per call, works in tests and fails in production. Knowing
how to convert recursion to iteration is how you keep the clear recursive design and still handle any input size.

## Detailed Explanation

### The recursion limit

`sys.getrecursionlimit()` returns the maximum depth of the Python call stack, 1000 by default. Every frame counts,
including the frames of the code that called your function, so a bottomless recursion stops a little before 1000
of its own calls.

Hidden frames count too. In

```python-norun
def nested_sum(item):
    if isinstance(item, list):
        return sum(nested_sum(x) for x in item)
    return item
```

the generator expression runs in a frame of its own, so every level of nesting costs **two** frames. The program
below measures this and finds that nesting 300 levels deep works while 600 fails, well below the limit of 1000.

### Raising the limit

`sys.setrecursionlimit(n)` raises the limit, and for depths of a few thousand it works. It is a patch, for three
reasons:

1. The input can always be deeper than the new limit.
2. A high limit can let deep recursion inside C code (such as printing a very deeply nested list) overflow the
   operating system's stack, which crashes the interpreter instead of raising an exception.
3. It changes a global setting for the whole program, so restore it afterwards with `try` / `finally`.

### No tail-call elimination

A call is a **tail call** when it is the very last thing a function does, with nothing left to compute afterwards:

```python-norun
def sum_to(n):                       # not a tail call: n + ... runs after the call returns
    return 0 if n == 0 else n + sum_to(n - 1)

def sum_acc(n, acc=0):               # a tail call: the result is returned unchanged
    return acc if n == 0 else sum_acc(n - 1, acc + n)
```

Some languages reuse the current frame for a tail call, so `sum_acc` would run in constant stack space. CPython does
not. Its designers chose to keep one frame per call so that tracebacks show every call. Both functions above fail
for \( n = 5000 \) with the default limit.

The good news is that a tail-recursive function converts into a loop **mechanically**:

1. The base-case test, negated, becomes the `while` condition.
2. The arguments of the tail call become assignments to the parameters.
3. The base-case result is returned after the loop.

```python-norun
def sum_loop(n):
    acc = 0
    while n != 0:
        n, acc = n - 1, acc + n
    return acc
```

### An explicit stack

Recursion that is not a tail call needs somewhere to keep the unfinished work. The call stack did that; a Python list
can do it instead. Push the work you would have recursed on, and pop it in a loop:

```python-norun
def nested_sum_stack(item):
    total, stack = 0, [item]
    while stack:
        x = stack.pop()
        if isinstance(x, list):
            stack.extend(x)          # push the children instead of calling on them
        else:
            total += x
    return total
```

The list can hold millions of entries, because it lives in ordinary memory, not on the call stack. The program sums
a list nested 100,000 levels deep this way.

**Order matters when the result is a sequence.** A stack is last-in, first-out. To visit children left to right,
push them **right to left**, so the leftmost child is popped first. For a tree node `(value, left, right)`, push
`right` and then `left`. This gives exactly the pre-order (node, left, right) of the recursive version.

### Work after the calls: the marker trick

In post-order (left, right, then the node), the node's own work happens **after** its recursive calls return. A
recursive frame remembers that it still has to do something. To copy that, push the node back with a flag before
pushing its children:

```python-norun
stack = [(root, False)]
while stack:
    node, children_done = stack.pop()
    if node is None:
        continue
    if children_done:
        out.append(node[0])                   # the work after the calls
    else:
        stack.append((node, True))            # come back here later
        stack.append((node[2], False))        # right child
        stack.append((node[1], False))        # left child, popped first
```

Each node is pushed twice: once to expand it and once to finish it. This is the general recipe: any recursive
function can be turned into a loop by storing, on your own stack, what each frame would have remembered.

### Bottom-up instead of memoised recursion

Memoised recursion computes each value once, but it still goes about \( n \) calls deep before the first value is
stored. `fib_memo(10000)` fails with the default limit. Computing the values in increasing order needs no recursion
at all, because each value only depends on smaller ones that are already known:

```python-norun
def fib_bottom_up(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
```

This is **bottom-up dynamic programming**. It uses \( O(n) \) time and, here, \( O(1) \) extra space.

## Intuition

The call stack is a to-do list that Python keeps for you, with a fixed length. When you write the loop yourself, you
keep the to-do list in a Python list instead, and it can be as long as memory allows.

Each entry on your list must say everything the frame would have remembered: which node or sub-list to work on and,
if work remains after the children, a note to come back. A tail call needs no entry at all, because nothing is left
to remember. That is why it turns into a plain loop.

## Mathematical Foundation

Let \( D \) be the deepest chain of nested calls a recursive function makes on an input, and \( L \) the recursion
limit. The function runs only if

$$ D + D_0 \le L $$

where \( D_0 \) is the number of frames already on the stack when it starts. If each level of the recursion uses
\( k \) frames (two for the generator version of `nested_sum`), a structure nested \( d \) levels deep needs
\( D = k d \).

**Depth of common recursions** on \( n \) items:

$$ D_{\mathrm{chain}} = n, \qquad D_{\mathrm{halving}} = \lceil \log_2 n \rceil + 1, \qquad D_{\mathrm{tree}} = h $$

where \( h \) is the height of the tree. A balanced tree has height about \( \log_2 n \), but a degenerate tree,
one long path, has height \( n \).

**An explicit stack uses the same amount of memory, in a different place.** For depth-first traversal the stack holds
at most the current path plus the waiting siblings, \( O(h) \) for a binary tree. The difference is that list memory
is limited only by RAM.

## Mathematical Derivation

**Why the tail-call conversion is correct.** Write the tail-recursive function as

$$ f(x) = \begin{cases} r(x) & \mathrm{if}\ b(x) \\ f(g(x)) & \mathrm{otherwise} \end{cases} $$

If \( b(x) \) is false, the answer for \( x \) is the answer for \( g(x) \). Applying this repeatedly, the answer
for \( x \) equals the answer for \( g^m(x) \), where \( m \) is the first step with \( b(g^m(x)) \) true. The loop
`while not b(x): x = g(x)` computes exactly \( g^m(x) \), then returns \( r(x) \). Nothing from the earlier calls is
needed, so no stack is needed.

For `sum_acc`, \( x = (n, \mathrm{acc}) \), \( g(n, \mathrm{acc}) = (n-1, \mathrm{acc}+n) \), and the loop leaves
\( \mathrm{acc} = n + (n-1) + \dots + 1 = n(n+1)/2 \): 12,502,500 for \( n = 5000 \).

**Why pushing the right child first keeps pre-order.** After a node is popped and output, its two children are
pushed, left on top. Everything pushed while handling the left subtree sits above the right child, so the whole left
subtree is popped and output before the right child is. By induction on the size of the subtree, the stack version
outputs node, left subtree, right subtree: the recursive order.

## Diagrams

The tree used in the program, with its pre-order and post-order:

```text
            A
          /   \
         B     C
        / \     \
       D   E     F

pre-order  (node, left, right): A B D E C F
post-order (left, right, node): D E B F C A
```

The explicit stack during post-order, with `+` marking "children done" entries (top of stack on the right):

```text
pop (A)    push A+, C, B        stack: A+ C B
pop (B)    push B+, E, D        stack: A+ C B+ E D
pop (D)    push D+              stack: A+ C B+ E D+
pop D+     output D             stack: A+ C B+ E
pop (E)    push E+  ...         output E, then B
pop (C)    push C+, F           ...   output F, then C, then A
```

(Empty children are pushed too and popped at once; they are left out here.)

## Python Implementation

The program finds the recursion limit, shows that a tail call does not avoid it, converts the tail call into a loop,
raises the limit temporarily, measures the frames per level of a nested-list sum, sums deeply nested lists with an
explicit stack, reproduces pre-order and post-order with a stack, and replaces memoised recursion with a bottom-up
loop.

```python
import sys

# 1. Python limits how deep the call stack may grow.
print("default recursion limit:", sys.getrecursionlimit())

def depth_reached():
    reached = 0
    def go(n):
        nonlocal reached
        reached = n
        go(n + 1)
    try:
        go(1)
    except RecursionError:
        pass
    return reached

d = depth_reached()
print("a bottomless recursion stops with RecursionError; depth reached is just under the limit:",
      sys.getrecursionlimit() - 50 < d < sys.getrecursionlimit())

# 2. No tail-call elimination: the recursive call being the last step does not help.
def sum_to(n):                       # not a tail call: + happens after the call returns
    return 0 if n == 0 else n + sum_to(n - 1)

def sum_acc(n, acc=0):               # a tail call: nothing is left to do after it returns
    return acc if n == 0 else sum_acc(n - 1, acc + n)

for f in (sum_to, sum_acc):
    try:
        f(5000)
        print(f"{f.__name__}(5000): finished")
    except RecursionError:
        print(f"{f.__name__}(5000): RecursionError")

# 3. A tail call converts mechanically into a loop: update the arguments and go round again.
def sum_loop(n):
    acc = 0
    while n != 0:                    # the base-case test, negated
        n, acc = n - 1, acc + n      # the arguments of the tail call
    return acc

print("sum_loop(5000) =", sum_loop(5000), "| sum_loop(10**6) =", sum_loop(10 ** 6))

# 4. Raising the limit works for moderate depths, but it is a patch, not a fix.
old = sys.getrecursionlimit()
sys.setrecursionlimit(6000)
try:
    print("with the limit at 6000: sum_to(5000) =", sum_to(5000))
finally:
    sys.setrecursionlimit(old)       # always put it back
print("limit restored:", sys.getrecursionlimit() == old)

# 5. An explicit stack replaces the call stack: nested lists of any depth.
def nested_sum_recursive(item):
    if isinstance(item, list):
        return sum(nested_sum_recursive(x) for x in item)
    return item

def nested_sum_stack(item):
    total = 0
    stack = [item]                   # work still to do
    while stack:
        x = stack.pop()
        if isinstance(x, list):
            stack.extend(x)          # push the children instead of calling on them
        else:
            total += x
    return total

def deep(n):                         # [1, [1, [1, ... ]]] nested n levels
    item = []
    for _ in range(n):
        item = [1, item]
    return item

import inspect
frames = []
def nested_frames(item):
    if isinstance(item, list):
        return sum(nested_frames(x) for x in item)
    frames.append(len(inspect.stack(0)))
    return item
nested_frames(deep(1)); one = frames[-1]
nested_frames(deep(2)); two = frames[-1]
print("frames added per nesting level by nested_sum_recursive:", two - one)

small = [1, [2, [3, 4], []], 5]
print("small list:", nested_sum_recursive(small), nested_sum_stack(small))
for n in (300, 600, 100000):
    data = deep(n)
    try:
        r = nested_sum_recursive(data)
    except RecursionError:
        r = "RecursionError"
    print(f"nesting depth {n}: recursive -> {r} | explicit stack -> {nested_sum_stack(data)}")

import json
try:
    json.dumps(deep(100000))
    print("json.dumps of the 100000-deep list: finished")
except RecursionError:
    print("json.dumps of the 100000-deep list: RecursionError (the library recurses too)")

# 6. Keeping the same order: push children in reverse so the leftmost is popped first.
tree = ("A", ("B", ("D", None, None), ("E", None, None)), ("C", None, ("F", None, None)))

def preorder_recursive(node, out):
    if node is not None:
        value, left, right = node
        out.append(value)
        preorder_recursive(left, out)
        preorder_recursive(right, out)
    return out

def preorder_stack(root):
    out, stack = [], [root]
    while stack:
        node = stack.pop()
        if node is not None:
            value, left, right = node
            out.append(value)
            stack.append(right)      # pushed first, popped last
            stack.append(left)
    return out

print("preorder recursive:", "".join(preorder_recursive(tree, [])), "| with a stack:", "".join(preorder_stack(tree)))

# 7. Work after the calls (post-order): mark each node "visit children" or "now emit".
def postorder_recursive(node, out):
    if node is not None:
        value, left, right = node
        postorder_recursive(left, out)
        postorder_recursive(right, out)
        out.append(value)
    return out

def postorder_stack(root):
    out, stack = [], [(root, False)]
    while stack:
        node, children_done = stack.pop()
        if node is None:
            continue
        value, left, right = node
        if children_done:
            out.append(value)                    # the work after the recursive calls
        else:
            stack.append((node, True))           # come back to this node later
            stack.append((right, False))
            stack.append((left, False))
    return out

print("postorder recursive:", "".join(postorder_recursive(tree, [])), "| with a stack:", "".join(postorder_stack(tree)))

chain = None
for i in range(50000):                           # a "tree" that is one long path
    chain = (i, chain, None)
print("postorder of a 50000-node path, first and last values:", postorder_stack(chain)[0], postorder_stack(chain)[-1])

# 8. Memoised recursion is still deep; bottom-up iteration fills the same table without recursion.
def fib_memo(n, memo=None):
    if memo is None:
        memo = {}
    if n < 2:
        return n
    if n not in memo:
        memo[n] = fib_memo(n - 1, memo) + fib_memo(n - 2, memo)
    return memo[n]

def fib_bottom_up(n):
    a, b = 0, 1                      # F(0), F(1)
    for _ in range(n):
        a, b = b, a + b
    return a

for n in (500, 10000):
    try:
        m = f"{len(str(fib_memo(n)))} digits"
    except RecursionError:
        m = "RecursionError"
    print(f"F({n}): memoised recursion -> {m} | bottom-up -> {len(str(fib_bottom_up(n)))} digits")
```

Output of this program:

```text
default recursion limit: 1000
a bottomless recursion stops with RecursionError; depth reached is just under the limit: True
sum_to(5000): RecursionError
sum_acc(5000): RecursionError
sum_loop(5000) = 12502500 | sum_loop(10**6) = 500000500000
with the limit at 6000: sum_to(5000) = 12502500
limit restored: True
frames added per nesting level by nested_sum_recursive: 2
small list: 15 15
nesting depth 300: recursive -> 300 | explicit stack -> 300
nesting depth 600: recursive -> RecursionError | explicit stack -> 600
nesting depth 100000: recursive -> RecursionError | explicit stack -> 100000
json.dumps of the 100000-deep list: RecursionError (the library recurses too)
preorder recursive: ABDECF | with a stack: ABDECF
postorder recursive: DEBFCA | with a stack: DEBFCA
postorder of a 50000-node path, first and last values: 0 49999
F(500): memoised recursion -> 105 digits | bottom-up -> 105 digits
F(10000): memoised recursion -> RecursionError | bottom-up -> 2090 digits
```

## Step-by-Step Code Explanation

1. **The limit.** `sys.getrecursionlimit()` prints 1000. A bottomless recursion stops with `RecursionError` a little
   below that, because the frames below it on the stack count too. The program checks this with a wide margin
   instead of printing the exact depth, which depends on how the program is started.
2. **No tail-call elimination.** Both `sum_to(5000)` and the tail-recursive `sum_acc(5000)` fail.
3. **`sum_loop`** is `sum_acc` converted mechanically. It handles 5000 and \( 10^6 \) with no stack growth.
4. **Raising the limit** to 6000 lets `sum_to(5000)` finish. The `finally` block restores the old limit.
5. **Frames per level.** `nested_frames` counts the stack frames at its innermost value for nesting depths 1 and 2.
   The difference is 2: one frame for the function and one for its generator expression.
6. **The explicit stack.** Both versions give 15 for the small list. The recursive version works at depth 300 and
   fails at 600 (600 levels need about 1200 frames); the stack version also handles 100,000 levels. `json.dumps`
   fails on that 100,000-level list, because the library recurses too.
7. **Pre-order with a stack** pushes the right child before the left one and gives `ABDECF`, the same as the
   recursive version.
8. **Post-order with a stack** pushes each node back with a flag and gives `DEBFCA`, the same as the recursive version.
   It also handles a 50,000-node path.
9. **Bottom-up.** Memoised `fib_memo(500)` and the loop agree on 105 digits. At 10,000 the memoised recursion fails,
   while the loop returns a number with 2090 digits.

## Practical Examples

**Example 1: a long linked list.** Printing or summing a linked list recursively, one node per call, fails at about a
thousand nodes. A `while node is not None:` loop handles any length. Linked lists are covered in the Linear
Structures domain.

**Example 2: depth-first search on a big graph.** Recursive DFS on a graph with a long path, such as a maze of
10,000 cells, raises `RecursionError`. The iterative version with a stack of vertices is the standard fix, and many
graph libraries implement it that way.

**Example 3: parsing untrusted input.** A recursive parser can be crashed by a document with thousands of nested
brackets. Either convert the parser to an explicit stack or check the nesting depth and reject the input above a
fixed limit.

## Real-World Applications

- **Standard library tools.** `json.dumps` and `copy.deepcopy` recurse over nested data, so a list nested
  100,000 levels deep makes them raise `RecursionError`. Code that accepts nested data from outside checks its
  depth first.
- **Graph and tree libraries** often implement depth-first search and tree traversals with explicit stacks for the
  same reason.
- **Interpreters and virtual machines** turn recursive evaluation into loops over their own stack of frames, which
  is exactly the transformation in this lesson.
- **Dynamic programming in production code** is usually written bottom-up, both to avoid the depth limit and to
  avoid the overhead of function calls.

## Common Mistakes

1. **Raising the limit to a huge value as a fix.** It hides the problem until a deeper input arrives, and can crash
   the interpreter. Convert the recursion instead.
2. **Expecting tail recursion to save stack space.** CPython keeps a frame for every call, tail call or not.
3. **Forgetting that hidden frames count.** Generator expressions, decorators and helper functions each add frames,
   so the real depth can be several times the recursion depth you counted.
4. **Pushing children in the natural order.** A stack reverses them. Push right before left (or reverse the list of
   children) to keep left-to-right order.
5. **Doing post-order work when a node is first popped.** That produces pre-order. Push the node back with a marker
   and do the work when the marker is popped.
6. **Popping from the front of a list.** `stack.pop(0)` is \( O(n) \) and turns the traversal quadratic. Use `pop()`
   for a stack, or `collections.deque` for a queue.

## Limitations

- **Readability.** The explicit-stack version of a complex recursion, with several kinds of entries, is harder to
  read and to get right than the recursive version. Keep the recursion when the depth is known to be small, such as
  \( \log_2 n \) in divide and conquer or a balanced tree.
- **Memory is still used.** An explicit stack removes the depth limit, not the memory cost: a deep traversal still
  holds \( O(\mathrm{depth}) \) entries.
- **Bottom-up needs an order.** Converting memoised recursion to a loop requires knowing an order in which every
  value's sub-problems are computed first. For some problems, only part of the table is ever needed, and top-down
  memoisation computes less.

## Comparison with Related Concepts

| Approach | Depth limit | Extra memory | When to use |
|---|---|---|---|
| Plain recursion | Yes, about 1000 frames | \( O(\mathrm{depth}) \) frames | Depth known to be small |
| Raised recursion limit | Yes, a higher one | \( O(\mathrm{depth}) \) frames | Quick scripts with moderate depth |
| Loop (from a tail call) | No | \( O(1) \) | Tail-recursive functions |
| Explicit stack | No | \( O(\mathrm{depth}) \) list entries | Deep trees, graphs, nested data |
| Bottom-up table | No | Table size, often reducible | Memoised recursion on numbers |

**Explicit stack and queue.** Replacing the stack with a queue (`collections.deque`, `popleft`) changes depth-first
order into breadth-first, level-by-level order. Both visit every node once.

## Interview Questions

1. **What happens if you call a recursive function on a 10,000-node linked list in Python?** With the default limit
   of 1000, it raises `RecursionError`. Use a loop, which needs no stack at all for a list.
2. **Does writing the function tail-recursively help?** Not in CPython, which does not eliminate tail calls. A tail
   call does, however, convert directly into a `while` loop.
3. **How do you do an iterative post-order traversal?** Push each node with a flag. When it is popped unexpanded,
   push it back marked as expanded, then the right child, then the left child. Output a node when its marked entry
   is popped. Alternatively, collect node, right, left with a plain stack and reverse the result.
4. **Is it safe to call `sys.setrecursionlimit(10**6)`?** No. It can let C-level recursion overflow the process
   stack and crash the interpreter, and a deeper input still fails. Prefer an iterative algorithm.

## Mini Assignment

1. Find the largest \( n \) for which `sum_to(n)` succeeds on your machine, by catching `RecursionError` in a loop.
   Compare it with `sys.getrecursionlimit()` and explain the difference.
2. Convert `digit_sum` from the previous lesson into a loop using the three-step tail-call recipe (first make it
   tail-recursive with an accumulator).
3. Write an iterative in-order traversal (left, node, right) of the tuple trees from this lesson, and check it against
   the recursive version on a full tree of height 10.
4. Write `fib_memo` with `functools.lru_cache` and find the smallest \( n \) at which it fails. Then fill a list
   `table[0..n]` bottom-up instead.

## Summary

- Python limits the call stack, 1000 frames by default; going deeper raises `RecursionError`.
- Every frame counts, including hidden ones: a generator expression doubles the frames per level of `nested_sum`.
- Raising the limit with `sys.setrecursionlimit` is a patch for moderate depths, never a fix.
- CPython does not eliminate tail calls, but a tail call converts mechanically into a loop.
- Any recursion can become a loop with an **explicit stack** that stores what each frame remembered; push children in
  reverse to keep their order, and push a marker to do work after the children.
- Memoised recursion becomes a **bottom-up** loop when values can be computed in increasing order.

## Further Reading

- The Python documentation, *sys.getrecursionlimit* and *sys.setrecursionlimit*, and the description of
  `RecursionError` in *Built-in Exceptions*.
- Harold Abelson and Gerald Jay Sussman, *Structure and Interpretation of Computer Programs*, 2nd edition, Section
  1.2.1 (recursive and iterative processes).
- Donald E. Knuth, *The Art of Computer Programming*, Volume 1, Section 2.3.1 (traversing binary trees, including
  traversal with an explicit stack).
- Robert Sedgewick and Kevin Wayne, *Algorithms*, 4th edition, Section 4.1 (depth-first search on graphs).
