"""Run each lesson's Python Implementation block and compare what it prints with the lesson's "Output" block.

usage: python tools/dev/check_outputs.py [prefix_or_id ...]     (no argument: every lesson)

Prints one line per lesson (MATCH, DIFFERS or NO OUTPUT BLOCK) and a unified diff for each lesson that differs.
Exit code 1 if any lesson differs. Run it on the machine you want to check, e.g. the Windows desktop.
"""
import difflib
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = str(Path(__file__).resolve().parents[2])
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from core.sandbox import run_python  # noqa: E402
from curriculum.curriculum import Curriculum  # noqa: E402
from curriculum.lesson_loader import load_lesson  # noqa: E402

cur = Curriculum()
wanted = sys.argv[1:]
tmp = Path(tempfile.mkdtemp())
bad = 0
for tid in cur.lesson_topic_ids:
    if wanted and not any(tid == w or tid.startswith(w) for w in wanted):
        continue
    impl = load_lesson(cur.lesson_path(tid), tid).sections.get("implementation", "")
    code = re.search(r"```python\n(.*?)```", impl, re.S)
    shown = re.search(r"Output of this program:\s*```text\n(.*?)```", impl, re.S)
    if not code:
        continue
    if not shown:
        print(f"NO OUTPUT BLOCK  {tid}")
        continue
    r = run_python(code.group(1), timeout_s=120, memory_mb=2048, mpl_cache=tmp / "mpl")
    got = (r.stdout or "").rstrip("\n").splitlines()
    want = shown.group(1).rstrip("\n").splitlines()
    if got == want:
        print(f"MATCH            {tid}")
    else:
        bad += 1
        print(f"DIFFERS          {tid}")
        print("\n".join(difflib.unified_diff(want, got, "lesson Output block", "this machine", lineterm="")))
        if r.stderr:
            print("stderr:", r.stderr[-800:])
sys.exit(1 if bad else 0)
