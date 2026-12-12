"""Quiz questions for the Mathematics for DSA module (foundations.math_for_dsa.*)."""
from exercises.question_bank import mcq, multi, numeric, output, tf

NT = "foundations.math_for_dsa.number_theory"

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
]
