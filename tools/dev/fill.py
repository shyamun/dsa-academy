"""Replace marker lines in a lesson with the contents of files (for example a prototyped script).

usage: python tools/dev/fill.py lesson.md CODE=script.py [MORE=file.md ...]
Each KEY must appear exactly once in the lesson, alone on its line.
"""
import sys
from pathlib import Path

lesson = Path(sys.argv[1])
s = lesson.read_text(encoding="utf-8")
for spec in sys.argv[2:]:
    key, path = spec.split("=", 1)
    assert s.count(f"\n{key}\n") == 1, key
    s = s.replace(f"\n{key}\n", "\n" + Path(path).read_text(encoding="utf-8").strip() + "\n")
lesson.write_text(s, encoding="utf-8")
print("filled", lesson.name)
