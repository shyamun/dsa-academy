"""Write STATUS.txt: only the two completion percentages (application, curriculum).

    .venv\\Scripts\\python.exe tools\\update_status.py

The curriculum percentage is computed from the lesson files. APP_PCT is the score in APP_FEATURES.md (the
feature list the owner agreed on 2026-12-12): update it whenever that score changes.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

APP_PCT: int | None = 88


def main() -> None:
    from curriculum.curriculum import Curriculum
    cur = Curriculum()
    canonical = [t for t in cur.ordered_topics if not t.alias_of]
    pct = 100 * len(set(cur.lesson_topic_ids)) / len(canonical) if canonical else 0.0
    app = f"{APP_PCT}% done" if APP_PCT is not None else "not estimated yet"
    text = f"App: {app}\nCurriculum: {pct:.1f}% done\n"
    (ROOT / "STATUS.txt").write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
