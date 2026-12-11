"""Rejoin inline maths \\( ... \\) that was wrapped across lines (the renderer needs it on one line).

usage: python tools/dev/join_inline.py <lesson.md> [...]
Code blocks are left untouched. Prints how many formulas were joined per file.
"""
import re
import sys
from pathlib import Path

CODE = re.compile(r"^```.*?^```", re.S | re.M)
INLINE = re.compile(r"\\\((.+?)\\\)", re.S)


def join(text: str) -> tuple[str, int]:
    out, pos, n = [], 0, 0

    def fix(m):
        nonlocal n
        body = m.group(1)
        if "\n" not in body:
            return m.group(0)
        n += 1
        return r"\(" + re.sub(r"\s*\n\s*", " ", body) + r"\)"

    for m in CODE.finditer(text):
        out.append(INLINE.sub(fix, text[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(INLINE.sub(fix, text[pos:]))
    return "".join(out), n


for name in sys.argv[1:]:
    path = Path(name)
    new, n = join(path.read_text(encoding="utf-8"))
    if n:
        path.write_text(new, encoding="utf-8")
    print(f"{path.name}: joined {n}")
