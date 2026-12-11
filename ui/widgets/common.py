"""Small building blocks: labels, cards, pills, stat tiles, grids, icons, empty states."""
from __future__ import annotations

import logging
from functools import lru_cache
from typing import Callable, Iterable

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (QFrame, QGridLayout, QHBoxLayout, QLabel, QLayout, QPushButton, QScrollArea,
                               QSizePolicy, QToolButton, QVBoxLayout, QWidget)

log = logging.getLogger(__name__)


# ------------------------------------------------------------------- icons
@lru_cache(maxsize=512)
def icon(name: str, color: str = "#9AA3B2") -> QIcon:
    """QtAwesome icon with graceful fallback to an empty icon."""
    if not name:
        return QIcon()
    try:
        import qtawesome as qta
        return qta.icon(name, color=color)
    except Exception as exc:  # unknown name or QtAwesome missing
        log.debug("Icon %s unavailable: %s", name, exc)
        return QIcon()


# ------------------------------------------------------------------ labels
def label(text: str = "", role: str | None = None, *, wrap: bool = False, selectable: bool = False,
          align: Qt.AlignmentFlag | None = None) -> QLabel:
    lab = QLabel(text)
    if role:
        lab.setProperty("role", role)
    if wrap:
        lab.setWordWrap(True)
        # Preferred (not Minimum) vertical policy, otherwise wrapped labels reserve their narrowest height.
        lab.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)
    if selectable:
        lab.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
    if align is not None:
        lab.setAlignment(align)
    return lab


def pill(text: str, kind: str = "neutral") -> QLabel:
    lab = QLabel(text)
    lab.setProperty("pill", kind)
    lab.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
    return lab


LEVEL_PILL = {"beginner": "success", "intermediate": "info", "advanced": "warning", "industry": "accent"}


def level_pill(level: str) -> QLabel:
    return pill(level.capitalize(), LEVEL_PILL.get(level, "neutral"))


def button(text: str, *, variant: str | None = None, icon_name: str = "", icon_color: str = "#9AA3B2",
           tooltip: str = "", on_click: Callable | None = None, checkable: bool = False) -> QPushButton:
    b = QPushButton(text)
    if variant:
        b.setProperty("variant", variant)
    if icon_name:
        b.setIcon(icon(icon_name, icon_color))
    if tooltip:
        b.setToolTip(tooltip)
    if checkable:
        b.setCheckable(True)
    if on_click:
        b.clicked.connect(on_click)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    return b


def tool_button(icon_name: str, tooltip: str, *, color: str = "#9AA3B2", on_click: Callable | None = None,
                checkable: bool = False, size: int = 18) -> QToolButton:
    b = QToolButton()
    b.setIcon(icon(icon_name, color))
    b.setIconSize(QSize(size, size))
    b.setToolTip(tooltip)
    b.setCheckable(checkable)
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    if on_click:
        b.clicked.connect(on_click)
    return b


def divider() -> QFrame:
    f = QFrame()
    f.setProperty("divider", True)
    f.setFixedHeight(1)
    return f


def hbox(*widgets, spacing: int = 8, margins=(0, 0, 0, 0), stretch_last: bool = False) -> QHBoxLayout:
    lay = QHBoxLayout()
    lay.setSpacing(spacing)
    lay.setContentsMargins(*margins)
    for w in widgets:
        _add(lay, w)
    if stretch_last:
        lay.addStretch(1)
    return lay


def vbox(*widgets, spacing: int = 8, margins=(0, 0, 0, 0)) -> QVBoxLayout:
    lay = QVBoxLayout()
    lay.setSpacing(spacing)
    lay.setContentsMargins(*margins)
    for w in widgets:
        _add(lay, w)
    return lay


def _add(lay, w) -> None:
    if w is None:
        return
    if w == "stretch":
        lay.addStretch(1)
    elif isinstance(w, int):
        lay.addSpacing(w)
    elif isinstance(w, QLayout):
        lay.addLayout(w)
    else:
        lay.addWidget(w)


def clear_layout(lay: QLayout) -> None:
    while lay.count():
        item = lay.takeAt(0)
        w = item.widget()
        if w is not None:
            w.setParent(None)
            w.deleteLater()
        elif item.layout() is not None:
            clear_layout(item.layout())


# -------------------------------------------------------------------- cards
class Card(QFrame):
    clicked = Signal()

    def __init__(self, parent: QWidget | None = None, *, interactive: bool = False, flat: bool = False,
                 padding: int = 16, spacing: int = 8):
        super().__init__(parent)
        self.setProperty("card", "flat" if flat else True)
        if interactive:
            self.setProperty("interactive", True)
            self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._interactive = interactive
        self.body = QVBoxLayout(self)
        self.body.setContentsMargins(padding, padding, padding, padding)
        self.body.setSpacing(spacing)

    def add(self, *items) -> "Card":
        for it in items:
            _add(self.body, it)
        return self

    def mouseReleaseEvent(self, e):  # noqa: N802
        if self._interactive and e.button() == Qt.MouseButton.LeftButton and self.rect().contains(e.position().toPoint()):
            self.clicked.emit()
        super().mouseReleaseEvent(e)


class StatTile(Card):
    def __init__(self, title: str, value: str = "–", sub: str = "", icon_name: str = "", color: str = "#9AA3B2"):
        super().__init__(padding=14, spacing=2)
        top = QHBoxLayout()
        top.setSpacing(8)
        if icon_name:
            ic = QLabel()
            ic.setPixmap(icon(icon_name, color).pixmap(18, 18))
            top.addWidget(ic)
        self.title = label(title, "muted")
        top.addWidget(self.title)
        top.addStretch(1)
        self.body.addLayout(top)
        self.value = label(value, "stat")
        self.sub = label(sub, "faint", wrap=True)
        self.body.addWidget(self.value)
        self.body.addWidget(self.sub)

    def set(self, value: str, sub: str | None = None) -> None:
        self.value.setText(value)
        if sub is not None:
            self.sub.setText(sub)


class EmptyState(QWidget):
    def __init__(self, title: str, text: str = "", icon_name: str = "mdi6.information-outline",
                 action_text: str = "", on_action: Callable | None = None, color: str = "#9AA3B2"):
        super().__init__()
        lay = QVBoxLayout(self)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.setSpacing(8)
        ic = QLabel()
        ic.setPixmap(icon(icon_name, color).pixmap(40, 40))
        ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(ic)
        t = label(title, "h3", align=Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(t)
        if text:
            d = label(text, "muted", wrap=True, align=Qt.AlignmentFlag.AlignCenter)
            d.setMaximumWidth(520)
            lay.addWidget(d, 0, Qt.AlignmentFlag.AlignCenter)
        if action_text and on_action:
            lay.addSpacing(6)
            lay.addWidget(button(action_text, variant="primary", on_click=on_action), 0, Qt.AlignmentFlag.AlignCenter)


class ResponsiveGrid(QWidget):
    """Lays out child widgets in as many columns as fit ``min_col_width``."""

    def __init__(self, min_col_width: int = 280, spacing: int = 14, max_cols: int = 6):
        super().__init__()
        self._min = min_col_width
        self._max_cols = max_cols
        self._items: list[QWidget] = []
        self._grid = QGridLayout(self)
        self._grid.setContentsMargins(0, 0, 0, 0)
        self._grid.setSpacing(spacing)
        self._cols = 0

    def set_widgets(self, widgets: Iterable[QWidget]) -> None:
        for w in self._items:
            self._grid.removeWidget(w)
            w.setParent(None)
            w.deleteLater()
        self._items = list(widgets)
        self._cols = 0
        self._relayout(force=True)

    def add_widget(self, w: QWidget) -> None:
        self._items.append(w)
        self._relayout(force=True)

    def _columns_for(self, width: int) -> int:
        spacing = self._grid.spacing()
        return max(1, min(self._max_cols, (width + spacing) // (self._min + spacing)))

    def _relayout(self, force: bool = False) -> None:
        cols = self._columns_for(max(self.width(), self._min))
        if not force and cols == self._cols:
            return
        self._cols = cols
        for w in self._items:
            self._grid.removeWidget(w)
        for i, w in enumerate(self._items):
            self._grid.addWidget(w, i // cols, i % cols)
        for c in range(self._max_cols):
            self._grid.setColumnStretch(c, 1 if c < cols else 0)

    def resizeEvent(self, e):  # noqa: N802
        super().resizeEvent(e)
        self._relayout()


def scroll_area(content: QWidget, *, horizontal: bool = False) -> QScrollArea:
    sa = QScrollArea()
    sa.setWidgetResizable(True)
    sa.setFrameShape(QFrame.Shape.NoFrame)
    if not horizontal:
        sa.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    sa.setWidget(content)
    return sa


class Callout(QLabel):
    """A wrapped, bordered message (info / warning / danger / success / ai)."""

    def __init__(self, text: str, kind: str = "info"):
        super().__init__(text)
        self.setProperty("callout", kind)
        self.setWordWrap(True)
        self.setTextFormat(Qt.TextFormat.RichText)
        self.setOpenExternalLinks(True)
        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred)


def fmt_duration(seconds: int) -> str:
    seconds = int(seconds)
    if seconds < 60:
        return f"{seconds}s"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes} min"
    hours, minutes = divmod(minutes, 60)
    return f"{hours} h {minutes:02d} min"
