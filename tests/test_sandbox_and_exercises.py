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


def test_starter_code_does_not_already_pass():
    """A challenge whose starter code passes teaches nothing."""
    first = next((c for c in CHALLENGES if c["expected_output"] is None), _SAMPLE)
    r, results = run_tests(first["starter"], build_harness(first), timeout_s=20)
    assert not (results and all(x["passed"] for x in results))
