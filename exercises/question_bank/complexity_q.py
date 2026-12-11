"""Quiz questions for the Complexity Analysis module (foundations.complexity.*)."""
from exercises.question_bank import mcq, multi, numeric, output, tf

INTRO = "foundations.complexity.algorithms_intro"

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
]
