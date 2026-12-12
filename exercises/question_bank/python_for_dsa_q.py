"""Quiz questions for the Python for DSA module (foundations.python_for_dsa.*)."""
from exercises.question_bank import mcq, multi, numeric, output, tf

COSTS = "foundations.python_for_dsa.builtin_costs"

QUESTIONS = [
    # ---- Time Cost of Python Built-ins ----
    mcq("pyc-01", COSTS, "beginner",
        "`nums` is a list of n items. What is the cost of `x in nums` when `x` is not in the list?",
        ["O(1)", "O(log n)", "O(n)", "O(n log n)"],
        2,
        "A list keeps no index of its values, so `in` compares `x` with every item before it can answer 'no'. "
        "On 10,000 items that is 10,000 comparisons. A set answers the same question with one hash."),
    multi("pyc-02", COSTS, "beginner",
          "Which of these are O(n) on a list of n items (amortised costs count as their average)?",
          ["`nums.append(x)`", "`nums.pop(0)`", "`nums.insert(0, x)`", "`nums[-1]`", "`nums.count(x)`",
           "`len(nums)`"],
          [1, 2, 4],
          "`pop(0)` and `insert(0, x)` shift every other item by one slot, and `count` reads the whole list. "
          "`append` is amortised O(1), `nums[-1]` is index arithmetic and `len` reads a stored size."),
    output("pyc-03", COSTS, "beginner",
           "a = [1, 2, 3]\n"
           "b = a[:]\n"
           "c = a\n"
           "b.append(4)\n"
           "c.append(5)\n"
           "print(a, b)",
           "[1, 2, 3, 5] [1, 2, 3, 4]",
           "`a[:]` builds a new list, so appending to `b` leaves `a` alone. `c = a` only adds a second name for the "
           "same list, so `c.append(5)` changes `a`."),
    output("pyc-04", COSTS, "intermediate",
           "class Item:\n"
           "    eq = 0\n"
           "    def __init__(self, v):\n"
           "        self.v = v\n"
           "    def __eq__(self, other):\n"
           "        Item.eq += 1\n"
           "        return self.v == other.v\n"
           "    def __hash__(self):\n"
           "        return hash(self.v)\n"
           "\n"
           "items = [Item(v) for v in range(100)]\n"
           "Item(37) in items\n"
           "in_list = Item.eq\n"
           "Item.eq = 0\n"
           "Item(37) in set(items)\n"
           "print(in_list, Item.eq)",
           "38 1",
           "The list scan compares `Item(37)` with items 0, 1, ..., 37 and stops at the match: 38 comparisons. "
           "The set hashes `Item(37)`, goes to one slot and compares once to confirm the match. Building "
           "`set(items)` makes no `__eq__` calls, because the 100 values have different hashes."),
    tf("pyc-05", COSTS, "beginner",
       "`key in d` and `value in d.values()` both take O(1) time on average for a dict `d`.",
       False,
       "Only the keys are hashed. `in d.values()` walks every value and compares: O(n). If you need fast lookup by "
       "value, keep a second dict that maps each value to its key."),
    mcq("pyc-06", COSTS, "intermediate",
        "What is the total time of this function on a list of n numbers?",
        ["O(n)", "O(n log n)", "O(n^2)", "O(2^n)"],
        2,
        "`nums[1:]` copies n - 1 references before the recursive call, then n - 2, and so on: "
        "(n - 1) + (n - 2) + ... + 1 = n(n - 1)/2 copies. Passing an index instead of a slice makes it O(n).",
        code="def total(nums):\n"
             "    if not nums:\n"
             "        return 0\n"
             "    return nums[0] + total(nums[1:])"),
    numeric("pyc-07", COSTS, "intermediate",
            "A loop builds a list of 1000 items with `out.insert(0, x)`, starting from an empty list. Each insertion "
            "shifts every item already in the list by one slot. How many shifts happen in total?",
            499500,
            "The k-th insertion (counting from 1) shifts the k - 1 items already there, so the total is "
            "0 + 1 + ... + 999 = 1000 * 999 / 2 = 499,500. With `append` nothing shifts.",
            verify="sum(range(1000))"),
    output("pyc-08", COSTS, "intermediate",
           "class Item:\n"
           "    lt = 0\n"
           "    def __init__(self, v):\n"
           "        self.v = v\n"
           "    def __lt__(self, other):\n"
           "        Item.lt += 1\n"
           "        return self.v < other.v\n"
           "\n"
           "sorted([Item(v) for v in range(500)])\n"
           "print(Item.lt)",
           "499",
           "Timsort first looks for runs. An ascending list is one run, found by comparing each pair of neighbours "
           "once: n - 1 = 499 comparisons, and no merging is needed. Sorting nearly sorted data is close to linear."),
    mcq("pyc-09", COSTS, "intermediate",
        "You build a long string from 100,000 pieces. Which method is linear in every Python implementation?",
        ["`s += piece` in a loop", "`s = s + piece` in a loop", "`\"\".join(pieces)`",
         "`s = piece + s` in a loop"],
        2,
        "Strings are immutable, so the language allows every `+` to copy the whole string so far, which is O(n^2) in "
        "total. CPython often grows `s += piece` in place when nothing else refers to `s`, but that is an "
        "optimisation, not a promise. `join` measures the pieces, allocates once and copies each piece once. "
        "Prepending (`piece + s`) is never helped by the optimisation."),
    mcq("pyc-10", COSTS, "advanced",
        "Every key of a dict has the same hash value. Roughly how many key comparisons does inserting 1000 new keys "
        "take?",
        ["About 1000", "About 10,000", "About 500,000", "About 1,000,000,000"],
        2,
        "With one shared hash, the k-th insertion has to compare the new key with all k - 1 keys already stored, "
        "so the total is about 1000 * 999 / 2 = 499,500. A run in the lesson measured just over that. Good hashes "
        "keep this to a constant per insertion."),
    tf("pyc-11", COSTS, "beginner",
       "`len(nums)` takes O(n) time on a list because Python counts the items.",
       False,
       "A list stores its length, so `len` is O(1). The same holds for `str`, `tuple`, `dict` and `set`. Counting "
       "the items that match a condition, such as `sum(1 for x in nums if x > 0)`, is O(n)."),
    mcq("pyc-12", COSTS, "intermediate",
        "A breadth-first search over n nodes keeps its queue in a Python list and removes the next node with "
        "`queue.pop(0)`. What does that do to the search's running time?",
        ["Nothing: `pop(0)` is O(1)", "It adds a log n factor",
         "It can make the search O(n^2), because each `pop(0)` shifts the rest of the queue",
         "It makes the search exponential"],
        2,
        "Each `pop(0)` shifts every remaining item left, which costs up to O(n), and it happens once per node. "
        "`collections.deque.popleft()` is O(1), which keeps BFS at O(n + m) for n nodes and m edges."),
]
