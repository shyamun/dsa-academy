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


def _fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a


def test_recursion_traces_count_calls_exactly():
    from visualizations.recursion_viz import trace_factorial, trace_fibonacci, trace_power, tree_layout
    for n in range(1, 9):
        t = trace_factorial(n)
        assert len(t.nodes) == n and t.nodes[0]["value"] == math.factorial(n)
    for n in range(0, 7):
        plain, memo = trace_fibonacci(n, False), trace_fibonacci(n, True)
        assert plain.nodes[0]["value"] == memo.nodes[0]["value"] == _fib(n)
        assert len(plain.nodes) == 2 * _fib(n + 1) - 1            # plain Fibonacci call count
        assert len(memo.nodes) == max(1, 2 * n - 1)               # memoised call count
    for n in range(0, 41):
        t = trace_power(n)
        assert t.nodes[0]["value"] == 2 ** n
        assert len(t.nodes) == n.bit_length() + 1                  # one call per binary digit, plus n = 0
    t = trace_fibonacci(5, False)
    # every call is followed by its return; the stack is empty only at the end
    assert sum(e["kind"] == "call" for e in t.events) == sum(e["kind"] == "return" for e in t.events) == len(t.nodes)
    assert t.events[-1]["stack"] == [] and all(e["stack"] for e in t.events[:-1])
    layout = tree_layout(t.nodes)
    for i, nd in enumerate(t.nodes):                               # children sit one level below their parent
        if nd["parent"] is not None:
            assert layout[i][1] == layout[nd["parent"]][1] + 1


def test_two_pointer_traces_match_brute_force():
    from visualizations.two_pointers import (MODES, dedup_trace, fixed_window_trace, longest_unique_trace,
                                             make_input, pair_sum_trace)
    for n in range(4, 21):
        for seed in range(1, 10):
            a = make_input("pair_sum", n, seed)
            assert a == sorted(set(a))
            for target in range(2, 4 * n * 2 + 2):
                trace = pair_sum_trace(a, target)
                exists = any(a[i] + a[j] == target for i in range(len(a)) for j in range(i + 1, len(a)))
                assert (trace[-1]["move"] == "found") == exists
                if exists:
                    assert a[trace[-1]["lo"]] + a[trace[-1]["hi"]] == target
                assert len(trace) <= len(a)                      # each step moves one pointer inwards
            d = make_input("dedup", n, seed)
            trace = dedup_trace(d)
            k = trace[-1]["write"]
            assert trace[-1]["arr"][:k] == sorted(set(d)) and len(trace) == len(d)
            w = make_input("fixed_window", n, seed)
            for k in range(1, n + 1):
                trace = fixed_window_trace(w, k)
                sums = [sum(w[i:i + k]) for i in range(n - k + 1)]
                assert [t["sum"] for t in trace] == sums
                assert trace[-1]["best"] == max(sums) and sums[trace[-1]["best_left"]] == max(sums)
            u = make_input("longest_unique", n, seed)
            trace = longest_unique_trace(u)
            brute = max(j - i for i in range(n) for j in range(i + 1, n + 1) if len(set(u[i:j])) == j - i)
            assert trace[-1]["best"] == brute
            bl = trace[-1]["best_left"]
            assert len(set(u[bl:bl + brute])) == brute
            assert all(t["left"] <= t["right"] for t in trace)
            assert [t["left"] for t in trace] == sorted(t["left"] for t in trace)   # left never moves back
    assert set(MODES) == {"pair_sum", "dedup", "fixed_window", "longest_unique"}


def test_hash_table_traces_match_a_dict():
    from visualizations.hash_viz import TOMB, chaining_trace, make_ops, probing_trace
    for m in range(5, 14):
        for n in range(4, 17):
            for seed in range(1, 10):
                ops = make_ops(n, seed, m)
                assert len(ops) == n and all(10 <= k <= 99 for _, k in ops)
                chain, probe = chaining_trace(m, ops), probing_trace(m, ops)
                model: set[int] = set()
                for (op, k), c, pr in zip(ops, chain, probe):
                    present = k in model
                    if op == "put":
                        model.add(k)
                        want = "replaced" if present else "added"
                    elif op == "get":
                        want = "found" if present else "missing"
                    else:
                        model.discard(k)
                        want = "removed" if present else "missing"
                    assert c["result"] == pr["result"] == want
                    # chaining: every key sits in bucket key % m, and the comparisons are a prefix of the bucket
                    assert sorted(x for b in c["table"] for x in b) == sorted(model)
                    assert all(x % m == i for i, b in enumerate(c["table"]) for x in b)
                    # probing: the path walks forward from the home slot, one slot at a time
                    path = pr["path"]
                    assert path[0] == k % m and len(path) <= m
                    assert all((b - a) % m == 1 for a, b in zip(path, path[1:]))
                    table = pr["table"]
                    assert sorted(x for x in table if x is not None and x != TOMB) == sorted(model)
                    for key in model:                      # every live key is reachable from its home slot
                        s = key % m
                        for _ in range(m):
                            if table[s] == key:
                                break
                            assert table[s] is not None
                            s = (s + 1) % m
                        assert table[s] == key



def test_linked_list_traces_match_list_operations():
    from visualizations.linked_list_viz import (DUMMY, delete_trace, insert_trace, lcg_values, merge_trace,
                                                reverse_trace)
    for n in range(0, 10):
        for seed in range(1, 4):
            values = lcg_values(n, seed, 1, 9)            # small range, so values repeat
            for i in range(n + 1):
                events, h = insert_trace(values, i, 42)
                assert events[-1]["result"] == values[:i] + [42] + values[i:]
                assert events[-1]["moves"] == i            # i moves from the dummy, then two writes
                assert h.values_from(h.nxt[DUMMY]) == values[:i] + [42] + values[i:]
            for i in range(n):
                events, h = delete_trace(values, i)
                assert events[-1]["result"] == values[:i] + values[i + 1:]
                assert h.values_from(h.nxt[DUMMY]) == values[:i] + values[i + 1:]
            events, h = reverse_trace(values)
            assert events[-1]["result"] == values[::-1] and events[-1]["writes"] == n
            # only "turn" events change a next field, and each changes at most one (a single node's None stays None)
            for before, after in zip(events, events[1:]):
                changed = [k for k in after["next"] if after["next"][k] != before["next"].get(k)]
                assert len(changed) <= (1 if after["event"] == "turn" else 0)
            for m in range(0, 7):
                a = sorted(lcg_values(n, seed, 1, 6))
                b = sorted(lcg_values(m, seed + 50, 1, 6))
                events, h = merge_trace(a, b)
                last = events[-1]
                assert last["result"] == sorted(a + b)
                assert last["compares"] <= max(0, n + m - 1)
                # stable: on equal values the node from a (ids 1..n) comes before the node from b
                ids, nid = [], h.nxt[DUMMY]
                while nid is not None:
                    ids.append(nid)
                    nid = h.nxt[nid]
                assert sorted(ids) == list(range(1, n + m + 1))
                keyed = [(h.val[x], 0 if x <= n else 1, x) for x in ids]
                assert keyed == sorted(keyed)
