"""Registry of interactive visualisations (lazy-imported, linked to curriculum topics).

Add entries to ``VISUALIZATIONS`` with :func:`_v`. ``factory`` is ``"<module in this package>:<Class>"``; the class
subclasses ``visualizations.engine.MplViz`` or ``PainterViz``.
"""
from __future__ import annotations

import importlib
from dataclasses import dataclass, field


@dataclass(frozen=True)
class VizSpec:
    id: str
    title: str
    category: str
    description: str
    factory: str                    # "module:Class"
    topics: tuple[str, ...] = field(default_factory=tuple)


def _v(id, title, category, description, factory, *topics):
    return VizSpec(id, title, category, description, "visualizations." + factory, tuple(topics))


VISUALIZATIONS: tuple[VizSpec, ...] = (
    _v("growth_curves", "Growth of Complexity Classes", "Foundations",
       "Add the curves 1, log n, n, n log n, n^2 and 2^n one at a time and see how fast each grows.",
       "growth:GrowthCurves", "foundations.complexity.asymptotic_notation", "foundations.complexity.time_complexity"),
    _v("binary_search", "Binary Search", "Searching & Sorting",
       "Step through bisect_left on a sorted list: each comparison halves the range [lo, hi).",
       "binary_search:BinarySearchViz", "searching_sorting.searching.binary_search",
       "foundations.python_for_dsa.heapq_bisect"),
    _v("binary_heap", "Binary Heap: Push and Pop", "Trees",
       "Watch a binary min-heap push and pop sift items up and down, shown as a tree and as the underlying list.",
       "heap_viz:HeapViz", "trees.heaps.binary_heap", "foundations.python_for_dsa.heapq_bisect"),
    _v("recursion_stack", "Recursion: Call Stack and Tree", "Foundations",
       "Run factorial, Fibonacci (with or without a memo) or fast power, and watch frames push and pop on the call "
       "stack while the recursion tree grows.",
       "recursion_viz:RecursionViz", "foundations.recursion.recursion_basics",
       "foundations.recursion.recursion_patterns", "foundations.recursion.recursion_limits"),
    _v("two_pointers", "Two Pointers and Sliding Window", "Linear Structures",
       "Watch two indices replace a nested loop: a pair sum from both ends, removing duplicates in place, a "
       "fixed-size window sum and the longest run without repeats.",
       "two_pointers:TwoPointersViz", "linear_structures.arrays_strings.two_pointers",
       "linear_structures.arrays_strings.sliding_window"),
    _v("hash_table", "Hash Table: Chaining and Probing", "Linear Structures",
       "Run puts, gets and removes on a small hash table and watch each key find its slot, with separate chaining "
       "or with linear probing and tombstones.",
       "hash_viz:HashTableViz", "linear_structures.hashing.hash_tables",
       "linear_structures.hashing.sets_membership"),    _v("linked_list", "Linked List: Insert, Delete, Reverse and Merge", "Linear Structures",
       "Watch the references change, one write or one move at a time: insert and delete with a dummy node, reverse "
       "in place with prev, cur and nxt, and merge two sorted lists.",
       "linked_list_viz:LinkedListViz", "linear_structures.linked_lists.singly_linked",
       "linear_structures.linked_lists.list_manipulation"),
)

_BY_ID = {v.id: v for v in VISUALIZATIONS}


def all_visualizations() -> tuple[VizSpec, ...]:
    return VISUALIZATIONS


def get_spec(viz_id: str) -> VizSpec | None:
    return _BY_ID.get(viz_id)


def create_visualization(viz_id: str, ctx, **kwargs):
    spec = _BY_ID[viz_id]
    mod_name, cls_name = spec.factory.split(":")
    cls = getattr(importlib.import_module(mod_name), cls_name)
    widget = cls(ctx, **kwargs)
    ctx.theme.style_widget(widget)
    return widget
