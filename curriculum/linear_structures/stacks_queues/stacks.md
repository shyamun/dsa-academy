---
title: Stacks
level: beginner
minutes: 40
runtime: 0
prerequisites: linear_structures.arrays_strings.arrays, foundations.recursion.recursion_basics
exercises: dsa.stk.decode_string, dsa.stk.min_stack, dsa.stk.asteroids
---

## Learning Objectives

By the end of this lesson you will be able to:

- Use a Python list as a stack, with `append`, `pop` and `[-1]`, each O(1) (amortised for `append`).
- Check that brackets are balanced in one pass, and explain why counting each kind of bracket is not enough.
- Evaluate a postfix expression, and turn an ordinary (infix) expression into postfix with the shunting-yard
  algorithm.
- Keep extra information on a stack, such as the current minimum, without making any operation slower.
- Build undo and redo from two stacks, and spot problems where "the most recent unfinished thing" decides what
  happens next.

## Prerequisites

- [Arrays and Dynamic Arrays](topic:linear_structures.arrays_strings.arrays): why `append` and `pop()` at the end of
  a list are O(1).
- [Recursion Basics](topic:foundations.recursion.recursion_basics): the call stack, which is a stack of frames.

## Introduction

A **stack** is a collection where you can only reach the item added most recently. Adding is called **push**,
removing is called **pop**, and looking at the top item without removing it is called **peek**. The rule is
**last in, first out** (LIFO): a pile of plates, where you take the top plate first.

Python has no separate stack type because a list already does the job. The end of the list is the top:

- `stack.append(x)` pushes,
- `stack.pop()` pops and returns the top item,
- `stack[-1]` peeks,
- `if stack:` checks whether it is empty.

All four are O(1). Popping from an empty list raises `IndexError`, so check first.

## Why This Concept Exists

Many problems have a nested shape: brackets inside brackets, function calls inside function calls, an edit made
after another edit. In each case the **innermost, most recent** unfinished thing must be finished first. A stack
keeps exactly those unfinished things in order, with the one you need on top.

The alternative is usually to search again. Checking brackets by deleting `()` pairs until nothing changes works,
but each pass scans the whole string. For 4000 nested pairs the program counted 47,996,000 characters scanned,
against 8000 reads for the stack: about 6000 times more work.

## Detailed Explanation

### Balanced brackets

Read the string from left to right.

- An opening bracket `(`, `[` or `{` is pushed.
- A closing bracket must match the opening bracket on **top** of the stack. If the stack is empty or the top is a
  different kind, the string is not balanced. Otherwise pop.
- At the end the stack must be empty. Anything left is an opener that was never closed.

Other characters are ignored, so `a[b(c)d]e` is balanced. The program also reports where the problem is: in
`([)]` the `)` at index 2 does not match the `[` on top. Counting each kind separately is not enough: `([)]` has
one of each opener and closer, so counting says it is fine, but the stack shows that the brackets cross.

The stack size at any moment is the current nesting depth, so the largest size reached is the maximum depth: 5 for
`{{{[()]}}}`. Because the loop uses a list and not recursion, 100,000 levels deep is no problem.

### Postfix expressions

In **postfix** notation (also called reverse Polish notation), an operator comes after its two operands: `3 4 +`
means 3 + 4. Postfix needs no brackets and no precedence rules, and a stack evaluates it in one pass:

- a number is pushed;
- an operator pops two numbers, applies itself and pushes the result.

The first number popped is the **right** operand. `7 2 -` pops 2, then 7, and pushes 7 − 2 = 5. Getting the order
wrong gives −5. At the end exactly one number must remain.

`5 1 2 + 4 * + 3 -` is 5 + (1 + 2) × 4 − 3 = 14, and the stack never holds more than 3 numbers. Division in the
program rounds toward zero, so `7 -2 /` gives −3, not the −4 that Python's `//` gives.

### From infix to postfix: the shunting-yard algorithm

Edsger Dijkstra's shunting-yard algorithm turns ordinary infix notation into postfix with a stack of operators:

- A number goes straight to the output.
- `(` is pushed. `)` pops operators to the output until the matching `(`, which is dropped.
- An operator first pops to the output every operator on top of the stack that must be done before it: one with
  higher precedence, or equal precedence when the new operator is **left-associative**. Then it is pushed.
- At the end, pop every remaining operator to the output.

So `3 + 4 * 2` becomes `3 4 2 * +` (multiply first), and `8 - 3 - 2` becomes `8 3 - 2 -`, which evaluates to 3
because subtraction is done from the left. Powers are **right-associative**: `2 ^ 3 ^ 2` means 2 ^ (3 ^ 2), so the
algorithm does not pop the first `^` and the result is `2 3 2 ^ ^`.

### Extra information on a stack: the minimum

Suppose you also need the smallest item on the stack at any moment. Scanning the stack costs O(n). Instead, keep a
second stack `mins` whose top is always the current minimum:

- on push, also push onto `mins` when the new item is **less than or equal to** the current minimum;
- on pop, also pop `mins` when the item removed equals its top.

Every operation stays O(1). The `<=` matters: in the program 3 is pushed twice, so `mins` holds 3 twice, and after
one 3 is popped the minimum is still 3. With `<` the second 3 would not be recorded, and popping the first copy would
wrongly remove 3 from `mins`.

### Undo and redo

An editor keeps two stacks of earlier states:

- **Edit:** push the current state onto `undo`, then clear `redo`, because the old future no longer follows.
- **Undo:** push the current state onto `redo` and pop the previous state from `undo`.
- **Redo:** the mirror image.

The program types three pieces of text, undoes twice, redoes once and then types again. The new typing clears the
redo stack, so the last redo does nothing.

## Intuition

A stack is a pile of plates. You put clean plates on top and take plates from the top, so the plate at the bottom
waits until every plate above it has gone.

For brackets, think of each opening bracket as a promise: "I will be closed". The promise made last must be kept
first. The stack is the list of promises still open, newest on top.

## Mathematical Foundation

With a Python list, `pop()` and `[-1]` are O(1) and `append` is O(1) amortised: n pushes cost O(n) in total even
though a few of them copy the list to a bigger array.

In the bracket check, each character is pushed at most once and popped at most once, so a string of length n costs
at most n pushes, n pops and O(n) time. The extra space is the maximum depth d, at most n/2 for a balanced string.

Deleting innermost pairs again and again instead, on d nested pairs `((…))`, scans

$$ \sum_{j=1}^{d} (6j - 4) = 3d^2 - d $$

characters (three `replace` calls a pass, d passes that change something, and one final pass on the empty string),
which is \( \Theta(n^2) \) for n = 2d.

The number of balanced strings of n pairs of one kind of bracket is the **Catalan number**

$$ C_n = \frac{1}{n+1}\binom{2n}{n} $$

so 1, 2, 5, 14, 42, 132 for n = 1 to 6, out of \( 4^n \) strings of that length.

## Mathematical Derivation

**Replacing pairs.** Take d nested pairs, length 2d. In each pass the first `replace("()", "")` scans the whole
string and removes exactly one pair (the only `()` is in the middle). The next two calls scan the shorter string of
length 2d − 2. So a pass on length 2j scans 2j + 2(2j − 2) = 6j − 4 characters and leaves length 2(j − 1). The
passes for j = d, d − 1, …, 1 add up to

$$ \sum_{j=1}^{d}(6j - 4) = 6\cdot\frac{d(d+1)}{2} - 4d = 3d^2 - d. $$

The last pass sees the empty string and scans nothing. For d = 4000 that is 48,000,000 − 4000 = 47,996,000, the
number the program counted. The stack reads each of the 2d characters once.

**The stack check is correct.** A string is balanced exactly when every closing bracket closes the most recent
unclosed opener of the same kind, and no opener is left at the end. The stack holds the unclosed openers in the order
they were opened, so its top is always the most recent one. The loop checks exactly these two conditions.

**Postfix evaluation.** After reading a complete sub-expression, the stack has exactly one more item than before
it. That is true for a number, and an operator pops two complete sub-expressions and pushes one result. So a valid
expression leaves exactly one item, and a stack that is too short for an operator, or holds more than one item at
the end, means the expression was malformed.

## Diagrams

The stack while checking `([]{()})`, top on the right:

```text
read (   [(
read [   [( [
read ]   [(          ] matches [ on top: pop
read {   [( {
read (   [( { (      depth 3, the maximum
read )   [( {
read }   [(
read )   []          empty at the end: balanced
```

Checking `([)]`:

```text
read (   [(
read [   [( [
read )   top is [, not (: not balanced, problem at index 2
```

Evaluating `5 1 2 + 4 * + 3 -`:

```text
5     [5]
1     [5, 1]
2     [5, 1, 2]
+     [5, 3]        1 + 2
4     [5, 3, 4]
*     [5, 12]       3 * 4
+     [17]          5 + 12
3     [17, 3]
-     [14]          17 - 3  (the first item popped is the right operand)
```

Shunting-yard on `3 + 4 * 2`:

```text
token   output        operator stack
3       3             []
+       3             [+]
4       3 4           [+]
*       3 4           [+, *]     * binds tighter than +, so + stays
2       3 4 2         [+, *]
end     3 4 2 * +     []
```

## Python Implementation

The program uses a list as a stack, checks brackets, evaluates postfix expressions, converts infix to postfix,
keeps a running minimum, builds undo and redo, and counts how much work the "delete pairs until nothing changes"
method does compared with a stack.

```python
from itertools import product
from math import comb

print("1. A Python list as a stack: push with append, pop with pop()")
stack = []
for x in ("a", "b", "c"):
    stack.append(x)
    print(f"   push {x!r:4} -> {stack}")
while stack:
    top = stack[-1]
    print(f"   peek {top!r}, pop {stack.pop()!r:4} -> {stack}")
try:
    stack.pop()
except IndexError as e:
    print("   pop on an empty stack raises IndexError:", e)

print()
print("2. Balanced brackets")
PAIRS = {")": "(", "]": "[", "}": "{"}


def check_brackets(s):
    """Return (True, max depth) if every bracket is closed in the right order, else (False, index of the problem)."""
    stack, depth = [], 0
    for i, ch in enumerate(s):
        if ch in "([{":
            stack.append((ch, i))
            depth = max(depth, len(stack))
        elif ch in PAIRS:
            if not stack or stack[-1][0] != PAIRS[ch]:
                return False, i                    # wrong or missing opener
            stack.pop()
    if stack:
        return False, stack[-1][1]                  # an opener that was never closed
    return True, depth


for s in ("([]{()})", "([)]", "((()", "())", "", "a[b(c)d]e", "{" * 3 + "[()]" + "}" * 3):
    ok, info = check_brackets(s)
    print(f"   {s!r:16} balanced = {ok!s:5} " + (f"max depth = {info}" if ok else f"problem at index {info}"))
counts_only = "([)]".count("(") == "([)]".count(")") and "([)]".count("[") == "([)]".count("]")
print("   counting each kind alone says '([)]' is fine:", counts_only, "| the stack says:", check_brackets("([)]")[0])
deep = "(" * 100000 + ")" * 100000
print("   100,000 levels deep:", check_brackets(deep), "(a loop with a list stack has no recursion limit)")
for n in range(1, 7):
    count = sum(check_brackets("".join(p))[0] for p in product("()", repeat=2 * n))
    print(f"   balanced strings of {n} pairs: {count:3} of {2 ** (2 * n):4}, Catalan number C({n}) = {comb(2 * n, n) // (n + 1)}")

print()
print("3. Evaluating postfix (reverse Polish) expressions")


def eval_rpn(tokens):
    stack, peak = [], 0
    for tok in tokens:
        if tok in ("+", "-", "*", "/"):
            b = stack.pop()                         # the right operand is on top
            a = stack.pop()
            if tok == "+":
                stack.append(a + b)
            elif tok == "-":
                stack.append(a - b)
            elif tok == "*":
                stack.append(a * b)
            else:
                q = abs(a) // abs(b)               # divide, rounding toward zero
                stack.append(q if (a < 0) == (b < 0) else -q)
        else:
            stack.append(int(tok))
        peak = max(peak, len(stack))
    assert len(stack) == 1, "malformed expression"
    return stack[0], peak


for expr in ("3 4 +", "5 1 2 + 4 * + 3 -", "2 3 4 * +", "2 3 + 4 *", "7 2 -", "7 -2 /", "10 6 9 3 + -11 * / * 17 + 5 +"):
    value, peak = eval_rpn(expr.split())
    print(f"   {expr:32} = {value:4}   (stack never held more than {peak})")

print()
print("4. Infix to postfix with the shunting-yard algorithm")
PREC = {"+": 1, "-": 1, "*": 2, "/": 2, "^": 3}
RIGHT = {"^"}


def to_postfix(tokens):
    out, ops = [], []
    for tok in tokens:
        if tok == "(":
            ops.append(tok)
        elif tok == ")":
            while ops[-1] != "(":
                out.append(ops.pop())
            ops.pop()                               # discard the "("
        elif tok in PREC:
            while (ops and ops[-1] != "(" and
                   (PREC[ops[-1]] > PREC[tok] or (PREC[ops[-1]] == PREC[tok] and tok not in RIGHT))):
                out.append(ops.pop())
            ops.append(tok)
        else:
            out.append(tok)
    while ops:
        out.append(ops.pop())
    return out


for expr in ("3 + 4 * 2", "( 3 + 4 ) * 2", "8 - 3 - 2", "2 ^ 3 ^ 2", "( 1 + 2 ) * ( 3 + 4 ) - 5"):
    print(f"   {expr:26} -> {' '.join(to_postfix(expr.split()))}")
print("   8 - 3 - 2 evaluates to", eval_rpn(to_postfix("8 - 3 - 2".split()))[0],
      "| ( 1 + 2 ) * ( 3 + 4 ) - 5 evaluates to", eval_rpn(to_postfix("( 1 + 2 ) * ( 3 + 4 ) - 5".split()))[0])

print()
print("5. A stack that also reports its minimum in O(1)")


class MinStack:
    def __init__(self):
        self.items = []
        self.mins = []                              # mins[-1] is the minimum of everything on the stack

    def push(self, x):
        self.items.append(x)
        if not self.mins or x <= self.mins[-1]:     # <= keeps a copy for each equal minimum
            self.mins.append(x)

    def pop(self):
        x = self.items.pop()
        if x == self.mins[-1]:
            self.mins.pop()
        return x

    def get_min(self):
        return self.mins[-1]


ms = MinStack()
for x in (5, 3, 7, 3, 8, 1):
    ms.push(x)
    print(f"   push {x}: stack {ms.items}, min {ms.get_min()}, mins {ms.mins}")
for _ in range(4):
    x = ms.pop()
    print(f"   pop  {x}: stack {ms.items}, min {ms.get_min()}, mins {ms.mins}")

print()
print("6. Undo and redo with two stacks")
doc, undo, redo = "", [], []


def type_text(t):
    global doc
    undo.append(doc)
    redo.clear()                                    # a new edit makes the old redo history meaningless
    doc += t


def do_undo():
    global doc
    if undo:
        redo.append(doc)
        doc = undo.pop()


def do_redo():
    global doc
    if redo:
        undo.append(doc)
        doc = redo.pop()


for action, arg in (("type", "Hello"), ("type", ", world"), ("type", "!"), ("undo", None), ("undo", None),
                    ("redo", None), ("type", " again"), ("redo", None)):
    type_text(arg) if action == "type" else (do_undo() if action == "undo" else do_redo())
    print(f"   {action:4} {'' if arg is None else repr(arg):10} doc = {doc!r:22} undo {len(undo)}, redo {len(redo)}")

print()
print("7. Why a stack: removing '()' pairs again and again is quadratic")


def check_by_replacing(s):
    """Delete innermost pairs until nothing changes. Returns (balanced, characters scanned)."""
    scanned = 0
    while True:
        t = s
        for pair in ("()", "[]", "{}"):
            scanned += len(t)                       # each replace call scans the whole string it is given
            t = t.replace(pair, "")
        if t == s:
            return s == "", scanned
        s = t


for depth in (10, 100, 1000, 4000):
    text = "(" * depth + ")" * depth
    ok, scanned = check_by_replacing(text)
    print(f"   depth {depth:5}: length {len(text):5}, replacing scans {scanned:10,} characters, "
          f"the stack reads {len(text):5}, ratio {scanned / len(text):7.1f}")
```

Output of this program:

```text
1. A Python list as a stack: push with append, pop with pop()
   push 'a'  -> ['a']
   push 'b'  -> ['a', 'b']
   push 'c'  -> ['a', 'b', 'c']
   peek 'c', pop 'c'  -> ['a', 'b']
   peek 'b', pop 'b'  -> ['a']
   peek 'a', pop 'a'  -> []
   pop on an empty stack raises IndexError: pop from empty list

2. Balanced brackets
   '([]{()})'       balanced = True  max depth = 3
   '([)]'           balanced = False problem at index 2
   '((()'           balanced = False problem at index 1
   '())'            balanced = False problem at index 2
   ''               balanced = True  max depth = 0
   'a[b(c)d]e'      balanced = True  max depth = 2
   '{{{[()]}}}'     balanced = True  max depth = 5
   counting each kind alone says '([)]' is fine: True | the stack says: False
   100,000 levels deep: (True, 100000) (a loop with a list stack has no recursion limit)
   balanced strings of 1 pairs:   1 of    4, Catalan number C(1) = 1
   balanced strings of 2 pairs:   2 of   16, Catalan number C(2) = 2
   balanced strings of 3 pairs:   5 of   64, Catalan number C(3) = 5
   balanced strings of 4 pairs:  14 of  256, Catalan number C(4) = 14
   balanced strings of 5 pairs:  42 of 1024, Catalan number C(5) = 42
   balanced strings of 6 pairs: 132 of 4096, Catalan number C(6) = 132

3. Evaluating postfix (reverse Polish) expressions
   3 4 +                            =    7   (stack never held more than 2)
   5 1 2 + 4 * + 3 -                =   14   (stack never held more than 3)
   2 3 4 * +                        =   14   (stack never held more than 3)
   2 3 + 4 *                        =   20   (stack never held more than 2)
   7 2 -                            =    5   (stack never held more than 2)
   7 -2 /                           =   -3   (stack never held more than 2)
   10 6 9 3 + -11 * / * 17 + 5 +    =   22   (stack never held more than 4)

4. Infix to postfix with the shunting-yard algorithm
   3 + 4 * 2                  -> 3 4 2 * +
   ( 3 + 4 ) * 2              -> 3 4 + 2 *
   8 - 3 - 2                  -> 8 3 - 2 -
   2 ^ 3 ^ 2                  -> 2 3 2 ^ ^
   ( 1 + 2 ) * ( 3 + 4 ) - 5  -> 1 2 + 3 4 + * 5 -
   8 - 3 - 2 evaluates to 3 | ( 1 + 2 ) * ( 3 + 4 ) - 5 evaluates to 16

5. A stack that also reports its minimum in O(1)
   push 5: stack [5], min 5, mins [5]
   push 3: stack [5, 3], min 3, mins [5, 3]
   push 7: stack [5, 3, 7], min 3, mins [5, 3]
   push 3: stack [5, 3, 7, 3], min 3, mins [5, 3, 3]
   push 8: stack [5, 3, 7, 3, 8], min 3, mins [5, 3, 3]
   push 1: stack [5, 3, 7, 3, 8, 1], min 1, mins [5, 3, 3, 1]
   pop  1: stack [5, 3, 7, 3, 8], min 3, mins [5, 3, 3]
   pop  8: stack [5, 3, 7, 3], min 3, mins [5, 3, 3]
   pop  3: stack [5, 3, 7], min 3, mins [5, 3]
   pop  7: stack [5, 3], min 3, mins [5, 3]

6. Undo and redo with two stacks
   type 'Hello'    doc = 'Hello'                undo 1, redo 0
   type ', world'  doc = 'Hello, world'         undo 2, redo 0
   type '!'        doc = 'Hello, world!'        undo 3, redo 0
   undo            doc = 'Hello, world'         undo 2, redo 1
   undo            doc = 'Hello'                undo 1, redo 2
   redo            doc = 'Hello, world'         undo 2, redo 1
   type ' again'   doc = 'Hello, world again'   undo 3, redo 0
   redo            doc = 'Hello, world again'   undo 3, redo 0

7. Why a stack: removing '()' pairs again and again is quadratic
   depth    10: length    20, replacing scans        290 characters, the stack reads    20, ratio    14.5
   depth   100: length   200, replacing scans     29,900 characters, the stack reads   200, ratio   149.5
   depth  1000: length  2000, replacing scans  2,999,000 characters, the stack reads  2000, ratio  1499.5
   depth  4000: length  8000, replacing scans 47,996,000 characters, the stack reads  8000, ratio  5999.5
```

## Step-by-Step Code Explanation

1. **A list as a stack.** Three pushes, then peek and pop until the list is empty. One more `pop()` raises
   `IndexError: pop from empty list`.
2. **Brackets.** `check_brackets` stores each opener with its index, so it can report where a problem is. For
   `((()` the opener left on top is at index 1. The 100,000-deep string is balanced with depth 100,000. The last
   block tries every string of n pairs of `(` and `)` and counts the balanced ones: 1, 2, 5, 14, 42, 132, the
   Catalan numbers.
3. **Postfix.** `eval_rpn` pops the right operand first and records the largest stack size. The longest example is
   10 × (6 / ((9 + 3) × −11)) + 17 + 5 = 22, with division rounding toward zero.
4. **Shunting-yard.** `to_postfix` uses `PREC` for precedence and `RIGHT` for the one right-associative operator.
   The two converted expressions are then evaluated: 3 and 16.
5. **Minimum.** `mins` grows only when a new minimum (or an equal one) arrives, and `get_min` reads its top.
6. **Undo and redo.** Each state is a whole string, which is simple but uses memory; real editors store the
   changes instead.
7. **Replacing against a stack.** The ratio grows in step with the depth (14.5, 149.5, 1499.5, 5999.5), which shows
   the quadratic cost of rescanning.

## Practical Examples

1. **Validating input:** brackets in a formula field, tags in a simple markup language, or `begin`/`end` blocks in
   a configuration file.
2. **Calculators:** convert the typed expression to postfix, then evaluate it.
3. **Decoding nested strings** such as `3[a2[c]]` → `accaccacc`: push the repeat count and the text built so far on
   each `[`, and pop them on each `]`.
4. **Simplifying a file path:** split `/a/./b/../c/` at `/`, push names, pop on `..`, ignore `.` and empty parts.
5. **Turning recursion into a loop:** push what the recursive call would have received, and pop it when the loop
   comes round. Depth-first search on a graph is the classic example.

## Real-World Applications

- **The call stack.** Every function call pushes a frame with its local variables, and `return` pops it. Python's
  `RecursionError` means this stack reached its limit.
- **Undo and redo** in editors, drawing programs and spreadsheets.
- **Browser history:** the back button pops pages you visited; going to a new page clears the forward list.
- **Parsers and compilers** check nesting and turn expressions into postfix or a tree. Python itself compiles to
  bytecode for a stack machine: `dis.dis` shows instructions that push and pop values.
- **Text editors** match brackets as you type.

## Common Mistakes

1. **Popping an empty stack.** `stack.pop()` on `[]` raises `IndexError`. Check `if stack:` first, or treat an empty
   stack as an error in the input.
2. **Forgetting the final check.** `((` never fails inside the loop; the stack must also be empty at the end.
3. **Counting instead of stacking.** Equal numbers of each kind do not make `([)]` balanced.
4. **Operands in the wrong order.** In postfix, the first item popped is the right operand: `a - b`, not `b - a`.
5. **Using `<` in the min stack.** Duplicated minimums then get lost on pop.
6. **Using the front of a list as the top.** `insert(0, x)` and `pop(0)` move every item, so they are O(n).
7. **Recursion for deep nesting.** A recursive parser fails at about 1000 levels in Python; an explicit stack does
   not.

## Limitations

- **Only the top is reachable.** Searching a stack, or removing from the middle, is O(n). If you need that, a stack
  is the wrong structure.
- **Memory.** A stack can grow to the full input size, for example n/2 items for a string of n opening brackets.
- **Not thread-safe for check-then-pop.** `if stack: stack.pop()` can fail if another thread pops in between. Use
  `queue.LifoQueue` across threads.
- **Infix needs care.** The shunting-yard algorithm as written here has no unary minus and no error messages; real
  parsers handle both.

## Comparison with Related Concepts

| Structure | Removes | Push / add | Pop / remove | Typical use |
|---|---|---|---|---|
| stack (list end) | newest first (LIFO) | O(1) amortised | O(1) | nesting, undo, DFS |
| queue (`collections.deque`) | oldest first (FIFO) | O(1) | O(1) with `popleft` | BFS, buffers, scheduling |
| `list.pop(0)` as a queue | oldest first | O(1) | O(n) | avoid |
| heap (`heapq`) | smallest first | O(log n) | O(log n) | priority order |
| recursion | newest call first | one frame per call | on return | short, shallow nesting |

## Interview Questions

1. **Check whether a string of brackets is valid.** Push openers, match closers against the top, and require an
   empty stack at the end. O(n) time and space.
2. **Design a stack that returns its minimum in O(1).** A second stack of minimums, pushed with `<=`.
3. **Evaluate an expression in reverse Polish notation.** Push numbers, pop two for each operator, right operand
   first.
4. **Decode a string like `3[a2[c]]`.** Push the count and the partial string on `[`, pop and repeat on `]`.
5. **Simplify a Unix path.** Split at `/`, push names, pop on `..`, skip `.` and empty parts.
6. **Implement a queue with two stacks.** Push onto an input stack; when the output stack is empty, move everything
   across, which reverses the order. Each item moves at most once, so O(1) amortised.

## Mini Assignment

1. Extend `eval_rpn` with `^` (power) and with a check that raises `ValueError` with a clear message for
   malformed input such as `1 +` or `1 2`.
2. Add unary minus to `to_postfix` (for example `- 3 + 4`), choosing a separate token for it.
3. Write `longest_valid(s)` that returns the length of the longest balanced run of `(` and `)` in `s`, in one pass
   with a stack of indices. Test it on `")()())"` (answer 4).
4. Change the undo and redo example to store the change made (text added at the end) instead of the whole document,
   and compare the memory used for 1000 edits with `tracemalloc`.

## Summary

- A stack is last in, first out. In Python, use a list: `append`, `pop()`, `[-1]` and `if stack:`.
- Brackets: push openers, match each closer with the top, finish with an empty stack. One pass, O(n).
- Postfix: push numbers, apply each operator to the top two, right operand popped first.
- Shunting-yard turns infix into postfix with a stack of operators, using precedence and associativity.
- Extra information that depends on everything below, such as the minimum, can be kept in a parallel stack.
- Rescanning instead of using a stack is often quadratic: 47,996,000 characters against 8000 for 4000 nested pairs.

## Further Reading

- Python documentation, [Using Lists as Stacks](https://docs.python.org/3/tutorial/datastructures.html#using-lists-as-stacks).
- Python documentation, [`dis` — Disassembler for Python bytecode](https://docs.python.org/3/library/dis.html), which
  shows the stack machine that runs Python code.
- Robert Sedgewick and Kevin Wayne, *Algorithms*, 4th edition, Addison-Wesley, Section 1.3 (bags, queues and stacks,
  including Dijkstra's two-stack evaluation).
- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest and Clifford Stein, *Introduction to Algorithms*, 3rd
  edition, MIT Press, Section 10.1 (stacks and queues).
