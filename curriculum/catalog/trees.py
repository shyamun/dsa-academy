from curriculum.schema import domain, module, t

DOMAIN = domain(
    "trees", "Trees",
    summary="Binary trees, search trees, heaps, tries and the range-query trees used in contests and interviews.",
    icon="mdi6.file-tree-outline", color="#14B8A6",
    modules=[
        module("binary_trees", "Binary Trees", "beginner", [
            t("tree_basics", "Tree Terminology",
              "Root, parent, child, leaf, depth and height, and the main shapes of binary tree."),
            t("tree_traversals", "Tree Traversals",
              "Pre-order, in-order, post-order and level-order traversal, recursive and iterative."),
            t("tree_problems", "Recursive Tree Problems",
              "Height, diameter, balance checks, path sums and the lowest common ancestor."),
        ], summary="Hierarchical data and the recursive way of thinking about it."),
        module("bst", "Binary Search Trees", "intermediate", [
            t("bst_operations", "BST Search, Insert and Delete",
              "The ordering property, its three operations, and why an unbalanced tree degrades to O(n)."),
            t("balanced_bst", "Balanced Search Trees",
              "How AVL and red-black trees use rotations to keep their height O(log n).", level="advanced"),
        ], summary="Ordered trees that support search, insertion and deletion."),
        module("heaps", "Heaps and Priority Queues", "intermediate", [
            t("binary_heap", "Binary Heaps",
              "The heap property, sift-up and sift-down, and building a heap in O(n)."),
            t("heap_patterns", "Priority Queue Patterns",
              "Top-k elements, merging k sorted lists and the running median with two heaps."),
        ], summary="Always knowing the smallest (or largest) item."),
        module("special_trees", "Specialised Trees", "advanced", [
            t("tries", "Tries", "Prefix trees for word lookup, autocomplete and prefix counting.",
              level="intermediate"),
            t("segment_tree", "Segment Trees",
              "Range queries and point updates in O(log n), and lazy propagation for range updates."),
            t("fenwick_tree", "Fenwick Trees", "Binary indexed trees for prefix sums with updates in O(log n)."),
        ], summary="Trees built for strings and for range queries."),
    ],
)
