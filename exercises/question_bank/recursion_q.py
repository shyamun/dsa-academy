"""Quiz questions for the Recursion module (foundations.recursion.*)."""
from exercises.question_bank import mcq, multi, numeric, output, tf

BASICS = "foundations.recursion.recursion_basics"
PATTERNS = "foundations.recursion.recursion_patterns"
LIMITS = "foundations.recursion.recursion_limits"

QUESTIONS = [
    # ---- Recursion Basics ----
    mcq("rb-01", BASICS, "beginner",
        "What is the job of the base case in a recursive function?",
        ["It calls the function on a smaller input",
         "It answers the smallest inputs directly, without another recursive call",
         "It counts how many calls have been made",
         "It stores the results of earlier calls"],
        1,
        "The base case is where the chain of calls stops. Every input must eventually reach it through the "
        "recursive case; without one, the calls never end and Python raises RecursionError."),
    output("rb-02", BASICS, "beginner",
           "def f(n):\n"
           "    print(\"in\", n)\n"
           "    if n == 0:\n"
           "        return 0\n"
           "    r = f(n - 1)\n"
           "    print(\"out\", n)\n"
           "    return r + n\n"
           "print(f(2))",
           "in 2\nin 1\nin 0\nout 1\nout 2\n3",
           "Every call prints 'in' before it makes its recursive call, so all three 'in' lines come first. The base "
           "call f(0) returns without printing 'out'. Then the waiting calls resume newest first: f(1) prints "
           "'out 1' and returns 1, and f(2) prints 'out 2' and returns 3."),
    output("rb-03", BASICS, "beginner",
           "def total(nums):\n"
           "    if not nums:\n"
           "        return 0\n"
           "    total(nums[1:])\n"
           "print(total([4, 5, 6]))",
           "None",
           "The recursive case calls `total(nums[1:])` but does not return anything, so the top call falls off the "
           "end of the function and returns None. The fix is `return nums[0] + total(nums[1:])`, or better, pass "
           "an index instead of slicing."),
    tf("rb-04", BASICS, "beginner",
       "Each active call of a recursive function has its own copy of the function's local variables.",
       True,
       "Every call gets its own stack frame. When the call for n = 3 sets its `n`, the frame for n = 4 below it "
       "keeps its own `n = 4`, ready for when it resumes."),
    numeric("rb-05", BASICS, "beginner",
            "`sum_list(nums)` returns `nums[0] + sum_list(nums[1:])`, and 0 for an empty list. How many list items "
            "does it copy in total when it is called on a list of 50 items?",
            1225,
            "A call on k items copies k - 1 of them into the slice. Adding 49 + 48 + ... + 0 gives 50 * 49 / 2 = "
            "1225. The copies grow as n(n - 1)/2, so slicing makes the function O(n^2).",
            verify="print(sum(k - 1 for k in range(1, 51)))"),
    mcq("rb-06", BASICS, "beginner",
        "A recursive function makes one call per level and goes n levels deep before reaching its base case. Each "
        "call stores a few local variables. What extra memory does it use at its deepest point?",
        ["O(1)", "O(log n)", "O(n)", "O(n^2)"],
        2,
        "All n calls are waiting on the stack at once, each holding a frame. A few variables per frame is constant "
        "space per call, so the total is O(n). A loop doing the same work could use O(1)."),
    output("rb-07", BASICS, "intermediate",
           "def g(n):\n"
           "    if n <= 1:\n"
           "        return n\n"
           "    return g(n // 2) + n % 2\n"
           "print(g(13), g(16))",
           "3 1",
           "Each call adds the last binary digit of n (n % 2) and recurses on the rest (n // 2), so g counts the 1 "
           "digits. 13 is 1101 in binary, with three 1s; 16 is 10000, with one."),
    output("rb-08", BASICS, "intermediate",
           "calls = 0\n"
           "def power(x, n):\n"
           "    global calls\n"
           "    calls += 1\n"
           "    if n == 0:\n"
           "        return 1\n"
           "    half = power(x, n // 2)\n"
           "    return half * half * (x if n % 2 else 1)\n"
           "power(2, 100)\n"
           "print(calls)",
           "8",
           "Each call halves n: 100, 50, 25, 12, 6, 3, 1, 0. That is 8 calls, the bit length of 100 (seven binary "
           "digits) plus one for n = 0. Shrinking n by one per call would need 101 calls."),
    multi("rb-09", BASICS, "intermediate",
          "Which of these recursive functions are guaranteed to stop for every whole number n >= 0?",
          ["`def a(n): return 0 if n == 0 else a(n - 1)`",
           "`def b(n): return 0 if n == 0 else b(n - 2)`",
           "`def c(n): return 0 if n <= 0 else c(n - 2)`",
           "`def d(n): return 0 if n == 0 else d(n // 2)`",
           "`def e(n): return 0 if n == 0 else e(n + 1)`"],
          [0, 2, 3],
          "a, c and d each shrink n towards their base case and cannot step past it. b skips over 0 for odd n "
          "(1, -1, -3, ...), and e moves away from 0. A safe recursion has a measure that is never negative and "
          "goes down at every call."),
    mcq("rb-10", BASICS, "intermediate",
        "`power(x, n)` returns `power(x, n // 2) * power(x, n // 2)` for even n (times x for odd n). About how many "
        "calls does it make for n = 1024?",
        ["About 11", "About 20", "About 4000", "About 2^1024"],
        2,
        "The answer is correct, but every call makes two calls on n // 2. The calls double at each level: 1 call for "
        "1024, 2 for 512, ..., 1024 for n = 1 and 2048 for n = 0, so the total is 2^12 - 1 = 4095. Storing `half = power(x, n // 2)` and "
        "squaring it makes just one call per level: 12 calls in total."),
    output("rb-11", BASICS, "intermediate",
           "def depth(item):\n"
           "    if not isinstance(item, list):\n"
           "        return 0\n"
           "    return 1 + max((depth(x) for x in item), default=0)\n"
           "print(depth(5), depth([]), depth([1, [2, [3]], [4]]))",
           "0 1 3",
           "A plain value has depth 0, and a list has depth 1 more than its deepest item. The empty list has no "
           "items, so `default=0` makes its depth 1. In `[1, [2, [3]], [4]]` the deepest item is `[3]` inside "
           "`[2, [3]]`, three lists down."),
    output("rb-12", BASICS, "advanced",
           "def collect(n, out=[]):\n"
           "    if n > 0:\n"
           "        out.append(n)\n"
           "        collect(n - 1, out)\n"
           "    return out\n"
           "print(collect(2), collect(1))",
           "[2, 1, 1] [2, 1, 1]",
           "The default list is created once, when the function is defined, and shared by every top-level call. "
           "collect(2) appends 2 and 1 to it, collect(1) appends another 1, and both calls return the same list, "
           "so print shows it twice in its final state. Use `out=None` and create the list inside the function."),
    # ---- Recursion Patterns ----
    mcq("rp-01", PATTERNS, "beginner",
        "Which of these is **branching** recursion?",
        ["`def f(n): return 0 if n == 0 else 1 + f(n - 1)`",
         "`def f(n): return 1 if n < 2 else f(n - 1) + f(n - 2)`",
         "`def f(n): return n if n < 10 else f(n // 10)`",
         "`def f(nums, i): return 0 if i == len(nums) else nums[i] + f(nums, i + 1)`"],
        1,
        "Only the second makes two recursive calls in one call, so its calls form a tree. The others make one "
        "call per level, so their calls form a chain (linear recursion)."),
    output("rp-02", PATTERNS, "beginner",
           "calls = 0\n"
           "def fib(n):\n"
           "    global calls\n"
           "    calls += 1\n"
           "    return n if n < 2 else fib(n - 1) + fib(n - 2)\n"
           "fib(6)\n"
           "print(calls)",
           "25",
           "Plain Fibonacci makes 2F(n + 1) - 1 calls. F(7) = 13, so fib(6) makes 2 * 13 - 1 = 25 calls, even though "
           "only 7 different arguments (0 to 6) ever appear."),
    numeric("rp-03", PATTERNS, "intermediate",
            "How many calls does plain recursive `fib(30)` make (no memoisation)?",
            2692537,
            "C(n) = 2F(n + 1) - 1, and F(31) = 1,346,269, so fib(30) makes 2,692,537 calls. With memoisation it makes "
            "2 * 30 - 1 = 59.",
            verify="def f(n):\n    a, b = 0, 1\n    for _ in range(n):\n        a, b = b, a + b\n    return a\n"
                   "print(2 * f(31) - 1)"),
    tf("rp-04", PATTERNS, "beginner",
       "With memoisation, recursive Fibonacci computes each value from 0 to n once, so it makes O(n) calls.",
       True,
       "Each value from 2 to n is computed once and makes two calls; every other call is a base case or a memo "
       "lookup. The total is exactly 2n - 1 calls."),
    mcq("rp-05", PATTERNS, "intermediate",
        "A function on n items does n units of work and then calls itself on each half. Reading its recursion tree, "
        "what is its total work?",
        ["O(n)", "O(n log n)", "O(n^2)", "O(2^n)"],
        1,
        "Level k has 2^k calls on n / 2^k items each, so every level does n work in total. Halving reaches size 1 "
        "after about log2 n levels, so the total is about n(log2 n + 1): 80 for n = 16. This is merge sort's cost."),
    output("rp-06", PATTERNS, "beginner",
           "def is_even(n):\n"
           "    return True if n == 0 else is_odd(n - 1)\n"
           "def is_odd(n):\n"
           "    return False if n == 0 else is_even(n - 1)\n"
           "print(is_even(7), is_odd(7))",
           "False True",
           "The two functions call each other (mutual recursion), handing n down by one each time. is_even(7) passes "
           "through is_odd(6), is_even(5), ... and reaches is_odd(0), which is False. is_odd(7) ends at is_even(0), "
           "which is True."),
    output("rp-07", PATTERNS, "beginner",
           "def subsets(items):\n"
           "    if not items:\n"
           "        return [[]]\n"
           "    rest = subsets(items[1:])\n"
           "    return rest + [[items[0]] + s for s in rest]\n"
           "print(subsets(['a', 'b']))",
           "[[], ['b'], ['a'], ['a', 'b']]",
           "subsets(['b']) is [[], ['b']]: the subsets of [] without 'b', then the same with 'b'. subsets(['a', 'b']) "
           "is those two, then the same two with 'a' in front."),
    numeric("rp-08", PATTERNS, "intermediate",
            "`max_of(nums, lo, hi)` returns `nums[lo]` when the range has one item, and otherwise the larger of "
            "`max_of` on the two halves of the range. Counting the first call as depth 1, how deep does the "
            "recursion go for a list of 1000 items?",
            11,
            "Each level halves the range, rounding up in the worst case: 1000, 500, 250, 125, 63, 32, 16, 8, 4, 2, 1. "
            "That is 11 levels, which is ceil(log2 1000) + 1. The function still makes 2n - 1 = 1999 calls in total.",
            verify="import math\nprint(math.ceil(math.log2(1000)) + 1)"),
    multi("rp-09", PATTERNS, "intermediate",
          "Which of these take O(n) time? Assume each call does constant work apart from its recursive calls.",
          ["`digit_sum` on an n-digit number, one call per digit", "Plain recursive `fib(n)`",
           "Memoised recursive `fib(n)`", "Divide-and-conquer `max_of` on n items",
           "Generating every subset of n items"],
          [0, 2, 3],
          "digit_sum makes n calls, memoised fib makes 2n - 1 and max_of makes 2n - 1. Plain fib makes about "
          "1.618^n calls, and listing every subset builds 2^n lists, so both are exponential."),
    output("rp-10", PATTERNS, "intermediate",
           "from functools import lru_cache\n"
           "@lru_cache(maxsize=None)\n"
           "def fib(n):\n"
           "    return n if n < 2 else fib(n - 1) + fib(n - 2)\n"
           "fib(10)\n"
           "info = fib.cache_info()\n"
           "print(info.misses, info.hits)",
           "11 8",
           "A miss means the value had to be computed: once for each n from 0 to 10, so 11 misses. A hit means the "
           "answer came from the cache. For k from 3 to 10, fib(k) calls fib(k - 1) first, which has already "
           "computed fib(k - 2), so the second call is a hit: 8 hits. In fib(2), the second call fib(0) is the "
           "first time 0 is seen, so it is a miss."),
    mcq("rp-11", PATTERNS, "advanced",
        "A parser computes `a - b` as `term() - expr()`, recursing on the right-hand side. What does it return for "
        "`2 - 3 - 4`?",
        ["-5", "3", "-1", "It raises an error"],
        1,
        "Recursing on the right groups the expression as 2 - (3 - 4) = 2 - (-1) = 3. Subtraction must work from "
        "left to right, so the parser should loop: read a term, then repeatedly apply the next operator to the "
        "running value."),
    output("rp-12", PATTERNS, "intermediate",
           "calls = 0\n"
           "def t(n):\n"
           "    global calls\n"
           "    calls += 1\n"
           "    if n <= 0:\n"
           "        return 1\n"
           "    return t(n - 1) + t(n - 2) + t(n - 3)\n"
           "print(t(3), calls)",
           "9 13",
           "t(0) = 1. t(1) = t(0) + t(-1) + t(-2) = 3 with 4 calls, t(2) = t(1) + t(0) + t(-1) = 5 with 1 + 4 + 1 + 1 = "
           "7 calls, and t(3) = t(2) + t(1) + t(0) = 9 with 1 + 7 + 4 + 1 = 13 calls. Three branches per call make "
           "the calls grow even faster than Fibonacci."),
    # ---- Recursion Limits and Iteration ----
    mcq("rl-01", LIMITS, "beginner",
        "What happens when a Python recursion goes deeper than the recursion limit?",
        ["Python silently returns None", "Python raises RecursionError",
         "Python switches to an iterative version automatically", "The program always crashes with no message"],
        1,
        "Python checks the depth of the call stack on every call. Past the limit, 1000 frames by default "
        "(`sys.getrecursionlimit()`), it raises RecursionError, which you can catch like any exception."),
    tf("rl-02", LIMITS, "beginner",
       "Rewriting a recursive function so that the recursive call is a tail call lets CPython run it in constant "
       "stack space.",
       False,
       "CPython does not eliminate tail calls: every call, tail call or not, keeps its own frame, so tracebacks "
       "show every call. A tail-recursive `sum_acc(5000)` fails just like `sum_to(5000)`. A tail call does convert "
       "directly into a while loop."),
    output("rl-03", LIMITS, "beginner",
           "def count_down(n):\n"
           "    return 0 if n == 0 else 1 + count_down(n - 1)\n"
           "try:\n"
           "    print(count_down(5000))\n"
           "except RecursionError:\n"
           "    print(\"too deep\")\n"
           "total = 0\n"
           "n = 5000\n"
           "while n:\n"
           "    total, n = total + 1, n - 1\n"
           "print(total)",
           "too deep\n5000",
           "The recursion needs about 5000 nested calls, more than the default limit of 1000, so it raises "
           "RecursionError. The loop does the same counting with no call stack at all and prints 5000."),
    output("rl-04", LIMITS, "intermediate",
           "tree = (\"A\", (\"B\", None, None), (\"C\", None, None))\n"
           "out, stack = [], [tree]\n"
           "while stack:\n"
           "    node = stack.pop()\n"
           "    if node is not None:\n"
           "        value, left, right = node\n"
           "        out.append(value)\n"
           "        stack.append(left)\n"
           "        stack.append(right)\n"
           "print(\"\".join(out))",
           "ACB",
           "A stack is last in, first out. Pushing left and then right means right is popped first, so C comes "
           "before B. To get the recursive pre-order ABC, push the right child first."),
    mcq("rl-05", LIMITS, "intermediate",
        "Which loop is equivalent to the tail-recursive `def gcd(a, b): return a if b == 0 else gcd(b, a % b)`?",
        ["Loop `while b != 0:` with the body `a, b = b, a % b`, then `return a`",
         "Loop `while b != 0:` with the body `a = b` then `b = a % b`, then `return a`",
         "Loop `while a != 0:` with the body `a, b = b, a % b`, then `return b`",
         "Loop `for _ in range(b):` with the body `a, b = b, a % b`, then `return a`"],
        0,
        "Negate the base-case test for the loop condition (b != 0), turn the tail call's arguments into a "
        "simultaneous assignment (a, b = b, a % b), and return the base-case result (a). The second option updates "
        "a before computing a % b, so it uses the new a by mistake."),
    output("rl-06", LIMITS, "beginner",
           "stack = [[1, [2, 3], 4]]\n"
           "seen = []\n"
           "while stack:\n"
           "    x = stack.pop()\n"
           "    if isinstance(x, list):\n"
           "        stack.extend(x)\n"
           "    else:\n"
           "        seen.append(x)\n"
           "print(*seen)",
           "4 3 2 1",
           "`extend` pushes the items in their order, so the last one is popped first. The sum would be right, but "
           "the order is reversed. Push `reversed(x)` to see the values in their original order."),
    multi("rl-07", LIMITS, "advanced",
          "In Python 3.12 or later, which of these add a frame to the call stack while their body runs?",
          ["A generator expression, such as `sum(f(x) for x in items)`",
           "A list comprehension, such as `[f(x) for x in items]`",
           "Calling a lambda", "Calling a function through a decorator's wrapper function"],
          [0, 2, 3],
          "A generator expression, a lambda and a wrapper function are each a function with its own frame, so "
          "they count towards the recursion limit. Since Python 3.12, list comprehensions are inlined into the "
          "function that contains them and add no frame. This is why `nested_sum` written with a generator "
          "expression uses two frames per level of nesting."),
    numeric("rl-08", LIMITS, "intermediate",
            "An iterative post-order traversal pushes `(root, False)` to start. Each time it pops an unexpanded real "
            "node, it pushes three entries: the node marked as done, its right child and its left child (empty "
            "children are pushed too). How many pushes does it make in total on a full binary tree of 7 nodes?",
            22,
            "Each of the 7 nodes is pushed once as a child (or as the root) and once more marked as done: 14 pushes. "
            "The 7 nodes have 8 empty child slots, each pushed once and discarded when popped. 14 + 8 = 22, which is "
            "1 + 3 * 7.",
            verify="print(1 + 3 * 7)"),
    output("rl-09", LIMITS, "intermediate",
           "tree = (\"1\", (\"2\", None, None), (\"3\", None, None))\n"
           "out, stack = [], [(tree, False)]\n"
           "while stack:\n"
           "    node, done = stack.pop()\n"
           "    if node is None:\n"
           "        continue\n"
           "    if done:\n"
           "        out.append(node[0])\n"
           "    else:\n"
           "        stack.append((node, True))\n"
           "        stack.append((node[2], False))\n"
           "        stack.append((node[1], False))\n"
           "print(\"\".join(out))",
           "231",
           "This is post-order: the root is pushed back marked as done underneath its children, so it is output "
           "after them. The left child is pushed last, so it is handled first: 2, then 3, then 1."),
    mcq("rl-10", LIMITS, "intermediate",
        "Why is `sys.setrecursionlimit(10**6)` a poor fix for a RecursionError on large inputs?",
        ["It makes every function call slower",
         "Deep recursion in C code can then overflow the process stack and crash Python, and deeper inputs still fail",
         "It only affects the next call", "It turns off tail-call elimination"],
        1,
        "The limit exists to turn a stack overflow into an exception. Set very high, deep recursion that passes "
        "through C code can overflow the operating system's stack and crash the interpreter with no traceback. "
        "An iterative algorithm removes the limit for every input size."),
    output("rl-11", LIMITS, "intermediate",
           "from functools import lru_cache\n"
           "@lru_cache(maxsize=None)\n"
           "def fib(n):\n"
           "    return n if n < 2 else fib(n - 1) + fib(n - 2)\n"
           "try:\n"
           "    print(len(str(fib(2000))))\n"
           "except RecursionError:\n"
           "    print(\"RecursionError\")\n"
           "a, b = 0, 1\n"
           "for _ in range(2000):\n"
           "    a, b = b, a + b\n"
           "print(len(str(a)))",
           "RecursionError\n418",
           "Memoisation stops repeated work but not depth: the first fib(2000) call recurses about 2000 levels "
           "before anything is cached, past the default limit. The bottom-up loop computes F(2000), a 418-digit "
           "number, with no recursion."),
    tf("rl-12", LIMITS, "beginner",
       "In an iterative traversal, replacing the stack (`pop()`) with a queue (`collections.deque` and `popleft()`) "
       "changes depth-first order into breadth-first, level-by-level order.",
       True,
       "A stack always continues with the most recently found node, going deep first. A queue continues with the "
       "oldest one, so all nodes at one level are handled before any node at the next level."),
]
