"""Run the implementation block of lessons (by topic prefix or exact ids) in the sandbox; print output and timing.

usage: python run_impl.py prefix_or_id [more ...]
"""
import os
import re
import sys
import tempfile
import time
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
for tid in cur.lesson_topic_ids:
    if not any(tid == w or tid.startswith(w) for w in wanted):
        continue
    lesson = load_lesson(cur.lesson_path(tid), tid)
    m = re.search(r"```python\n(.*?)```", lesson.sections.get("implementation", ""), re.S)
    if not m:
        print("==", tid, "NO CODE")
        continue
    t0 = time.perf_counter()
    r = run_python(m.group(1), timeout_s=120, memory_mb=2048, mpl_cache=tmp / "mpl")   # same limit as the slow test
    dt = time.perf_counter() - t0
    print(f"== {tid}  ok={r.ok}  {dt:.1f}s")
    print((r.stdout or "").rstrip())
    if not r.ok:
        print("STDERR:", (r.stderr or "")[-1500:])
