"""Measures *active* study time and records it as learning activity.

Time only counts while the window is active and the learner has used the mouse
or keyboard within the idle threshold. Time is attributed to the current section
(and lesson topic, when one is open) and flushed to the database every minute
and whenever the context changes – so dashboards show real, not estimated, time.
"""
from __future__ import annotations

import logging
import time

from PySide6.QtCore import QEvent, QObject, Qt, QTimer, Signal
from PySide6.QtGui import QGuiApplication

log = logging.getLogger(__name__)

IDLE_AFTER_S = 300
FLUSH_EVERY_S = 60
_INPUT_EVENTS = {QEvent.Type.MouseButtonPress, QEvent.Type.KeyPress, QEvent.Type.Wheel,
                 QEvent.Type.MouseMove, QEvent.Type.TouchBegin}


class StudyTimer(QObject):
    tick = Signal(int)   # active seconds in this session

    def __init__(self, ctx):
        super().__init__()
        self.ctx = ctx
        self.session_seconds = 0
        self._pending = 0
        self._section = "dashboard"
        self._topic: str | None = None
        self._domain: str | None = None
        self._last_input = time.monotonic()
        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._on_tick)

    def start(self) -> None:
        app = QGuiApplication.instance()
        if app is not None:
            app.installEventFilter(self)
        self._timer.start()

    def eventFilter(self, obj, event):  # noqa: N802
        if event.type() in _INPUT_EVENTS:
            self._last_input = time.monotonic()
        return False

    def set_context(self, section: str, topic_id: str | None = None, domain_id: str | None = None) -> None:
        if (section, topic_id) != (self._section, self._topic):
            self.flush()
            self._section, self._topic, self._domain = section, topic_id, domain_id
            self._last_input = time.monotonic()

    def _active(self) -> bool:
        app = QGuiApplication.instance()
        if app is None or QGuiApplication.applicationState() != Qt.ApplicationState.ApplicationActive:
            return False
        return time.monotonic() - self._last_input < IDLE_AFTER_S

    def _on_tick(self) -> None:
        if not self._active():
            return
        self.session_seconds += 1
        self._pending += 1
        self.tick.emit(self.session_seconds)
        if self._pending >= FLUSH_EVERY_S:
            self.flush()

    def flush(self) -> None:
        seconds, self._pending = self._pending, 0
        if seconds <= 0:
            return
        try:
            self.ctx.repos.activity.log("study_time", ref_id=self._topic or self._section, section=self._section,
                                        domain_id=self._domain or "", duration_s=seconds)
            if self._topic:
                self.ctx.repos.progress.add_time(self._topic, seconds)
        except Exception:
            log.exception("Could not record study time")
