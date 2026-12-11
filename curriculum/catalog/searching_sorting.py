from curriculum.schema import domain, module, t

DOMAIN = domain(
    "searching_sorting", "Searching and Sorting",
    summary="Binary search in all its forms, the classic sorting algorithms and divide and conquer.",
    icon="mdi6.sort-ascending", color="#F59E0B",
    modules=[
        module("searching", "Searching", "beginner", [
            t("linear_search", "Linear Search", "Scanning a sequence item by item, and when that is the right choice."),
            t("binary_search", "Binary Search",
              "Halving a sorted range: loop invariants, off-by-one errors, and lower and upper bounds."),
            t("binary_search_answer", "Binary Search on the Answer",
              "Searching a yes/no condition that flips once over a numeric range, such as the smallest capacity "
              "that works.", level="intermediate"),
        ], summary="Finding things fast, from scanning to halving the search space."),
        module("sorting", "Sorting", "beginner", [
            t("elementary_sorts", "Bubble, Selection and Insertion Sort",
              "Quadratic sorts, the invariant each one keeps, and why insertion sort is fast on nearly sorted data."),
            t("merge_sort", "Merge Sort",
              "Split, sort the halves and merge: a stable O(n log n) sort that also counts inversions."),
            t("quick_sort", "Quick Sort",
              "Partitioning, pivot choice, the O(n log n) average case and the O(n²) worst case."),
            t("heap_sort", "Heap Sort", "Sorting in place in O(n log n) with a binary heap.", level="intermediate"),
            t("linear_time_sorts", "Counting, Radix and Bucket Sort",
              "Sorts that do not compare items and beat O(n log n) for keys from a small range.",
              level="intermediate"),
            t("sorting_in_python", "Sorting in Python",
              "sorted and list.sort, key functions, stability, and the Timsort algorithm behind them."),
        ], summary="Putting data in order, and what each algorithm trades for speed."),
        module("divide_conquer", "Divide and Conquer", "intermediate", [
            t("divide_and_conquer", "The Divide-and-Conquer Pattern",
              "Split the problem, solve the parts recursively and combine the answers, as in fast power and "
              "maximum subarray."),
            t("quickselect", "Quickselect",
              "Finding the k-th smallest element in expected linear time with partitioning."),
        ], summary="Breaking a problem into smaller copies of itself."),
    ],
)
