"""Offscreen smoke test: open lessons in the real LessonReader and report render errors.

usage: python smoke_lessons.py topic_prefix   (env ACADEMY_DATA_DIR must point at a scratch dir)
"""
import os
import sys
from pathlib import Path
import time
import traceback

ROOT = str(Path(__file__).resolve().parents[2])
sys.path.insert(0, ROOT)
os.chdir(ROOT)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication  # noqa: E402

app = QApplication.instance() or QApplication(sys.argv)
from config.settings import default_paths  # noqa: E402
from core import logging_setup  # noqa: E402
from core.context import build_context  # noqa: E402
from curriculum.lesson_loader import load_lesson  # noqa: E402
from ui.lessons.reader import LessonReader  # noqa: E402

errors = []
logging_setup.add_error_listener(lambda msg: errors.append(msg))
sys.excepthook = lambda et, ev, tb: errors.append("".join(traceback.format_exception(et, ev, tb)))

ctx = build_context(default_paths())
ctx.theme.install(app)
prefix = sys.argv[1] if len(sys.argv) > 1 else ""
tids = [t for t in ctx.curriculum.lesson_topic_ids if t.startswith(prefix)]
times = []
for tid in tids:
    before = len(errors)
    t0 = time.perf_counter()
    r = LessonReader(ctx, tid, load_lesson(ctx.curriculum.lesson_path(tid), tid))
    r.resize(1300, 900)
    r.show()
    for _ in range(40):
        app.processEvents()
        if not r._pending:
            break
    app.processEvents()
    times.append(time.perf_counter() - t0)
    failed = [b for b in r.blocks.values() if "failed to render" in " ".join(
        w.text() for w in b.findChildren(type(r.header).__mro__[0]) if hasattr(w, "text") and callable(w.text)
        and isinstance(w.text(), str))]
    if len(errors) > before or r._pending:
        print("PROBLEM", tid, "pending", len(r._pending), errors[before:][:2])
    r.close()
    r.deleteLater()
    app.processEvents()
print(f"opened {len(tids)} lessons, errors {len(errors)}, max {max(times):.2f}s, mean {sum(times) / len(times):.2f}s")
