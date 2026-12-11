"""Auto-checked Python coding challenges.

Each challenge is either *function-based* (hidden tests call your function and
compare results) or *output-based* (your program's printed output is compared
with the expected output). ``tests/test_sandbox_and_exercises.py`` runs every
reference solution against its own tests in the sandbox.

Add challenges to ``CHALLENGES`` with :func:`ch`; ``topic`` must be a curriculum topic id.
"""
from __future__ import annotations

from core.sandbox import RESULT_MARKER


def ch(id, topic, title, difficulty, prompt, starter, solution, *, tests=None, expected_output=None, stdin="",
       hints=(), explanation="", setup=""):
    return {"id": id, "topic": topic, "title": title, "difficulty": difficulty, "prompt": prompt,
            "starter": starter.strip("\n") + "\n", "solution": solution.strip("\n") + "\n", "tests": tests or [],
            "expected_output": expected_output, "stdin": stdin, "hints": list(hints), "explanation": explanation,
            "setup": setup, "language": "python"}


CHALLENGES: list[dict] = []

CHALLENGE_BY_ID = {c["id"]: c for c in CHALLENGES}


def build_harness(ch: dict) -> str:
    """Python source appended after the learner's code to check function-based tests."""
    lines = ["import json as _academy_json, math as _academy_math", ch.get("setup", ""),
             "def _academy_cmp(got, exp, approx):",
             "    if approx:",
             "        if isinstance(exp, (list, tuple)):",
             "            return len(got) == len(exp) and all(_academy_math.isclose(a, b, rel_tol=1e-6, abs_tol=1e-9) "
             "for a, b in zip(got, exp))",
             "        return _academy_math.isclose(got, exp, rel_tol=1e-6, abs_tol=1e-9)",
             "    return got == exp",
             "_academy_tests = " + repr([(t[0], repr(t[1]), len(t) > 2 and t[2] == "approx") for t in ch["tests"]])]
    lines += [
        "for _expr, _exp_src, _approx in _academy_tests:",
        "    _exp = eval(_exp_src)",
        "    try:",
        "        _got = eval(_expr)",
        "        _ok = bool(_academy_cmp(_got, _exp, _approx))",
        "        _shown = repr(_got)[:300]",
        "    except Exception as _e:",
        "        _ok, _shown = False, f'{type(_e).__name__}: {_e}'[:300]",
        f"    print({RESULT_MARKER!r} + _academy_json.dumps({{'test': _expr, 'passed': _ok, 'got': _shown, "
        "'expected': _exp_src}))",
    ]
    return "\n".join(lines) + "\n"

