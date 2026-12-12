"""Quiz questions for the Searching and Sorting domain (searching_sorting.*)."""
from exercises.question_bank import mcq, multi, numeric, output, tf

LIN = "searching_sorting.searching.linear_search"
BIN = "searching_sorting.searching.binary_search"
BSA = "searching_sorting.searching.binary_search_answer"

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
    # ---- Binary Search ----
    output("bin-01", BIN, "beginner",
           "a = [3, 7, 11, 15, 19, 24, 28, 31]\n"
           "lo, hi, mids = 0, len(a) - 1, []\n"
           "while lo <= hi:\n"
           "    mid = (lo + hi) // 2\n"
           "    mids.append(a[mid])\n"
           "    if a[mid] == 24:\n"
           "        break\n"
           "    if a[mid] < 24:\n"
           "        lo = mid + 1\n"
           "    else:\n"
           "        hi = mid - 1\n"
           "print(mids)",
           "[15, 24]",
           "The first middle is index 3, value 15, which is too small, so the search continues in indices 4 to 7. "
           "Their middle is index 5, value 24."),
    numeric("bin-02", BIN, "beginner",
            "At most how many loop iterations does binary search need on a sorted list of 1,000,000 values?",
            20,
            "Each iteration leaves at most half of the values, so the bound is floor(log2 n) + 1, the number of "
            "binary digits of n. 1,000,000 has 20 binary digits, and the lesson's program measures 20.",
            verify="print((1000000).bit_length())"),
    numeric("bin-03", BIN, "intermediate",
            "Binary search needs at most 10 iterations for 1000 values. How many does it need, at most, for 1024 "
            "values?",
            11,
            "1024 = 2^10 has 11 binary digits, so floor(log2 1024) + 1 = 11. Crossing a power of two adds one "
            "iteration, which the lesson's table shows.",
            verify="print((1024).bit_length())"),
    output("bin-04", BIN, "beginner",
           "import bisect\n"
           "b = [1, 2, 2, 2, 5, 5, 8]\n"
           "print(bisect.bisect_left(b, 2), bisect.bisect_right(b, 2), bisect.bisect_left(b, 4))",
           "1 4 4",
           "The first 2 is at index 1 and the first value greater than 2 is at index 4, so there are 4 - 1 = 3 twos. "
           "4 is missing, and it would be inserted at index 4, before the first 5."),
    mcq("bin-05", BIN, "intermediate",
        "In the half-open lower-bound search (`lo, hi = 0, len(a)`, `while lo < hi`), what should happen when "
        "`a[mid] >= x`?",
        ["`hi = mid`, because mid itself may be the answer", "`hi = mid - 1`", "`lo = mid`", "return mid at once"],
        0,
        "Lower bound is the first index with a value at least x, and mid has such a value, so it must stay in "
        "the interval. Since mid < hi whenever lo < hi, setting hi = mid still shrinks the interval."),
    tf("bin-06", BIN, "intermediate",
       "Writing `lo = mid` instead of `lo = mid + 1` in a lower-bound search can make the loop run forever.",
       True,
       "When hi = lo + 1, mid = lo, so lo = mid changes nothing and the interval never shrinks. The lesson's "
       "program gets stuck on lower_bound([1, 3], 2) at lo = 0, hi = 1, while target 0 still works."),
    output("bin-07", BIN, "intermediate",
           "def lower_bound(a, x):\n"
           "    lo, hi = 0, len(a)\n"
           "    while lo < hi:\n"
           "        mid = (lo + hi) // 2\n"
           "        if a[mid] < x:\n"
           "            lo = mid + 1\n"
           "        else:\n"
           "            hi = mid\n"
           "    return lo\n"
           "c = [2, 4, 4, 4, 4, 7, 9, 9]\n"
           "print(lower_bound(c, 4), lower_bound(c, 5) - 1, lower_bound(c, 10))",
           "1 4 8",
           "The first 4 is at index 1. The first value at least 5 is the 7 at index 5, so the last 4 is at index 4. "
           "Nothing is at least 10, so the answer is len(c) = 8."),
    mcq("bin-08", BIN, "beginner",
        "Which condition must hold for binary search on a list to give correct answers?",
        ["The list is sorted", "The list has no repeated values", "The list length is a power of two",
         "The list holds integers"],
        0,
        "Binary search discards half the list on the assumption that everything on one side of mid is smaller "
        "and everything on the other side larger. Repeats, odd lengths and any comparable values are fine."),
    output("bin-09", BIN, "advanced",
           "def search_rotated(a, t):\n"
           "    lo, hi = 0, len(a) - 1\n"
           "    while lo <= hi:\n"
           "        mid = (lo + hi) // 2\n"
           "        if a[mid] == t:\n"
           "            return mid\n"
           "        if a[lo] <= a[mid]:\n"
           "            if a[lo] <= t < a[mid]:\n"
           "                hi = mid - 1\n"
           "            else:\n"
           "                lo = mid + 1\n"
           "        else:\n"
           "            if a[mid] < t <= a[hi]:\n"
           "                lo = mid + 1\n"
           "            else:\n"
           "                hi = mid - 1\n"
           "    return -1\n"
           "r = [40, 52, 61, 70, 3, 9, 15, 22, 31]\n"
           "print(search_rotated(r, 9), search_rotated(r, 61), search_rotated(r, 50))",
           "5 2 -1",
           "For 9: mid is index 4 (value 3); the left half [40, 52, 61, 70, 3] is not in order, so the right half "
           "is, and 9 lies in 3..31, so the search goes right and finds 9 at index 5. 61 is in the ordered left "
           "half. 50 is in neither run."),
    multi("bin-10", BIN, "intermediate",
          "Which questions can lower and upper bounds answer on a sorted list in O(log n)?",
          ["How many copies of x are there?", "Where should x be inserted to keep the list sorted?",
           "How many values lie between low and high?", "Which value appears most often?"],
          [0, 1, 2],
          "Copies are upper - lower, the insertion point is the lower bound, and a range count is "
          "upper(high) - lower(low). The most frequent value needs a look at every run of equal values."),
    tf("bin-11", BIN, "beginner",
       "Binary search is a good way to find a value in a singly linked list whose values are sorted.",
       False,
       "Binary search needs to jump to the middle in O(1). In a linked list, reaching the middle means following "
       "about n/2 links, so a binary search costs O(n) per search and gives no advantage over a linear search."),
    numeric("bin-12", BIN, "intermediate",
            "Guessing a whole number from 1 to 100, with the answer 'higher' or 'lower' after each wrong guess, how "
            "many guesses are always enough if you guess the middle each time?",
            7,
            "Each guess halves the numbers left, and 2^7 = 128 is the first power of two at least 100, so 7 guesses "
            "are always enough (floor(log2 100) + 1 = 7).",
            verify="print((100).bit_length())"),
    # ---- Binary Search on the Answer ----
    output("bsa-01", BSA, "beginner",
           "def first_true(lo, hi, ok):\n"
           "    hi += 1\n"
           "    while lo < hi:\n"
           "        mid = (lo + hi) // 2\n"
           "        if ok(mid):\n"
           "            hi = mid\n"
           "        else:\n"
           "            lo = mid + 1\n"
           "    return lo\n"
           "print(first_true(0, 100, lambda x: x * x >= 50))",
           "8",
           "x * x >= 50 is false up to 7 (49) and true from 8 (64) on, so the first true value is 8."),
    output("bsa-02", BSA, "intermediate",
           "def days(ws, cap):\n"
           "    d, load = 1, 0\n"
           "    for w in ws:\n"
           "        if load + w > cap:\n"
           "            d, load = d + 1, 0\n"
           "        load += w\n"
           "    return d\n"
           "ws = [3, 2, 2, 4, 1, 4]\n"
           "print(days(ws, 5), days(ws, 6), days(ws, 16))",
           "4 3 1",
           "With capacity 5 the days carry [3, 2], [2], [4, 1] and [4]: 4 days. With 6 they carry [3, 2], [2, 4] "
           "and [1, 4]: 3 days. 16 is the total weight, so everything goes on day one."),
    mcq("bsa-03", BSA, "beginner",
        "What must be true of the check `ok(x)` for binary search on the answer to work?",
        ["Once it becomes true as x grows, it stays true for every larger x",
         "It must run in O(1) time",
         "It must be true for exactly one value of x",
         "The candidate values must be stored in a sorted list"],
        0,
        "The search assumes the pattern false ... false true ... true (or the reverse), so that one check tells it "
        "which half to throw away. The check may take any time, and no list of candidates is needed."),
    numeric("bsa-04", BSA, "beginner",
            "About how many checks does binary search on the answer need when the answer is a whole number between "
            "1 and 1,000,000,000?",
            30,
            "Each check halves the range, so it needs about log2 of the range size: the bit length of 10^9, which "
            "is 30. The lesson's table measures 30.",
            verify="print((10 ** 9).bit_length())"),
    mcq("bsa-05", BSA, "intermediate",
        "For the smallest ship capacity that moves every package within D days, which search range is right?",
        ["From max(weights) to sum(weights)", "From 1 to max(weights)", "From 0 to D",
         "From min(weights) to max(weights)"],
        0,
        "Every package must fit, so the capacity is at least the heaviest; one day for everything works, so the "
        "total weight is always enough. The answer lies between them."),
    tf("bsa-06", BSA, "intermediate",
       "If capacity c ships every package within D days, then every capacity larger than c does too.",
       True,
       "A larger capacity can carry at least the same run of packages each day, so the greedy loading never needs "
       "more days. This is the monotone property that makes the binary search correct."),
    output("bsa-07", BSA, "intermediate",
           "def first_true(lo, hi, ok):\n"
           "    hi += 1\n"
           "    while lo < hi:\n"
           "        mid = (lo + hi) // 2\n"
           "        if ok(mid):\n"
           "            hi = mid\n"
           "        else:\n"
           "            lo = mid + 1\n"
           "    return lo\n"
           "cond = 'FFTFFFFTTT'\n"
           "print(first_true(0, 9, lambda i: cond[i] == 'T'), cond.index('T'))",
           "7 2",
           "The first middle index is 5, where the condition is false, so the search drops indices 0 to 5, "
           "including the true value at 2. The condition flips more than once, so binary search gives a wrong "
           "answer."),
    mcq("bsa-08", BSA, "intermediate",
        "You search for the LAST value where `ok` is true with `lo = mid` when `ok(mid)` holds and `hi = mid - 1` "
        "otherwise. How must mid be computed?",
        ["`mid = (lo + hi + 1) // 2`, rounding up", "`mid = (lo + hi) // 2`, rounding down",
         "`mid = lo + 1`", "Either way works"],
        0,
        "With `hi = lo + 1`, rounding down gives `mid = lo`; if `ok(lo)` is true, `lo = mid` changes nothing and the "
        "loop never ends. Rounding up makes mid equal to hi, so the interval always shrinks."),
    numeric("bsa-09", BSA, "intermediate",
            "Two machines take 2 and 3 minutes per item and work at the same time. What is the least whole number "
            "of minutes in which they make at least 5 items together?",
            6,
            "In t minutes they make t // 2 + t // 3 items: 3 + 1 = 4 at t = 5 and 3 + 2 = 5 at t = 6.",
            verify="print(next(t for t in range(1, 100) if t // 2 + t // 3 >= 5))"),
    multi("bsa-10", BSA, "intermediate",
          "Which of these problems can be solved by binary search on the answer?",
          ["The smallest speed that finishes all tasks before a deadline",
           "The largest smallest distance between k stations on a line",
           "The k-th smallest value in the n by n multiplication table",
           "The most frequent value in an unsorted list"],
          [0, 1, 2],
          "The first three have a yes/no check that flips once: a faster speed, a smaller gap or a larger value "
          "never turns a yes into a no. The most frequent value has no condition that flips once as a number "
          "grows; count the values with a dict instead."),
    numeric("bsa-11", BSA, "advanced",
            "Bisection on real numbers starts with an interval of width 10 and halves it each step. After how many "
            "steps is the width below 0.001 for the first time?",
            14,
            "The width after k steps is 10 / 2^k. 10 / 2^13 is about 0.00122 and 10 / 2^14 is about 0.00061, so it "
            "takes 14 steps.",
            verify="print(next(k for k in range(100) if 10 / 2 ** k < 0.001))"),
    mcq("bsa-12", BSA, "advanced",
        "The check for the ship problem is O(n) and the total weight is W. What is the cost of the whole search?",
        ["O(n log W)", "O(n W)", "O(log W)", "O(n log n)"],
        0,
        "The search makes about log2 W checks, each a pass over the n packages, so O(n log W). Trying every "
        "capacity one by one would be O(n W)."),
]
