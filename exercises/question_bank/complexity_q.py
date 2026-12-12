"""Quiz questions for the Complexity Analysis module (foundations.complexity.*)."""
from exercises.question_bank import mcq, multi, numeric, output, tf

INTRO = "foundations.complexity.algorithms_intro"
ASYM = "foundations.complexity.asymptotic_notation"
TIME = "foundations.complexity.time_complexity"
SPACE = "foundations.complexity.space_complexity"
AMORT = "foundations.complexity.amortized_analysis"
REC = "foundations.complexity.recurrences"

QUESTIONS = [
    # ---- What Is an Algorithm? ----
    mcq("algo-01", INTRO, "beginner",
        "Which of these is a **problem** rather than an algorithm?",
        ["Given a list of numbers, report a value that is at least as large as every other value",
         "Keep the first value, then replace it whenever a larger value appears",
         "Sort the list, then return its last element",
         "Compare every pair of values and keep the larger of each pair"],
        0,
        "A problem only states the required input-output relationship. The other three options each describe a "
        "method for computing it, so they are algorithms for the same problem."),
    tf("algo-02", INTRO, "beginner",
       "An algorithm must stop after a finite number of steps on every valid input.",
       True,
       "Termination is part of the definition. A procedure that may run forever on some valid input (such as the "
       "Collatz process, whose termination is unproved) is not known to be an algorithm."),
    mcq("algo-03", INTRO, "beginner",
        "A running-maximum loop starts with `best = 0` and replaces `best` whenever it sees a larger value. On which "
        "input does it return a wrong answer?",
        ["[3, 1, 2]", "[0, 0, 0]", "[-3, -7, -1]", "[5]"],
        2,
        "For [-3, -7, -1] no value is larger than 0, so the loop returns 0, which is not even in the list. Start "
        "from the first element instead."),
    output("algo-04", INTRO, "beginner",
           "count = 0\n"
           "n = 6\n"
           "for i in range(n):\n"
           "    for j in range(i + 1, n):\n"
           "        count += 1\n"
           "print(count)",
           "15",
           "The inner loop runs 5, 4, 3, 2, 1, 0 times: 15 in total, which is n(n - 1)/2 = 6 * 5 / 2."),
    numeric("algo-05", INTRO, "beginner",
            "`find_max` compares each element after the first with the best value so far. How many comparisons "
            "does it make on a list of 50 numbers?",
            49,
            "One comparison per element after the first: n - 1 = 49, whatever the values are.",
            tol=0, verify="50 - 1"),
    multi("algo-06", INTRO, "intermediate",
          "Why is counting basic operations a better way to compare two algorithms than timing one run of each? "
          "Select all that apply.",
          ["The count does not depend on the computer's speed or on other programs running",
           "The count can be written as a formula in n, which predicts larger inputs",
           "The count includes every real cost, such as memory and disk access",
           "The count is the same every time the algorithm runs on the same input"],
          [0, 1, 3],
          "Counts are exact, repeatable and machine-independent, and a formula in n extrapolates. They do not "
          "include every real cost: memory traffic and constant factors are hidden, which is why timings are still "
          "used to confirm a prediction."),
    output("algo-07", INTRO, "beginner",
           "nums = [5, 8, 1]\n"
           "for i in range(len(nums)):\n"
           "    for j in range(i + 1, len(nums)):\n"
           "        print((i, j), end=' ')",
           "(0, 1) (0, 2) (1, 2)",
           "`range(i + 1, n)` visits each pair of positions once, never pairs an index with itself and never visits "
           "(j, i) after (i, j)."),
    numeric("algo-08", INTRO, "intermediate",
            "The pairwise duplicate check compares every pair of positions i < j. How many comparisons does it make "
            "in the worst case on a list of 100 values?",
            4950,
            "With no duplicates it never stops early, so it compares all n(n - 1)/2 = 100 * 99 / 2 = 4950 pairs.",
            tol=0, verify="100 * 99 // 2"),
    tf("algo-09", INTRO, "intermediate",
       "Testing `find_max` against `max` on every list of length 1 to 5 with values 0 to 3 proves that `find_max` "
       "is correct for every list.",
       False,
       "Exhaustive tests on small inputs catch many bugs, but they say nothing certain about longer lists or other "
       "values. A proof needs an argument such as a loop invariant."),
    mcq("algo-10", INTRO, "intermediate",
        "The pairwise duplicate check returns as soon as it finds an equal pair. For a list of n >= 2 values, how "
        "many comparisons does it make in the **best** case?",
        ["0", "1", "n - 1", "n(n - 1)/2"],
        1,
        "If the first two values are equal, the very first comparison finds the duplicate and the function returns."),
    multi("algo-11", INTRO, "beginner",
          "You must specify the problem \"return the position of the largest value\". Which questions should the "
          "specification answer? Select all that apply.",
          ["What is returned for an empty list",
           "Which position is returned when the largest value appears twice",
           "Whether a position or a value is returned",
           "Which variable names the code should use"],
          [0, 1, 2],
          "A specification fixes inputs, outputs and edge cases. Variable names are an implementation detail."),
    output("algo-12", INTRO, "intermediate",
           "def steps(n):\n"
           "    count = 0\n"
           "    while n != 1:\n"
           "        n = n // 2 if n % 2 == 0 else 3 * n + 1\n"
           "        count += 1\n"
           "    return count\n"
           "print(steps(6), steps(7))",
           "8 16",
           "6 -> 3 -> 10 -> 5 -> 16 -> 8 -> 4 -> 2 -> 1 is 8 steps; 7 needs 16. The value rises and falls, which is "
           "why proving that this loop always stops is an open problem."),
    # ---- Big-O, Big-Ω and Big-Θ ----
    mcq("asym-01", ASYM, "beginner",
        "What is the tightest growth class of f(n) = 5n^3 + 2n^2 + 7?",
        ["Θ(n^2)", "Θ(n^3)", "Θ(5n^3)", "Θ(n^3 + n^2)"],
        1,
        "Keep the dominant term and drop its coefficient. Θ(5n^3) and Θ(n^3 + n^2) are the same set as Θ(n^3), "
        "but they are not written in simplest form."),
    tf("asym-02", ASYM, "beginner",
       "n = O(n^2).",
       True,
       "Big-O is only an upper bound: n <= 1 * n^2 for every n >= 1. It is true but loose; the tight bound is Θ(n)."),
    tf("asym-03", ASYM, "beginner",
       "Big-O describes the worst case and Big-Ω describes the best case.",
       False,
       "Cases and bounds are independent. Each case (best, average, worst) is a function of n, and each of those "
       "functions has its own O, Ω and Θ. Linear search has a Θ(1) best case and a Θ(n) worst case."),
    numeric("asym-04", ASYM, "intermediate",
            "For f(n) = 3n^2 + 5n + 2 and c = 4, what is the smallest integer n0 such that f(n) <= 4n^2 for every "
            "n >= n0?",
            6,
            "f(n) <= 4n^2 means n^2 - 5n - 2 >= 0. The positive root is (5 + sqrt(33)) / 2, about 5.37, so the "
            "smallest integer is 6. Check: f(5) = 102 > 100, f(6) = 140 <= 144.",
            tol=0),
    multi("asym-05", ASYM, "intermediate",
          "Which of these statements are true? Select all that apply.",
          ["2^(n+1) = O(2^n)", "2^(2n) = O(2^n)", "log2(n^2) = O(log n)", "n^2 = O(n log n)"],
          [0, 2],
          "2^(n+1) = 2 * 2^n is a constant multiple. 2^(2n) / 2^n = 2^n grows without limit, so 2^(2n) is not O(2^n). "
          "log2(n^2) = 2 log2 n. n^2 / (n log n) = n / log n grows without limit."),
    mcq("asym-06", ASYM, "beginner",
        "Which list is in increasing order of growth?",
        ["log n, n, n log n, n^2, 2^n", "n, log n, n log n, 2^n, n^2", "log n, n log n, n, n^2, 2^n",
         "1, n, log n, n^2, n!"],
        0,
        "From slowest to fastest: 1, log n, n, n log n, n^2, n^3, 2^n, n!."),
    output("asym-07", ASYM, "intermediate",
           "f = lambda n: 3 * n * n + 5 * n + 2\n"
           "for n in (10, 1000):\n"
           "    print(round(f(n) / n**2, 3))",
           "3.52\n3.005",
           "The ratio tends to the leading coefficient 3: the lower-order terms 5n + 2 fade as n grows. A finite, "
           "positive limit means f(n) = Θ(n^2)."),
    numeric("asym-08", ASYM, "intermediate",
            "Algorithm A makes 100n steps and algorithm B makes n^2 steps. What is the smallest integer n at which B "
            "makes strictly more steps than A?",
            101,
            "n^2 > 100n means n > 100, so the first integer is 101. At n = 100 the two are equal (10000 steps each).",
            tol=0, verify="next(n for n in range(1, 1000) if n * n > 100 * n)"),
    mcq("asym-09", ASYM, "intermediate",
        "Why is the base of the logarithm left out in O(log n)?",
        ["Because computers always use base 2",
         "Because logarithms of different bases differ only by a constant factor",
         "Because log n is so small that its base does not matter",
         "Because the base is always e in mathematics"],
        1,
        "log_a n = log_b n / log_b a, and 1 / log_b a is a constant. Constants are absorbed into c, so every base "
        "gives the same class."),
    multi("asym-10", ASYM, "advanced",
          "A program processes a graph with V vertices and E edges in Θ(V + E) time. Which simplifications are "
          "valid without knowing anything more about the graph? Select all that apply.",
          ["Θ(V + E) = Θ(V)", "Θ(V + E) = Θ(max(V, E))", "Θ(V + E) = Θ(E)", "Θ(2V + 3E) = Θ(V + E)"],
          [1, 3],
          "With two independent sizes neither term can be dropped: E can be much larger or much smaller than V. "
          "V + E is always between max(V, E) and 2 max(V, E), and constant multipliers inside are absorbed."),
    output("asym-11", ASYM, "beginner",
           "def comparisons(nums, target):\n"
           "    for count, x in enumerate(nums, start=1):\n"
           "        if x == target:\n"
           "            return count\n"
           "    return len(nums)\n"
           "nums = list(range(10))\n"
           "print(comparisons(nums, 0), comparisons(nums, 99))\n"
           "print(sum(comparisons(nums, t) for t in nums) / len(nums))",
           "1 10\n5.5",
           "Best case 1 comparison, worst case n = 10, average (n + 1)/2 = 5.5 over all present targets. The best case "
           "is Θ(1); the worst and average cases are both Θ(n)."),
    tf("asym-12", ASYM, "advanced",
       "For any two cost functions f and g, either f = O(g) or g = O(f).",
       False,
       "Some pairs are incomparable. For example n and n^(1 + sin n): for integer n, sin n keeps returning close to "
       "1 and close to -1, so neither function is eventually bounded by a constant times the other."),
    # ---- Analysing Running Time ----
    output("rt-01", TIME, "beginner",
           "count = 0\n"
           "for i in range(6):\n"
           "    for j in range(i):\n"
           "        count += 1\n"
           "print(count)",
           "15",
           "The inner loop runs 0 + 1 + 2 + 3 + 4 + 5 = 15 times, which is n(n - 1)/2 for n = 6. Dependent nested "
           "loops need a sum, and this one is Θ(n^2)."),
    output("rt-02", TIME, "beginner",
           "count = 0\n"
           "n = 1000\n"
           "while n > 0:\n"
           "    n //= 2\n"
           "    count += 1\n"
           "print(count)",
           "10",
           "1000, 500, 250, 125, 62, 31, 15, 7, 3, 1, 0: ten halvings. The loop runs floor(log2 n) + 1 times, which "
           "is n.bit_length()."),
    mcq("rt-03", TIME, "beginner",
        "What is the time complexity of this function for a list of length n?",
        ["Θ(1)", "Θ(log n)", "Θ(n)", "Θ(n^2)"],
        2,
        "Two loops in sequence cost n + n = 2n, which is Θ(n). Sequential blocks add; they do not multiply.",
        code="def stats(nums):\n"
             "    total = 0\n"
             "    for x in nums:\n"
             "        total += x\n"
             "    biggest = nums[0]\n"
             "    for x in nums:\n"
             "        if x > biggest:\n"
             "            biggest = x\n"
             "    return total, biggest"),
    mcq("rt-04", TIME, "intermediate",
        "`a` has n elements and `b` is a list with m elements. What does this cost?",
        ["Θ(n)", "Θ(n + m)", "Θ(n · m)", "Θ(n^2)"],
        2,
        "`x in b` scans the list b, which costs up to m comparisons, and it runs once per element of a. Converting b "
        "to a set first makes the whole function Θ(n + m) on average.",
        code="common = [x for x in a if x in b]"),
    mcq("rt-05", TIME, "intermediate",
        "What is the tightest bound on the total number of times `work()` runs?",
        ["Θ(log n)", "Θ(n)", "Θ(n log n)", "Θ(n^2)"],
        1,
        "The inner loop runs 1 + 2 + 4 + ... + 2^(k-1) = 2^k - 1 times, and 2^(k-1) < n, so the total is below 2n. "
        "Multiplying 'log n outer iterations' by 'up to n inner iterations' gives O(n log n), which is a true bound "
        "but not tight.",
        code="i = 1\n"
             "while i < n:\n"
             "    for j in range(i):\n"
             "        work()\n"
             "    i *= 2"),
    numeric("rt-06", TIME, "beginner",
            "How many times does the body of `i = 1` / `while i * i <= n: i += 1` run for n = 100?",
            10,
            "It runs for i = 1, 2, ..., 10 and stops at i = 11, because 121 > 100. That is floor(sqrt(n)) = 10 "
            "iterations: a Θ(sqrt n) loop.",
            tol=0, verify="__import__('math').isqrt(100)"),
    multi("rt-07", TIME, "intermediate",
          "`nums` is a Python list of length n. Which of these operations cost Θ(n) rather than O(1)? Select all that "
          "apply.",
          ["nums[i]", "nums[:k] for k close to n", "x in nums", "nums.append(x) (amortised)", "nums.insert(0, x)",
           "sum(nums)"],
          [1, 2, 4, 5],
          "Indexing is O(1) and append is O(1) amortised. A slice copies k elements, `in` scans the list, insert at "
          "the front shifts every element, and sum visits every element."),
    numeric("rt-08", TIME, "intermediate",
            "The loop `for i in range(n): k = n; while k > 0: k //= 2` (the inner `while` inside the `for`). How "
            "many times does the body of the inner loop run in total for n = 8?",
            32,
            "The inner loop always starts from n = 8 and runs 8, 4, 2, 1 -> 4 times. The outer loop runs 8 times: "
            "8 * 4 = 32. In general n(floor(log2 n) + 1), which is Θ(n log n).",
            tol=0),
    tf("rt-09", TIME, "beginner",
       "Any code with two nested loops runs in Θ(n^2) time.",
       False,
       "The total depends on how many times the inner body runs. A doubling outer loop with an inner loop of length "
       "i is Θ(n); a two-pointer loop whose inner pointer never moves back is Θ(n); nested loops over inputs of sizes "
       "n and m cost Θ(n · m)."),
    tf("rt-10", TIME, "intermediate",
       "When the input size doubles and the operation count roughly quadruples, the algorithm is probably quadratic.",
       True,
       "For T(n) = c n^2, T(2n) / T(n) = 4. A ratio near 2 suggests linear, a bit above 2 suggests n log n, and near "
       "8 suggests cubic."),
    output("rt-11", TIME, "intermediate",
           "nums = list(range(20))\n"
           "copied = 0\n"
           "for i in range(len(nums)):\n"
           "    part = nums[:i + 1]\n"
           "    copied += len(part)\n"
           "print(copied)",
           "210",
           "Each slice copies i + 1 elements, for a total of 1 + 2 + ... + 20 = 20 * 21 / 2 = 210. A slice inside a "
           "loop turned a linear task into a quadratic one."),
    mcq("rt-12", TIME, "advanced",
        "What is the time complexity of this loop, which finds runs of equal values in a list of length n?",
        ["Θ(n)", "Θ(n log n)", "Θ(n^2)", "It depends on how many runs there are"],
        0,
        "The inner loop moves j forward and the outer loop jumps i to j, so every index is passed by j exactly once "
        "over the whole run. Count the total movement of the pointers, not the product of the loop lengths.",
        code="i = 0\n"
             "while i < len(nums):\n"
             "    j = i\n"
             "    while j < len(nums) and nums[j] == nums[i]:\n"
             "        j += 1\n"
             "    i = j"),
    # ---- Space Complexity ----
    mcq("sp-01", SPACE, "beginner",
        "When someone says an algorithm uses O(1) space, which memory do they almost always mean?",
        ["The extra (auxiliary) memory it allocates, not counting the input",
         "The input plus everything the algorithm allocates",
         "Only the memory of the returned result",
         "The number of bytes of the program's source code"],
        0,
        "Total space can never be below the size of the input, so 'O(1) space' only makes sense for auxiliary "
        "space: the extra structures and the call stack. Say which convention you use, and whether the output "
        "counts."),
    mcq("sp-02", SPACE, "beginner",
        "What is the auxiliary space of this function on a list of n numbers?",
        ["Θ(1)", "Θ(log n)", "Θ(n)", "Θ(n^2)"],
        2,
        "It allocates no lists, but each call waits for the next one, so n + 1 frames are alive at the deepest "
        "point. The call stack is memory: Θ(n).",
        code="def total(nums, i=0):\n"
             "    if i == len(nums):\n"
             "        return 0\n"
             "    return nums[i] + total(nums, i + 1)"),
    tf("sp-03", SPACE, "beginner",
       "Naive recursive Fibonacci, `fib(n) = fib(n - 1) + fib(n - 2)`, uses exponential space because it makes an "
       "exponential number of calls.",
       False,
       "Space depends on how many frames are alive at once, not on the total number of calls. A frame is freed when "
       "its call returns, and the deepest chain is fib(n), fib(n - 1), ..., fib(1): Θ(n) space with exponential "
       "time. fib(25) makes 242,785 calls but needs only 25 frames."),
    output("sp-04", SPACE, "intermediate",
           "live = peak = 0\n"
           "def f(nums):\n"
           "    global live, peak\n"
           "    live += len(nums)\n"
           "    peak = max(peak, live)\n"
           "    if nums:\n"
           "        f(nums[1:])\n"
           "    live -= len(nums)\n"
           "f(list(range(12)))\n"
           "print(peak)",
           "78",
           "Each live frame keeps its own slice: 12 + 11 + ... + 1 + 0 = 12 * 13 / 2 = 78 cells at the deepest point. "
           "Slicing turned a Θ(n) recursion into Θ(n^2) space. Passing an index instead keeps one frame per element "
           "and no copies."),
    numeric("sp-05", SPACE, "intermediate",
            "A function splits the range [0, n) in half and recurses on both halves until a range has length 1. "
            "Counting the top call, how many frames are alive at the deepest point when n = 1000?",
            11,
            "The depth is ceil(log2 n) + 1. log2 1000 is about 9.97, so ceil gives 10, plus one for the top call: 11. "
            "The function makes about 2n calls in total, but at most 11 are alive at once.",
            tol=0, verify="(1000 - 1).bit_length() + 1"),
    multi("sp-06", SPACE, "intermediate",
          "Which of these use Θ(1) auxiliary space on a list `nums` of length n? Select all that apply.",
          ["`nums.reverse()`",
           "`nums = nums[::-1]`",
           "A loop that keeps a running maximum in one variable",
           "`sorted(nums)[-1]`",
           "Swapping `nums[lo]` and `nums[hi]` while two indices move towards each other"],
          [0, 2, 4],
          "`nums.reverse()`, a running maximum and two-index swaps keep only a few variables. `nums[::-1]` builds a "
          "new reversed list and rebinds the name, and `sorted` returns a new sorted list: both are Θ(n)."),
    mcq("sp-07", SPACE, "intermediate",
        "A DP fills an (n + 1) x (m + 1) table where each row depends only on the row above. You keep two rows of "
        "length m + 1 instead. What do you lose?",
        ["Nothing: the value and the solution can both still be recovered",
         "The ability to rebuild the optimal solution itself (for example the actual subsequence), not its value",
         "Correctness for inputs where n < m",
         "The time complexity gets worse by a factor of m"],
        1,
        "Two rows give the same optimal value, and the time is unchanged. Rebuilding the actual choices needs the "
        "earlier rows, which were dropped. Linear-space reconstruction is possible, but needs a cleverer algorithm "
        "such as Hirschberg's."),
    output("sp-08", SPACE, "beginner",
           "def build(n):\n"
           "    return [] if n == 0 else build(n - 1) + [n]\n"
           "print(len(build(6)), build(4))",
           "6 [1, 2, 3, 4]",
           "The final list has n items, and the recursion is n + 1 frames deep, so the space is at least Θ(n). Each "
           "`+` also builds a new list, copying 1 + 2 + ... + n items in total: Θ(n^2) time."),
    tf("sp-09", SPACE, "intermediate",
       "Converting a recursive tree traversal into a loop with an explicit stack lowers its space complexity from "
       "Θ(h) to Θ(1), where h is the height of the tree.",
       False,
       "The explicit stack holds what the call stack held: about one entry per level, so it is still Θ(h). The "
       "benefit is avoiding CPython's recursion limit, not using less memory. Θ(1)-space traversals exist (Morris "
       "traversal) but they temporarily modify the tree."),
    mcq("sp-10", SPACE, "intermediate",
        "Which line uses the least peak memory for a large n?",
        ["`total = sum([x * x for x in range(n)])`",
         "`total = sum(x * x for x in range(n))`",
         "`squares = list(map(lambda x: x * x, range(n))); total = sum(squares)`",
         "`total = sum(sorted(x * x for x in range(n)))`"],
        1,
        "The generator expression produces one square at a time and `sum` keeps only a running total: Θ(1) extra. "
        "The others build a list of n squares first (Θ(n)), and `sorted` also adds Θ(n log n) time."),
    numeric("sp-11", SPACE, "advanced",
            "An iterative in-order traversal pushes nodes onto a stack while walking left. What is the largest "
            "stack size on a tree of 4095 nodes that is a chain where every node has only a left child?",
            4095,
            "Walking left from the root pushes every node before the first pop, because each node's only child is on "
            "the left. On a perfectly balanced tree of 4095 nodes (height 11) the stack would peak at 12 entries.",
            tol=0, verify="4095"),
    multi("sp-12", SPACE, "advanced",
          "A function returns every subset of a list of n distinct items. Which statements are true? Select all that "
          "apply.",
          ["The output alone needs Θ(n · 2^n) memory, counting the items inside the subsets",
           "Its auxiliary space can be O(n) if the output is not counted, using backtracking with one shared list",
           "Its space can never be smaller than its time",
           "If it uses recursion, the stack depth is about n"],
          [0, 1, 3],
          "There are 2^n subsets with n/2 items on average, so the output is Θ(n · 2^n). Excluding the output, "
          "backtracking keeps one current subset and a recursion n deep. Space is always at most proportional to "
          "time, not the other way round, because writing a cell takes a step."),
    # ---- Amortized Analysis ----
    mcq("am-01", AMORT, "beginner",
        "A Python list sometimes copies all its elements during `append`. Why is `append` still called O(1)?",
        ["The copies are done in a background thread",
         "Capacity grows by a constant factor, so the copies over n appends total O(n), which is O(1) per append "
         "amortised",
         "Python lists are linked lists, so appending never copies",
         "Copying is free because it is done in C"],
        1,
        "Geometric growth makes resizes rare: with doubling, n appends copy fewer than 2n elements in total. Each "
        "append is O(1) amortised, although a single append that triggers a resize costs O(n)."),
    tf("am-02", AMORT, "beginner",
       "Amortised O(1) means that every single operation finishes in constant time.",
       False,
       "Amortised bounds limit the total cost of a sequence. An individual operation can still be expensive: an "
       "append that resizes a list of a million elements copies a million references."),
    numeric("am-03", AMORT, "beginner",
            "A dynamic array starts with capacity 1 and doubles when full. How many element copies happen in total "
            "during 1000 appends?",
            1023,
            "Resizes happen when the size reaches 1, 2, 4, ..., 512, copying that many elements each time: "
            "1 + 2 + ... + 512 = 1023, which is less than 2 * 1000.",
            tol=0, verify="sum(2**j for j in range(10))"),
    mcq("am-04", AMORT, "intermediate",
        "A dynamic array grows by 100 slots each time it is full, instead of doubling. What is the amortised cost of "
        "an append over n appends?",
        ["O(1)", "O(log n)", "Θ(n)", "Θ(n^2)"],
        2,
        "A resize every 100 appends copies the whole array, so the copies sum to about n^2 / 200: Θ(n^2) in total "
        "and Θ(n) per append. 10,000 appends copy 495,100 elements, against 16,383 with doubling."),
    output("am-05", AMORT, "intermediate",
           "flips, bits = 0, []\n"
           "for _ in range(8):\n"
           "    i = 0\n"
           "    while i < len(bits) and bits[i] == 1:\n"
           "        bits[i] = 0\n"
           "        flips += 1\n"
           "        i += 1\n"
           "    if i == len(bits):\n"
           "        bits.append(1)\n"
           "    else:\n"
           "        bits[i] = 1\n"
           "    flips += 1\n"
           "print(flips)",
           "15",
           "Bit 0 flips 8 times, bit 1 four times, bit 2 twice and bit 3 once: 15 = 2 * 8 - 1. The total is always "
           "2n - popcount(n), under 2 flips per increment, even though one increment (7 -> 8) flips 4 bits."),
    multi("am-06", AMORT, "intermediate",
          "Which statements about the accounting method for a doubling array are true? Select all that apply.",
          ["Charging 3 per append is enough: the bank never goes negative",
           "Charging 2 per append is enough",
           "The charge pays for the element's own write and saves for future copies",
           "The charges must equal the actual costs operation by operation"],
          [0, 2],
          "Each append pays 1 for its write and saves 2. When an array of capacity c fills, the c/2 elements added "
          "since the last resize have saved c coins, enough to copy c elements. A charge of 2 goes into debt at the "
          "fifth append. Charges only need to cover the total, not each operation."),
    numeric("am-07", AMORT, "intermediate",
            "Using the potential Φ = 2·size − capacity for a doubling array, what is the amortised cost of an append "
            "that resizes an array from capacity 16 (size 16) to capacity 32?",
            3,
            "Actual cost: 16 copies + 1 write = 17. Φ changes from 2·16 − 16 = 16 to 2·17 − 32 = 2, a change of −14. "
            "Amortised cost 17 − 14 = 3, the same as a cheap append (1 + 2).",
            tol=0, verify="(16 + 1) + (2 * 17 - 32) - (2 * 16 - 16)"),
    mcq("am-08", AMORT, "intermediate",
        "How does amortised analysis differ from average-case analysis?",
        ["They are the same thing",
         "Amortised analysis bounds the total of every sequence of operations; average-case analysis takes an "
         "expectation over random inputs",
         "Amortised analysis only applies to randomised algorithms",
         "Average-case analysis is always the stronger guarantee"],
        1,
        "Amortised bounds are worst-case bounds on sequences: no assumption about the input is needed. Average-case "
        "bounds can fail badly on unlucky or adversarial inputs, such as an already sorted list for a naive quick "
        "sort."),
    tf("am-09", AMORT, "advanced",
       "A dynamic array that halves its capacity as soon as it is half empty keeps O(1) amortised push and pop.",
       False,
       "Alternating push and pop at the boundary resizes on every operation: the push doubles the array and the "
       "next pop halves it, copying about n elements each time. Halving at a quarter full leaves room on both "
       "sides and restores O(1) amortised cost."),
    output("am-10", AMORT, "intermediate",
           "inbox, outbox, moves = [], [], 0\n"
           "def pop():\n"
           "    global moves\n"
           "    if not outbox:\n"
           "        while inbox:\n"
           "            outbox.append(inbox.pop())\n"
           "            moves += 1\n"
           "    return outbox.pop()\n"
           "for x in [1, 2, 3]:\n"
           "    inbox.append(x)\n"
           "a = pop()\n"
           "inbox.append(4)\n"
           "b, c, d = pop(), pop(), pop()\n"
           "print(a, b, c, d, moves)",
           "1 2 3 4 4",
           "The first pop moves 1, 2, 3 to outbox (3 moves) and returns 1. 4 waits in inbox until outbox is empty, "
           "then moves (1 more). Each item moves once, so n operations cost O(n): O(1) amortised."),
    mcq("am-11", AMORT, "advanced",
        "For the potential method to give a valid upper bound on the total actual cost, what must hold for the "
        "potential Φ?",
        ["Φ must be constant",
         "Φ after the last operation must be at least Φ before the first",
         "Φ must decrease with every operation",
         "Φ must equal the number of elements"],
        1,
        "The amortised costs sum to the actual total plus Φn − Φ0 (the sum telescopes). If Φn ≥ Φ0, the amortised "
        "total is an upper bound. Usually Φ0 = 0 and Φ ≥ 0 throughout."),
    multi("am-12", AMORT, "advanced",
          "Which of these operations are O(1) amortised but not O(1) in the worst case? Select all that apply.",
          ["`list.append(x)`", "`list.pop()` from the end, ignoring any shrinking",
           "Adding a new key to a `dict`", "`collections.deque.appendleft(x)`",
           "Popping from a queue built from two stacks"],
          [0, 2, 4],
          "Appends and dict insertions occasionally resize and copy everything; a two-stack queue occasionally moves "
          "a whole stack. `list.pop()` from the end never needs to copy, and `deque.appendleft` is worst-case O(1) "
          "because a deque is a linked list of fixed-size blocks."),
    # ---- Recurrences and the Master Theorem ----
    mcq("rec-01", REC, "beginner",
        "Which recurrence describes this function's running time?",
        ["T(n) = T(n/2) + 1", "T(n) = 2T(n/2) + 1", "T(n) = 2T(n/2) + n", "T(n) = T(n - 1) + n"],
        2,
        "Two recursive calls on halves give 2T(n/2). The slices and the merge loop each touch n elements: Θ(n) "
        "work outside the calls. This is merge sort's recurrence, Θ(n log n).",
        code="def f(nums):\n"
             "    if len(nums) <= 1:\n"
             "        return nums\n"
             "    mid = len(nums) // 2\n"
             "    return merge(f(nums[:mid]), f(nums[mid:]))   # merge is a linear loop"),
    numeric("rec-02", REC, "beginner",
            "How many moves does the optimal Towers of Hanoi solution need for 12 discs?",
            4095,
            "T(n) = 2T(n - 1) + 1 with T(0) = 0 solves to 2^n - 1. For 12 discs: 4096 - 1 = 4095.",
            tol=0, verify="2**12 - 1"),
    mcq("rec-03", REC, "intermediate",
        "Solve T(n) = 4T(n/2) + n.",
        ["Θ(n)", "Θ(n log n)", "Θ(n^2)", "Θ(n^2 log n)"],
        2,
        "a = 4, b = 2, so log_b a = 2, which is bigger than d = 1: the leaves dominate and T(n) = Θ(n^2). The level "
        "sums n, 2n, 4n, ... double, so the bottom level (n^2 leaves) outweighs the rest."),
    mcq("rec-04", REC, "intermediate",
        "Solve T(n) = 2T(n/2) + n^2.",
        ["Θ(n)", "Θ(n log n)", "Θ(n^2)", "Θ(n^2 log n)"],
        2,
        "log_2 2 = 1 < d = 2: the root dominates. Level sums n^2, n^2/2, n^2/4, ... form a geometric series bounded "
        "by 2n^2, so T(n) = Θ(n^2)."),
    tf("rec-05", REC, "intermediate",
       "The master theorem shows that T(n) = 2T(n - 1) + 1 is Θ(n).",
       False,
       "The master theorem needs subproblems of size n/b with b > 1. Here the size only drops by 1, and the number of "
       "calls doubles at every level: T(n) = 2^n - 1, exponential."),
    output("rec-06", REC, "beginner",
           "calls = 0\n"
           "def search(lo, hi):\n"
           "    global calls\n"
           "    calls += 1\n"
           "    if hi - lo <= 1:\n"
           "        return\n"
           "    search((lo + hi) // 2, hi)\n"
           "search(0, 2000)\n"
           "print(calls)",
           "12",
           "The call keeps the right half, which has ceil(len / 2) items: 2000, 1000, 500, 250, 125, 63, 32, 16, 8, 4, "
           "2, 1. That is ceil(log2 n) + 1 = 12 calls. Halving with floor instead (n // 2) would give "
           "floor(log2 n) + 1 = 11. Rounding changes the count by at most one, never the Θ(log n) class."),
    numeric("rec-07", REC, "intermediate",
            "Merge sort's merges write every element once per level. How many element writes do they make in total "
            "when sorting 8192 items (a power of two)?",
            106496,
            "n log2 n = 8192 × 13 = 106,496: 13 levels of merging, each writing all 8192 elements.",
            tol=0, verify="8192 * 13"),
    multi("rec-08", REC, "intermediate",
          "Which recurrences solve to Θ(n log n)? Select all that apply.",
          ["T(n) = 2T(n/2) + n", "T(n) = T(n/2) + n", "T(n) = 4T(n/4) + n", "T(n) = 3T(n/3) + n",
           "T(n) = 2T(n/2) + 1"],
          [0, 2, 3],
          "For aT(n/a) + n we have log_a a = 1 = d: case 2, Θ(n log n). T(n/2) + n has log_2 1 = 0 < 1: root "
          "dominates, Θ(n). 2T(n/2) + 1 has log_2 2 = 1 > 0: leaves dominate, Θ(n)."),
    mcq("rec-09", REC, "intermediate",
        "Fast exponentiation computes `half = power(x, n // 2)` once and returns `half * half` (times x if n is odd). "
        "A buggy version returns `power(x, n // 2) * power(x, n // 2)`. What are their costs in multiplications?",
        ["Both Θ(log n)", "Θ(log n) and Θ(n)", "Θ(log n) and Θ(n log n)", "Both Θ(n)"],
        1,
        "One call per level gives T(n) = T(n/2) + 1 = Θ(log n). Two calls give T(n) = 2T(n/2) + 1, whose leaves "
        "dominate: Θ(n), no better than multiplying n times."),
    numeric("rec-10", REC, "advanced",
            "Karatsuba multiplication satisfies T(n) = 3T(n/2) + Θ(n). To three decimal places, what is the exponent "
            "c in T(n) = Θ(n^c)?",
            1.585,
            "log_2 3 is about 1.58496, which is larger than d = 1, so the leaves dominate: Θ(n^1.585). Using four "
            "half-size products would give log_2 4 = 2, no better than schoolbook multiplication.",
            tol=0.0005, verify="__import__('math').log2(3)"),
    tf("rec-11", REC, "advanced",
       "In case 2 of the master theorem (d = log_b a), the extra log factor appears because each of the about "
       "log_b n levels of the recursion tree does the same amount of work.",
       True,
       "When a/b^d = 1, level i costs a^i (n/b^i)^d = n^d for every i. Summing n^d over log_b n levels gives "
       "Θ(n^d log n)."),
    output("rec-12", REC, "advanced",
           "from functools import lru_cache\n"
           "@lru_cache(maxsize=None)\n"
           "def T(n):\n"
           "    return 1 if n < 2 else 3 * T(n // 2) + n\n"
           "print(T(64), round(T(128) / T(64), 2))",
           "2059 3.06",
           "T(64) unrolls to 2059. The doubling ratio 3.06 settles towards 2^(log2 3) = 3 as n grows, the signature of "
           "Θ(n^log2 3), not of Θ(n log n) (just above 2) or Θ(n^2) (4)."),
]
