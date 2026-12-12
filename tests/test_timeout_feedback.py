"""Feature 12: explain a challenge check that ran out of time, and point at the likely slow code."""
import pytest

from core.sandbox import RunResult, run_tests
from exercises.python_challenges import CHALLENGE_BY_ID, CHALLENGES, build_harness
from exercises.timeout_feedback import slow_spots, timeout_report

_TIMEOUT_ONLY = [(c, w) for c in CHALLENGES for w in c["wrong"] if w["timeout"]]


@pytest.mark.parametrize("ch, wrong", _TIMEOUT_ONLY, ids=[f"{c['id']}:{i}" for i, (c, _) in enumerate(_TIMEOUT_ONLY)])
def test_every_timeout_only_wrong_answer_gets_a_specific_hint(ch, wrong):
    """These are the answers a learner sees "timed out" for, so each must get a pointer to a line."""
    spots = slow_spots(wrong["code"])
    assert spots, f"no slow spot found for {ch['id']}: {wrong['label']}"
    lines = wrong["code"].splitlines()
    assert all(1 <= line <= len(lines) for line, _ in spots)


@pytest.mark.parametrize("cid, pattern", [
    ("dsa.builtin.first_repeat", "in seen"), ("dsa.coll.window_max", "pop(0)"), ("dsa.recp.climb_ways", "memo"),
    ("dsa.builtin.remove_value", "remove"), ("dsa.builtin.range_sums", "sum(...)"),
    ("dsa.heap.kth_largest", "sorted(self.nums)"), ("dsa.amort.two_stack_queue", "every time `pop`"),
    ("dsa.coll.top_k_words", "words.count"), ("dsa.comb.binomials", "`fact_mod(...)` runs a loop of its own"),
    ("dsa.dll.josephus", "removes from the middle of a list")])
def test_slow_spots_name_the_cause(cid, pattern):
    texts = " ".join(t for w in CHALLENGE_BY_ID[cid]["wrong"] for _, t in slow_spots(w["code"]))
    assert pattern in texts


def test_a_looping_helper_called_in_a_loop_is_found_and_a_single_call_is_not():
    helper = "def total(xs):\n    s = 0\n    for x in xs:\n        s += x\n    return s\n"
    in_loop = helper + "def f(rows):\n    return [total(r) for r in rows]\n"
    once = helper + "def f(rows):\n    t = total(rows[0])\n    return [t] * len(rows)\n"
    assert [line for line, _ in slow_spots(in_loop)] == [7]
    assert slow_spots(once) == []


def test_a_binary_search_stuck_on_two_values_is_found():
    stuck = ("def f(lo, hi, ok):\n    while lo < hi:\n        mid = (lo + hi) // 2\n        if ok(mid):\n"
             "            lo = mid\n        else:\n            hi = mid - 1\n    return lo\n")
    spots = slow_spots(stuck)
    assert [line for line, _ in spots] == [5] and "(lo + hi + 1) // 2" in spots[0][1]
    assert slow_spots(stuck.replace("(lo + hi) // 2", "(lo + hi + 1) // 2")) == []
    assert slow_spots(stuck.replace("(lo + hi) // 2", "lo + (hi - lo) // 2"))[0][0] == 5
    assert slow_spots(stuck.replace("lo = mid\n", "lo = mid + 1\n")) == []
    for c in CHALLENGES:                     # no reference solution is flagged
        assert not any("rounds down" in t for _, t in slow_spots(c["solution"])), c["id"]


def test_linear_solutions_raise_no_alarm():
    for cid in ("dsa.time.equal_pairs", "dsa.builtin.first_repeat", "dsa.builtin.range_sums",
                "dsa.builtin.remove_value", "dsa.coll.top_k_words", "dsa.heap.kth_largest"):
        assert slow_spots(CHALLENGE_BY_ID[cid]["solution"]) == [], cid
    assert slow_spots("def f(stack):\n    out = []\n    while out:\n        out.pop(-1)\n    return out\n") == []
    assert slow_spots("def f(d, keys):\n    for k in keys:\n        d.pop(k, None)\n") == []
    assert slow_spots("def f(:\n") == []          # code that does not parse gives no advice, not an error


def test_report_names_the_test_that_ran_out_of_time():
    """The harness flushes each result, so a timeout keeps the results of the tests that finished."""
    ch = CHALLENGE_BY_ID["dsa.time.equal_pairs"]
    code = next(w["code"] for w in ch["wrong"] if w["timeout"])
    r, results = run_tests(code, build_harness(ch), timeout_s=3)
    assert r.timed_out and len(results) == 7 and all(x["passed"] for x in results)
    assert all(isinstance(x["ms"], int) for x in results)
    rep = timeout_report(ch, results, code, 3)
    assert (rep.passed, rep.finished, rep.total) == (7, 7, 9)
    assert rep.slow_test == ch["tests"][7][0]
    assert "test 8 of 9" in rep.html and "all 7 tests before it" in rep.html and "Line 4" in rep.html


def test_report_for_a_first_test_timeout_and_for_failures_before_it():
    ch = CHALLENGE_BY_ID["dsa.time.equal_pairs"]
    rep = timeout_report(ch, [], "def equal_pairs(nums):\n    while True:\n        pass\n", 10)
    assert rep.finished == 0 and "first test" in rep.html and "never ends" in rep.html
    some = [{"test": t[0], "passed": i != 1} for i, t in enumerate(ch["tests"][:3])]
    rep = timeout_report(ch, some, "def equal_pairs(nums):\n    return 0\n", 10)
    assert "2 passed, 1 failed" in rep.html and "Fix the failing tests first" in rep.html


@pytest.mark.gui
def test_playground_shows_the_timeout_explanation(ctx, qapp):
    from ui.main_window import MainWindow
    w = MainWindow(ctx)
    w.nav.navigate("python", {"challenge": "dsa.time.equal_pairs"})
    qapp.processEvents()
    page = w.nav.pages["python"]
    ch = CHALLENGE_BY_ID["dsa.time.equal_pairs"]
    code = next(x["code"] for x in ch["wrong"] if x["timeout"])
    results = [{"test": t[0], "passed": True, "got": repr(e), "expected": repr(e), "ms": 0} for t, e in
               ((t, t[1]) for t in ch["tests"][:7])]
    page._show_test_check(code, RunResult(timed_out=True, returncode=None), results)
    assert not page.timeout_note.isHidden()
    assert "test 8 of 9" in page.timeout_note.text()
    assert page.tests_table.item(7, 1).text() == "TIMED OUT" and page.tests_table.item(8, 1).text() == "not run"
    assert page.status.text().startswith("Ran out of time on test 8 of 9")
    page.load_challenge("dsa.time.halving_steps")                      # a new challenge clears the note
    assert page.timeout_note.isHidden() and page.tests_table.rowCount() == 0
    w.close()
