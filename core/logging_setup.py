"""Logging configuration: rotating file log + console, and an exception hook."""
from __future__ import annotations

import logging
import sys
import traceback
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Callable

_FORMAT = "%(asctime)s %(levelname)-7s %(name)s: %(message)s"
_error_listeners: list[Callable[[str], None]] = []


def configure_logging(logs_dir: Path, level: int = logging.INFO) -> None:
    logs_dir.mkdir(parents=True, exist_ok=True)
    root = logging.getLogger()
    if getattr(root, "_academy_configured", False):
        return
    root.setLevel(level)
    file_handler = RotatingFileHandler(logs_dir / "academy.log", maxBytes=2_000_000,
                                       backupCount=3, encoding="utf-8")
    file_handler.setFormatter(logging.Formatter(_FORMAT))
    root.addHandler(file_handler)
    console = logging.StreamHandler(sys.stderr)
    console.setFormatter(logging.Formatter(_FORMAT))
    console.setLevel(logging.WARNING)
    root.addHandler(console)
    for noisy in ("matplotlib", "PIL", "urllib3", "numba", "h5py"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    root._academy_configured = True  # type: ignore[attr-defined]


def add_error_listener(callback: Callable[[str], None]) -> None:
    """Register a callable that receives a short message for uncaught errors."""
    _error_listeners.append(callback)


def install_exception_hook() -> None:
    """Log uncaught exceptions (including ones raised inside Qt slots)."""

    def hook(exc_type, exc, tb):
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc, tb)
            return
        text = "".join(traceback.format_exception(exc_type, exc, tb))
        logging.getLogger("academy.uncaught").error("Uncaught exception:\n%s", text)
        for listener in list(_error_listeners):
            try:
                listener(f"{exc_type.__name__}: {exc}")
            except Exception:  # pragma: no cover - never fail inside the hook
                pass

    sys.excepthook = hook
