"""Detection of optional libraries.

The core application only needs PySide6, NumPy, Matplotlib, SQLAlchemy, Pygments,
Markdown and QtAwesome. Everything below is optional: features that need it
check :func:`available` first and explain how to install the package instead of
failing. Detection uses ``find_spec``, so a package is never imported just to
check that it is there.
"""
from __future__ import annotations

import importlib
import importlib.metadata as md
import importlib.util
import logging
from dataclasses import dataclass
from functools import lru_cache
from types import ModuleType

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class OptionalDep:
    key: str
    import_name: str
    dist: str
    purpose: str
    install: str
    note: str = ""


_DEPS = [
    OptionalDep("sortedcontainers", "sortedcontainers", "sortedcontainers",
                "SortedList / SortedDict: ordered containers often used in Python DSA solutions",
                "pip install sortedcontainers"),
    OptionalDep("networkx", "networkx", "networkx", "Reference graph algorithms for checking your own answers",
                "pip install networkx"),
]

OPTIONAL: dict[str, OptionalDep] = {d.key: d for d in _DEPS}


@lru_cache(maxsize=None)
def available(key: str) -> bool:
    dep = OPTIONAL.get(key)
    name = dep.import_name if dep else key
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


@lru_cache(maxsize=None)
def version(key: str) -> str | None:
    dep = OPTIONAL.get(key)
    dist = dep.dist if dep else key
    try:
        return md.version(dist)
    except md.PackageNotFoundError:
        return None


_import_failures: dict[str, str] = {}


def try_import(key: str) -> ModuleType | None:
    """Import an optional module, returning ``None`` (and remembering why) on failure."""
    if not available(key):
        return None
    dep = OPTIONAL.get(key)
    name = dep.import_name if dep else key
    try:
        return importlib.import_module(name)
    except Exception as exc:  # broken installs raise more than ImportError
        _import_failures[key] = f"{type(exc).__name__}: {exc}"
        log.warning("Optional dependency %s failed to import: %s", key, exc)
        return None


def import_failure(key: str) -> str | None:
    return _import_failures.get(key)


def install_hint(key: str) -> str:
    dep = OPTIONAL.get(key)
    if not dep:
        return f"pip install {key}"
    return dep.install + (f"\n{dep.note}" if dep.note else "")


def status_table() -> list[dict]:
    rows = []
    for dep in _DEPS:
        rows.append({
            "key": dep.key, "package": dep.dist, "purpose": dep.purpose,
            "available": available(dep.key), "version": version(dep.key) or "",
            "install": dep.install, "note": dep.note,
        })
    return rows
