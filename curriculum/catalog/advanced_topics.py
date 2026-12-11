from curriculum.schema import domain, module, t

DOMAIN = domain(
    "advanced_topics", "Advanced Topics",
    summary="Linear-time string matching and the limits of efficient computation.",
    icon="mdi6.rocket-launch-outline", color="#EF4444",
    modules=[
        module("string_algorithms", "String Algorithms", "advanced", [
            t("kmp", "Knuth–Morris–Pratt", "Linear-time pattern matching with the prefix (failure) function."),
            t("rabin_karp", "Rabin–Karp and Rolling Hashes",
              "Hash-based pattern matching and comparing substrings in O(1) after preprocessing."),
            t("z_algorithm", "Z-Algorithm", "Z-arrays for pattern matching and finding string periods."),
        ], summary="Finding patterns in text faster than checking every position."),
        module("complexity_classes", "Complexity Classes", "advanced", [
            t("p_vs_np", "P, NP and NP-Completeness",
              "Decision problems, polynomial-time reductions, and why some problems have no known fast algorithm."),
            t("approximation", "Approximation and Heuristics",
              "Good-enough answers for NP-hard problems, with guarantees where they exist."),
        ], summary="What makes a problem hard, and what to do about it."),
    ],
)
