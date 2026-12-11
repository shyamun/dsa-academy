"""Smooth mouse-wheel scrolling for scroll areas.

Qt jumps a QScrollArea by a fixed number of pixels per wheel notch. This app-wide event filter turns each notch into a
short eased animation of the vertical scroll bar instead, and accumulates notches that arrive while an animation is
running, so fast wheel spins glide rather than stutter.

It only acts when all of the following hold, so nothing else changes behaviour:
* the receiver is the viewport of a QScrollArea inside a window with the dynamic property ``smoothScroll`` set;
* the event comes from a notched mouse wheel (touchpads send pixel deltas and are already smooth) without modifiers;
* the ``enabled`` callback (the "Reduce motion" setting) allows animation;
* the area can still scroll in that direction – otherwise the event propagates to an outer scroll area.
"""
from __future__ import annotations

from typing import Callable

from PySide6.QtCore import QAbstractAnimation, QEasingCurve, QEvent, QObject, QPropertyAnimation, Qt
from PySide6.QtWidgets import QApplication, QScrollArea, QScrollBar

DURATION_MS = 200
_installed: dict[int, "SmoothScroller"] = {}


class SmoothScroller(QObject):
    def __init__(self, parent: QObject, enabled: Callable[[], bool]):
        super().__init__(parent)
        self._enabled = enabled
        self._anims: dict[int, QPropertyAnimation] = {}

    def eventFilter(self, obj, event):  # noqa: N802 - Qt API
        if event.type() != QEvent.Type.Wheel:
            return False
        area = obj.parentWidget() if hasattr(obj, "parentWidget") else None
        if not isinstance(area, QScrollArea) or obj is not area.viewport():
            return False
        window = area.window()
        if window is None or not window.property("smoothScroll") or not self._enabled():
            return False
        if not event.pixelDelta().isNull() or event.modifiers() != Qt.KeyboardModifier.NoModifier:
            return False
        dy = event.angleDelta().y()
        if dy == 0:
            return False
        return self._scroll(area.verticalScrollBar(), dy)

    def _scroll(self, bar: QScrollBar, dy: int) -> bool:
        anim = self._anims.get(id(bar))
        running = anim is not None and anim.state() == QAbstractAnimation.State.Running
        start = int(anim.endValue()) if running else bar.value()
        step = round(-dy / 120 * QApplication.wheelScrollLines() * max(bar.singleStep(), 1))
        target = max(bar.minimum(), min(bar.maximum(), start + step))
        if target == start:
            return running            # at the edge: let an outer scroll area handle the wheel
        if anim is None:
            anim = QPropertyAnimation(bar, b"value", self)
            anim.setEasingCurve(QEasingCurve.Type.OutCubic)
            self._anims[id(bar)] = anim
            bar.destroyed.connect(lambda *_a, key=id(bar): self._anims.pop(key, None))
        anim.stop()
        anim.setDuration(DURATION_MS)
        anim.setStartValue(bar.value())
        anim.setEndValue(target)
        anim.start()
        return True


def install_smooth_scroll(enabled: Callable[[], bool], app: QApplication | None = None) -> SmoothScroller:
    """Install the filter once per application; later calls return the existing one."""
    app = app or QApplication.instance()
    if id(app) in _installed:
        return _installed[id(app)]
    scroller = SmoothScroller(app, enabled)
    app.installEventFilter(scroller)
    _installed[id(app)] = scroller
    return scroller
