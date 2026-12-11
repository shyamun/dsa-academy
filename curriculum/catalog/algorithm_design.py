from curriculum.schema import domain, module, t

DOMAIN = domain(
    "algorithm_design", "Algorithm Design",
    summary="Backtracking, greedy algorithms and dynamic programming: general strategies for designing solutions.",
    icon="mdi6.puzzle-outline", color="#EC4899",
    modules=[
        module("backtracking", "Backtracking", "intermediate", [
            t("backtracking_basics", "Backtracking Basics",
              "Choose, explore, undo: searching a tree of decisions and pruning branches that cannot succeed."),
            t("subsets_permutations", "Subsets, Permutations and Combinations",
              "Generating every subset, permutation and combination, with and without duplicate items."),
            t("constraint_search", "N-Queens and Sudoku", "Solving constraint problems by backtracking with early pruning."),
        ], summary="Exhaustive search that abandons dead ends early."),
        module("greedy", "Greedy Algorithms", "intermediate", [
            t("greedy_basics", "The Greedy Choice",
              "When a locally best choice is also globally optimal, and the exchange argument that proves it."),
            t("interval_problems", "Interval Problems",
              "Activity selection, merging intervals and the minimum number of meeting rooms."),
            t("huffman_coding", "Huffman Coding", "Optimal prefix-free codes built greedily with a priority queue.",
              level="advanced"),
        ], summary="Taking the best-looking step each time, and proving when that works."),
        module("dynamic_programming", "Dynamic Programming", "intermediate", [
            t("dp_basics", "Memoization and Tabulation",
              "Overlapping subproblems and optimal substructure, solved top-down or bottom-up."),
            t("dp_1d", "1-D Dynamic Programming",
              "Climbing stairs, house robber and coin change: states and transitions along a line."),
            t("dp_grid", "Grid Dynamic Programming",
              "Counting paths and finding minimum-cost paths on a grid, then cutting the table to one row."),
            t("knapsack", "Knapsack Problems", "0/1 knapsack, unbounded knapsack and subset sum."),
            t("lis", "Longest Increasing Subsequence",
              "The O(n²) DP and the O(n log n) method based on patience sorting."),
            t("string_dp", "LCS and Edit Distance",
              "Two-string DP tables for the longest common subsequence and Levenshtein distance."),
        ], summary="Solving each subproblem once and reusing the answer."),
        module("advanced_dp", "Advanced Dynamic Programming", "advanced", [
            t("interval_dp", "Interval DP", "DP over subarrays, such as matrix-chain multiplication and burst balloons."),
            t("tree_dp", "DP on Trees",
              "Combining children's results in post-order, such as the maximum independent set of a tree."),
            t("bitmask_dp", "Bitmask DP", "Using subsets as states, as in the O(2ⁿ·n²) travelling salesman algorithm."),
        ], summary="DP over intervals, trees and subsets."),
    ],
)
