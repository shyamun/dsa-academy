"""Transient notifications shown at the bottom-right of the main window."""
from __future__ import annotations

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, Qt, QTimer
from PySide6.QtWidgets import QGraphicsOpacityEffect, QHBoxLayout, QLabel, QWidget

KIND_ICONS = {"info": "mdi6.information-outline", "success": "mdi6.check-circle-outline",
              "warning": "mdi6.alert-outline", "error": "mdi6.alert-circle-outline"}


class Toast(QWidget):
    def __init__(self, host: QWidget, message: str, kind: str, theme, reduce_motion: bool = False):
        super().__init__(host)
        from .common import icon
        color = {"info": theme.info, "success": theme.success, "warning": theme.warning,
                 "error": theme.danger}.get(kind, theme.info)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setObjectName("Toast")
        self.setStyleSheet(
            f"QWidget#Toast {{ background: {theme.surface2}; border: 1px solid {color}; border-radius: 10px; }}"
            f"QLabel {{ color: {theme.text}; background: transparent; }}")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(12, 10, 14, 10)
        lay.setSpacing(10)
        ic = QLabel()
        ic.setPixmap(icon(KIND_ICONS.get(kind, KIND_ICONS["info"]), color).pixmap(18, 18))
        lay.addWidget(ic)
        text = QLabel(message)
        text.setWordWrap(True)
        text.setMaximumWidth(380)
        lay.addWidget(text)
        self.adjustSize()
        self._effect = QGraphicsOpacityEffect(self)
        self.setGraphicsEffect(self._effect)
        self._fade = QPropertyAnimation(self._effect, b"opacity", self)
        self._fade.setDuration(0 if reduce_motion else 220)
        self._fade.setEasingCurve(QEasingCurve.Type.OutCubic)
        self._reduce = reduce_motion

    def popup(self, offset_index: int, duration_ms: int = 3200) -> None:
        host = self.parentWidget()
        self.adjustSize()
        x = host.width() - self.width() - 24
        y = host.height() - self.height() - 24 - offset_index * (self.height() + 10)
        self.move(max(8, x), max(8, y))
        self.show()
        self.raise_()
        self._fade.setStartValue(0.0)
        self._fade.setEndValue(1.0)
        self._fade.start()
        QTimer.singleShot(duration_ms, self._dismiss)

    def _dismiss(self) -> None:
        self._fade.stop()
        self._fade.setStartValue(1.0)
        self._fade.setEndValue(0.0)
        self._fade.finished.connect(self.deleteLater)
        self._fade.start()


class ToastManager:
    def __init__(self, host: QWidget, theme_manager, reduce_motion_getter):
        self.host = host
        self.theme_manager = theme_manager
        self.reduce_motion = reduce_motion_getter
        self._live: list[Toast] = []

    def show(self, message: str, kind: str = "info") -> None:
        self._live = [t for t in self._live if _alive(t)]
        toast = Toast(self.host, message, kind, self.theme_manager.theme, self.reduce_motion())
        toast.destroyed.connect(lambda *_: None)
        self._live.append(toast)
        toast.popup(len(self._live) - 1)


def _alive(w: QWidget) -> bool:
    try:
        return w.isVisible()
    except RuntimeError:
        return False
