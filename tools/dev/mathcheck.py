"""Validate every $$...$$ and \\( ... \\) formula of lessons with the app's maths renderer, and flag pandoc-style
$...$ inline maths, which the renderer does not support.  usage: python tools/dev/mathcheck.py prefix

Validation only needs Matplotlib's mathtext. Without PySide6 (for example on a build server) a stub stands in for
PySide6.QtGui, whose classes the renderer imports but MathRenderer.validate never uses."""
import re
import sys
import types

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
try:
    from PySide6.QtWidgets import QApplication
    app = QApplication([])
except ImportError:
    qtgui = types.ModuleType("PySide6.QtGui")
    for name in ("QColor", "QImage", "QPainter"):
        setattr(qtgui, name, type(name, (), {}))
    sys.modules.setdefault("PySide6", types.ModuleType("PySide6"))
    sys.modules["PySide6.QtGui"] = qtgui
    print("PySide6 not installed: validating with Matplotlib only")
from curriculum.curriculum import Curriculum
from curriculum.lesson_loader import load_lesson
from ui.widgets.math_render import MathRenderer

CODE = re.compile(r"^```.*?^```|`[^`\n]+`", re.S | re.M)
SINGLE_DOLLAR = re.compile(r"(?<![$\\])\$(?![$\s])(.+?)(?<![\s\\])\$(?![$\d])")

mr = MathRenderer(None)
cur = Curriculum()
prefix = sys.argv[1] if len(sys.argv) > 1 else ""
n = problems = 0
for tid in cur.lesson_topic_ids:
    if not tid.startswith(prefix):
        continue
    les = load_lesson(cur.lesson_path(tid), tid)
    text = CODE.sub("", "\n".join(les.sections.values()))
    for tex in re.findall(r"\$\$(.+?)\$\$", text, re.S) + re.findall(r"\\\((.+?)\\\)", text, re.S):
        n += 1
        e = mr.validate(tex.strip())
        if e:
            problems += 1
            print(tid, repr(tex.strip()[:100]), "->", e[:200].replace("\n", " | "))
    for tex in SINGLE_DOLLAR.findall(re.sub(r"\$\$.+?\$\$", "", text, flags=re.S)):
        problems += 1
        print(tid, repr(tex[:60]), r"-> write inline maths as \( ... \), not $ ... $")
print("checked", n)
sys.exit(1 if problems else 0)
