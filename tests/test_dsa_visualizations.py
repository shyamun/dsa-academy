"""The DSA visualisations draw from traces of the real algorithms; check those traces against the library."""
import bisect
import heapq
import math


def test_binary_search_trace_matches_bisect_left():
    from visualizations.binary_search import bisect_left_trace, sorted_values
    for n in range(0, 32):
        a = sorted_values(n)
        assert a == sorted(set(a))
        for x in range(-3, 3 * n + 5):
            trace = bisect_left_trace(a, x)
            assert trace[-1]["lo"] == trace[-1]["hi"] == bisect.bisect_left(a, x)
            assert len(trace) - 1 <= math.ceil(math.log2(n + 1))


def test_heap_traces_match_heapq():
    from visualizations.heap_viz import lcg_values, pop_trace, push_trace
    for values in (lcg_values(15), list(range(150, 0, -10)), [5, 5, 5, 1, 1]):
        h, ref, log = [], [], []
        for x in values:
            push_trace(h, x, log)
            heapq.heappush(ref, x)
            assert h == ref                       # sift-up is the same algorithm as heapq's
        while h:
            assert pop_trace(h, log) == heapq.heappop(ref)
            assert all(h[(i - 1) // 2] <= h[i] for i in range(1, len(h)))
        # every recorded frame is a snapshot, not a shared list
        assert len({id(frame[0]) for frame in log}) == len(log)


def test_growth_classes_are_in_order_for_large_n():
    from visualizations.growth import CLASSES
    for n in (16, 32, 64):
        values = [fn(n) for _, fn, _ in CLASSES]
        assert values == sorted(values)
