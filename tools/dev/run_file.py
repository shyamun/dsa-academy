"""Run a Python file in the academy sandbox (same thread cap and limits as lessons); print output and timing."""
import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = str(Path(__file__).resolve().parents[2])
sys.path.insert(0, ROOT)
os.chdir(ROOT)
from core.sandbox import run_python  # noqa: E402

for f in sys.argv[1:]:
    code = Path(f).read_text(encoding="utf-8")
    t0 = time.perf_counter()
    r = run_python(code, timeout_s=300, memory_mb=3072, mpl_cache=Path(tempfile.mkdtemp()) / "mpl")
    print(f"== {f}  ok={r.ok}  {time.perf_counter() - t0:.1f}s")
    print((r.stdout or "").rstrip())
    if not r.ok:
        print("STDERR:", (r.stderr or "")[-2500:])
