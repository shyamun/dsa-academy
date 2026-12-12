"""Quiz questions for the Recursion module (foundations.recursion.*)."""
from exercises.question_bank import mcq, multi, numeric, output, tf

BASICS = "foundations.recursion.recursion_basics"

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
]
