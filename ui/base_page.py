"""Base class for every section page plus shared page scaffolding."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QPlainTextEdit, QVBoxLayout, QWidget

from .widgets.common import label


class BasePage(QWidget):
    """A navigable section. Subclasses build their UI in ``__init__``.

    Lifecycle hooks (all optional):

    * ``on_navigate(params)`` – called on every navigation to the page
    * ``on_shown()``          – after the page became visible (refresh stale data here)
    * ``on_theme_changed()``  – re-render custom-painted content (charts…)
    """

    crumbs_changed = Signal(list)

    def __init__(self, ctx, spec):
        super().__init__()
        self.ctx = ctx
        self.spec = spec
        self.setProperty("page", True)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._stale = True
        self._crumbs: list = []

    # -------------------------------------------------------------- hooks
    def on_navigate(self, params: dict) -> None:
        pass

    def on_shown(self) -> None:
        self.ctx.timer and self.ctx.timer.set_context(self.spec.id, *self.study_topic())
        if self._stale:
            self._stale = False
            self.refresh()

    def refresh(self) -> None:
        """Reload data from repositories (called lazily when the page is shown)."""

    def on_theme_changed(self) -> None:
        pass

    def mark_stale(self, *_args) -> None:
        self._stale = True
        if self.isVisible():
            self._stale = False
            self.refresh()

    def study_topic(self) -> tuple[str | None, str | None]:
        """(topic_id, domain_id) that active study time should be attributed to."""
        return None, None

    # ------------------------------------------------------------ crumbs
    def set_crumbs(self, crumbs: list) -> None:
        self._crumbs = list(crumbs)
        self.crumbs_changed.emit(self._crumbs)

    def current_crumbs(self) -> list:
        return list(self._crumbs)

    @property
    def theme(self):
        return self.ctx.theme.theme


def page_header(title: str, subtitle: str = "", actions: list[QWidget] | None = None,
                eyebrow: str = "") -> QWidget:
    w = QWidget()
    lay = QHBoxLayout(w)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(12)
    col = QVBoxLayout()
    col.setSpacing(2)
    if eyebrow:
        col.addWidget(label(eyebrow.upper(), "eyebrow"))
    col.addWidget(label(title, "h1"))
    if subtitle:
        col.addWidget(label(subtitle, "muted", wrap=True))
    lay.addLayout(col, 1)
    for a in actions or []:
        lay.addWidget(a, 0, Qt.AlignmentFlag.AlignBottom)
    return w


def page_layout(page: QWidget, margins=(28, 22, 28, 22), spacing: int = 16) -> QVBoxLayout:
    lay = QVBoxLayout(page)
    lay.setContentsMargins(*margins)
    lay.setSpacing(spacing)
    return lay


class ErrorPage(BasePage):
    """Shown if a page fails to build, so one broken page never takes down the app."""

    def __init__(self, ctx, spec, details: str):
        super().__init__(ctx, spec)
        lay = page_layout(self)
        lay.addWidget(page_header(spec.title, "This page failed to load. The error was logged; details below."))
        box = QPlainTextEdit(details)
        box.setReadOnly(True)
        box.setProperty("console", True)
        lay.addWidget(box, 1)
