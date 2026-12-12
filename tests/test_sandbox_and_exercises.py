"""Sandboxed execution limits, the challenge harness and every Python challenge solution."""
import pytest

from core.sandbox import normalise_output, run_python, run_tests
from exercises.python_challenges import CHALLENGES, build_harness, ch


def test_sandbox_runs_and_captures_output():
    r = run_python("print(sum(range(10)))")
    assert r.ok and r.stdout.strip() == "45"


def test_sandbox_timeout_kills_infinite_loop():
    r = run_python("while True: pass", timeout_s=1.5)
    assert r.timed_out and not r.ok


def test_sandbox_reports_exceptions():
    r = run_python("1/0")
    assert not r.ok and "ZeroDivisionError" in r.stderr


def test_sandbox_isolated_working_dir_and_nested_files():
    r = run_python("import pathlib; print(pathlib.Path('pkg/data.txt').read_text())",
                   extra_files={"pkg/data.txt": "hello"})
    assert r.stdout.strip() == "hello"
    with pytest.raises(ValueError):
        run_python("print(1)", extra_files={"../escape.txt": "x"})


def test_sandbox_captures_matplotlib_figures(tmp_path):
    r = run_python("import matplotlib.pyplot as plt\nplt.plot([1, 2, 3])", mpl_cache=tmp_path / "mpl")
    assert r.ok and len(r.figures) == 1 and r.figures[0][:4] == b"\x89PNG"


@pytest.mark.slow
@pytest.mark.parametrize("ch", CHALLENGES, ids=[c["id"] for c in CHALLENGES])
def test_python_challenge_solution_passes(ch):
    if ch["expected_output"] is not None:
        r = run_python(ch["solution"], stdin=ch["stdin"], timeout_s=20)
        assert r.ok, r.stderr
        assert normalise_output(r.stdout) == normalise_output(ch["expected_output"])
    else:
        r, results = run_tests(ch["solution"], build_harness(ch), timeout_s=20)
        assert results and all(x["passed"] for x in results), results


# A self-contained challenge, so the harness is tested even while the challenge bank is empty.
_SAMPLE = ch("sample.max_pair", "foundations.complexity.time_complexity", "Largest pair sum", "beginner",
             "Return the largest sum of the values at two different positions of `nums`.",
             "def max_pair(nums):\n    pass",
             "def max_pair(nums):\n    a, b = sorted(nums)[-2:]\n    return a + b",
             tests=[("max_pair([1, 5, 3])", 8), ("max_pair([-2, -1])", -3), ("max_pair([4, 4, 1])", 8)])


def test_harness_accepts_a_correct_solution():
    r, results = run_tests(_SAMPLE["solution"], build_harness(_SAMPLE), timeout_s=20)
    assert len(results) == 3 and all(x["passed"] for x in results), results


def _check(ch, code, timeout_s):
    """Run `code` against the challenge. Returns (rejected, timed_out, failed_test, detail): failed_test is True when
    a test that finished reported a failure (results are flushed one by one, so they survive a timeout)."""
    if ch["expected_output"] is not None:
        r = run_python(code, stdin=ch["stdin"], timeout_s=timeout_s)
        ok = r.ok and normalise_output(r.stdout) == normalise_output(ch["expected_output"])
        return not ok, r.timed_out, not ok and not r.timed_out, (r.stdout or r.stderr)[-200:]
    r, results = run_tests(code, build_harness(ch), timeout_s=timeout_s)
    fail = next((x for x in results if not x["passed"]), None)
    detail = f"{fail['test']} -> {fail.get('got')}" if fail else (r.stderr or "")[-200:]
    rejected = not (results and len(results) == len(ch["tests"]) and all(x["passed"] for x in results))
    return rejected, r.timed_out, fail is not None or (not results and not r.timed_out), detail


@pytest.mark.parametrize("ch", CHALLENGES or [_SAMPLE], ids=[c["id"] for c in CHALLENGES or [_SAMPLE]])
def test_starter_code_does_not_already_pass(ch):
    """A challenge whose starter code passes teaches nothing."""
    rejected, _, _, _ = _check(ch, ch["starter"], 20)
    assert rejected, f"the starter code already passes {ch['id']}"


# Wrong answers that only the time limit rejects are marked "timeout". The default limit is 10 s and the owner can
# raise it to 120 s, so each of them was also run once with a 125 s limit and still timed out (handoff.md, work log).
# Here a short limit is enough to see that they still time out.
_TIMEOUT_ONLY_LIMIT_S = 5


@pytest.mark.slow
@pytest.mark.parametrize("ch", CHALLENGES, ids=[c["id"] for c in CHALLENGES])
def test_wrong_answers_are_rejected(ch):
    """Every challenge keeps at least two typical wrong answers, and each must fail.

    A wrong answer marked "timeout" must time out without failing any test first. Any other wrong answer must fail a
    test on its own merits (a wrong value, a count, a memory check) before any timeout, so that it stays rejected
    when the owner raises the time limit."""
    from concurrent.futures import ThreadPoolExecutor
    assert len(ch["wrong"]) >= 2, f"{ch['id']} needs at least two wrong answers"

    def check(w):
        return w, _check(ch, w["code"], _TIMEOUT_ONLY_LIMIT_S if w["timeout"] else 10)

    with ThreadPoolExecutor(4) as pool:
        outcomes = list(pool.map(check, ch["wrong"]))
    problems = []
    for w, (rejected, timed_out, failed_test, detail) in outcomes:
        if not rejected:
            problems.append(f"accepted: {w['label']}")
        elif w["timeout"] and (failed_test or not timed_out):
            problems.append(f"marked timeout, but a test rejects it ({detail}); remove the mark: {w['label']}")
        elif not w["timeout"] and not failed_test:
            problems.append(f"only the time limit rejects it; add a counting test or mark it \"timeout\": "
                            f"{w['label']}")
    assert not problems, problems
