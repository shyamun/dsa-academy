"""Quiz questions for the Mathematics for DSA module (foundations.math_for_dsa.*)."""
from exercises.question_bank import mcq, multi, numeric, output, tf

NT = "foundations.math_for_dsa.number_theory"
MOD = "foundations.math_for_dsa.modular_arithmetic"
BITS = "foundations.math_for_dsa.bit_manipulation"
COMB = "foundations.math_for_dsa.combinatorics"

QUESTIONS = [
    # ---- GCD, LCM and Primes ----
    mcq("nt-01", NT, "beginner",
        "Why can Euclid's algorithm replace the pair (a, b) with (b, a % b)?",
        ["Because a % b is always 1 when a and b share no factor",
         "Because the two pairs have exactly the same common divisors",
         "Because a % b is the GCD after one step",
         "Because b always divides a"],
        1,
        "Write a = q*b + r. Anything dividing a and b divides r = a - q*b, and anything dividing b and r divides "
        "a = q*b + r. So both pairs have the same common divisors, and the same greatest one."),
    output("nt-02", NT, "beginner",
           "a, b = 84, 36\n"
           "while b:\n"
           "    print(a, b)\n"
           "    a, b = b, a % b\n"
           "print(\"gcd\", a)",
           "84 36\n36 12\ngcd 12",
           "84 % 36 is 12, so the pair becomes (36, 12). 36 % 12 is 0, so it becomes (12, 0) and the loop stops "
           "without printing that pair. The GCD is 12."),
    numeric("nt-03", NT, "intermediate",
            "How many remainder steps does `while b: a, b = b, a % b` take for a = 89 and b = 55 (consecutive "
            "Fibonacci numbers)?",
            9,
            "Every quotient is 1, so the pair walks down the Fibonacci numbers: (89, 55), (55, 34), ..., (2, 1), "
            "(1, 0). That is 9 steps. Consecutive Fibonacci numbers are the slowest inputs for their size, which is "
            "where Lame's bound of 5 steps per decimal digit comes from.",
            verify="a, b, s = 89, 55, 0\nwhile b:\n    a, b = b, a % b\n    s += 1\nprint(s)"),
    numeric("nt-04", NT, "beginner",
            "A bus leaves every 12 minutes and a train every 18 minutes. Both leave at noon. After how many minutes "
            "do they next leave together?",
            36,
            "That is lcm(12, 18) = 12 * 18 / gcd(12, 18) = 216 / 6 = 36.",
            verify="import math\nprint(math.lcm(12, 18))"),
    mcq("nt-05", NT, "beginner",
        "A trial-division primality test loops `while d * d < n`. Which input does it get wrong?",
        ["2", "15", "49", "97"],
        2,
        "For 49 the loop stops when d * d reaches 49, so d = 7 is never tried and 49 is reported prime. The "
        "condition must be `d * d <= n` so that a square of a prime is caught."),
    tf("nt-06", NT, "intermediate",
       "`int(n ** 0.5)` gives the exact whole-number square root for every Python integer n.",
       False,
       "`n ** 0.5` is a float with 53 bits of precision, so for large n the result can be off by one, and for very "
       "large n it overflows. `math.isqrt(n)` is exact for any size."),
    numeric("nt-07", NT, "intermediate",
            "10007 is prime. How many divisions does trial division make on it if it tries d = 2, 3, 4, ... while "
            "d * d <= n?",
            99,
            "The largest d tried is isqrt(10007) = 100, so d runs from 2 to 100: 99 divisions. Trying every d up to "
            "n - 1 would take 10005.",
            verify="import math\nprint(math.isqrt(10007) - 1)"),
    mcq("nt-08", NT, "intermediate",
        "Why does the Sieve of Eratosthenes start crossing out the multiples of p at p * p?",
        ["Because p * p is the first multiple of p that is even",
         "Because each smaller multiple k * p with k < p has a smaller prime factor and is already crossed out",
         "Because multiples below p * p are all prime",
         "Because it saves memory"],
        1,
        "A multiple k * p with 2 <= k < p has a prime factor of k, which is smaller than p, so an earlier prime "
        "already crossed it out. The same reasoning lets the outer loop stop once p * p > n."),
    mcq("nt-09", NT, "intermediate",
        "What is the running time of the Sieve of Eratosthenes up to n?",
        ["O(n)", "O(n log log n)", "O(n log n)", "O(n sqrt(n))"],
        1,
        "Each prime p crosses out about n / p numbers, and the sum of 1/p over primes up to sqrt(n) grows like "
        "ln ln n. Up to a million the sieve makes about two crossings per number."),
    output("nt-10", NT, "intermediate",
           "def factorise(n):\n"
           "    factors = []\n"
           "    d = 2\n"
           "    while d * d <= n:\n"
           "        while n % d == 0:\n"
           "            factors.append(d)\n"
           "            n //= d\n"
           "        d += 1\n"
           "    return factors\n"
           "print(factorise(84))",
           "[2, 2, 3]",
           "After dividing out 2, 2 and 3, n is 7 and the loop stops at d = 4 because 16 > 7. The leftover 7 is a "
           "prime factor, but the function never adds it. The fix is `if n > 1: factors.append(n)` after the loop."),
    numeric("nt-11", NT, "intermediate",
            "720 = 2^4 * 3^2 * 5. How many positive divisors does 720 have?",
            30,
            "A divisor picks the power of 2 from 0 to 4 (5 choices), of 3 from 0 to 2 (3 choices) and of 5 from 0 "
            "to 1 (2 choices): 5 * 3 * 2 = 30.",
            verify="print(sum(1 for d in range(1, 721) if 720 % d == 0))"),
    multi("nt-12", NT, "beginner",
          "Which of these numbers are prime?",
          ["0", "1", "2", "91", "97", "221"],
          [2, 4],
          "0 and 1 are not prime by definition. 91 = 7 * 13 and 221 = 13 * 17. 2 is the only even prime, and 97 has "
          "no divisor up to its square root (2, 3, 5 and 7 all fail)."),
    # ---- Modular Arithmetic ----
    output("ma-01", MOD, "beginner",
           "print(-7 % 3, -7 // 3)",
           "2 -3",
           "Python's `//` rounds down, so -7 // 3 is -3, and the remainder is chosen so that (-7 // 3) * 3 + (-7 % 3) "
           "equals -7: that is 2. C and Java round towards zero and would give -2 and -1."),
    tf("ma-02", MOD, "beginner",
       "(a * b) % m always equals ((a % m) * (b % m)) % m for whole numbers a, b and m >= 1.",
       True,
       "Writing a = q1*m + r1 and b = q2*m + r2, the product is a multiple of m plus r1*r2. So multiplication, like "
       "addition and subtraction, can be reduced modulo m at every step."),
    mcq("ma-03", MOD, "intermediate",
        "Why is `(a // b) % m` not a correct way to divide modulo m after a has already been reduced modulo m?",
        ["Because // rounds the wrong way for negative numbers",
         "Because division does not respect remainders; you must multiply by the inverse of b instead",
         "Because b must be reduced modulo m first",
         "Because % binds tighter than //"],
        1,
        "Remainders survive +, - and *, but not division. For example 10 / 4 modulo 7 is 6, since 4 * 6 = 24 and "
        "24 % 7 = 3 = 10 % 7, but (10 % 7) // 4 is 0. Division by b means multiplying by b's modular inverse."),
    numeric("ma-04", MOD, "intermediate",
            "How many multiplications does repeated squaring make for a^45 (45 = 101101 in binary), counting one "
            "squaring per binary digit and one extra multiplication per 1 digit?",
            10,
            "45 has 6 binary digits, so 6 squarings, and 4 of the digits are 1, so 4 extra multiplications: 10 in "
            "total, against 45 for multiplying by a one step at a time.",
            verify="n = 45\nprint(n.bit_length() + bin(n).count('1'))"),
    output("ma-05", MOD, "beginner",
           "print(pow(3, 13, 7))",
           "3",
           "pow with three arguments computes 3^13 modulo 7 by repeated squaring. 3^6 is 1 modulo 7 (Fermat, since "
           "7 is prime), so 3^13 = (3^6)^2 * 3 leaves 3."),
    mcq("ma-06", MOD, "beginner",
        "Which number has no inverse modulo 15?",
        ["2", "4", "6", "7"],
        2,
        "An inverse exists exactly when gcd(a, 15) = 1. gcd(6, 15) = 3, so 6x is always a multiple of 3 modulo 15 and "
        "can never be 1. 2, 4 and 7 share no factor with 15."),
    numeric("ma-07", MOD, "intermediate",
            "What is the inverse of 5 modulo 11, as a number from 0 to 10?",
            9,
            "5 * 9 = 45 = 4 * 11 + 1. Since 11 is prime, Fermat also gives it as 5^9 modulo 11.",
            verify="print(pow(5, -1, 11))"),
    mcq("ma-08", MOD, "intermediate",
        "`pow(a, m - 2, m)` gives the inverse of a modulo m when...",
        ["m is any number greater than 2",
         "m is prime and m does not divide a",
         "a is prime",
         "a and m are both odd"],
        1,
        "Fermat's little theorem says a^(p-1) is 1 modulo a prime p that does not divide a, so a * a^(p-2) is 1. For "
        "a composite m this fails: for a = 3 and m = 10 it gives 3^8 modulo 10 = 1, but the inverse of 3 is 7."),
    tf("ma-09", MOD, "advanced",
       "If pow(a, n - 1, n) == 1 for every a that shares no factor with n, then n is prime.",
       False,
       "Carmichael numbers break this. 561 = 3 * 11 * 17 passes for every one of the 320 bases that share no factor "
       "with it. Miller-Rabin adds a check on the square roots of 1 that Carmichael numbers fail."),
    mcq("ma-10", MOD, "intermediate",
        "You need to count pairs i < j with (nums[i] + nums[j]) % k == 0 for 200,000 numbers. Which approach is "
        "O(n + k)?",
        ["Sort the list, then use two pointers",
         "Check every pair",
         "Count remainders while scanning; each number pairs with the count of remainder (k - r) % k seen so far",
         "Use binary search for k - nums[i]"],
        2,
        "Divisibility of a sum depends only on the remainders. Scanning once and keeping a count of each remainder "
        "lets each number add the number of earlier partners in O(1). Checking every pair is O(n^2), and the "
        "sorting approaches look for one exact sum, not every multiple of k."),
    numeric("ma-11", MOD, "beginner",
            "What is 10! modulo 13, reducing after every multiplication?",
            6,
            "Reducing at every step gives the same remainder as computing 10! = 3628800 and reducing once: 3628800 = "
            "279138 * 13 + 6.",
            verify="r = 1\nfor k in range(1, 11):\n    r = r * k % 13\nprint(r)"),
    multi("ma-12", MOD, "intermediate",
          "Which of these are good reasons to ask for an answer modulo 10^9 + 7?",
          ["The true answer may have thousands of digits",
           "10^9 + 7 is prime, so every non-zero remainder has an inverse",
           "The product of two remainders fits in a 64-bit integer",
           "Every answer modulo 10^9 + 7 is even"],
          [0, 1, 2],
          "Reducing keeps numbers small and comparable, primality makes division possible through inverses, and "
          "(10^9 + 7)^2 is below 2^63, so other languages can multiply two remainders without overflow. Remainders "
          "can be odd or even."),
    # ---- Bit Manipulation ----
    output("bm-01", BITS, "beginner",
           "print(12 & 10, 12 | 10, 12 ^ 10)",
           "8 14 6",
           "12 is 1100 and 10 is 1010. AND keeps the bits set in both (1000 = 8), OR the bits set in either "
           "(1110 = 14), and XOR the bits set in exactly one (0110 = 6)."),
    mcq("bm-02", BITS, "beginner",
        "What does 2 ^ 3 evaluate to in Python?",
        ["8", "1", "6", "9"],
        1,
        "^ is XOR, not a power: 10 XOR 11 is 01, which is 1. Write 2 ** 3 or 1 << 3 for 8."),
    output("bm-03", BITS, "intermediate",
           "print(~12, -13 >> 1, -5 & 0xFF)",
           "-13 -7 251",
           "Python integers act as two's complement with infinitely many sign bits, so ~x is -x - 1 = -13. Shifting "
           "right rounds down like //, so -13 >> 1 is -7, not -6. Masking with 0xFF keeps the low 8 bits of -5, "
           "11111011, which is 251."),
    mcq("bm-04", BITS, "beginner",
        "Which expression clears bit i of x and leaves every other bit as it was?",
        ["x | (1 << i)", "x ^ (1 << i)", "x & ~(1 << i)", "x & (1 << i)"],
        2,
        "~(1 << i) has every bit set except bit i, so the AND keeps all of x except bit i. | sets the bit, ^ "
        "toggles it, and & (1 << i) keeps only bit i."),
    output("bm-05", BITS, "intermediate",
           "x = 40\n"
           "print(x & (x - 1), x & -x)",
           "32 8",
           "40 is 101000. x - 1 is 100111, so x & (x - 1) clears the lowest set bit: 100000 = 32. x & -x keeps only "
           "the lowest set bit: 1000 = 8."),
    tf("bm-06", BITS, "intermediate",
       "For every integer x >= 0, x & (x - 1) == 0 is true exactly when x is a power of two.",
       False,
       "It is also true for 0, because 0 & -1 is 0, and 0 is not a power of two. The full test is "
       "x > 0 and x & (x - 1) == 0."),
    numeric("bm-07", BITS, "intermediate",
            "Brian Kernighan's loop `while x: x &= x - 1; count += 1` counts set bits. How many times does it run "
            "for x = 2**40 + 2**20 + 1?",
            3,
            "Each pass clears exactly one set bit, so it runs once per set bit, 3 times. A loop that shifts right "
            "one place at a time would run 41 times, once per bit position.",
            verify="x = 2**40 + 2**20 + 1\ncount = 0\nwhile x:\n    x &= x - 1\n    count += 1\nprint(count)"),
    output("bm-08", BITS, "beginner",
           "acc = 0\n"
           "for v in [6, 3, 9, 3, 6]:\n"
           "    acc ^= v\n"
           "print(acc)",
           "9",
           "XOR is associative and commutative, v ^ v is 0 and v ^ 0 is v. The two 6s and the two 3s cancel, so only "
           "9 is left."),
    mcq("bm-09", BITS, "intermediate",
        "In Python, what does `x & 1 == 0` mean?",
        ["(x & 1) == 0, because comparisons bind more loosely than &",
         "x & (1 == 0), which is always 0",
         "It is a syntax error",
         "x & 1, then the result is thrown away"],
        0,
        "In Python, comparisons come after every bitwise operator, so this tests whether x is even. In C, C++ and "
        "Java, == binds tighter than &, so the same text means x & (1 == 0) there, a common bug when porting."),
    output("bm-10", BITS, "intermediate",
           "items = ['a', 'b', 'c', 'd']\n"
           "mask = 0b1010\n"
           "print([items[i] for i in range(4) if mask >> i & 1])",
           "['b', 'd']",
           "Bit i of the mask says whether item i is in the subset. 1010 has bits 1 and 3 set, so the subset is "
           "items[1] and items[3]."),
    numeric("bm-11", BITS, "advanced",
            "A loop visits every submask of every mask of n = 6 bits, including the empty submask, with "
            "`sub = (sub - 1) & mask`. How many (mask, submask) pairs does it visit?",
            729,
            "Each of the 6 items is either outside the mask, in the mask but not the submask, or in both: 3 choices "
            "per item, so 3^6 = 729 pairs. Looping over every pair of masks would be 4^6 = 4096.",
            verify="n = 6\ntotal = 0\nfor mask in range(1 << n):\n    sub = mask\n    while True:\n"
                   "        total += 1\n        if sub == 0:\n            break\n        sub = (sub - 1) & mask\n"
                   "print(total)"),
    multi("bm-12", BITS, "intermediate",
          "Which of these are O(n) time and O(1) extra memory for a list of n integers?",
          ["Finding the one value without a partner by XORing every value",
           "Finding the missing number in 0..n by XORing the list with 0..n",
           "Counting how often each value appears with a Counter",
           "Summing the Hamming distances of all pairs by comparing every pair"],
          [0, 1],
          "XOR keeps one running value, so both XOR methods are O(n) time and O(1) memory. A Counter needs memory "
          "for every distinct value, and comparing every pair is O(n^2) time; going bit position by position "
          "makes the Hamming sum O(n * bits)."),
    # ---- Counting and Combinatorics ----
    mcq("cb-01", COMB, "beginner",
        "A club of 10 people picks a president, a secretary and a treasurer, all different people. How many ways are "
        "there?",
        ["120", "720", "1000", "30"],
        1,
        "Order matters, because the roles differ: 10 choices for president, 9 for secretary, 8 for treasurer, so "
        "P(10, 3) = 720. An unnamed committee of 3 would be C(10, 3) = 120, because each committee is counted once "
        "for each of its 3! = 6 orderings."),
    output("cb-02", COMB, "beginner",
           "import math\n"
           "print(math.comb(6, 3), math.perm(6, 3), math.comb(6, 0), math.comb(3, 5))",
           "20 120 1 0",
           "C(6, 3) = 6! / (3! 3!) = 20 and P(6, 3) = 6 * 5 * 4 = 120. There is one way to choose nothing, and no way "
           "to choose 5 items from 3, so math.comb returns 0."),
    numeric("cb-03", COMB, "beginner",
            "How many different strings can be made by reordering all the letters of BANANA?",
            60,
            "6 letters with A three times, N twice and B once: 6! / (3! 2! 1!) = 720 / 12 = 60. Swapping equal "
            "letters gives the same string, so dividing removes the repeats.",
            verify="from itertools import permutations\nprint(len(set(permutations('BANANA'))))"),
    output("cb-04", COMB, "intermediate",
           "row = [1]\n"
           "for _ in range(5):\n"
           "    row = [1] + [row[i] + row[i + 1] for i in range(len(row) - 1)] + [1]\n"
           "print(row, sum(row))",
           "[1, 5, 10, 10, 5, 1] 32",
           "Each step builds the next row of Pascal's triangle from C(n, k) = C(n - 1, k - 1) + C(n - 1, k). After 5 "
           "steps it is row 5, and the entries add up to 2^5 = 32, the number of subsets of 5 items."),
    numeric("cb-05", COMB, "intermediate",
            "How many paths go from the top-left corner to the bottom-right corner of a grid that is 4 steps down "
            "and 6 steps across, moving only right or down?",
            210,
            "Every path makes 10 moves, 4 of them down. Choosing which 4 gives C(10, 4) = 210 paths.",
            verify="import math\nprint(math.comb(10, 4))"),
    mcq("cb-06", COMB, "intermediate",
        "In how many ways can 8 identical sweets be shared among 3 children, if a child may get none?",
        ["C(8, 3) = 56", "C(10, 2) = 45", "3^8 = 6561", "C(7, 2) = 21"],
        1,
        "Stars and bars: 8 sweets and 2 dividers in a row of 10, choosing where the dividers go, so C(10, 2) = 45. "
        "C(7, 2) = 21 is the count when every child gets at least one. 3^8 would be for 8 different sweets."),
    numeric("cb-07", COMB, "intermediate",
            "How many of the numbers from 1 to 100 are divisible by 4 or by 6?",
            33,
            "Inclusion-exclusion: 25 multiples of 4 plus 16 of 6, minus the numbers divisible by both. Those are the "
            "multiples of lcm(4, 6) = 12, not of 24: there are 8. So 25 + 16 - 8 = 33.",
            verify="print(sum(1 for x in range(1, 101) if x % 4 == 0 or x % 6 == 0))"),
    tf("cb-08", COMB, "intermediate",
       "Modulo the prime p = 10^9 + 7, C(n, k) can be computed as fact[n] // (fact[k] * fact[n - k]) % p, where "
       "fact holds the factorials already reduced modulo p.",
       False,
       "Once the factorials are reduced, the remainders no longer divide each other the way the true factorials do. "
       "Multiply by inverses instead: fact[n] * inv_fact[k] * inv_fact[n - k] % p, with inverses from Fermat's "
       "little theorem."),
    mcq("cb-09", COMB, "advanced",
        "You need C(n, k) modulo 10^9 + 7 for 100,000 queries with n up to 10^6. What is the best plan?",
        ["Call math.comb(n, k) % p for each query",
         "Build factorials and inverse factorials up to 10^6 once, then answer each query with three look-ups",
         "Build Pascal's triangle up to row 10^6",
         "Compute n!, k! and (n - k)! with a loop for each query"],
        1,
        "The tables take O(N) once: one pow for the largest inverse factorial and one multiplication for each of the "
        "rest. Each query is then O(1). math.comb builds exact numbers with up to 300,000 digits, the loops cost "
        "O(n) per query, and Pascal's triangle up to row 10^6 has about 5 * 10^11 entries."),
    output("cb-10", COMB, "intermediate",
           "d = [1, 0]\n"
           "for i in range(2, 6):\n"
           "    d.append((i - 1) * (d[i - 1] + d[i - 2]))\n"
           "print(d)",
           "[1, 0, 1, 2, 9, 44]",
           "These are derangements: orderings of n items where nothing stays in its place. For 4 items, 9 of the 24 "
           "orderings qualify. The share tends to 1/e, about 0.368."),
    multi("cb-11", COMB, "intermediate",
          "Which of these brute-force searches fit in about 10^7 simple steps?",
          ["Every subset of 20 items",
           "Every ordering of 10 items",
           "Every ordering of 13 items",
           "Every subset of 40 items"],
          [0, 1],
          "2^20 = 1,048,576 and 10! = 3,628,800 fit. 13! is over 6 billion and 2^40 over a trillion, so those need "
          "pruning, a formula or dynamic programming."),
    numeric("cb-12", COMB, "advanced",
            "How many strings of 5 pairs of brackets are balanced, such as (()()) for 3 pairs?",
            42,
            "Balanced bracket strings are counted by the Catalan numbers C(2n, n) / (n + 1). For n = 5: "
            "C(10, 5) / 6 = 252 / 6 = 42.",
            verify="import math\nprint(math.comb(10, 5) // 6)"),
]
