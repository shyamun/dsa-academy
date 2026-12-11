"""Join $$...$$ formulas that contain line breaks into a single line (the renderer needs one-line formulas)."""
import re
import sys
from pathlib import Path

for name in sys.argv[1:]:
    p = Path(name)
    s = p.read_text(encoding="utf-8")
    fixed = re.sub(r"\$\$(.+?)\$\$", lambda m: "$$" + re.sub(r"\s*\n\s*", " ", m.group(1)) + "$$", s, flags=re.S)
    if fixed != s:
        p.write_text(fixed, encoding="utf-8")
        print("joined formulas in", p.name)
