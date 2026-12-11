"""Animated progress indicators drawn with QPainter (no stylesheet re-polish needed)."""
from __future__ import annotations

from PySide6.QtCore import Property, QEasingCurve, QPropertyAnimation, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPainter, QPen
from PySide6.QtWidgets import QSizePolicy, QWidget


class ProgressRing(QWidget):
    """Circular progress with an animated value (0–100) and centred caption."""

    def __init__(self, size: int = 120, thickness: int = 10, parent=None):
        super().__init__(parent)
        self._value = 0.0
        self._target = 0.0
        self._thickness = thickness
        self._caption = ""
        self._track = QColor("#262B36")
        self._fill = QColor("#6D5DF6")
        self._text = QColor("#E7EAF0")
        self._muted = QColor("#9AA3B2")
        self.setFixedSize(size, size)
        self._anim = QPropertyAnimation(self, b"value", self)
        self._anim.setDuration(900)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.reduce_motion = False

    def set_colors(self, track: str, fill: str, text: str, muted: str) -> None:
        self._track, self._fill, self._text, self._muted = QColor(track), QColor(fill), QColor(text), QColor(muted)
        self.update()

    def set_caption(self, caption: str) -> None:
        self._caption = caption
        self.update()

    def set_target(self, value: float) -> None:
        self._target = max(0.0, min(100.0, float(value)))
        if self.reduce_motion:
            self.value = self._target
            return
        self._anim.stop()
        self._anim.setStartValue(self._value)
        self._anim.setEndValue(self._target)
        self._anim.start()

    def _get(self) -> float:
        return self._value

    def _set(self, v: float) -> None:
        self._value = v
        self.update()

    value = Property(float, _get, _set)

    def paintEvent(self, _e):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        m = self._thickness / 2 + 2
        rect = QRectF(m, m, self.width() - 2 * m, self.height() - 2 * m)
        pen = QPen(self._track, self._thickness)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        p.drawArc(rect, 0, 360 * 16)
        if self._value > 0.05:
            pen.setColor(self._fill)
            p.setPen(pen)
            p.drawArc(rect, 90 * 16, int(-self._value / 100 * 360 * 16))
        p.setPen(self._text)
        f = QFont(self.font())
        f.setPixelSize(max(12, self.width() // 5))
        f.setBold(True)
        p.setFont(f)
        text_rect = QRectF(rect)
        if self._caption:
            text_rect.adjust(0, -8, 0, -8)
        p.drawText(text_rect, Qt.AlignmentFlag.AlignCenter, f"{self._value:.0f}%")
        if self._caption:
            f2 = QFont(self.font())
            f2.setPixelSize(max(10, self.width() // 11))
            p.setFont(f2)
            p.setPen(self._muted)
            cap_rect = QRectF(rect)
            cap_rect.adjust(0, self.width() // 5, 0, self.width() // 5)
            p.drawText(cap_rect, Qt.AlignmentFlag.AlignCenter, self._caption)


class AnimatedBar(QWidget):
    """Thin horizontal progress bar with an animated fill."""

    def __init__(self, height: int = 6, parent=None):
        super().__init__(parent)
        self._value = 0.0
        self.setFixedHeight(height)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self._track = QColor("#262B36")
        self._fill = QColor("#6D5DF6")
        self._anim = QPropertyAnimation(self, b"value", self)
        self._anim.setDuration(700)
        self._anim.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.reduce_motion = False

    def set_colors(self, track: str, fill: str) -> None:
        self._track, self._fill = QColor(track), QColor(fill)
        self.update()

    def set_target(self, value: float) -> None:
        value = max(0.0, min(100.0, float(value)))
        if self.reduce_motion:
            self.value = value
            return
        self._anim.stop()
        self._anim.setStartValue(self._value)
        self._anim.setEndValue(value)
        self._anim.start()

    def _get(self) -> float:
        return self._value

    def _set(self, v: float) -> None:
        self._value = v
        self.update()

    value = Property(float, _get, _set)

    def paintEvent(self, _e):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = self.height() / 2
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(self._track)
        p.drawRoundedRect(QRectF(0, 0, self.width(), self.height()), r, r)
        w = self.width() * self._value / 100
        if w > 0.5:
            p.setBrush(self._fill)
            p.drawRoundedRect(QRectF(0, 0, max(w, self.height()), self.height()), r, r)


class Spinner(QWidget):
    """Indeterminate loading indicator (rotating arc)."""

    def __init__(self, size: int = 22, parent=None):
        super().__init__(parent)
        self.setFixedSize(QSize(size, size))
        self._angle = 0
        self._color = QColor("#6D5DF6")
        self._timer = QTimer(self)
        self._timer.setInterval(16)
        self._timer.timeout.connect(self._tick)
        self.hide()

    def set_color(self, color: str) -> None:
        self._color = QColor(color)

    def start(self) -> None:
        self.show()
        self._timer.start()

    def stop(self) -> None:
        self._timer.stop()
        self.hide()

    def _tick(self) -> None:
        self._angle = (self._angle + 8) % 360
        self.update()

    def paintEvent(self, _e):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        pen = QPen(self._color, 3)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        rect = QRectF(3, 3, self.width() - 6, self.height() - 6)
        p.drawArc(rect, -self._angle * 16, 270 * 16)
