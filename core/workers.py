"""Background execution helpers so the GUI never blocks.

Usage::

    runner.run(train_model, data, on_result=self._show, on_error=self._fail,
               on_progress=self._tick, control=True)

When ``control=True`` the callable receives a ``control`` keyword argument
(:class:`TaskControl`) offering ``progress(payload)`` and ``cancelled``.
"""
from __future__ import annotations

import logging
import threading
import traceback
from typing import Any, Callable

from PySide6.QtCore import QObject, QRunnable, QThreadPool, Signal

log = logging.getLogger(__name__)


class TaskCancelled(Exception):
    """Raised by long tasks that notice a cancellation request."""


class WorkerSignals(QObject):
    result = Signal(object)
    error = Signal(str, str)      # short message, full traceback
    progress = Signal(object)
    finished = Signal()


class TaskControl:
    def __init__(self, signals: WorkerSignals, flag: threading.Event):
        self._signals = signals
        self._flag = flag

    @property
    def cancelled(self) -> bool:
        return self._flag.is_set()

    def check(self) -> None:
        if self._flag.is_set():
            raise TaskCancelled()

    def progress(self, payload: Any) -> None:
        self._signals.progress.emit(payload)


class Worker(QRunnable):
    def __init__(self, fn: Callable, *args, control: bool = False, **kwargs):
        super().__init__()
        self.fn, self.args, self.kwargs = fn, args, kwargs
        self.signals = WorkerSignals()
        self._flag = threading.Event()
        self._control = control
        self.setAutoDelete(False)

    def cancel(self) -> None:
        self._flag.set()

    @property
    def cancelled(self) -> bool:
        return self._flag.is_set()

    def run(self) -> None:  # executed on a pool thread
        try:
            if self._control:
                self.kwargs["control"] = TaskControl(self.signals, self._flag)
            out = self.fn(*self.args, **self.kwargs)
        except TaskCancelled:
            self.signals.error.emit("Cancelled", "")
        except Exception as exc:  # report everything to the GUI thread
            tb = traceback.format_exc()
            log.warning("Background task failed: %s", tb)
            self.signals.error.emit(f"{type(exc).__name__}: {exc}", tb)
        else:
            self.signals.result.emit(out)
        finally:
            self.signals.finished.emit()


class TaskRunner(QObject):
    """Owns running workers (keeps Python references alive until they finish)."""

    def __init__(self, parent: QObject | None = None, max_threads: int | None = None):
        super().__init__(parent)
        self.pool = QThreadPool()
        if max_threads:
            self.pool.setMaxThreadCount(max_threads)
        self._active: set[Worker] = set()

    def run(self, fn: Callable, *args, on_result: Callable | None = None,
            on_error: Callable | None = None, on_progress: Callable | None = None,
            on_finished: Callable | None = None, control: bool = False, **kwargs) -> Worker:
        worker = Worker(fn, *args, control=control, **kwargs)
        if on_result:
            worker.signals.result.connect(on_result)
        if on_error:
            worker.signals.error.connect(on_error)
        if on_progress:
            worker.signals.progress.connect(on_progress)
        if on_finished:
            worker.signals.finished.connect(on_finished)
        worker.signals.finished.connect(lambda w=worker: self._active.discard(w))
        self._active.add(worker)
        self.pool.start(worker)
        return worker

    def cancel_all(self) -> None:
        for w in list(self._active):
            w.cancel()

    def wait(self, msecs: int = 3000) -> bool:
        return self.pool.waitForDone(msecs)
