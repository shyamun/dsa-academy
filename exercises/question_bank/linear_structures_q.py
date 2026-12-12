"""Quiz questions for the Linear Data Structures domain (linear_structures.*)."""
from exercises.question_bank import mcq, multi, numeric, output, tf

ARR = "linear_structures.arrays_strings.arrays"
STR = "linear_structures.arrays_strings.strings"
TP = "linear_structures.arrays_strings.two_pointers"
SW = "linear_structures.arrays_strings.sliding_window"
PS = "linear_structures.arrays_strings.prefix_sums"
MAT = "linear_structures.arrays_strings.matrices"
HT = "linear_structures.hashing.hash_tables"
HM = "linear_structures.hashing.hash_map_patterns"
SET = "linear_structures.hashing.sets_membership"
SLL = "linear_structures.linked_lists.singly_linked"
DLL = "linear_structures.linked_lists.doubly_linked"
FSP = "linear_structures.linked_lists.fast_slow_pointers"
LM = "linear_structures.linked_lists.list_manipulation"
STK = "linear_structures.stacks_queues.stacks"
QUE = "linear_structures.stacks_queues.queues"
MST = "linear_structures.stacks_queues.monotonic_stack"
MQU = "linear_structures.stacks_queues.monotonic_queue"

QUESTIONS = [
    # ---- Arrays and Dynamic Arrays ----
    mcq("ar-01", ARR, "beginner",
        "Why does reading `a[i]` from an array take the same time for every index i?",
        ["The array keeps a hash table from indices to values",
         "Element i is at base + i * size, so finding it is one multiplication and one addition",
         "The processor caches every element of the array",
         "Python stores small arrays in registers"],
        1,
        "Every slot has the same size and the slots have no gaps, so the address of slot i is computed directly. "
        "No other slot is looked at."),
    numeric("ar-02", ARR, "beginner",
            "An array holds 10 values at indices 0 to 9. How many values move when you insert a new value at "
            "index 3?",
            7,
            "The values at indices 3 to 9 each move one place right, starting from the end: 10 - 3 = 7 moves.",
            verify="n, i = 10, 3\nprint(n - i)"),
    numeric("ar-03", ARR, "intermediate",
            "Starting from an empty array, you insert 100 values, each one at the front (index 0). How many element "
            "moves happen in total?",
            4950,
            "The k-th insert, counting from 0, moves the k values already there: 0 + 1 + ... + 99 = 100 * 99 / 2 = "
            "4950. Building a list with insert(0, x) is quadratic.",
            verify="print(sum(range(100)))"),
    output("ar-04", ARR, "beginner",
           "grid = [[0] * 2] * 3\n"
           "grid[1][0] = 5\n"
           "print(grid)",
           "[[5, 0], [5, 0], [5, 0]]",
           "`[[0] * 2] * 3` holds three references to one inner list. Changing row 1 changes the only row there is, "
           "so every row shows the 5. Build grids with `[[0] * 2 for _ in range(3)]`."),
    output("ar-05", ARR, "beginner",
           "def clear(a):\n"
           "    a = []\n"
           "\n"
           "def clear_in_place(a):\n"
           "    a[:] = []\n"
           "\n"
           "x, y = [1, 2], [3, 4]\n"
           "clear(x)\n"
           "clear_in_place(y)\n"
           "print(x, y)",
           "[1, 2] []",
           "`a = []` only points the local name at a new list; the caller's list is untouched. `a[:] = []` "
           "replaces the contents of the list the caller passed in."),
    output("ar-06", ARR, "intermediate",
           "nums = [1, 2, 3, 4, 5]\n"
           "alias = nums\n"
           "part = nums[1:3]\n"
           "part.append(9)\n"
           "nums[3:] = [0]\n"
           "print(nums, alias, part)",
           "[1, 2, 3, 0] [1, 2, 3, 0] [2, 3, 9]",
           "The slice `nums[1:3]` is a new list, so appending to it leaves nums alone. Slice assignment changes "
           "nums itself, shortening it from 5 to 4 values, and `alias` names the same list."),
    tf("ar-07", ARR, "beginner",
       "`list.pop(0)` on a list of n values is O(1) in CPython, just like `list.pop()`.",
       False,
       "`pop(0)` removes the first value and shifts the other n - 1 values one place left, so it is O(n). Use "
       "`collections.deque.popleft()` for a queue."),
    mcq("ar-08", ARR, "intermediate",
        "A dynamic array multiplies its capacity by 2 whenever it is full. Over n appends, how many values does it "
        "copy in total?",
        ["Fewer than 2n", "About n log n", "About n^2 / 2", "Exactly n"],
        0,
        "The resizes copy at most n/2 + n/4 + n/8 + ... values before the last one, so the total stays below 2n. "
        "That is why append is amortised O(1)."),
    mcq("ar-09", ARR, "intermediate",
        "A dynamic array grows by a fixed 100 slots each time it is full. What is the total copying cost of n "
        "appends?",
        ["O(n)", "O(n log n)", "O(n^2)", "O(1)"],
        2,
        "Resizes happen at 100, 200, 300, ... values and copy that many each time, about n^2 / 200 copies in all. "
        "The constant 100 does not change the quadratic growth; only a constant factor does."),
    multi("ar-10", ARR, "intermediate",
          "Which of these take time proportional to the length of a Python list? Choose all that apply.",
          ["`lst.insert(0, x)`", "`lst.append(x)`", "`x in lst`", "`lst[1:]`", "`lst[-1]`"],
          [0, 2, 3],
          "Inserting at the front shifts every value, `in` scans the list, and a slice copies the references it "
          "covers. `append` is amortised O(1) and `lst[-1]` is a direct index."),
    output("ar-11", ARR, "intermediate",
           "a = [2, 5, 8, 0, 0]\n"
           "b = [1, 9]\n"
           "i, j, w = 2, 1, 4\n"
           "while j >= 0:\n"
           "    if i >= 0 and a[i] > b[j]:\n"
           "        a[w] = a[i]\n"
           "        i -= 1\n"
           "    else:\n"
           "        a[w] = b[j]\n"
           "        j -= 1\n"
           "    w -= 1\n"
           "print(a, w)",
           "[1, 2, 5, 8, 9] -1",
           "Filling from the back writes 9, then 8, 5 and 2 from a, and finally 1 from b. Here b's smallest value "
           "goes into slot 0, so every slot was written and w ends at -1."),
    mcq("ar-12", ARR, "advanced",
        "You need the product of every element except nums[i], for each i, without division. Which approach is "
        "O(n) time with O(1) memory besides the output?",
        ["Sort the array and multiply neighbours",
         "A nested loop that multiplies all the other values for each i",
         "One pass from the left storing prefix products, then one pass from the right multiplying in suffix "
         "products",
         "Compute the total product once and divide by nums[i]"],
        2,
        "Each answer is (product of everything left of i) times (product of everything right of i). Two passes with "
        "a running product build both. The nested loop is O(n^2), and division is not allowed and fails on zeros."),

    # ---- Strings ----
    output("st-01", STR, "beginner",
           "s = \"hello\"\n"
           "t = s.upper()\n"
           "s.replace(\"l\", \"L\")\n"
           "print(s, t)",
           "hello HELLO",
           "Strings are immutable. `upper` and `replace` return new strings; the result of `replace` was thrown "
           "away, so `s` is still `hello`."),
    output("st-02", STR, "beginner",
           "line = \" a  b \"\n"
           "print(line.split())\n"
           "print(line.split(\" \"))",
           "['a', 'b']\n['', 'a', '', 'b', '']",
           "`split()` with no argument splits on runs of whitespace and ignores the ends. `split(\" \")` splits at "
           "every single space, so each extra space leaves an empty string."),
    numeric("st-03", STR, "intermediate",
            "A loop appends 200 one-character pieces to a string with `s = s + piece`. If every `+` builds a new "
            "string and copies all of its characters, how many characters are copied in total?",
            20100,
            "The k-th step builds a string of length k, so the copies are 1 + 2 + ... + 200 = 200 * 201 / 2 = 20100. "
            "`\"\".join(pieces)` copies 200.",
            verify="print(sum(range(1, 201)))"),
    numeric("st-04", STR, "beginner",
            "How many non-empty substrings does a string of length 8 have?",
            36,
            "Choose a start i and an end j with 0 <= i < j <= 8: 8 + 7 + ... + 1 = 8 * 9 / 2 = 36.",
            verify="s = 'abcdefgh'\nprint(len([s[i:j] for i in range(8) for j in range(i + 1, 9)]))"),
    output("st-05", STR, "beginner",
           "counts = [0] * 26\n"
           "for ch in \"mississippi\":\n"
           "    counts[ord(ch) - ord(\"a\")] += 1\n"
           "print(counts[ord(\"s\") - ord(\"a\")], counts[ord(\"p\") - ord(\"a\")])",
           "4 2",
           "`ord(ch) - ord(\"a\")` maps each lowercase letter to 0..25. \"mississippi\" has four s's and two p's."),
    mcq("st-06", STR, "beginner",
        "What does `sorted([\"banana\", \"Cherry\", \"apple\"])` return?",
        ["['apple', 'banana', 'Cherry']", "['Cherry', 'apple', 'banana']", "['banana', 'Cherry', 'apple']",
         "['apple', 'Cherry', 'banana']"],
        1,
        "Strings compare by code point, and every capital letter has a smaller code point than every small letter, "
        "so `Cherry` comes first. Use `key=str.lower` to ignore case."),
    tf("st-07", STR, "intermediate",
       "`len(\"café\")` and `len(\"café\".encode(\"utf-8\"))` are equal.",
       False,
       "`len` of a str counts code points: 4. In UTF-8 the `é` takes two bytes, so the encoded form has 5."),
    output("st-08", STR, "intermediate",
           "a = \"\\u00e9\"\n"
           "b = \"e\\u0301\"\n"
           "print(len(a), len(b), a == b)",
           "1 2 False",
           "Both display as é, but `a` is one precomposed code point and `b` is `e` followed by a combining accent. "
           "They compare unequal until both are normalised, for example with `unicodedata.normalize(\"NFC\", ...)`."),
    mcq("st-09", STR, "beginner",
        "`\"data\".find(\"z\")` and `\"data\".index(\"z\")` both look for a missing substring. What happens?",
        ["Both return -1", "find returns -1 and index raises ValueError", "Both raise ValueError",
         "find returns None and index returns -1"],
        1,
        "`find` reports a miss with -1; `index` raises `ValueError`. Use `find` when a miss is normal, `index` "
        "when it is an error."),
    multi("st-10", STR, "intermediate",
          "Which of these find the first character that appears once in a string of length n in O(n) time? Choose "
          "all that apply.",
          ["Count with a Counter, then scan s for the first character with count 1",
           "For each index i, return i if `s.count(s[i]) == 1`",
           "Count with a 26-slot list (lowercase letters only), then scan s again",
           "Sort the characters and look for one that differs from both neighbours"],
          [0, 2],
          "Counting once and scanning once is O(n) with either a Counter or a fixed list. Calling `count` inside the "
          "loop is O(n^2). Sorting is O(n log n) and also loses the original positions."),
    output("st-11", STR, "intermediate",
           "def compress(s):\n"
           "    parts, i = [], 0\n"
           "    while i < len(s):\n"
           "        j = i\n"
           "        while j < len(s) and s[j] == s[i]:\n"
           "            j += 1\n"
           "        parts.append(s[i] + str(j - i))\n"
           "        i = j\n"
           "    return \"\".join(parts)\n"
           "\n"
           "print(compress(\"aabbbaz\"))",
           "a2b3a1z1",
           "Each run is encoded separately, so the `a` after the b's starts a new run of length 1. The whole-string "
           "count of `a` (3) would be wrong here."),
    mcq("st-12", STR, "advanced",
        "A recursive palindrome check is written as `return s[0] == s[-1] and is_pal(s[1:-1])`. What is its total "
        "running time for a string of length n?",
        ["O(n)", "O(n log n)", "O(n^2)", "O(2^n)"],
        2,
        "Each call makes the slice `s[1:-1]`, which copies about n - 2 characters, then n - 4, and so on: about "
        "n^2 / 4 copies in all. Passing two indices instead of slicing makes it O(n)."),

    # ---- Two Pointers ----
    mcq("tp-01", TP, "beginner",
        "In a sorted list, `a[lo] + a[hi]` is smaller than the target. Why is it safe to move `lo` right?",
        ["Because a[lo] has already been compared with every other value",
         "Because a[hi] is the largest value left, so a[lo] is too small for every partner",
         "Because the list has no repeated values",
         "Because the answer is always nearer the middle"],
        1,
        "Every partner of a[lo] in the range is at most a[hi], so every sum with a[lo] is at most the current sum, "
        "which is already too small. a[lo] is in no pair."),
    output("tp-02", TP, "beginner",
           "a = [1, 2, 4, 7, 11, 15]\n"
           "lo, hi, steps = 0, len(a) - 1, 0\n"
           "while lo < hi:\n"
           "    steps += 1\n"
           "    s = a[lo] + a[hi]\n"
           "    if s == 15:\n"
           "        break\n"
           "    if s < 15:\n"
           "        lo += 1\n"
           "    else:\n"
           "        hi -= 1\n"
           "print(lo, hi, steps)",
           "2 4 4",
           "1 + 15 = 16 is too big (hi to 4), 1 + 11 = 12 too small (lo to 1), 2 + 11 = 13 too small (lo to 2), "
           "4 + 11 = 15 found on step 4."),
    numeric("tp-03", TP, "beginner",
            "A nested loop checks every pair of a 2000-element list. How many pairs does it check when no pair works?",
            1999000,
            "n(n - 1)/2 = 2000 * 1999 / 2 = 1999000. The two-pointer scan on sorted data needs at most 1999 steps.",
            verify="n = 2000\nprint(n * (n - 1) // 2)"),
    output("tp-04", TP, "beginner",
           "a = [3, 3, 3, 5, 8, 8, 9]\n"
           "write = 1\n"
           "for read in range(1, len(a)):\n"
           "    if a[read] != a[write - 1]:\n"
           "        a[write] = a[read]\n"
           "        write += 1\n"
           "print(write, a[:write])",
           "4 [3, 5, 8, 9]",
           "write marks the end of the distinct prefix. The values 5, 8 and 9 are copied forward; the repeats are "
           "skipped."),
    tf("tp-05", TP, "intermediate",
       "In the container-with-most-water problem, moving the pointer at the taller line can never find a better "
       "container than the one just measured, among the containers that keep the shorter line.",
       True,
       "Containers that keep the shorter line are narrower and no taller than the one measured, so they hold less. "
       "That is why the shorter line is the one to drop; moving the taller line would discard the only side that "
       "might improve."),
    mcq("tp-06", TP, "intermediate",
        "A pair-sum loop on a sorted list uses `while lo <= hi`. What goes wrong?",
        ["It can miss pairs at the ends", "It can return a value paired with itself, such as (2, 2)",
         "It never stops", "Nothing; it is the same as lo < hi"],
        1,
        "When lo equals hi both pointers name the same element, so a target equal to twice that value returns "
        "(lo, lo). A pair needs two different indices: loop while lo < hi."),
    output("tp-07", TP, "intermediate",
           "def move_zeros(a):\n"
           "    write = 0\n"
           "    for read in range(len(a)):\n"
           "        if a[read] != 0:\n"
           "            a[write], a[read] = a[read], a[write]\n"
           "            write += 1\n"
           "    return a\n"
           "\n"
           "print(move_zeros([0, 4, 0, 0, 2, 7]))",
           "[4, 2, 7, 0, 0, 0]",
           "Each non-zero value is swapped to the write position, so the non-zeros keep their order and the zeros "
           "end up at the back."),
    mcq("tp-08", TP, "intermediate",
        "What is the running time of the sort-then-two-pointers solution to three sum on n values?",
        ["O(n log n)", "O(n^2)", "O(n^2 log n)", "O(n^3)"],
        1,
        "Sorting is O(n log n). Each of the n first values runs a pair scan of at most n steps, which is O(n^2) and "
        "dominates the sort."),
    output("tp-09", TP, "intermediate",
           "def is_pal(s):\n"
           "    lo, hi = 0, len(s) - 1\n"
           "    while lo < hi:\n"
           "        if not s[lo].isalnum():\n"
           "            lo += 1\n"
           "        elif not s[hi].isalnum():\n"
           "            hi -= 1\n"
           "        elif s[lo].lower() != s[hi].lower():\n"
           "            return False\n"
           "        else:\n"
           "            lo, hi = lo + 1, hi - 1\n"
           "    return True\n"
           "\n"
           "print(is_pal(\"No 'x' in Nixon\"), is_pal(\"ab, ca\"))",
           "True False",
           "Spaces and quotes are skipped and case is ignored, so \"No 'x' in Nixon\" reads noxinnixon both ways. In "
           "\"ab, ca\" the second letter b does not match the second-last letter c."),
    multi("tp-10", TP, "advanced",
          "Which changes to the three-sum loop produce wrong results? Choose all that apply.",
          ["Skipping `a[i]` when it equals `a[i + 1]` instead of `a[i - 1]`",
           "Skipping `a[i]` when it equals `a[i - 1]`, for i > 0",
           "Stopping the pair scan after the first match for each `a[i]`",
           "Not skipping repeated values at all"],
          [0, 2, 3],
          "Comparing with the next value skips the first copy and loses triplets like [-1, -1, 2]. Stopping at the "
          "first match misses other pairs for the same first value. Not skipping repeats lists triplets twice. "
          "Comparing with the previous value is the correct skip."),
    output("tp-11", TP, "advanced",
           "a = [2, 0, 1, 2, 0]\n"
           "low = mid = 0\n"
           "high = len(a) - 1\n"
           "swaps = 0\n"
           "while mid <= high:\n"
           "    if a[mid] == 0:\n"
           "        a[low], a[mid] = a[mid], a[low]\n"
           "        low += 1\n"
           "        mid += 1\n"
           "        swaps += 1\n"
           "    elif a[mid] == 1:\n"
           "        mid += 1\n"
           "    else:\n"
           "        a[mid], a[high] = a[high], a[mid]\n"
           "        high -= 1\n"
           "        swaps += 1\n"
           "print(a, swaps)",
           "[0, 0, 1, 2, 2] 4",
           "Each 2 at mid is swapped to high and each 0 to low, four swaps in all; a 1 just advances mid. mid does "
           "not advance after a swap with high, because the value that arrives has not been checked."),
    mcq("tp-12", TP, "beginner",
        "You need any pair with a given sum from an *unsorted* list, and you must report their original positions. "
        "Which approach is O(n) on average?",
        ["Two pointers from both ends of the list as it is",
         "A dictionary from value to index, checking target - x for each x",
         "Sort the list, then two pointers",
         "Binary search for each value"],
        1,
        "Two pointers need sorted data, and sorting costs O(n log n) and loses positions unless you carry them. A "
        "dictionary of seen values finds the complement in O(1) on average per element."),

    # ---- Sliding Window ----
    mcq("sw-01", SW, "beginner",
        "You need the largest sum of any 4 consecutive values in a list of n numbers. What does the sliding window "
        "do at each step after the first window?",
        ["Re-sum the 4 values in the new window",
         "Add the value that enters and subtract the value that leaves",
         "Sort the window and take the largest values",
         "Add the value that enters only"],
        1,
        "Consecutive windows share all but one value at each end, so one addition and one subtraction update the "
        "sum. The whole scan costs about 2n updates instead of 4(n - 3) additions."),
    output("sw-02", SW, "beginner",
           "a = [4, 2, -1, 5, 3, 1]\n"
           "k = 3\n"
           "s = sum(a[:k])\n"
           "best = s\n"
           "for right in range(k, len(a)):\n"
           "    s += a[right] - a[right - k]\n"
           "    best = max(best, s)\n"
           "print(best)",
           "9",
           "The window sums are 5, 6, 7 and 9, so the best is the last window [5, 3, 1]."),
    numeric("sw-03", SW, "intermediate",
            "How many additions does summing every window of length k = 10 from scratch cost for n = 100 values? "
            "(Count k additions per window.)",
            910, "There are n - k + 1 = 91 windows and each costs 10 additions: 910. The sliding version needs "
            "k + 2(n - k) = 190 updates.", tol=0),
    mcq("sw-04", SW, "intermediate",
        "In the shortest-run-with-sum-at-least-T loop, why must the shrinking step be a `while` and not an `if`?",
        ["`if` would never shrink the window",
         "One new value can make several values on the left unnecessary",
         "`while` is faster than `if` in Python",
         "`if` would move the left edge backwards"],
        1,
        "A large value entering on the right can let several small values on the left go. With `if`, only one "
        "leaves per step, so the recorded length can be too long."),
    output("sw-05", SW, "intermediate",
           "def shortest(nums, target):\n"
           "    best = len(nums) + 1\n"
           "    left = 0\n"
           "    s = 0\n"
           "    for right, x in enumerate(nums):\n"
           "        s += x\n"
           "        while s >= target:\n"
           "            best = min(best, right - left + 1)\n"
           "            s -= nums[left]\n"
           "            left += 1\n"
           "    return 0 if best > len(nums) else best\n"
           "print(shortest([2, 3, 1, 2, 4, 3], 7), shortest([1, 1, 1], 5))",
           "2 0",
           "[4, 3] is the shortest run reaching 7. No run of [1, 1, 1] reaches 5, so the answer is 0."),
    tf("sw-06", SW, "intermediate",
       "The shortest-run-with-sum-at-least-T window also works when the list contains negative numbers.",
       False,
       "Removing a negative number raises the sum, so the window is no longer monotone. For [-5, 1, 6] with target "
       "6 the window never drops -5 and answers 0, although [6] works. Use prefix sums instead."),
    output("sw-07", SW, "intermediate",
           "def longest_unique(s):\n"
           "    last = {}\n"
           "    left = best = 0\n"
           "    for right, ch in enumerate(s):\n"
           "        if ch in last and last[ch] >= left:\n"
           "            left = last[ch] + 1\n"
           "        last[ch] = right\n"
           "        best = max(best, right - left + 1)\n"
           "    return best\n"
           "print(longest_unique('abba'), longest_unique('dvdf'), longest_unique('pwwkew'))",
           "2 3 3",
           "In 'abba' the second 'a' was last seen before left, so left stays and the window is 'ba'. 'dvdf' gives "
           "'vdf' and 'pwwkew' gives 'wke'."),
    mcq("sw-08", SW, "advanced",
        "In longest_unique, what goes wrong if the check `last[ch] >= left` is removed and the code always sets "
        "`left = last[ch] + 1` when ch was seen before?",
        ["Nothing; the result is the same",
         "left can move backwards and reopen a window with a repeat",
         "The loop never ends",
         "It raises KeyError"],
        1,
        "A copy seen before left is already outside the window. Jumping to it moves left backwards, as in 'abba', "
        "where the answer becomes 3 instead of 2."),
    multi("sw-09", SW, "intermediate",
          "Which of these can a variable sliding window solve in O(n)? Select all that apply.",
          ["Longest substring with at most k distinct characters",
           "Shortest run of positive numbers with sum at least T",
           "Shortest run of any integers (negatives allowed) with sum at least T",
           "Smallest window of s containing every character of t"],
          [0, 1, 3],
          "Each of the three has a monotone rule: growing the window only adds distinct characters, sum or "
          "coverage, and shrinking only removes them. With negative numbers, shrinking can raise the sum, so the "
          "rule breaks."),
    output("sw-10", SW, "advanced",
           "def count_at_most(a, k):\n"
           "    counts = {}\n"
           "    left = total = 0\n"
           "    for right, x in enumerate(a):\n"
           "        counts[x] = counts.get(x, 0) + 1\n"
           "        while len(counts) > k:\n"
           "            y = a[left]\n"
           "            counts[y] -= 1\n"
           "            if counts[y] == 0:\n"
           "                del counts[y]\n"
           "            left += 1\n"
           "        total += right - left + 1\n"
           "    return total\n"
           "a = [1, 2, 1, 3, 4]\n"
           "print(count_at_most(a, 2), count_at_most(a, 1), count_at_most(a, 2) - count_at_most(a, 1))",
           "10 5 5",
           "At most 2 distinct gives 10 subarrays and at most 1 gives 5 (the single values). The difference, 5, "
           "counts the subarrays with exactly 2 distinct: [1, 2], [2, 1], [1, 2, 1], [1, 3] and [3, 4]."),
    mcq("sw-11", SW, "advanced",
        "In the minimum window substring method, what does the single number `missing` save?",
        ["It saves sorting t",
         "It replaces comparing two whole counters at every step with an O(1) check",
         "It stores the best window found so far",
         "It removes the need for a dictionary"],
        1,
        "`missing` counts how many characters of t the window still lacks. Adding or removing a character changes "
        "it by at most 1, and the window covers t exactly when it is 0."),
    mcq("sw-12", SW, "beginner",
        "You need the maximum of every window of length k. Why is a running sum-style update not enough?",
        ["The maximum cannot be updated when the largest value leaves without looking at the rest of the window",
         "Python has no max function for lists",
         "Windows of maximums overlap",
         "The maximum is always the last value added"],
        0,
        "Adding and subtracting work for sums. When the current maximum leaves, the new maximum could be anywhere "
        "in the window. A monotonic deque keeps it in O(1) amortised time per step."),

    # ---- Prefix Sums ----
    mcq("ps-01", PS, "beginner",
        "With `P[0] = 0` and `P[i + 1] = P[i] + nums[i]`, which expression gives the sum of `nums[left..right]`, "
        "both ends included?",
        ["P[right] - P[left]", "P[right + 1] - P[left]", "P[right + 1] - P[left + 1]", "P[right] - P[left - 1]"],
        1,
        "P[right + 1] is the sum of the first right + 1 values and P[left] the sum of the first left values. "
        "Their difference is exactly nums[left] to nums[right]."),
    output("ps-02", PS, "beginner",
           "nums = [3, -1, 4, 1, 5]\n"
           "P = [0]\n"
           "for x in nums:\n"
           "    P.append(P[-1] + x)\n"
           "print(P, P[4] - P[1])",
           "[0, 3, 2, 6, 7, 12] 4",
           "The prefix array has one more value than nums. P[4] - P[1] is the sum of nums[1..3] = -1 + 4 + 1."),
    mcq("ps-03", PS, "beginner",
        "Why does the prefix array start with an extra 0?",
        ["To make the list one element longer for Python",
         "So a range starting at index 0 uses the same formula as every other range",
         "Because sums of negative numbers need it",
         "To store the length of the list"],
        1,
        "Without P[0] = 0, a range from index 0 needs P[left - 1], which in Python reads P[-1], the last element, "
        "and silently gives a wrong answer."),
    numeric("ps-04", PS, "beginner",
            "How many non-empty subarrays (runs of consecutive values) does a list of 6 values have?",
            21, "A run is fixed by its start and end with start <= end: n(n + 1) / 2 = 21 for n = 6. Checking each "
            "one is why brute force is O(n^2) or worse.", tol=0),
    mcq("ps-05", PS, "intermediate",
        "You must count subarrays with sum exactly k, and the values can be negative. Which approach is O(n)?",
        ["A sliding window that shrinks while the sum is above k",
         "A running sum and a dictionary counting earlier prefix sums",
         "Sorting the list and using two pointers",
         "Binary search on the prefix array"],
        1,
        "A run ending here has sum k when an earlier prefix equals running - k. A dictionary answers that in O(1). "
        "The sliding window fails because negative values can lower the sum as the window grows, and sorting "
        "destroys which values are consecutive."),
    output("ps-06", PS, "intermediate",
           "def count_sum_k(nums, k):\n"
           "    seen = {0: 1}\n"
           "    running = count = 0\n"
           "    for x in nums:\n"
           "        running += x\n"
           "        count += seen.get(running - k, 0)\n"
           "        seen[running] = seen.get(running, 0) + 1\n"
           "    return count\n"
           "print(count_sum_k([1, 1, 1], 2), count_sum_k([0, 0, 0], 0), count_sum_k([1, -1, 1, -1], 0))",
           "2 6 4",
           "[1, 1, 1] has two runs summing to 2. Every one of the six runs of [0, 0, 0] sums to 0. [1, -1, 1, -1] has "
           "three runs of length 2 and the whole list summing to 0."),
    mcq("ps-07", PS, "intermediate",
        "In count_sum_k, what goes wrong if `seen[running]` is updated *before* `count += seen.get(running - k, 0)`?",
        ["Nothing changes",
         "When k = 0, each prefix matches itself, so empty subarrays are counted",
         "The function raises KeyError",
         "It misses subarrays that start at index 0"],
        1,
        "With k = 0 the lookup asks for running itself, which was just recorded, so every position adds one empty "
        "subarray. For [1, -1, 1, -1] the answer becomes 8 instead of 4."),
    output("ps-08", PS, "beginner",
           "n = 6\n"
           "diff = [0] * (n + 1)\n"
           "for left, right, v in [(1, 4, 2), (3, 5, 1), (0, 1, -3)]:\n"
           "    diff[left] += v\n"
           "    diff[right + 1] -= v\n"
           "out, run = [], 0\n"
           "for i in range(n):\n"
           "    run += diff[i]\n"
           "    out.append(run)\n"
           "print(out)",
           "[-3, -1, 2, 3, 3, 1]",
           "Each update touches two cells of diff. The running sum rebuilds the values: position 0 gets -3, "
           "position 1 gets +2 and -3, "
           "positions 3 and 4 get +2 and +1, and position 5 gets +1."),
    tf("ps-09", PS, "beginner",
       "A difference array for a list of n positions needs n + 1 slots if updates may end at position n - 1.",
       True,
       "An update ending at right = n - 1 subtracts at diff[n]. With only n slots that raises IndexError, so give "
       "diff one extra slot and ignore it when rebuilding."),
    mcq("ps-10", PS, "intermediate",
        "With a 2-D prefix array P (one extra row and column of zeros), which expression is the sum of the "
        "rectangle with rows r1..r2 and columns c1..c2?",
        ["P[r2+1][c2+1] - P[r1][c2+1] - P[r2+1][c1] + P[r1][c1]",
         "P[r2][c2] - P[r1][c2] - P[r2][c1] + P[r1][c1]",
         "P[r2+1][c2+1] - P[r1][c1]",
         "P[r2+1][c2+1] - P[r1][c2+1] - P[r2+1][c1] - P[r1][c1]"],
        0,
        "Take the whole rectangle from the corner, subtract the strip above and the strip to the left, then add back "
        "the top-left block, which was subtracted twice."),
    multi("ps-11", PS, "intermediate",
          "Which of these can prefix sums answer in O(1) per query after O(n) preparation? Select all that apply.",
          ["The sum of any range of a list that never changes",
           "The maximum of any range of a list that never changes",
           "How many 1s are in any range of a list of 0s and 1s",
           "The sum of any range of a list that changes between queries"],
          [0, 2],
          "Sums and counts work because subtraction undoes addition. A maximum cannot be undone, so it needs a "
          "sparse table or segment tree. A changing list invalidates the prefix array; use a Fenwick tree."),
    output("ps-12", PS, "advanced",
           "def count_divisible(nums, k):\n"
           "    seen = {0: 1}\n"
           "    running = count = 0\n"
           "    for x in nums:\n"
           "        running = (running + x) % k\n"
           "        count += seen.get(running, 0)\n"
           "        seen[running] = seen.get(running, 0) + 1\n"
           "    return count\n"
           "print(count_divisible([4, 5, 0, -2, -3, 1], 5), -7 % 5)",
           "7 3",
           "Two prefixes with the same remainder bound a run whose sum is a multiple of k; there are 7 such runs. "
           "Python's % with a positive k gives a remainder from 0 to k - 1 even for negative numbers, so -7 % 5 is 3."),

    # ---- Matrices ----
    output("mt-01", MAT, "beginner",
           "grid = [[0] * 3] * 2\n"
           "grid[0][1] = 5\n"
           "print(grid)",
           "[[0, 5, 0], [0, 5, 0]]",
           "Multiplying the outer list repeats a reference to the same row, so both rows show the change. Build "
           "rows with a list comprehension instead."),
    mcq("mt-02", MAT, "beginner",
        "In row-major order, which flat index does cell (r, c) of a grid with C columns have?",
        ["c * R + r", "r * C + c", "r + c", "(r + 1) * (c + 1)"],
        1,
        "Each full row before row r contributes C cells, then c more cells come before column c in row r."),
    output("mt-03", MAT, "beginner",
           "cols = 4\n"
           "print(divmod(9, cols), 2 * cols + 1)",
           "(2, 1) 9",
           "divmod gives the row and column of flat index 9 in a 4-column grid, and 2 * 4 + 1 turns them back into 9."),
    output("mt-04", MAT, "beginner",
           "m = [[1, 2, 3], [4, 5, 6]]\n"
           "print([list(col) for col in zip(*m)])",
           "[[1, 4], [2, 5], [3, 6]]",
           "zip(*m) pairs up the first values of each row, then the second, and so on, which are the columns. The "
           "2 by 3 matrix becomes 3 by 2."),
    mcq("mt-05", MAT, "intermediate",
        "Which pair of in-place steps rotates a square matrix 90 degrees clockwise?",
        ["Reverse each row, then transpose",
         "Transpose, then reverse each row",
         "Transpose twice",
         "Reverse the order of the rows, then reverse each row"],
        1,
        "Transposing moves (r, c) to (c, r); reversing each row then moves it to (c, n - 1 - r), a clockwise turn. "
        "Reversing first gives an anticlockwise turn, and reversing rows and row order gives a half turn."),
    output("mt-06", MAT, "intermediate",
           "m = [[1, 2], [3, 4]]\n"
           "n = len(m)\n"
           "for r in range(n):\n"
           "    for c in range(n):\n"
           "        m[r][c], m[c][r] = m[c][r], m[r][c]\n"
           "print(m)",
           "[[1, 2], [3, 4]]",
           "The loops visit both (0, 1) and (1, 0), so the pair is swapped twice and ends where it started. An "
           "in-place transpose must swap only c > r."),
    tf("mt-07", MAT, "beginner",
       "In Python, reading grid[-1][0] on a grid raises an IndexError, so a missing bounds check will always be "
       "noticed.",
       False,
       "A negative index counts from the end, so grid[-1] silently reads the last row. Neighbour code must check "
       "0 <= r < rows itself."),
    numeric("mt-08", MAT, "beginner",
            "How many anti-diagonals (cells with equal r + c) does a 5 by 5 grid have?",
            9, "r + c runs from 0 to 2n - 2 = 8, so there are 2n - 1 = 9 values.", tol=0),
    mcq("mt-09", MAT, "intermediate",
        "Every row and every column of a matrix is sorted ascending. Where should a search that moves one cell at a "
        "time start, so that each comparison rules out a whole row or column?",
        ["Top-left", "Top-right", "The centre", "Any corner"],
        1,
        "At the top-right, values grow downwards and shrink leftwards, so a value that is too big rules out its "
        "column and one that is too small rules out its row. Bottom-left also works; top-left and bottom-right do "
        "not, because there both directions move the same way."),
    numeric("mt-10", MAT, "intermediate",
            "At most how many cells does the staircase search look at in a matrix with 40 rows and 60 columns?",
            99, "Each step removes a row or a column, so at most R + C - 1 = 99 cells are looked at.", tol=0),
    output("mt-11", MAT, "intermediate",
           "def spiral(m):\n"
           "    out = []\n"
           "    top, bottom, left, right = 0, len(m) - 1, 0, len(m[0]) - 1\n"
           "    while top <= bottom and left <= right:\n"
           "        for c in range(left, right + 1):\n"
           "            out.append(m[top][c])\n"
           "        top += 1\n"
           "        for r in range(top, bottom + 1):\n"
           "            out.append(m[r][right])\n"
           "        right -= 1\n"
           "        if top <= bottom:\n"
           "            for c in range(right, left - 1, -1):\n"
           "                out.append(m[bottom][c])\n"
           "            bottom -= 1\n"
           "        if left <= right:\n"
           "            for r in range(bottom, top - 1, -1):\n"
           "                out.append(m[r][left])\n"
           "            left += 1\n"
           "    return out\n"
           "print(spiral([[1, 2, 3], [4, 5, 6]]))",
           "[1, 2, 3, 6, 5, 4]",
           "The first lap walks the top row, the right column (just 6), the bottom row backwards and up the left "
           "column, which has no cells left. Every value appears once."),
    multi("mt-12", MAT, "intermediate",
          "Which of these are safe ways to build a 3 by 4 grid of zeros whose rows can be changed independently? "
          "Select all that apply.",
          ["[[0] * 4 for _ in range(3)]",
           "[[0] * 4] * 3",
           "[[0 for _ in range(4)] for _ in range(3)]",
           "[list([0] * 4)] * 3"],
          [0, 2],
          "A list comprehension evaluates the inner list once per row, giving separate lists. Multiplying the outer "
          "list, even around list(...), repeats one reference."),

    # ---- How Hash Tables Work ----
    numeric("ht-01", HT, "beginner",
            "A hash table has 8 slots and puts key k in slot hash(k) % 8. In which slot does the integer key 23 go "
            "(hash of a small int is the int itself)?",
            7,
            "23 = 2 * 8 + 7, so 23 % 8 = 7.",
            verify="print(hash(23) % 8)"),
    tf("ht-02", HT, "beginner",
       "If a == b, then hash(a) must equal hash(b) for a and b to work correctly as dictionary keys.",
       True,
       "A dict finds the slot from the hash first. If equal keys had different hashes, an equal key would be looked "
       "for in the wrong place and never found."),
    tf("ht-03", HT, "beginner",
       "If hash(a) == hash(b), then a == b.",
       False,
       "Different keys may share a hash: that is a collision, and the table settles it by comparing keys with ==. "
       "For example hash(-1) and hash(-2) are both -2 in CPython."),
    output("ht-04", HT, "intermediate",
           'print(hash(1) == hash(1.0), {1: "a", 1.0: "b", True: "c"})',
           "True {1: 'c'}",
           "1, 1.0 and True compare equal and hash the same, so they are one key. The dict keeps the first key "
           "object (1) and the last value ('c')."),
    mcq("ht-05", HT, "intermediate",
        "In a table with open addressing and linear probing, why does removing a key leave a tombstone instead of an "
        "empty slot?",
        ["To make the table smaller after many removals",
         "An empty slot would end the probe path early, so keys stored after it could no longer be found",
         "Tombstones make the hash function faster",
         "Python requires every slot to hold a value"],
        1,
        "A lookup stops at the first empty slot. A key that was pushed past the removed one would sit beyond a gap "
        "and become unreachable. A tombstone tells searches to keep going, and inserts may reuse it."),
    numeric("ht-06", HT, "intermediate",
            "A linear-probing table has 8 slots and uses slot = key % 8. You insert 10, 18, 26 and 34 into the empty "
            "table in that order. Which slot does 34 end up in?",
            5,
            "All four keys start at slot 2. 10 takes slot 2, 18 slot 3, 26 slot 4, and 34 probes 2, 3, 4 and takes "
            "slot 5.",
            verify="slots = [None] * 8\nfor k in (10, 18, 26, 34):\n    i = k % 8\n    while slots[i] is not None:\n"
                   "        i = (i + 1) % 8\n    slots[i] = k\nprint(slots.index(34))"),
    numeric("ht-07", HT, "intermediate",
            "Knuth's estimate for the expected probes of a successful search with linear probing is "
            "(1 + 1 / (1 - a)) / 2, where a is the load factor. What is it at a = 0.75?",
            2.5,
            "1 / (1 - 0.75) = 4, so (1 + 4) / 2 = 2.5. The lesson's program measured 2.52.",
            tol=0.01,
            verify="a = 0.75\nprint((1 + 1 / (1 - a)) / 2)"),
    multi("ht-08", HT, "beginner",
          "Which of these can be used as a dictionary key?",
          ["(1, 2)", "[1, 2]", "frozenset({1})", "(1, [2])", '"ab"'],
          [0, 2, 4],
          "Keys must be hashable. Tuples of hashable values, frozensets and strings are; a list is not, and a tuple "
          "that holds a list is not either, because hashing it would hash the list."),
    output("ht-09", HT, "intermediate",
           "class P:\n    def __init__(self, x):\n        self.x = x\n    def __eq__(self, other):\n"
           "        return self.x == other.x\nprint(P.__hash__ is None)",
           "True",
           "Defining __eq__ without __hash__ makes Python set __hash__ to None, so instances are unhashable. "
           "Otherwise equal objects could get different hashes from the default identity hash."),
    numeric("ht-10", HT, "beginner",
            "A separate-chaining map has 4 buckets and puts key k in bucket k % 4, appending new keys to the end of "
            "the bucket. You insert 3, 7, 11, 15 and 2. How many keys does get(15) compare with?",
            4,
            "3, 7, 11 and 15 all go to bucket 3, in that order, so the search checks 3, 7, 11 and then 15. Key 2 is "
            "in bucket 2 and is not checked.",
            verify="buckets = [[] for _ in range(4)]\nfor k in (3, 7, 11, 15, 2):\n    buckets[k % 4].append(k)\n"
                   "print(buckets[15 % 4].index(15) + 1)"),
    mcq("ht-11", HT, "intermediate",
        "Every key you insert into a dict has the same hash value but the keys are all different. What is the total "
        "cost of inserting n keys?",
        ["O(n), as usual", "O(n log n)", "O(n^2), because each insert compares with the keys already there",
         "It raises an error after the first collision"],
        2,
        "All keys follow the same probe path, so the k-th insert compares with about k earlier keys: about n^2 / 2 "
        "comparisons in total. The lesson's program counts at least 39,900 for 400 keys."),
    numeric("ht-12", HT, "intermediate",
            "A hash map starts with 4 buckets and doubles the number of buckets whenever size / buckets goes above "
            "0.75 after an insert. How many buckets does it have after 1000 inserts?",
            2048,
            "1024 buckets would give a load of 1000 / 1024, about 0.98, which is above 0.75, so the map doubles "
            "once more to 2048 (load 0.488).",
            verify="cap, n = 4, 0\nfor _ in range(1000):\n    n += 1\n    if n / cap > 0.75:\n        cap *= 2\n"
                   "print(cap)"),

    # ---- Hash Map Patterns ----
    output("hm-01", HM, "beginner",
           'from collections import Counter\nprint(Counter("banana").most_common(1))',
           "[('a', 3)]",
           "\"banana\" has 3 a's, 2 n's and 1 b. most_common(1) returns a list with the single most frequent pair."),
    output("hm-02", HM, "beginner",
           'print(list(dict.fromkeys("abracadabra")))',
           "['a', 'b', 'r', 'c', 'd']",
           "dict.fromkeys keeps the first copy of each key in the order it was first seen, so this removes "
           "duplicates without losing order."),
    tf("hm-03", HM, "beginner",
       'Two strings are anagrams exactly when set(a) == set(b).',
       False,
       "A set forgets how many times each letter appears. \"aab\" and \"abb\" have the same set of letters but are "
       "not anagrams; compare Counter(a) == Counter(b) instead."),
    mcq("hm-04", HM, "beginner",
        "In one-pass two-sum, why do you look up `target - x` before storing `x` in the dictionary?",
        ["Storing first would make the dictionary too large",
         "Otherwise x could be paired with itself when target = 2 * x",
         "Dictionary lookups are faster than stores",
         "It makes the answer come out sorted"],
        1,
        "If x is already stored, looking up target - x = x finds the same index, giving a pair of one element. "
        "Looking first means only earlier values are candidates."),
    output("hm-05", HM, "intermediate",
           "first, last = {}, {}\nfor i, x in enumerate([5, 3, 5, 3, 5]):\n    first.setdefault(x, i)\n"
           "    last[x] = i\nprint(first, last)",
           "{5: 0, 3: 1} {5: 4, 3: 3}",
           "setdefault only stores a key the first time, so it keeps first indices. Plain assignment overwrites, so "
           "it keeps last indices."),
    mcq("hm-06", HM, "intermediate",
        "To find the longest run with as many 0s as 1s, you map each running balance to an index. Which index should "
        "you keep for each balance?",
        ["The last index where the balance occurred",
         "The first index where the balance occurred",
         "The middle index",
         "Any index, the answer is the same"],
        1,
        "For a fixed end, the longest run starts right after the earliest index with the same balance. Overwriting "
        "with later indices makes runs shorter."),
    numeric("hm-07", HM, "intermediate",
            "How many index pairs (i, j) with i < j have abs(nums[i] - nums[j]) == 2 in nums = [2, 2, 2, 4, 4]?",
            6,
            "Each of the three 2s pairs with each of the two 4s: 3 * 2 = 6.",
            verify="nums = [2, 2, 2, 4, 4]\nprint(sum(1 for i in range(5) for j in range(i + 1, 5) "
                   "if abs(nums[i] - nums[j]) == 2))"),
    numeric("hm-08", HM, "intermediate",
            "How many index pairs (i, j) with i < j have nums[i] == nums[j] in nums = [7, 7, 7, 7]?",
            6,
            "Four equal values give 4 * 3 / 2 = 6 pairs.",
            verify="nums = [7, 7, 7, 7]\nprint(sum(1 for i in range(4) for j in range(i + 1, 4) if nums[i] == nums[j]))"),
    output("hm-09", HM, "beginner",
           'from collections import defaultdict\ng = defaultdict(list)\nfor w in ["ab", "ba", "abc", "cab", "x"]:\n'
           '    g[len(w)].append(w)\nprint(dict(g))',
           "{2: ['ab', 'ba'], 3: ['abc', 'cab'], 1: ['x']}",
           "defaultdict(list) creates an empty list the first time a key is used. Keys appear in the order they were "
           "first added."),
    mcq("hm-10", HM, "intermediate",
        "You check whether the pattern \"abba\" matches the words \"dog dog dog dog\" with one dictionary from letters "
        "to words. What goes wrong?",
        ["Nothing, one dictionary is enough",
         "It raises KeyError",
         "It accepts the match, because it never checks that two letters map to different words",
         "It rejects every input"],
        2,
        "a maps to dog and b maps to dog, which one dictionary allows. A one-to-one match also needs a dictionary "
        "from words back to letters."),
    multi("hm-11", HM, "intermediate",
          "Which of these can be used as the grouping key to put anagrams in the same group?",
          ['"".join(sorted(word))', "sorted(word)", "tuple(sorted(word))", "set(word)", "len(word)"],
          [0, 2],
          "The key must be hashable and equal exactly for anagrams. A sorted list is unhashable; a set ignores "
          "repeated letters; length puts non-anagrams together."),
    numeric("hm-12", HM, "beginner",
            "Removing duplicates from 2000 values with `if x not in kept: kept.append(x)`, where the values are 1000 "
            "distinct numbers each appearing twice (the first 1000 values all distinct), how many equality checks "
            "does `in` make in total? Count one check per kept value it compares with, and assume none are the same "
            "object.",
            1000000,
            "The first 1000 values each scan the whole kept list: 0 + 1 + ... + 999 = 499,500 checks. Each of the "
            "second 1000 finds its first copy at position i, after i + 1 checks: 1 + 2 + ... + 1000 = 500,500. "
            "Total 1,000,000, the number the lesson's program counts.",
            verify="kept, checks = [], 0\nfor x in [i % 1000 for i in range(2000)]:\n    for y in kept:\n"
                   "        checks += 1\n        if y == x:\n            break\n    else:\n        kept.append(x)\n"
                   "print(checks)"),

    # ---- Sets and Membership Tests ----
    output("set-01", SET, "beginner",
           "print(type({}).__name__)",
           "dict",
           "Empty braces make an empty dict. An empty set is written set()."),
    output("set-02", SET, "beginner",
           'print(len(set("banana")), len({"banana"}))',
           "3 1",
           "set(\"banana\") iterates over the string and keeps the distinct letters b, a and n. {\"banana\"} is a set "
           "holding one string."),
    output("set-03", SET, "beginner",
           "a = {1, 2, 3, 4}\nb = {3, 4, 5}\nprint(sorted(a - b), sorted(b - a), sorted(a ^ b))",
           "[1, 2] [5] [1, 2, 5]",
           "a - b keeps what is only in a, b - a what is only in b, and a ^ b what is in exactly one of them. "
           "The results are sorted because a set has no order."),
    output("set-04", SET, "intermediate",
           "print({1, 2} <= {1, 2, 3}, {1, 2} < {1, 2}, {1, 2}.isdisjoint({3}))",
           "True False True",
           "<= is subset, < is proper subset (a set is not a proper subset of itself), and isdisjoint is True when "
           "there is no common element."),
    numeric("set-05", SET, "intermediate",
            'How many elements does {1, True, 1.0, "1"} have?',
            2,
            "1, True and 1.0 are equal and hash the same, so they are one element. The string \"1\" is different.",
            verify='print(len({1, True, 1.0, "1"}))'),
    mcq("set-06", SET, "beginner",
        "Inside a loop that runs n times, the code checks `if x in items`, where items is a list of n values. "
        "What is the cost of all the checks, and how do you fix it?",
        ["O(n), nothing to fix",
         "O(n^2) in the worst case; build set(items) once before the loop to make it O(n) on average",
         "O(log n) per check, because Python sorts the list",
         "O(1) per check, because lists are hash tables"],
        1,
        "Each `in` on a list may compare with every element, n checks, so n of them cost n^2. A set built once "
        "answers each check with one hash on average."),
    numeric("set-07", SET, "intermediate",
            "A list has 10,000 values and none of your lookups is in it. Counting one operation per comparison or "
            "hash, how many lookups do you need before building a set first does strictly less work than scanning "
            "the list each time?",
            2,
            "One lookup: list 10,000, set 10,000 + 1. Two lookups: list 20,000, set 10,002. So two.",
            verify="n = 10000\nq = 1\nwhile not n + q < q * n:\n    q += 1\nprint(q)"),
    tf("set-08", SET, "beginner",
       "Iterating over a set of strings gives the same order every time you run the program.",
       False,
       "Set order depends on the hashes, and string hashes are randomised for each run. Sort a set before printing "
       "or comparing it as a sequence."),
    mcq("set-09", SET, "intermediate",
        "You want a set of teams, where each team is a set of names and the order of names does not matter. What "
        "should each team be?",
        ["A set", "A list", "A frozenset", "A dict"],
        2,
        "Elements of a set must be hashable. A set and a list are not; a frozenset is, and it ignores order."),
    output("set-10", SET, "beginner",
           "s = {frozenset({1, 2}), frozenset({2, 1})}\nprint(len(s))",
           "1",
           "Two frozensets with the same members are equal and hash the same, whatever order they were written in."),
    mcq("set-11", SET, "intermediate",
        "To find the longest run of consecutive integers in an unsorted list in O(n), you put the values in a set. "
        "Why do you only start counting from values x where x - 1 is not in the set?",
        ["It handles negative numbers",
         "So each run is walked once from its start, keeping the total work O(n)",
         "Because sets cannot hold x - 1",
         "It avoids a KeyError"],
        1,
        "Walking up from every value would walk a run of length L about L^2 / 2 times in total. Starting only at "
        "run starts walks each value once."),
    multi("set-12", SET, "intermediate",
          "Which of these are true for a = {1, 2, 3} and b = {3, 4}?",
          ["len(a | b) == 4", "len(a & b) == 1", "len(a | b) == len(a) + len(b)", "a - b == {1, 2}",
           "a ^ b == a | b"],
          [0, 1, 3],
          "The union has 4 elements because 3 is shared: 3 + 2 - 1. The intersection is {3}. The symmetric "
          "difference leaves out 3, so it is not the union."),

    mcq("sll-01", SLL, "beginner",
        "In a singly linked list of n nodes with only a head pointer, how long does it take to read the value at "
        "position k?",
        ["O(1)", "O(log n)", "O(k)", "O(n^2)"],
        2,
        "There is no way to jump to a node. You follow k links from the head, so the cost grows with k."),
    output("sll-02", SLL, "beginner",
           "class Node:\n    def __init__(self, val, next=None):\n        self.val = val\n        self.next = next\n"
           "head = Node(1, Node(2, Node(3)))\n"
           "head = Node(0, head)\n"
           "vals = []\n"
           "cur = head\n"
           "while cur is not None:\n"
           "    vals.append(cur.val)\n"
           "    cur = cur.next\n"
           "print(vals)",
           "[0, 1, 2, 3]",
           "Node(0, head) makes a new node that points at the old head, so 0 is now first."),
    output("sll-03", SLL, "intermediate",
           "class Node:\n    def __init__(self, val, next=None):\n        self.val = val\n        self.next = next\n"
           "a = Node(1, Node(2, Node(3)))\n"
           "b = Node(9)\n"
           "b.next = a.next\n"
           "a.next = b\n"
           "cur, vals = a, []\n"
           "while cur:\n"
           "    vals.append(cur.val)\n"
           "    cur = cur.next\n"
           "print(vals)",
           "[1, 9, 2, 3]",
           "The new node first points at the rest of the list (2), then node 1 points at the new node. Doing it in "
           "the other order would lose 2 and 3."),
    output("sll-04", SLL, "intermediate",
           "class Node:\n    def __init__(self, val, next=None):\n        self.val = val\n        self.next = next\n"
           "a = Node(1, Node(2, Node(3)))\n"
           "b = Node(9)\n"
           "a.next = b\n"
           "b.next = a.next\n"
           "cur, vals = a, []\n"
           "for _ in range(4):\n"
           "    vals.append(cur.val)\n"
           "    cur = cur.next\n"
           "print(vals)",
           "[1, 9, 9, 9]",
           "After a.next = b, a.next is b itself, so b.next = a.next makes b point at itself. Nodes 2 and 3 are "
           "lost and the list now loops on 9. Link the new node to the rest before changing the old link."),
    mcq("sll-05", SLL, "beginner",
        "Why do many linked list functions start with dummy = Node(None, head)?",
        ["It makes the list doubly linked",
         "It gives the head a node before it, so changes at the head need no special case",
         "It stops the list from being freed",
         "It makes traversal faster"],
        1,
        "Inserting or deleting needs the node before the change. The dummy is that node for the head, and the "
        "function returns dummy.next because the head may have changed."),
    tf("sll-06", SLL, "beginner",
       "With a tail pointer, appending to a singly linked list is O(1), and so is removing the last node.",
       False,
       "Appending is O(1): link after the tail and move it. Removing the last node needs the node before it, which "
       "a singly linked list can only find by walking from the head, so it is O(n)."),
    numeric("sll-07", SLL, "intermediate",
            "You read every position of a 1000-node linked list with node_at(head, i), which follows i links from "
            "the head, for i = 0 to 999. How many links are followed in total?",
            499500,
            "0 + 1 + ... + 999 = 1000 * 999 / 2 = 499,500. One traversal follows 999 links.",
            verify="print(sum(range(1000)))"),
    output("sll-08", SLL, "intermediate",
           "class Node:\n    def __init__(self, val, next=None):\n        self.val = val\n        self.next = next\n"
           "def remove(head, val):\n"
           "    dummy = Node(0, head)\n"
           "    prev = dummy\n"
           "    while prev.next:\n"
           "        if prev.next.val == val:\n"
           "            prev.next = prev.next.next\n"
           "        prev = prev.next\n"
           "        if prev is None:\n"
           "            break\n"
           "    return dummy.next\n"
           "h = remove(Node(5, Node(5, Node(1, Node(5)))), 5)\n"
           "vals = []\n"
           "while h:\n"
           "    vals.append(h.val)\n"
           "    h = h.next\n"
           "print(vals)",
           "[5, 1]",
           "After unlinking a node, the loop moves prev forward anyway, so it skips the node that followed the "
           "removed one. The second 5 survives. Stay on prev after a removal."),
    mcq("sll-09", SLL, "intermediate",
        "A linked list class keeps head, tail and size. Which operation must also update tail?",
        ["get(i)", "add_at_head on a non-empty list", "deleting the last node", "deleting the first of three nodes"],
        2,
        "If the last node is removed, tail must move back to the node before it. Otherwise the next append links "
        "after a node that is no longer in the list. Adding to an empty list also sets tail."),
    multi("sll-10", SLL, "intermediate",
          "Which of these are O(1) on a singly linked list with head and tail pointers and a size counter?",
          ["Insert at the head", "Append at the tail", "Insert after a node you hold", "Read position n // 2",
           "len()", "Delete the tail"],
          [0, 1, 2, 4],
          "Reading the middle walks n / 2 links, and deleting the tail needs the node before it, which needs a "
          "walk. The others change a fixed number of references or read the counter."),
    tf("sll-11", SLL, "beginner",
       "In CPython, a linked list of 100,000 nodes uses less memory than a list of the same 100,000 values, because "
       "it has no unused spare slots.",
       False,
       "A list stores one 8-byte reference per item, plus some spare room. Each node is a separate object with a "
       "header and two references. The lesson measures the nodes at more than four times the list's memory."),
    mcq("sll-12", SLL, "intermediate",
        "You need a queue in Python: add at one end and remove at the other, both often. What is the usual choice?",
        ["A list with insert(0, x) and pop()", "collections.deque", "A set", "A dict keyed by position"],
        1,
        "list.insert(0, x) moves every item, O(n). deque is built from linked blocks and adds and removes at "
        "both ends in O(1), so you rarely need to write your own linked list for a queue."),

    mcq("dll-01", DLL, "beginner",
        "You hold a reference to a node in the middle of a list. Removing it is O(1) in which kind of list?",
        ["Singly linked", "Doubly linked", "Both", "Neither"],
        1,
        "Removing a node changes its predecessor's next link. A doubly linked node stores its predecessor; a singly "
        "linked list has to walk from the head to find it."),
    output("dll-02", DLL, "intermediate",
           "class DNode:\n    def __init__(self, val=None):\n        self.val = val\n        self.prev = self.next = None\n"
           "s = DNode()\n"
           "s.prev = s.next = s\n"
           "def push_back(val):\n"
           "    new = DNode(val)\n"
           "    new.prev, new.next = s.prev, s\n"
           "    s.prev.next = new\n"
           "    s.prev = new\n"
           "    return new\n"
           "a, b, c = push_back(1), push_back(2), push_back(3)\n"
           "b.prev.next, b.next.prev = b.next, b.prev\n"
           "out, cur = [], s.prev\n"
           "while cur is not s:\n"
           "    out.append(cur.val)\n"
           "    cur = cur.prev\n"
           "print(out)",
           "[3, 1]",
           "Removing b joins 1 and 3 in both directions. The walk goes backwards from the last node, s.prev, and stops "
           "at the sentinel."),
    tf("dll-03", DLL, "beginner",
       "In a doubly linked list with a single sentinel node, an empty list is the sentinel with prev and next both "
       "pointing at itself.",
       True,
       "That is what makes insertion uniform: inserting after the sentinel in an empty list sets the new node's "
       "neighbours to the sentinel on both sides, with no special case."),
    output("dll-04", DLL, "intermediate",
           "class DNode:\n    def __init__(self, val=None):\n        self.val = val\n        self.prev = self.next = None\n"
           "a, b = DNode('a'), DNode('b')\n"
           "a.next, b.prev = b, a\n"
           "new = DNode('x')\n"
           "a.next = new\n"
           "new.prev, new.next = a, a.next\n"
           "print(new.next is new, b.prev.val)",
           "True a",
           "a.next was changed before new.next was set from it, so new points at itself and b still points back at a. "
           "Set the new node's links from the old neighbours first, then change the neighbours."),
    mcq("dll-05", DLL, "intermediate",
        "An LRU cache uses a dict from key to node and a doubly linked list in order of use. Why must each node also "
        "store its key?",
        ["To keep the list sorted",
         "So that evicting the least recently used node can delete its key from the dict",
         "Because dict values must be hashable",
         "To make get O(1)"],
        1,
        "Eviction finds the oldest node at the front of the list. Without its key you cannot remove the matching "
        "dict entry, and the dict would keep pointing at a removed node."),
    output("dll-06", DLL, "intermediate",
           "from collections import OrderedDict\n"
           "cache = OrderedDict()\n"
           "for key in ['a', 'b', 'c']:\n"
           "    cache[key] = key.upper()\n"
           "cache.move_to_end('a')\n"
           "cache['d'] = 'D'\n"
           "cache.popitem(last=False)\n"
           "print(list(cache))",
           "['c', 'a', 'd']",
           "After move_to_end('a') the order is b, c, a. Adding d gives b, c, a, d, and popitem(last=False) removes "
           "the oldest, b. This is an LRU cache step."),
    multi("dll-07", DLL, "intermediate",
          "A doubly linked list has a sentinel and a size counter. Which of these are O(1)?",
          ["Remove the last node", "Insert before a node you hold", "Find the node holding a given value",
           "Read position n // 2", "len()", "Insert at the front"],
          [0, 1, 4, 5],
          "The last node is sentinel.prev and every node knows both neighbours, so the ends and held nodes are O(1). "
          "Searching by value and reaching the middle still walk the list."),
    numeric("dll-08", DLL, "intermediate",
            "A circular linked list holds 50 people. Every 4th person leaves until no one is left, and each round "
            "walks 3 links to the person before the one who leaves, then unlinks them. How many links are walked in "
            "total?",
            150,
            "Each of the 50 rounds walks k - 1 = 3 links, so n(k - 1) = 50 * 3 = 150.",
            verify="n, k = 50, 4\nprint(n * (k - 1))"),
    output("dll-09", DLL, "advanced",
           "def survivor(n, k):\n"
           "    j = 0\n"
           "    for m in range(2, n + 1):\n"
           "        j = (j + k) % m\n"
           "    return j + 1\n"
           "print(survivor(7, 3), survivor(10, 2))",
           "4 5",
           "The Josephus recurrence J(m) = (J(m - 1) + k) mod m, numbered from 0, gives the last person standing "
           "without simulating: person 4 for n = 7, k = 3 and person 5 for n = 10, k = 2."),
    mcq("dll-10", DLL, "beginner",
        "A walk round a circular linked list uses `while cur is not None: ...; cur = cur.next`. What happens?",
        ["It visits each node once", "It never stops, because no node's next is None",
         "It raises AttributeError at the end", "It skips the first node"],
        1,
        "In a circular list the last node points back to the first, so None never appears. Stop when you return to "
        "the starting node or the sentinel."),
    tf("dll-11", DLL, "beginner",
       "Python's collections.OrderedDict can move a key to either end in O(1) because it keeps a doubly linked list "
       "of its keys next to its hash table.",
       True,
       "The hash table finds the key's link and the doubly linked list lets it be unlinked and relinked at an end in "
       "O(1). The same idea is the LRU cache."),
    mcq("dll-12", DLL, "intermediate",
        "Compared with a singly linked list of the same values, a doubly linked list...",
        ["uses less memory, because it needs no head pointer",
         "uses more memory, because every node stores one more reference",
         "uses the same memory",
         "uses more memory only when it is circular"],
        1,
        "Each node holds prev as well as next. The lesson measures 100,000 doubly linked nodes using more memory "
        "than 100,000 singly linked ones."),

    output("fsp-01", FSP, "beginner",
           "class Node:\n    def __init__(self, val, next=None):\n        self.val = val\n        self.next = next\ndef build(vals):\n    head = None\n    for v in reversed(vals):\n        head = Node(v, head)\n    return head\n"
           "def middle(head):\n"
           "    slow = fast = head\n"
           "    while fast and fast.next:\n"
           "        slow, fast = slow.next, fast.next.next\n"
           "    return slow.val\n"
           "print(middle(build([1, 2, 3, 4, 5])), middle(build([1, 2, 3, 4])))",
           "3 3",
           "For five nodes slow stops at the middle, 3. For four nodes there are two middles, 2 and 3, and this loop "
           "returns the second."),
    mcq("fsp-02", FSP, "beginner",
        "Why do slow and fast pointers always meet if the list has a cycle?",
        ["Because fast skips over slow",
         "Inside the cycle, fast gains exactly one node per round, so the gap shrinks to zero",
         "Because the cycle length is always even",
         "Because slow stops moving inside the cycle"],
        1,
        "Once both are in the cycle, each round fast moves two and slow one, so the distance from fast to slow "
        "drops by exactly one. It cannot jump past zero, so they land on the same node."),
    tf("fsp-03", FSP, "beginner",
       "In Floyd's algorithm, the node where slow and fast first meet is always the first node of the cycle.",
       False,
       "They meet somewhere inside the cycle. To find the start, put one pointer back at the head and move both "
       "one node at a time; they meet at the start."),
    numeric("fsp-04", FSP, "intermediate",
            "A list has 10 nodes before a cycle of 3 nodes. Slow moves 1 and fast moves 2 each round, both from the "
            "head. After how many rounds do they first meet?",
            12,
            "They meet when the round number t is at least 10 and a multiple of 3: t = 12. The lesson's program "
            "counts 12 for this case.",
            verify="mu, lam = 10, 3\nt = 1\nwhile not (t >= mu and t % lam == 0):\n    t += 1\nprint(t)"),
    output("fsp-05", FSP, "intermediate",
           "class Node:\n    def __init__(self, val, next=None):\n        self.val = val\n        self.next = next\ndef build(vals):\n    head = None\n    for v in reversed(vals):\n        head = Node(v, head)\n    return head\n"
           "def kth_from_end(head, k):\n"
           "    lead = trail = head\n"
           "    for _ in range(k):\n"
           "        if lead is None:\n"
           "            return None\n"
           "        lead = lead.next\n"
           "    while lead:\n"
           "        lead, trail = lead.next, trail.next\n"
           "    return trail.val\n"
           "h = build([10, 20, 30, 40, 50])\n"
           "print(kth_from_end(h, 1), kth_from_end(h, 4), kth_from_end(h, 9))",
           "50 20 None",
           "With a gap of k, trail stops k nodes from the end: the last node for k = 1 and 20 for k = 4. For k = 9 "
           "lead runs out first, so the function returns None."),
    mcq("fsp-06", FSP, "intermediate",
        "After slow and fast meet in a cycle, one pointer goes back to the head and both move one node at a time. "
        "Why do they meet at the start of the cycle?",
        ["Because the meeting point is always the middle of the cycle",
         "Because the number of rounds before the meeting is a multiple of the cycle length, so both reach the "
         "start after the length of the tail",
         "Because slow was always exactly at the start",
         "Because fast moves faster in phase 2"],
        1,
        "Fast walked 2t and slow t, and they met, so t is a whole number of laps. The pointer at the meeting point is "
        "t steps along; mu more steps put it at mu plus whole laps, the start, just as the head pointer arrives."),
    output("fsp-07", FSP, "intermediate",
           "def find_duplicate(nums):\n"
           "    slow = fast = 0\n"
           "    while True:\n"
           "        slow, fast = nums[slow], nums[nums[fast]]\n"
           "        if slow == fast:\n"
           "            break\n"
           "    slow = 0\n"
           "    while slow != fast:\n"
           "        slow, fast = nums[slow], nums[fast]\n"
           "    return slow\n"
           "print(find_duplicate([1, 3, 4, 2, 2]), find_duplicate([3, 1, 3, 4, 2]))",
           "2 3",
           "Following i -> nums[i] from index 0 enters a cycle that starts at the repeated value. The two phases of "
           "Floyd's algorithm find 2 and 3 without changing the lists."),
    multi("fsp-08", FSP, "intermediate",
          "Which of these can be solved with fast and slow pointers (or two pointers a fixed gap apart) in O(1) "
          "extra space?",
          ["The middle node of a linked list", "Whether a linked list has a cycle",
           "The k-th node from the end of a linked list", "The shortest path between two nodes of a graph",
           "Whether repeatedly summing the squares of a number's digits reaches 1"],
          [0, 1, 2, 4],
          "Each of these follows one successor at a time. A graph node can have many neighbours, so shortest paths "
          "need breadth-first search and memory for visited nodes."),
    mcq("fsp-09", FSP, "beginner",
        "Which loop condition is safe for a fast pointer that moves two nodes at a time?",
        ["while fast.next is not None:",
         "while fast is not None and fast.next is not None:",
         "while fast.next.next is not None:",
         "while slow is not fast:"],
        1,
        "fast may become None after a move, so check it first, then fast.next. The other conditions crash on short "
        "lists or loop before the pointers move."),
    tf("fsp-10", FSP, "intermediate",
       "Detecting a cycle with a set of visited nodes uses O(1) extra space, the same as Floyd's algorithm.",
       False,
       "The set stores every node it passes, mu + lambda of them. The lesson's example stores 137 nodes, while "
       "Floyd's algorithm keeps two references."),
    output("fsp-11", FSP, "beginner",
           "def step(x):\n"
           "    return sum(int(d) ** 2 for d in str(x))\n"
           "seq = [7]\n"
           "while seq[-1] != 1:\n"
           "    seq.append(step(seq[-1]))\n"
           "print(seq)",
           "[7, 49, 97, 130, 10, 1]",
           "7 is a happy number: 49, 16 + 81 = 97, 81 + 49 = 130, 1 + 9 + 0 = 10, then 1. A number that is not happy "
           "would loop for ever here, which is why fast and slow pointers are used to decide."),
    mcq("fsp-12", FSP, "intermediate",
        "To delete the n-th node from the end in one pass, you start lead and trail at a dummy node in front of the "
        "head. How far ahead must lead go before both move together?",
        ["n - 1 nodes", "n nodes", "n + 1 nodes", "2n nodes"],
        2,
        "To unlink the n-th node from the end, trail must stop at the node before it, n + 1 nodes from the end "
        "(counting None as the end). So lead starts n + 1 nodes ahead, and then trail.next is the node to remove."),
    output("lm-01", LM, "beginner",
           "class Node:\n"
           "    def __init__(self, val, next=None):\n"
           "        self.val, self.next = val, next\n"
           "head = Node(1, Node(2, Node(3, Node(4))))\n"
           "prev, cur = None, head\n"
           "while cur is not None:\n"
           "    nxt = cur.next\n"
           "    cur.next = prev\n"
           "    prev, cur = cur, nxt\n"
           "out = []\n"
           "while prev is not None:\n"
           "    out.append(prev.val)\n"
           "    prev = prev.next\n"
           "print(out, head.next)",
           "[4, 3, 2, 1] None",
           "The loop turns every arrow round, so prev ends on the old tail, 4. The old head is now the last node, so its "
           "next is None."),
    mcq("lm-02", LM, "beginner",
        "In the reversal loop, which line must come first in the body?",
        ["cur.next = prev", "nxt = cur.next", "prev = cur", "cur = nxt"],
        1,
        "Save the rest of the list before overwriting cur.next. If cur.next = prev runs first, the only reference to "
        "the rest of the list is gone."),
    numeric("lm-03", LM, "beginner",
            "How many next fields does the iterative reversal write for a list of 1000 nodes?",
            1000,
            "Each node's next is written exactly once, when its arrow is turned round. The lesson's program prints "
            "1000 for 1000 nodes.",
            verify="class Node:\n    def __init__(self, v, n=None):\n        self.val, self.next = v, n\n"
                   "head = None\nfor v in range(1000):\n    head = Node(v, head)\n"
                   "prev, cur, w = None, head, 0\nwhile cur is not None:\n"
                   "    nxt = cur.next\n    cur.next = prev\n    w += 1\n    prev, cur = cur, nxt\nprint(w)"),
    tf("lm-04", LM, "intermediate",
       "The recursive reversal of a 2000-node list works with Python's default recursion limit.",
       False,
       "It uses one stack frame per node, and the default limit is 1000, so it raises RecursionError. The lesson's "
       "program shows this."),
    output("lm-05", LM, "intermediate",
           "def reverse_between(vals, left, right):\n"
           "    return vals[:left - 1] + vals[left - 1:right][::-1] + vals[right:]\n"
           "print(reverse_between([1, 2, 3, 4, 5, 6, 7], 3, 6))",
           "[1, 2, 6, 5, 4, 3, 7]",
           "Positions 3 to 6 (values 3, 4, 5, 6) are reversed and the rest stay put. On a linked list the same result "
           "comes from rewiring: before.next points at 6, and 3 points at 7."),
    mcq("lm-06", LM, "intermediate",
        "Why does reverse_between start from a dummy node placed in front of the head?",
        ["It makes the loop run faster",
         "So the node before position left always exists, even when left is 1",
         "So the reversed section can be stored in the dummy",
         "Python needs a dummy node to change head.next"],
        1,
        "After reversing, the node before the section must point at the section's new first node. When the section "
        "starts at the head there is no such node, unless a dummy is put in front."),
    output("lm-07", LM, "intermediate",
           "def merge(a, b):\n"
           "    out, i, j, compares = [], 0, 0, 0\n"
           "    while i < len(a) and j < len(b):\n"
           "        compares += 1\n"
           "        if a[i] <= b[j]:\n"
           "            out.append(a[i]); i += 1\n"
           "        else:\n"
           "            out.append(b[j]); j += 1\n"
           "    out += a[i:] + b[j:]\n"
           "    return out, compares\n"
           "print(merge([1, 2, 3], [10, 20, 30, 40]))",
           "([1, 2, 3, 10, 20, 30, 40], 3)",
           "Every value of the first list is smaller, so each comparison places one of them. After 3 comparisons the "
           "first list is empty and the rest of the second is attached without comparing."),
    numeric("lm-08", LM, "intermediate",
            "Two sorted linked lists have 6 and 9 nodes. What is the largest number of comparisons a merge can need?",
            14,
            "Each comparison places one node, and when one list runs out the rest of the other is attached without a "
            "comparison, so at most m + n - 1 = 6 + 9 - 1 = 14.",
            verify="print(6 + 9 - 1)"),
    mcq("lm-09", LM, "beginner",
        "When merging two sorted lists, what does choosing a.val <= b.val (rather than <) on a tie achieve?",
        ["It halves the number of comparisons",
         "Equal values keep their original order, with the first list's first: the merge is stable",
         "It avoids a TypeError",
         "Nothing; the two give identical output in every case"],
        1,
        "With <=, a tie takes the node from the first list, so equal keys keep their order. With <, the second "
        "list's equal values come first. The lesson's program shows 3a, 3a, 3b."),
    multi("lm-10", LM, "intermediate",
          "You must merge k sorted lists with N nodes in all. Which methods take O(N log k) time?",
          ["Merge them one after another into a growing result",
           "Merge them in pairs, round after round",
           "Keep the k front nodes in a min-heap and pop the smallest each time",
           "Scan all k front nodes for the smallest at every step"],
          [1, 2],
          "In pairs: log2 k rounds of at most N comparisons each. Heap: N pushes and pops of O(log k). One after "
          "another re-compares the growing result, about Nk/2 comparisons, and scanning costs k comparisons per "
          "node. For k = 256 lists of 20 values the lesson counts 628,394 comparisons one after another against "
          "40,469 in pairs."),
    mcq("lm-11", LM, "intermediate",
        "Pushing (node.val, node) tuples into heapq crashes on some inputs. Why, and what is the usual fix?",
        ["The heap is too small; call heapify first",
         "On equal values Python compares the nodes, which have no order; add the list number as a tie-breaker",
         "Nodes are not hashable; push id(node) instead of the node",
         "heapq only accepts integers; push node.val alone"],
        1,
        "Tuples compare item by item. If two values are equal, the next items, the nodes, are compared and "
        "raise TypeError. (value, list number, node) never reaches the node, because list numbers differ."),
    mcq("lm-12", LM, "advanced",
        "To reorder L0, L1, ..., Ln into L0, Ln, L1, Ln-1, ... in O(1) extra space, what goes wrong if you reverse "
        "the second half without first cutting the list at the middle?",
        ["Nothing; the result is the same",
         "The first half still points into the second, so the weave can create a cycle",
         "The reversal raises an exception",
         "Only the first two nodes are reordered"],
        1,
        "The last node of the first half still points at a node that is now inside the reversed half. Weaving then "
        "links nodes back into each other and the list no longer ends in None. Setting slow.next = None first "
        "prevents it."),
    # ---- Stacks ----
    output("stk-01", STK, "beginner",
           "stack = []\n"
           "for x in (1, 2, 3):\n"
           "    stack.append(x)\n"
           "a = stack.pop()\n"
           "stack.append(4)\n"
           "print(a, stack.pop(), stack[-1], stack)",
           "3 4 2 [1, 2]",
           "pop() takes the item added last: first 3, then 4, which was pushed after it. stack[-1] only looks at the "
           "new top, 2, without removing it."),
    mcq("stk-02", STK, "beginner",
        "Which pair of list operations gives an O(1) stack in Python?",
        ["append(x) and pop()", "insert(0, x) and pop(0)", "append(x) and pop(0)", "insert(0, x) and pop()"],
        0,
        "The top of the stack must be the end of the list. insert(0, x) and pop(0) move every other item, so they "
        "are O(n); append is O(1) amortised and pop() is O(1)."),
    tf("stk-03", STK, "beginner",
       "If a string has as many '(' as ')', as many '[' as ']' and as many '{' as '}', its brackets are balanced.",
       False,
       "Counting ignores order. '([)]' has one of each, but the ')' closes while '[' is still open. The lesson's "
       "program shows counting accepting it and the stack rejecting it."),
    output("stk-04", STK, "beginner",
           "def check(s):\n"
           "    pairs = {')': '(', ']': '['}\n"
           "    stack = []\n"
           "    for ch in s:\n"
           "        if ch in '([':\n"
           "            stack.append(ch)\n"
           "        elif not stack or stack.pop() != pairs[ch]:\n"
           "            return False\n"
           "    return not stack\n"
           "print(check('([])'), check('(]'), check('(('), check(''))",
           "True False False True",
           "'(]' fails because ']' meets '(' on top. '((' never fails in the loop, but the final check finds two "
           "unclosed openers. The empty string is balanced."),
    numeric("stk-05", STK, "beginner",
            "What is the value of the postfix expression 5 1 2 + 4 * + 3 - ?",
            14,
            "Push 5, 1, 2; + makes 3; push 4; * makes 12; + makes 17; push 3; - makes 14. In infix: "
            "5 + (1 + 2) * 4 - 3.",
            verify="st = []\nfor t in '5 1 2 + 4 * + 3 -'.split():\n    if t in '+-*':\n"
                   "        b = st.pop(); a = st.pop()\n"
                   "        st.append(a + b if t == '+' else a - b if t == '-' else a * b)\n"
                   "    else:\n        st.append(int(t))\nprint(st[0])"),
    mcq("stk-06", STK, "intermediate",
        "While evaluating the postfix expression 9 4 -, a program pops b and then a. Which result is correct?",
        ["a - b = 5, because the first number popped is the right operand",
         "b - a = -5, because the first number popped is the left operand",
         "Either, because subtraction does not care about order",
         "Neither: postfix needs brackets to say which is first"],
        0,
        "4 was pushed last, so it is popped first and is the right operand: 9 - 4 = 5. Swapping them is a common "
        "bug that gives -5."),
    output("stk-07", STK, "intermediate",
           "PREC = {'+': 1, '-': 1, '*': 2}\n"
           "def to_postfix(tokens):\n"
           "    out, ops = [], []\n"
           "    for t in tokens:\n"
           "        if t in PREC:\n"
           "            while ops and PREC[ops[-1]] >= PREC[t]:\n"
           "                out.append(ops.pop())\n"
           "            ops.append(t)\n"
           "        else:\n"
           "            out.append(t)\n"
           "    return ' '.join(out + ops[::-1])\n"
           "print(to_postfix('1 + 2 * 3 - 4'.split()))",
           "1 2 3 * + 4 -",
           "'*' binds tighter than '+', so '+' waits on the stack. When '-' arrives, both '*' and '+' (equal "
           "precedence, left-associative) are popped first, then '-' is pushed and popped at the end."),
    mcq("stk-08", STK, "intermediate",
        "The shunting-yard algorithm converts 2 ^ 3 ^ 2 into 2 3 2 ^ ^. Why does it not pop the first ^ when the "
        "second arrives?",
        ["^ is right-associative, so 2 ^ 3 ^ 2 means 2 ^ (3 ^ 2)",
         "^ has the lowest precedence",
         "The algorithm never pops an operator of equal precedence",
         "Powers are evaluated by Python, not by the stack"],
        0,
        "For a left-associative operator such as '-' an equal-precedence operator on the stack is popped first. For "
        "a right-associative one such as '^' it is not, so the later power is done first."),
    output("stk-09", STK, "intermediate",
           "items, mins = [], []\n"
           "def push(x):\n"
           "    items.append(x)\n"
           "    if not mins or x <= mins[-1]:\n"
           "        mins.append(x)\n"
           "def pop():\n"
           "    x = items.pop()\n"
           "    if x == mins[-1]:\n"
           "        mins.pop()\n"
           "for x in (4, 2, 6, 2, 1):\n"
           "    push(x)\n"
           "pop(); pop()\n"
           "print(mins[-1], mins)",
           "2 [4, 2]",
           "mins holds 4, 2, 2, 1 after the pushes (each new minimum, including the repeated 2). Popping 1 and then "
           "2 removes one entry each, so the minimum is still 2."),
    multi("stk-10", STK, "intermediate",
          "Which of these are naturally solved with a stack?",
          ["Undo and redo in an editor",
           "Serving customers in the order they arrived",
           "Matching opening and closing HTML tags",
           "Turning a recursive depth-first search into a loop"],
          [0, 2, 3],
          "Each of these needs the most recent unfinished thing first. Serving in arrival order is first in, first "
          "out, which is a queue."),
    numeric("stk-11", STK, "advanced",
            "Checking 4 nested pairs '(((())))' by deleting '()', then '[]', then '{}' in passes until nothing changes, "
            "how many characters do the replace calls scan in total?",
            44,
            "A pass on a string of length 2j scans 2j characters, then 2j - 2 twice, which is 6j - 4. Adding j = 4, 3, "
            "2, 1 gives 20 + 14 + 8 + 2 = 44, which is 3d^2 - d for d = 4. The final pass on the empty string scans "
            "nothing. A stack reads the 8 characters once.",
            verify="s, n = '(' * 4 + ')' * 4, 0\nwhile True:\n    t = s\n    for p in ('()', '[]', '{}'):\n"
                   "        n += len(t)\n        t = t.replace(p, '')\n    if t == s:\n        break\n"
                   "    s = t\nprint(n)"),
    tf("stk-12", STK, "advanced",
       "Checking brackets with an explicit list as a stack handles 100,000 levels of nesting, while a recursive "
       "checker would raise RecursionError under Python's default limit.",
       True,
       "The list grows on the heap and has no depth limit beyond memory. A recursive checker uses one call frame "
       "per level and the default limit is 1000. The lesson's program checks 100,000 levels."),
    # ---- Queues and Deques ----
    output("que-01", QUE, "beginner",
           "from collections import deque\n"
           "q = deque()\n"
           "for x in 'abc':\n"
           "    q.append(x)\n"
           "first = q.popleft()\n"
           "q.append('d')\n"
           "print(first, q.popleft(), q[0], list(q))",
           "a b c ['c', 'd']",
           "A queue serves items in arrival order: a, then b. q[0] peeks at the new front, c, without removing it, "
           "and d waits behind it."),
    mcq("que-02", QUE, "beginner",
        "Which pair of deque methods makes a first in, first out queue?",
        ["append and popleft", "append and pop", "appendleft and popleft", "insert and remove"],
        0,
        "Add at one end and remove at the other. append with pop works at the same end, which is a stack, and so "
        "does appendleft with popleft."),
    numeric("que-03", QUE, "beginner",
            "A list holds 1000 items. If you empty it with pop(0) one item at a time, how many times is an item "
            "moved one place to the left in total?",
            499500,
            "Removing the front of a list of length m moves the other m - 1 items. Adding 999 + 998 + ... + 0 gives "
            "1000 * 999 / 2 = 499,500, the number the lesson's program counts.",
            verify="moves = 0\nfor m in range(1000, 0, -1):\n    moves += m - 1\nprint(moves)"),
    tf("que-04", QUE, "beginner",
       "Reading q[i] from the middle of a collections.deque is O(1), just like a list.",
       False,
       "A deque is O(1) at both ends but O(n) in the middle, because it is made of linked blocks. The Python "
       "documentation says so. Use a list when you need fast access by index."),
    output("que-05", QUE, "intermediate",
           "cap, head, size = 4, 3, 2\n"
           "back = (head + size) % cap\n"
           "print(back, (head + 1) % cap)",
           "1 0",
           "A circular buffer of capacity 4 with the front at index 3 and 2 items uses indices 3 and 0. The next free "
           "slot is (3 + 2) % 4 = 1, and after one dequeue the head moves to (3 + 1) % 4 = 0."),
    mcq("que-06", QUE, "intermediate",
        "A circular buffer stores only a head index and a tail index (the next free slot). Why is head == tail a "
        "problem?",
        ["It means the buffer is full, but it is also how an empty buffer looks",
         "It can never happen",
         "It means the buffer must be copied to a bigger array",
         "Python lists do not allow two indices to be equal"],
        0,
        "After filling every slot the tail wraps round to the head, which is the same state as an empty buffer. "
        "Keeping a size field, or always leaving one slot empty, tells the two apart."),
    numeric("que-07", QUE, "intermediate",
            "A growing circular buffer starts with capacity 1 and doubles whenever it is full, copying every item it "
            "holds. How many items are copied in total by the time its capacity reaches 1024?",
            1023,
            "It grows from 1 to 2, 4, ..., 1024, copying a full array each time: 1 + 2 + ... + 512 = 1023. The "
            "lesson's program counts 1023 copies for 1000 enqueues.",
            verify="c, copies = 1, 0\nwhile c < 1024:\n    copies += c\n    c *= 2\nprint(copies)"),
    output("que-08", QUE, "intermediate",
           "inbox, outbox = [], []\n"
           "def push(x):\n"
           "    inbox.append(x)\n"
           "def pop():\n"
           "    if not outbox:\n"
           "        while inbox:\n"
           "            outbox.append(inbox.pop())\n"
           "    return outbox.pop()\n"
           "push(1); push(2); push(3)\n"
           "a = pop()\n"
           "push(4)\n"
           "print(a, pop(), inbox, outbox)",
           "1 2 [4] [3]",
           "The first pop pours 1, 2, 3 into the outbox as [3, 2, 1] and pops 1. 4 waits in the inbox, because the "
           "outbox still has items; the next pop takes 2 and leaves [3]."),
    tf("que-09", QUE, "intermediate",
       "In a queue built from two stacks, every single dequeue is O(1) in the worst case.",
       False,
       "A dequeue that finds the outbox empty moves the whole inbox, which can be O(n). Each item is moved at most "
       "once, so the cost is O(1) amortised, which means on average over any sequence of operations."),
    output("que-10", QUE, "intermediate",
           "from collections import deque\n"
           "jobs = deque([('A', 4), ('B', 1), ('C', 3)])\n"
           "clock, done = 0, []\n"
           "while jobs:\n"
           "    name, left = jobs.popleft()\n"
           "    run = min(2, left)\n"
           "    clock += run\n"
           "    if left > run:\n"
           "        jobs.append((name, left - run))\n"
           "    else:\n"
           "        done.append(name + str(clock))\n"
           "print(done)",
           "['B3', 'A7', 'C8']",
           "With slices of 2: A runs from 0 to 2 and goes to the back with 2 left, B finishes at 3, C runs from 3 to "
           "5 with 1 left, A finishes at 7 and C at 8."),
    multi("que-11", QUE, "intermediate",
          "Which tasks are naturally solved with a first in, first out queue?",
          ["Visiting the nodes of a graph in order of distance from the start (breadth-first search)",
           "Undoing the last edit in a text editor",
           "Serving print jobs in the order they were sent",
           "Keeping the last 100 log lines with deque(maxlen=100)"],
          [0, 2, 3],
          "Breadth-first search, print queues and a window of recent lines all take the oldest item first. Undo "
          "takes the newest edit first, which is a stack."),
    output("que-12", QUE, "beginner",
           "from collections import deque\n"
           "w = deque(maxlen=3)\n"
           "for x in (5, 1, 4, 2, 8):\n"
           "    w.append(x)\n"
           "print(list(w), sum(w) / len(w))",
           "[4, 2, 8] 4.666666666666667",
           "A deque with maxlen=3 drops the oldest item when a fourth arrives, so only the last three values remain. "
           "Their average is 14 / 3."),
    # ---- Monotonic Stacks ----
    output("mst-01", MST, "beginner",
           "a = [3, 1, 4, 2, 5]\n"
           "out, stack = [-1] * len(a), []\n"
           "for i, x in enumerate(a):\n"
           "    while stack and a[stack[-1]] < x:\n"
           "        out[stack.pop()] = x\n"
           "    stack.append(i)\n"
           "print(out)",
           "[4, 4, 5, 5, -1]",
           "Each value waits on the stack until a bigger value pops it. 4 answers both 3 and 1, 5 answers 4 and 2, and "
           "5 itself is never popped, so its answer stays -1."),
    mcq("mst-02", MST, "beginner",
        "While finding the next greater element from left to right, the values on the stack, read from bottom to "
        "top, are always ...",
        ["non-increasing (each is at most the one below it)", "increasing", "sorted by index only, in any order of value",
         "all equal"],
        0,
        "A value is pushed only after every smaller value on top has been popped, so it always sits on a value at "
        "least as big. That is why it is called a decreasing (monotonic) stack."),
    numeric("mst-03", MST, "intermediate",
            "Next greater element with a monotonic stack, scanning left to right: how many comparisons does it make "
            "on the decreasing array 2000, 1999, ..., 1?",
            1999,
            "Nothing is ever popped. Every value after the first makes one failed comparison with the top, so the "
            "total is n - 1 = 1999, the number the lesson's program counts. Brute force makes n(n - 1)/2 = 1,999,000.",
            verify="a = list(range(2000, 0, -1))\nc, st = 0, []\nfor x in a:\n    while st:\n        c += 1\n"
                   "        if st[-1] < x:\n            st.pop()\n        else:\n            break\n    st.append(x)\nprint(c)"),
    tf("mst-04", MST, "intermediate",
       "Because the monotonic stack has a while loop inside a for loop, next greater element with it is O(n^2) in "
       "the worst case.",
       False,
       "Each index is pushed once and popped at most once, and each value ends its while loop with at most one "
       "failed comparison, so there are at most 2n - 2 comparisons in all: O(n)."),
    output("mst-05", MST, "beginner",
           "temps = [70, 72, 71, 75, 69]\n"
           "out, stack = [0] * len(temps), []\n"
           "for i, t in enumerate(temps):\n"
           "    while stack and temps[stack[-1]] < t:\n"
           "        j = stack.pop()\n"
           "        out[j] = i - j\n"
           "    stack.append(i)\n"
           "print(out)",
           "[1, 2, 1, 0, 0]",
           "72 is one day after 70. 72 waits until 75, two days later, and so does 71 (one day). Nothing after 75 or "
           "69 is warmer, so they keep 0."),
    output("mst-06", MST, "intermediate",
           "def spans(prices):\n"
           "    out, stack = [], []\n"
           "    for p in prices:\n"
           "        span = 1\n"
           "        while stack and stack[-1][0] <= p:\n"
           "            span += stack.pop()[1]\n"
           "        stack.append((p, span))\n"
           "        out.append(span)\n"
           "    return out\n"
           "print(spans([10, 4, 5, 90, 120, 80]))",
           "[1, 1, 2, 4, 5, 1]",
           "5 covers itself and 4. 90 pops 5 (span 2) and 10 (span 1), so 1 + 2 + 1 = 4. 120 pops 90 (span 4) for 5. "
           "80 is lower than 120, so its span is 1."),
    numeric("mst-07", MST, "intermediate",
            "What is the area of the largest rectangle in the histogram with bar heights 2, 1, 5, 6, 2, 3?",
            10,
            "Height 5 across the bars of height 5 and 6 gives 10. Height 2 across the last four bars gives 8, and "
            "height 1 across all six gives 6.",
            verify="h = [2, 1, 5, 6, 2, 3]\nprint(max(min(h[i:j + 1]) * (j - i + 1) for i in range(6) for j in range(i, 6)))"),
    mcq("mst-08", MST, "advanced",
        "In the histogram algorithm, bar j is popped while processing bar i. Which bars bound the widest rectangle of "
        "height heights[j]?",
        ["The new top of the stack on the left and bar i on the right",
         "Bar j itself on the left and bar i on the right",
         "The first bar of the histogram and the last bar",
         "The bars directly next to j"],
        0,
        "Bar i is the first bar to the right that is not higher, and after popping j the new top is the nearest "
        "lower bar to the left. The width is i - (new top + 1), or i if the stack is empty."),
    output("mst-09", MST, "intermediate",
           "def remove_k(num, k):\n"
           "    stack = []\n"
           "    for d in num:\n"
           "        while k and stack and stack[-1] > d:\n"
           "            stack.pop()\n"
           "            k -= 1\n"
           "        stack.append(d)\n"
           "    stack = stack[:len(stack) - k]\n"
           "    return ''.join(stack).lstrip('0') or '0'\n"
           "print(remove_k('4325043', 3), remove_k('12345', 2))",
           "2043 123",
           "In 4325043 the 4 and 3 are popped by 2, then 5 by 0, which uses all 3 deletions and leaves 2043. 12345 "
           "never pops, so the 2 deletions come off the end."),
    multi("mst-10", MST, "intermediate",
          "Which problems are solved in O(n) with a monotonic stack?",
          ["Next smaller element for every value",
           "Largest rectangle in a histogram",
           "Maximum of every window of k values",
           "Number of days until a warmer day"],
          [0, 1, 3],
          "Each of these asks for the nearest greater or smaller value on one side. The sliding window maximum also "
          "needs values to leave from the old end of the window, which a monotonic queue (a deque) handles."),
    output("mst-11", MST, "advanced",
           "a = [1, 5, 3]\n"
           "n = len(a)\n"
           "out, stack = [-1] * n, []\n"
           "for i in range(2 * n):\n"
           "    x = a[i % n]\n"
           "    while stack and a[stack[-1]] < x:\n"
           "        out[stack.pop()] = x\n"
           "    if i < n:\n"
           "        stack.append(i)\n"
           "print(out)",
           "[5, -1, 5]",
           "On the first lap 5 answers 1, and 3 waits. On the second lap the 5 at index 1 answers 3, because the array "
           "wraps round. Nothing is bigger than 5."),
    tf("mst-12", MST, "advanced",
       "For the online stock span, using < instead of <= when popping earlier days still gives correct spans.",
       False,
       "The span counts days with a price less than or equal to today's. With <, a day with an equal price stops "
       "the span: for 5, 5, 5, 5 it gives 1, 1, 1, 1 instead of 1, 2, 3, 4."),
    # ---- Monotonic Queues ----
    output("mqu-01", MQU, "beginner",
           "from collections import deque\n"
           "a, k = [4, 2, 12, 11, -5], 2\n"
           "out, dq = [], deque()\n"
           "for i, x in enumerate(a):\n"
           "    while dq and a[dq[-1]] <= x:\n"
           "        dq.pop()\n"
           "    dq.append(i)\n"
           "    if dq[0] <= i - k:\n"
           "        dq.popleft()\n"
           "    if i >= k - 1:\n"
           "        out.append(a[dq[0]])\n"
           "print(out)",
           "[4, 12, 12, 11]",
           "The windows are [4, 2], [2, 12], [12, 11] and [11, -5]. 12 clears 2 from the back, and 12 expires at the "
           "front when the window moves past it, leaving 11."),
    mcq("mqu-02", MQU, "beginner",
        "In a monotonic queue for the sliding window maximum, the values of the indices in the deque, read from front "
        "to back, are always ...",
        ["decreasing, so the front is the window's maximum", "increasing, so the back is the window's maximum",
         "in the same order as they appear in the window, unsorted", "all equal"],
        0,
        "Before an index joins at the back, every index whose value is at most the new value is popped, so each "
        "value is smaller than the one in front of it. The front is the maximum."),
    tf("mqu-03", MQU, "beginner",
       "In the sliding window maximum, an index is removed from the front of the deque when its value is smaller "
       "than the new value.",
       False,
       "Smaller values are removed from the back. The front is removed only when its index has slid out of the "
       "window, which is a check on the position, not on the value."),
    numeric("mqu-04", MQU, "intermediate",
            "How many comparisons does taking max of every window make for n = 2000 values and k = 100? (max makes "
            "k - 1 comparisons per window.)",
            188199,
            "There are n - k + 1 = 1901 windows of k - 1 = 99 comparisons each: 188,199, the number the lesson's "
            "program counts on every input. The deque needs at most 2n - 2 = 3,998.",
            verify="print((2000 - 100 + 1) * (100 - 1))"),
    numeric("mqu-05", MQU, "intermediate",
            "The deque for the sliding window maximum scans 2000 strictly increasing values with k = 100. How many "
            "value comparisons does its back-cleaning loop make?",
            1999,
            "Every value after the first pops its one predecessor (one true comparison) and then finds the deque "
            "empty, so there is no failed comparison: n - 1 = 1999.",
            verify="from collections import deque\na, k = list(range(2000)), 100\nc, dq = 0, deque()\n"
                   "for i, x in enumerate(a):\n    while dq:\n        c += 1\n        if a[dq[-1]] <= x:\n"
                   "            dq.pop()\n        else:\n            break\n    dq.append(i)\n"
                   "    if dq[0] <= i - k:\n        dq.popleft()\nprint(c)"),
    mcq("mqu-06", MQU, "intermediate",
        "The window ending at index i has length k. When should the front index f be removed?",
        ["When f <= i - k", "When f < i - k", "When f <= i - k + 1", "When f == i"],
        0,
        "The window covers i - k + 1 .. i, so index i - k and anything earlier is outside it. Using f < i - k keeps "
        "a window of k + 1 values."),
    output("mqu-07", MQU, "intermediate",
           "from collections import deque\n"
           "a, k = [5, 1, 4, 2, 3], 3\n"
           "out, dq = [], deque()\n"
           "for i, x in enumerate(a):\n"
           "    while dq and a[dq[-1]] >= x:\n"
           "        dq.pop()\n"
           "    dq.append(i)\n"
           "    if dq[0] <= i - k:\n"
           "        dq.popleft()\n"
           "    if i >= k - 1:\n"
           "        out.append(a[dq[0]])\n"
           "print(out)",
           "[1, 1, 2]",
           "Popping while the back is greater than or equal to the new value keeps the deque increasing, so the "
           "front is the minimum. The windows [5, 1, 4], [1, 4, 2] and [4, 2, 3] have minima 1, 1 and 2."),
    tf("mqu-08", MQU, "intermediate",
       "At most one index can expire from the front of the deque in each step of the sliding window maximum.",
       True,
       "The window moves one place per step, so only index i - k leaves it. The deque's indices increase from front "
       "to back, so if it is still there it is at the front, and a single if is enough."),
    multi("mqu-09", MQU, "intermediate",
          "Which problems does a monotonic deque solve in O(n)?",
          ["Minimum of every window of k values",
           "Median of every window of k values",
           "Longest run whose maximum minus minimum is at most a limit",
           "Shortest run with sum at least T when values can be negative"],
          [0, 2, 3],
          "The deque gives the maximum or minimum of a window whose ends only move forward, and an increasing deque "
          "of prefix sums gives the shortest run. A median needs the middle value, which a deque does not keep; it "
          "needs two heaps or a balanced tree."),
    output("mqu-10", MQU, "advanced",
           "from collections import deque\n"
           "def shortest(nums, t):\n"
           "    p = [0]\n"
           "    for x in nums:\n"
           "        p.append(p[-1] + x)\n"
           "    best, dq = len(nums) + 1, deque()\n"
           "    for j in range(len(p)):\n"
           "        while dq and p[j] - p[dq[0]] >= t:\n"
           "            best = min(best, j - dq.popleft())\n"
           "        while dq and p[dq[-1]] >= p[j]:\n"
           "            dq.pop()\n"
           "        dq.append(j)\n"
           "    return best if best <= len(nums) else 0\n"
           "print(shortest([2, -1, 2], 3), shortest([3, -2, 5], 4), shortest([1, 2], 4))",
           "3 1 0",
           "[2, -1, 2] needs all three values to reach 3. In [3, -2, 5] the single 5 is enough. [1, 2] adds up to "
           "only 3, so there is no answer and the function returns 0."),
    mcq("mqu-11", MQU, "advanced",
        "For the shortest run with sum at least T, why does the usual grow-and-shrink window fail when values can be "
        "negative?",
        ["Adding a value can lower the sum and removing one can raise it, so the sum no longer tells the method "
         "which end to move",
         "Negative values make the prefix sums too large to store",
         "The window can never become valid",
         "Python cannot compare negative numbers with the target"],
        0,
        "The two-pointer method assumes that extending the window never lowers its sum. With negatives that is "
        "false. For [-5, 1, 6] and T = 6 the whole window sums to only 2, so it never shrinks past -5 and reports no "
        "answer, while prefix sums with an increasing deque find the single 6."),
    numeric("mqu-12", MQU, "advanced",
            "Pick a non-empty subsequence of [10, 2, -10, 5, 20] in which consecutive picks are at most 2 places "
            "apart. What is the largest possible sum?",
            37,
            "Pick 10, 2, 5 and 20, jumping over -10 (from index 1 to index 3 is 2 places). The recurrence "
            "best[i] = a[i] + max(0, best of the previous 2) gives 37, and a decreasing deque over best makes it "
            "O(n).",
            verify="a, k = [10, 2, -10, 5, 20], 2\nbest = []\nfor i, x in enumerate(a):\n"
                   "    best.append(x + max([0] + best[max(0, i - k):i]))\nprint(max(best))"),
]
