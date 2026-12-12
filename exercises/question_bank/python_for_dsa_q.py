"""Quiz questions for the Python for DSA module (foundations.python_for_dsa.*)."""
from exercises.question_bank import mcq, multi, numeric, output, tf

COSTS = "foundations.python_for_dsa.builtin_costs"
COLL = "foundations.python_for_dsa.collections_module"
HEAP = "foundations.python_for_dsa.heapq_bisect"
BENCH = "foundations.python_for_dsa.benchmarking"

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
    # ---- deque, Counter and defaultdict ----
    mcq("coll-01", COLL, "beginner",
        "Which operation is O(1) on a `collections.deque` but O(n) on a list of n items?",
        ["Reading the item at index n // 2", "Removing the first item", "Appending at the end",
         "Checking `x in container`"],
        1,
        "A list must shift every other item when the first one is removed. A deque keeps free space at both ends "
        "of its block list, so `popleft()` is O(1). Reading the middle is the opposite: O(1) for a list, O(n) for a "
        "deque. Appending at the end is O(1) for both, and `in` is O(n) for both."),
    output("coll-02", COLL, "beginner",
           "from collections import deque\n"
           "d = deque([1, 2, 3])\n"
           "d.appendleft(0)\n"
           "d.append(4)\n"
           "d.popleft()\n"
           "d.rotate(1)\n"
           "print(list(d))",
           "[4, 1, 2, 3]",
           "After the appends the deque is [0, 1, 2, 3, 4]. `popleft()` removes 0, giving [1, 2, 3, 4]. `rotate(1)` "
           "moves the last item to the front: [4, 1, 2, 3]."),
    output("coll-03", COLL, "beginner",
           "from collections import deque\n"
           "recent = deque(maxlen=3)\n"
           "for x in [5, 1, 4, 2, 3]:\n"
           "    recent.append(x)\n"
           "print(list(recent))",
           "[4, 2, 3]",
           "A deque with `maxlen=3` never holds more than 3 items. Each append to a full deque drops the item at the "
           "opposite end, so only the three newest values remain."),
    output("coll-04", COLL, "beginner",
           "from collections import Counter\n"
           "c = Counter('banana')\n"
           "print(c['a'], c['z'], len(c))",
           "3 0 3",
           "'banana' has three a's. A Counter returns 0 for a missing key such as 'z' and does not insert it, so "
           "`len(c)` still counts only the 3 distinct letters b, a and n."),
    output("coll-05", COLL, "intermediate",
           "from collections import Counter\n"
           "a = Counter('aabbbc')\n"
           "b = Counter('abbbbd')\n"
           "print(sorted((a - b).items()), sorted((a & b).items()))",
           "[('a', 1), ('c', 1)] [('a', 1), ('b', 3)]",
           "Subtraction keeps only positive results: a 2 - 1 = 1, b 3 - 4 is dropped, c 1 - 0 = 1, and d 0 - 1 is "
           "dropped. `&` keeps the smaller count of items in both: a min(2, 1) = 1 and b min(3, 4) = 3."),
    output("coll-06", COLL, "intermediate",
           "from collections import defaultdict\n"
           "d = defaultdict(int)\n"
           "if d['x'] == 0:\n"
           "    pass\n"
           "print(len(d), d.get('y'), len(d))",
           "1 None 1",
           "Reading `d['x']` on a missing key calls `int()`, stores 0 under 'x' and returns it, so the dict now has one "
           "key. `get` reads without inserting and returns None."),
    mcq("coll-07", COLL, "intermediate",
        "What is wrong with this grouping code on a plain dict?",
        ["Nothing; it groups correctly",
         "Nothing is stored: `get` returns a new empty list that is thrown away after the append",
         "It raises KeyError for a new key",
         "It is O(n^2)"],
        1,
        "`d.get(key, [])` returns a temporary list when the key is missing. The value is appended to that list, but "
        "the list is never stored in `d`. Use `d.setdefault(key, []).append(value)` or a `defaultdict(list)`.",
        code="d = {}\n"
             "for key, value in pairs:\n"
             "    d.get(key, []).append(value)"),
    output("coll-08", COLL, "intermediate",
           "from collections import Counter\n"
           "print(Counter(['b', 'a', 'b', 'a', 'c']).most_common(2))",
           "[('b', 2), ('a', 2)]",
           "'a' and 'b' both appear twice. `most_common` orders equal counts by first appearance, and 'b' was seen "
           "first. Sort with the key (-count, item) if you need alphabetical ties."),
    tf("coll-09", COLL, "beginner",
       "Iterating over a deque with `for i in range(len(d)): print(d[i])` is O(n) in total.",
       False,
       "Each `d[i]` walks from the nearer end of the deque, so indices near the middle cost O(n) and the loop is "
       "O(n^2) in total. `for x in d: print(x)` visits every item in O(n)."),
    numeric("coll-10", COLL, "intermediate",
            "A list of 1000 items is used as a queue and emptied with `pop(0)`. Each `pop(0)` moves every item that "
            "is left one slot to the left. How many moves happen in total?",
            499500,
            "Removing the first item from a list of k items moves the other k - 1, so the total is "
            "999 + 998 + ... + 0 = 1000 * 999 / 2 = 499,500. `deque.popleft()` moves nothing.",
            verify="sum(range(1000))"),
    mcq("coll-11", COLL, "advanced",
        "In the deque solution to 'maximum of every window of size k', why is the total time O(n) rather than O(nk)?",
        ["Because the deque never holds more than one index",
         "Because each index is appended once and removed at most once, so there are at most 2n deque operations",
         "Because `max` on a deque is O(1)", "Because k is a constant"],
        1,
        "The inner `while` loop can pop many indices in one step, but every pop removes an index that was appended "
        "earlier, and no index comes back. Across the whole run that is at most n appends and n pops, so the "
        "work is O(n) whatever k is."),
    multi("coll-12", COLL, "intermediate",
          "Which of these are correct anagram tests for strings s and t?",
          ["`Counter(s) == Counter(t)`", "`sorted(s) == sorted(t)`", "`set(s) == set(t)`",
           "`len(s) == len(t) and set(s) == set(t)`"],
          [0, 1],
          "Anagrams need the same letters with the same counts. Comparing Counters (O(n)) or sorted letters "
          "(O(n log n)) checks both. Sets forget counts: 'aab' and 'abb' have the same set and the same length but "
          "are not anagrams."),
    # ---- heapq and bisect ----
    mcq("heap-01", HEAP, "beginner",
        "`h` is a list kept with the `heapq` functions. What is guaranteed about it?",
        ["The whole list is sorted", "`h[0]` is the smallest item", "`h[-1]` is the largest item",
         "`h[1]` is the second smallest item"],
        1,
        "A min-heap only guarantees that every parent is at most its children, so the root `h[0]` is the smallest. "
        "The rest is partly ordered: `[1, 3, 2, 5, 9, 8]` is a valid heap whose second smallest item, 2, is at index 2."),
    output("heap-02", HEAP, "beginner",
           "import heapq\n"
           "h = []\n"
           "for x in [4, 1, 7, 3]:\n"
           "    heapq.heappush(h, x)\n"
           "print(heapq.heappop(h), heapq.heappop(h), h[0])",
           "1 3 4",
           "Pops always return the current smallest item: 1, then 3. The smallest of what is left, 4, is at `h[0]`."),
    mcq("heap-03", HEAP, "intermediate",
        "What does `heapq.heapify(nums)` cost on a list of n items?",
        ["O(log n)", "O(n)", "O(n log n)", "O(n^2)"],
        1,
        "Heapify sifts down each non-leaf from the bottom up. Most items are near the leaves and move only a few "
        "levels; the heights add up to n - log2(n + 1) in a perfect tree. The lesson measured 1737 comparisons for "
        "1023 items, under 2n. Pushing the items one by one is O(n log n) in the worst case."),
    output("heap-04", HEAP, "intermediate",
           "import heapq\n"
           "nums = [5, 1, 9, 3, 7]\n"
           "h = [-x for x in nums]\n"
           "heapq.heapify(h)\n"
           "print(-heapq.heappop(h), -h[0])",
           "9 7",
           "Negating every value turns the min-heap into a max-heap: the most negative value, -9, is popped first and "
           "negated back to 9. The largest remaining value, 7, is then at the root as -7."),
    mcq("heap-05", HEAP, "intermediate",
        "A task heap stores `(priority, task)` where each task is a dict. What can go wrong?",
        ["Nothing; tuples compare by their first item only",
         "Two tasks with equal priority make Python compare the dicts, which raises TypeError",
         "Dicts cannot be stored in a list", "The heap becomes a max-heap"],
        1,
        "Tuples compare item by item. When the priorities are equal, Python compares the second items, and dicts do "
        "not support `<`. Store `(priority, counter, task)` with a counter that increases on every push: it breaks "
        "ties in arrival order and the tasks are never compared."),
    numeric("heap-06", HEAP, "advanced",
            "You push 2^m - 1 = 1023 values into an empty heap in falling order, so each new value climbs all the way "
            "to the root and makes one comparison per level. How many comparisons do the pushes make in total?",
            8194,
            "The i-th push lands at depth floor(log2 i). Depth d holds 2^d items, each needing d comparisons, so the "
            "total is the sum of d * 2^d for d = 0..9, which is (10 - 2) * 2^10 + 2 = 8194. The lesson's program "
            "measured the same count.",
            verify="sum(d * 2**d for d in range(10))"),
    output("heap-07", HEAP, "beginner",
           "import bisect\n"
           "a = [10, 20, 20, 30]\n"
           "print(bisect.bisect_left(a, 20), bisect.bisect_right(a, 20), bisect.bisect_left(a, 25))",
           "1 3 3",
           "`bisect_left` returns the position before the equal items (index 1) and `bisect_right` the position after "
           "them (index 3). 25 would go between 20 and 30, at index 3."),
    numeric("heap-08", HEAP, "beginner",
            "At most how many comparisons does `bisect_left` need on a sorted list of 1,000,000 items?",
            20,
            "Each comparison halves the remaining range of n + 1 possible insertion points, so it needs "
            "ceil(log2(1,000,001)) = 20 comparisons in the worst case.",
            verify="__import__('math').ceil(__import__('math').log2(1_000_001))"),
    tf("heap-09", HEAP, "intermediate",
       "`bisect.insort(a, x)` takes O(log n) time on a list of n items.",
       False,
       "Finding the position is O(log n), but `insort` then calls `list.insert`, which shifts every later item: "
       "O(n) overall. Use a heap if you only need the smallest item quickly, or a balanced tree for both."),
    output("heap-10", HEAP, "intermediate",
           "import bisect\n"
           "def grade(score):\n"
           "    return 'FDCBA'[bisect.bisect_right([60, 70, 80, 90], score)]\n"
           "print(grade(59), grade(60), grade(85), grade(90))",
           "F D B A",
           "`bisect_right` counts the boundaries at most the score: 59 passes none (F), 60 passes one (D), 85 passes "
           "three (B), and 90 passes all four (A). With `bisect_left`, a score exactly on a boundary would get the "
           "lower grade."),
    mcq("heap-11", HEAP, "intermediate",
        "To keep the 100 **largest** numbers of a long stream with O(100) memory, which structure do you keep?",
        ["A max-heap of all the numbers", "A min-heap of size 100",
         "A sorted list of all the numbers", "A deque of the last 100 numbers"],
        1,
        "The root of a size-100 min-heap is the smallest of the best 100, so a new number only needs one comparison "
        "with it. If it is larger, `heapreplace` swaps it in for O(log 100). Memory stays at 100 numbers however long "
        "the stream is."),
    multi("heap-12", HEAP, "intermediate",
          "Which of these are O(log n) on a heap of n items kept with `heapq`?",
          ["`heapq.heappush(h, x)`", "`heapq.heappop(h)`", "Reading the smallest with `h[0]`",
           "Removing an arbitrary value with `h.remove(x)` and re-heapifying", "`heapq.heapreplace(h, x)`"],
          [0, 1, 4],
          "Push, pop and replace move one item along one root-to-leaf path. Reading `h[0]` is O(1), not O(log n). "
          "Removing an arbitrary value needs an O(n) search, and `heapify` afterwards is O(n) too."),
    # ---- Measuring Performance ----
    mcq("bench-01", BENCH, "beginner",
        "Which clock should you use to time a piece of Python code?",
        ["`time.time()`", "`time.perf_counter()`", "`datetime.now()`", "`time.process_time()` in every case"],
        1,
        "`perf_counter` is monotonic (it never goes backwards) and has the finest resolution available. `time.time` "
        "follows the system clock, which can jump when the clock is corrected. `process_time` counts only CPU time, "
        "so it ignores time spent waiting."),
    mcq("bench-02", BENCH, "beginner",
        "You time a function five times and get 0.81, 0.80, 1.95, 0.82 and 0.80 seconds. Which number best describes "
        "the function's own cost?",
        ["0.80, the minimum", "1.036, the mean", "1.95, the maximum", "0.82, the last run"],
        0,
        "Noise from other programs, interrupts and caches can only add time, never remove it. The 1.95 s run was "
        "almost certainly interrupted, and it pulls the mean up to 1.036. The minimum is closest to the true cost; "
        "the median (0.81) is a good second number for a typical run."),
    numeric("bench-03", BENCH, "beginner",
            "A function's running time grows like n^2. It takes 0.5 seconds for n = 10,000. About how many seconds "
            "should it take for n = 40,000?",
            8.0,
            "Doubling n multiplies an n^2 cost by 4. Going from 10,000 to 40,000 doubles twice, so the time grows by "
            "4 * 4 = 16: 0.5 * 16 = 8 seconds.",
            verify="0.5 * (40000 / 10000) ** 2"),
    numeric("bench-04", BENCH, "intermediate",
            "A doubling experiment gives T(n) = 0.25 s and T(2n) = 2.0 s. Assuming T(n) = c * n^k, what is k?",
            3.0,
            "The ratio is 2.0 / 0.25 = 8 = 2^k, so k = log2(8) = 3: the cost looks cubic.",
            verify="__import__('math').log2(2.0 / 0.25)"),
    tf("bench-05", BENCH, "beginner",
       "`timeit.timeit(stmt, number=1000)` returns the average time of one run of `stmt`.",
       False,
       "It returns the **total** time of all 1000 runs. Divide by `number` to get the time per run. `timeit.repeat` "
       "returns a list of such totals, one per repeat, and you report the smallest."),
    output("bench-06", BENCH, "beginner",
           "import math\n"
           "def classify(t1, t2):\n"
           "    k = math.log2(t2 / t1)\n"
           "    if k < 0.5:\n"
           "        return 'constant'\n"
           "    if k < 1.5:\n"
           "        return 'linear'\n"
           "    return 'quadratic'\n"
           "print(classify(0.020, 0.021), classify(0.10, 0.19), classify(0.10, 0.41))",
           "constant linear quadratic",
           "The ratios are 1.05, 1.9 and 4.1, so the exponents log2(ratio) are about 0.07, 0.93 and 2.04. The "
           "thresholds 0.5 and 1.5 sit halfway between 0, 1 and 2, which tolerates a lot of noise."),
    mcq("bench-07", BENCH, "intermediate",
        "What is wrong with `timeit.repeat('data.sort()', setup='data = make_random_list()', repeat=5, number=100)`?",
        ["Nothing: it measures sorting random data 500 times",
         "Only the first run sorts random data; the other runs sort a list that is already sorted",
         "`sort` cannot be timed with `timeit`",
         "`setup` runs before every single call, so the list building is timed"],
        1,
        "`setup` runs once per repeat, before the 100 calls. The first call sorts the list in place, so the next 99 "
        "sort an already-sorted list, which Timsort finishes in O(n). Time `sorted(data)`, or build a fresh copy for "
        "every run outside the timed region."),
    multi("bench-08", BENCH, "intermediate",
          "Which of these make a benchmark **less** trustworthy?",
          ["Building the test data inside the timed statement", "Taking the minimum of several repeats",
           "Using inputs so small that each run takes a few microseconds", "Comparing two solutions on the same "
           "machine at the same time", "Timing each solution only once", "Using `time.perf_counter`"],
          [0, 2, 4],
          "Building data in the timed code measures the building too, tiny inputs let noise dominate, and a single "
          "run mixes the code's cost with whatever else was happening. The other three are good practice."),
    output("bench-09", BENCH, "intermediate",
           "def pairs(n):\n"
           "    return n * (n - 1) // 2\n"
           "print(pairs(2000) / pairs(1000))",
           "4.002002002002002",
           "pairs(2000) = 1,999,000 and pairs(1000) = 499,500, so the ratio is 2 * 1999 / 999 = 4 + 2 / 999. Counting "
           "operations gives an exact ratio; timing would only give 'about 4'."),
    numeric("bench-10", BENCH, "intermediate",
            "You measure a cost of 100 at n = 1000 and 800 at n = 8000. Fitting a straight line to log(cost) against "
            "log(n) through these two points, what slope (growth exponent) do you get?",
            1.0,
            "The slope is log(800 / 100) / log(8000 / 1000) = log 8 / log 8 = 1: the cost grows linearly. The base "
            "of the logarithm does not matter, because it cancels.",
            verify="__import__('math').log(800 / 100) / __import__('math').log(8000 / 1000)"),
    tf("bench-11", BENCH, "intermediate",
       "If a doubling experiment on sizes 1000, 2000 and 4000 gives ratios near 2, the function is proved to be O(n) "
       "for every input.",
       False,
       "Measurements show how the function behaved on the inputs you tried. A different input, such as a sorted list "
       "for a naive quicksort, may trigger a slower worst case. Measurements support an analysis; they cannot "
       "replace it."),
    mcq("bench-12", BENCH, "intermediate",
        "`f(n) = n * log2(n)`. In a doubling experiment from n = 1024 to n = 2048, what ratio f(2n) / f(n) do you "
        "expect?",
        ["Exactly 2", "2.2", "4", "11"],
        1,
        "f(2048) / f(1024) = (2048 * 11) / (1024 * 10) = 2 * 11 / 10 = 2.2. In general the ratio is "
        "2(1 + 1/log2 n), a little above 2 and falling towards 2 as n grows, so n log n is easy to mistake for a "
        "slightly noisy O(n)."),
]
