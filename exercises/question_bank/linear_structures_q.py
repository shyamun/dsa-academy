"""Quiz questions for the Linear Data Structures domain (linear_structures.*)."""
from exercises.question_bank import mcq, multi, numeric, output, tf

ARR = "linear_structures.arrays_strings.arrays"
STR = "linear_structures.arrays_strings.strings"
TP = "linear_structures.arrays_strings.two_pointers"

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
]
