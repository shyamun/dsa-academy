"""Lightweight QPainter bar chart with hover tooltips (used on dashboard/analytics).

Follows the data-viz rules: single series → no legend (the title names it),
thin rounded bars anchored to a baseline, recessive axis, values on hover,
selective direct labels (only the maximum).
"""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QSizePolicy, QToolTip, QWidget


class BarChart(QWidget):
    def __init__(self, parent=None, height: int = 180):
        super().__init__(parent)
        self.setMinimumHeight(height)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        self.setMouseTracking(True)
        self._labels: list[str] = []
        self._values: list[float] = []
        self._fmt = lambda v: f"{v:g}"
        self._bar = QColor("#338ced")
        self._text = QColor("#9C9C9C")
        self._grid = QColor("#2A2F3A")
        self._ink = QColor("#EFEFEF")
        self._bars: list[QRectF] = []
        self._hover = -1
        self.empty_text = "No data yet"

    def set_colors(self, bar: str, text: str, grid: str, ink: str) -> None:
        self._bar, self._text, self._grid, self._ink = QColor(bar), QColor(text), QColor(grid), QColor(ink)
        self.update()

    def set_data(self, labels: list[str], values: list[float], fmt=None) -> None:
        self._labels, self._values = list(labels), [float(v) for v in values]
        if fmt:
            self._fmt = fmt
        self.update()

    def paintEvent(self, _e):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        f = QFont(self.font())
        f.setPixelSize(11)
        p.setFont(f)
        w, h = self.width(), self.height()
        left, right, top, bottom = 8, 8, 18, 24
        plot = QRectF(left, top, w - left - right, h - top - bottom)
        p.setPen(QPen(self._grid, 1))
        p.drawLine(QPointF(plot.left(), plot.bottom()), QPointF(plot.right(), plot.bottom()))
        self._bars = []
        if not self._values or max(self._values) <= 0:
            p.setPen(self._text)
            p.drawText(plot, Qt.AlignmentFlag.AlignCenter, self.empty_text)
            return
        vmax = max(self._values)
        n = len(self._values)
        slot = plot.width() / n
        bw = max(4.0, min(36.0, slot * 0.56))
        imax = self._values.index(vmax)
        for i, v in enumerate(self._values):
            x = plot.left() + i * slot + (slot - bw) / 2
            bh = 0 if v <= 0 else max(2.0, plot.height() * v / vmax)
            rect = QRectF(x, plot.bottom() - bh, bw, bh)
            self._bars.append(QRectF(plot.left() + i * slot, plot.top(), slot, plot.height()))
            if bh > 0:
                color = QColor(self._bar)
                if self._hover not in (-1, i):
                    color.setAlpha(150)
                path = QPainterPath()
                r = min(4.0, bw / 2, bh)
                path.moveTo(rect.left(), rect.bottom())
                path.lineTo(rect.left(), rect.top() + r)
                path.quadTo(rect.left(), rect.top(), rect.left() + r, rect.top())
                path.lineTo(rect.right() - r, rect.top())
                path.quadTo(rect.right(), rect.top(), rect.right(), rect.top() + r)
                path.lineTo(rect.right(), rect.bottom())
                path.closeSubpath()
                p.fillPath(path, color)
            p.setPen(self._text)
            if i < len(self._labels) and (n <= 16 or i % max(1, n // 8) == 0):
                p.drawText(QRectF(plot.left() + i * slot, plot.bottom() + 4, slot, 16),
                           Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, self._labels[i])
            if i == imax and bh > 0:
                p.setPen(self._ink)
                p.drawText(QRectF(x - 20, rect.top() - 16, bw + 40, 14),
                           Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignBottom, self._fmt(v))

    def mouseMoveEvent(self, e):  # noqa: N802
        pos = e.position()
        idx = next((i for i, r in enumerate(self._bars) if r.contains(pos)), -1)
        if idx != self._hover:
            self._hover = idx
            self.update()
        if idx >= 0:
            QToolTip.showText(e.globalPosition().toPoint(),
                              f"{self._labels[idx]}: {self._fmt(self._values[idx])}", self)
        else:
            QToolTip.hideText()

    def leaveEvent(self, _e):  # noqa: N802
        self._hover = -1
        self.update()
