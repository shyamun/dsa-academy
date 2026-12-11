from curriculum.schema import domain, module, t

DOMAIN = domain(
    "foundations", "Foundations",
    summary="How to measure algorithms, the Python tools DSA code relies on, recursion and the maths behind it.",
    icon="mdi6.speedometer", color="#3B82F6",
    modules=[
        module("complexity", "Complexity Analysis", "beginner", [
            t("algorithms_intro", "What Is an Algorithm?",
              "Problems, inputs and outputs, correctness, and why algorithms are compared by growth rate rather "
              "than stopwatch time.",
              subs="Problem vs algorithm; Correctness and termination; Pseudocode; Counting basic operations"),
            t("asymptotic_notation", "Big-O, Big-Ω and Big-Θ",
              "Upper, lower and tight bounds on growth, and why constants and lower-order terms are dropped.",
              subs="Formal definitions; Common growth classes; Best, average and worst case"),
            t("time_complexity", "Analysing Running Time",
              "Counting the work in sequential loops, nested loops, halving loops and function calls.",
              subs="Sequential and nested loops; Logarithmic loops; Cost of function calls"),
            t("space_complexity", "Space Complexity",
              "Auxiliary memory, the share the call stack takes, and in-place algorithms.",
              subs="Auxiliary vs total space; Recursion depth; In-place algorithms"),
            t("amortized_analysis", "Amortized Analysis",
              "Why appending to a dynamic array costs O(1) on average: the aggregate, accounting and potential "
              "methods.",
              subs="Aggregate method; Accounting method; Potential method; Array doubling", level="intermediate"),
            t("recurrences", "Recurrences and the Master Theorem",
              "Writing a recurrence for a recursive algorithm and solving it with a recursion tree or the master "
              "theorem.",
              subs="Recursion trees; Substitution method; Master theorem cases", level="intermediate"),
        ], summary="Big-O and friends: predicting how running time and memory grow with the input."),
        module("python_for_dsa", "Python for DSA", "beginner", [
            t("builtin_costs", "Time Cost of Python Built-ins",
              "What common list, dict, set and str operations cost, and the hidden O(n) steps inside one-liners.",
              subs="list operations; dict and set operations; Building strings; Slices are copies"),
            t("collections_module", "deque, Counter and defaultdict",
              "Containers from the collections module that make queues, counting and grouping short and fast."),
            t("heapq_bisect", "heapq and bisect",
              "Binary-heap priority queues and binary search on sorted lists from the standard library."),
            t("benchmarking", "Measuring Performance",
              "timeit, perf_counter and doubling experiments that test a complexity claim on real runs."),
        ], summary="The standard-library tools and costs every Python DSA solution depends on."),
        module("recursion", "Recursion", "beginner", [
            t("recursion_basics", "Recursion Basics",
              "Base cases, recursive cases and how the call stack runs a recursive function.",
              subs="Base and recursive case; Stack frames; Tracing a call"),
            t("recursion_patterns", "Recursion Patterns",
              "Linear, branching and mutual recursion, and reading their cost from a recursion tree."),
            t("recursion_limits", "Recursion Limits and Iteration",
              "Python's recursion limit, its lack of tail-call elimination, and rewriting recursion with an "
              "explicit stack."),
        ], summary="Functions that call themselves: the idea behind trees, divide and conquer and backtracking."),
        module("math_for_dsa", "Mathematics for DSA", "intermediate", [
            t("number_theory", "GCD, LCM and Primes",
              "Euclid's algorithm, the Sieve of Eratosthenes and prime factorisation."),
            t("modular_arithmetic", "Modular Arithmetic",
              "Arithmetic modulo m, fast exponentiation and modular inverses."),
            t("bit_manipulation", "Bit Manipulation",
              "Bitwise operators, masks, and tricks such as testing for a power of two and counting set bits."),
            t("combinatorics", "Counting and Combinatorics",
              "Permutations, combinations and Pascal's triangle, used to size a search space."),
        ], summary="The number theory, bit tricks and counting that algorithm problems use most."),
    ],
)
