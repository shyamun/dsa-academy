"""DSA Academy – entry point.

Run with ``run.bat`` (creates the virtual environment on first use) or
``.venv\\Scripts\\python.exe main.py``.
"""
from __future__ import annotations

import sys


def main() -> int:
    if sys.version_info < (3, 11):
        print("DSA Academy needs Python 3.11 or newer (developed and tested on Python 3.15).")
        return 1
    from core.application import run
    return run(sys.argv)


if __name__ == "__main__":
    raise SystemExit(main())
