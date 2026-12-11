"""Keep the mouse wheel scrolling the page instead of silently changing dropdowns, spin boxes and sliders.

Qt delivers a wheel event to whatever widget is under the pointer. On a long, scrollable page that means a combo box,
spin box or slider that slides under the pointer "steals" the scroll: the page stops moving and the control's value
changes without the learner noticing. :class:`WheelGuard` is one application-wide event filter that

* forwards wheel events that land on such value widgets to the nearest scrollable ancestor (the page keeps scrolling,
  the value stays untouched),
* swallows them when there is nothing to scroll – except for a spin box or slider the learner has deliberately
  focused (clicked or tabbed into), which may still use the wheel,
* stops the wheel from *giving* focus to these widgets (``Qt.WheelFocus`` → ``Qt.StrongFocus`` when they are
  polished), so hovering never arms them.

Values still change by clicking, typing, the arrow keys, the spin buttons, or dragging a slider. Scroll bars and
item views are not affected.
"""
from __future__ import annotations

from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtGui import QWheelEvent
from PySide6.QtWidgets import (QAbstractScrollArea, QAbstractSlider, QAbstractSpinBox, QApplication, QComboBox,
                               QScrollBar, QWidget)

_VALUE_WIDGETS = (QAbstractSpinBox, QComboBox, QAbstractSlider)
_installed: dict[int, "WheelGuard"] = {}        # id(app) -> guard (one guard per application object)


def is_value_widget(obj) -> bool:
    """True for widgets whose value the wheel would change (scroll bars excluded – they *are* the page scroll)."""
    return isinstance(obj, _VALUE_WIDGETS) and not isinstance(obj, QScrollBar)


def _value_owner(obj) -> QWidget | None:
    """The value widget a wheel event really targets: the widget itself, or the spin box / combo box that owns an
    inner child such as its line edit (popup windows are excluded)."""
    if is_value_widget(obj):
        return obj
    if isinstance(obj, QWidget) and not obj.isWindow():
        parent = obj.parentWidget()
        if parent is not None and is_value_widget(parent):
            return parent
    return None


def scrollable_ancestor(widget: QWidget, vertical: bool = True) -> QAbstractScrollArea | None:
    """Nearest ancestor scroll area that can actually scroll in the wheel's direction."""
    w = widget.parentWidget()
    while w is not None:
        if isinstance(w, QAbstractScrollArea):
            bar = w.verticalScrollBar() if vertical else w.horizontalScrollBar()
            if bar is not None and bar.maximum() > bar.minimum():
                return w
        w = w.parentWidget()
    return None


class WheelGuard(QObject):
    """Application-wide event filter; install it once with :func:`install_wheel_guard`."""

    def eventFilter(self, obj, event):  # noqa: N802 - Qt API name
        etype = event.type()
        if etype == QEvent.Type.Wheel:
            owner = _value_owner(obj)
            if owner is not None:
                return self._redirect(owner, event)
        elif etype == QEvent.Type.Polish:
            if is_value_widget(obj) and obj.focusPolicy() == Qt.FocusPolicy.WheelFocus:
                obj.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        return False

    @staticmethod
    def _redirect(widget: QWidget, event) -> bool:
        delta = event.angleDelta()
        vertical = abs(delta.y()) >= abs(delta.x())
        area = scrollable_ancestor(widget, vertical)
        if area is None:
            if widget.hasFocus() and not isinstance(widget, QComboBox):
                return False                    # nothing to scroll: a focused spin box / slider may use the wheel
            event.ignore()
            return True                         # never change a value by accident
        viewport = area.viewport()
        forwarded = QWheelEvent(viewport.mapFromGlobal(event.globalPosition()), event.globalPosition(),
                                event.pixelDelta(), delta, event.buttons(), event.modifiers(), event.phase(),
                                event.inverted(), event.source())
        QApplication.sendEvent(viewport, forwarded)
        event.accept()                          # handled: stop Qt from also propagating the original event
        return True


def install_wheel_guard(app: QApplication | None = None) -> WheelGuard | None:
    """Install the guard on the application (idempotent). Returns the active guard."""
    app = app or QApplication.instance()
    if app is None:
        return None
    guard = _installed.get(id(app))
    if guard is not None:
        return guard
    guard = WheelGuard(app)                     # parented to the app, so it lives as long as the app
    app.installEventFilter(guard)
    _installed[id(app)] = guard
    return guard
