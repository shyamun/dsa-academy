"""Quiz questions for the Complexity Analysis module (foundations.complexity.*)."""
from exercises.question_bank import mcq, multi, numeric, output, tf

INTRO = "foundations.complexity.algorithms_intro"
ASYM = "foundations.complexity.asymptotic_notation"
TIME = "foundations.complexity.time_complexity"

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
]
