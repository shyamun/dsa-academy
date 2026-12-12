"""Quiz questions for the Searching and Sorting domain (searching_sorting.*)."""
from exercises.question_bank import mcq, multi, numeric, output, tf

LIN = "searching_sorting.searching.linear_search"

QUESTIONS = [
    # ---- Linear Search ----
    output("lin-01", LIN, "beginner",
           "def linear_search(a, target):\n"
           "    for i, x in enumerate(a):\n"
           "        if x == target:\n"
           "            return i\n"
           "    return -1\n"
           "a = [6, 2, 9, 2, 4]\n"
           "print(linear_search(a, 2), linear_search(a, 4), linear_search(a, 5))",
           "1 4 -1",
           "The search stops at the first 2, at index 1, so the second 2 is never reached. 4 is the last item, and 5 "
           "is missing, so the function returns -1 after looking at every item."),
    numeric("lin-02", LIN, "beginner",
            "A list holds 1000 different values, and the target is equally likely to be at any position. On average, "
            "how many equality checks does a successful linear search make?",
            500.5,
            "Finding the item at position p (counting from 0) takes p + 1 checks, so the average is "
            "(1 + 2 + ... + 1000) / 1000 = (1000 + 1) / 2 = 500.5, the number the lesson's program counts.",
            verify="print(sum(p + 1 for p in range(1000)) / 1000)"),
    numeric("lin-03", LIN, "beginner",
            "How many equality checks does `x in a` make on a list of 1000 values when x is not in the list?",
            1000,
            "It cannot know that x is missing until it has compared x with every item, so it makes n = 1000 checks.",
            verify="class E(int):\n    n = 0\n    __hash__ = int.__hash__\n    def __eq__(self, o):\n"
                   "        E.n += 1\n        return int.__eq__(self, o)\na = [E(v) for v in range(1000)]\n"
                   "-1 in a\nprint(E.n)"),
    tf("lin-04", LIN, "beginner",
       "`x in s` takes about the same time whether `s` is a list or a set of the same values.",
       False,
       "On a list, `in` is a linear search: O(n). On a set it hashes x and looks in one place: O(1) on average. For "
       "many membership tests on the same data, build a set once."),
    output("lin-05", LIN, "beginner",
           "prices = [12, 45, 8, 120, 67]\n"
           "print(next((p for p in prices if p > 50), None), next((p for p in prices if p > 500), None))",
           "120 None",
           "`next` takes the first value the generator produces: 45 is not above 50, so the first is 120. No price is "
           "above 500, so the generator is empty and `next` returns the default, None."),
    mcq("lin-06", LIN, "intermediate",
        "What does the sentinel trick in linear search save?",
        ["The test that checks the index is still inside the list, once per item",
         "Half of the equality checks",
         "The need for the list to be sorted",
         "The memory used by the list"],
        0,
        "With the target placed at the end, the loop is sure to stop, so it needs only the value test. The lesson's "
        "program counts 2001 tests against 1001 for a missing item in a list of 1000."),
    output("lin-07", LIN, "intermediate",
           "lst = ['A', 'B', 'C', 'D', 'E']\n"
           "for key in ['D', 'D', 'B']:\n"
           "    i = lst.index(key)\n"
           "    lst.insert(0, lst.pop(i))\n"
           "print(lst)",
           "['B', 'D', 'A', 'C', 'E']",
           "Move to front: the first D moves to position 0, the second D is already there, and then B moves to the "
           "front, pushing D to position 1."),
    output("lin-08", LIN, "intermediate",
           "lst = ['A', 'B', 'C', 'D', 'E']\n"
           "for key in ['D', 'D', 'B']:\n"
           "    i = lst.index(key)\n"
           "    if i:\n"
           "        lst[i - 1], lst[i] = lst[i], lst[i - 1]\n"
           "print(lst)",
           "['A', 'B', 'D', 'C', 'E']",
           "Transpose moves a found item one place forward. D moves from index 3 to 2 and then to 1, which pushes B "
           "to index 2; the request for B then swaps it back in front of D."),
    numeric("lin-09", LIN, "intermediate",
            "Comparing values in pairs, how many order comparisons are needed to find both the minimum and the "
            "maximum of 1000 values?",
            1498,
            "One comparison sorts the first pair. Each of the other 499 pairs needs 3: one inside the pair, one "
            "against the minimum and one against the maximum. 1 + 3 * 499 = 1498, against 1998 for min and then max.",
            verify="n = 1000\nprint(1 + 3 * (n // 2 - 1))"),
    mcq("lin-10", LIN, "intermediate",
        "You will search an unsorted list of 10,000 values only 3 times. Which is cheapest in comparisons?",
        ["Three linear searches", "Sort once, then three binary searches", "Build a balanced tree, then search it",
         "Sort three times"],
        0,
        "Three linear searches cost about 3 * 5000 = 15,000 checks on average. Sorting costs about n log2 n, and "
        "the lesson's program counts 120,158 comparisons, so sorting pays off only from about 25 searches."),
    multi("lin-11", LIN, "beginner",
          "Which of these are linear searches when `a` is a Python list?",
          ["`x in a`", "`a.index(x)`", "`a.count(x)`", "`a[5]`"],
          [0, 1, 2],
          "`in`, `index` and `count` all scan the list item by item (count always to the end). `a[5]` jumps "
          "straight to slot 5, which is O(1)."),
    tf("lin-12", LIN, "intermediate",
       "Move to front helps even when every key is requested equally often.",
       False,
       "Self-organising lists gain only when some keys are much more popular than others. With even requests the "
       "expected position of a key stays about the same, and each move costs work of its own."),
]
