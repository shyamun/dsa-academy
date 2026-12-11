"""Section registry, lazy page creation, history and page transitions."""
from __future__ import annotations

import importlib
import logging
import time
import traceback
from dataclasses import dataclass

from PySide6.QtCore import QEasingCurve, QObject, QParallelAnimationGroup, QPoint, QPropertyAnimation, Qt, Signal
from PySide6.QtWidgets import QGraphicsOpacityEffect, QLabel, QStackedWidget, QWidget

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class SectionSpec:
    id: str
    title: str
    icon: str
    group: str
    factory: str          # "package.module:ClassName" – imported on first visit (lazy loading)
    shortcut: str = ""
    description: str = ""


SECTIONS: tuple[SectionSpec, ...] = (
    SectionSpec("dashboard", "Dashboard", "mdi6.view-dashboard-outline", "Learn",
                "ui.dashboard.page:DashboardPage", "Ctrl+1", "Your progress, streaks and what to study next"),
    SectionSpec("learn", "Learn", "mdi6.book-open-page-variant-outline", "Learn",
                "ui.lessons.page:LearnPage", "Ctrl+2", "Domains, modules and lessons"),
    SectionSpec("visualizations", "Interactive Visualizations", "mdi6.animation-play-outline", "Learn",
                "ui.visualizations.page:VisualizationsPage", "Ctrl+3", "Step-through animations of algorithms"),
    SectionSpec("python", "Python Playground", "mdi6.language-python", "Code",
                "ui.playground.python_page:PythonPlaygroundPage", "Ctrl+4", "Editor, sandboxed runner, challenges"),
    SectionSpec("quizzes", "Quizzes & Assessments", "mdi6.clipboard-check-outline", "Practice",
                "ui.quizzes.page:QuizzesPage", "", "Topic quizzes with instant feedback"),
    SectionSpec("notes", "Notes", "mdi6.note-edit-outline", "Practice",
                "ui.notes.page:NotesPage", "", "Notes, snippets, bookmarks, difficult topics"),
    SectionSpec("revision", "Revision", "mdi6.cards-outline", "Practice",
                "ui.revision.page:RevisionPage", "", "Spaced-repetition review (SM-2)"),
    SectionSpec("interview", "Interview Preparation", "mdi6.account-tie-voice-outline", "Practice",
                "ui.interview.page:InterviewPage", "", "Question banks and mock interviews"),
    SectionSpec("analytics", "Progress Analytics", "mdi6.chart-line", "More",
                "ui.analytics.page:AnalyticsPage", "", "Activity, mastery and quiz performance"),
    SectionSpec("settings", "Settings", "mdi6.cog-outline", "More",
                "ui.settings.page:SettingsPage", "", "Theme, sandbox, AI tutor, data"),
)
SECTION_BY_ID = {s.id: s for s in SECTIONS}


class NavigationController(QObject):
    section_changed = Signal(str)
    crumbs_changed = Signal(list)          # [(label, callable | None)]
    history_changed = Signal(bool, bool)   # can_back, can_forward

    def __init__(self, ctx, stack: QStackedWidget):
        super().__init__()
        self.ctx = ctx
        self.stack = stack
        self.pages: dict[str, QWidget] = {}
        self.current: str | None = None
        self._history: list[tuple[str, dict]] = []
        self._index = -1
        self._anim: QParallelAnimationGroup | None = None
        self._overlay: QLabel | None = None
        ctx.theme.theme_changed.connect(self._on_theme_changed)

    # ---------------------------------------------------------------- pages
    def page(self, section_id: str) -> QWidget:
        if section_id not in self.pages:
            spec = SECTION_BY_ID[section_id]
            t0 = time.perf_counter()
            try:
                mod_name, cls_name = spec.factory.split(":")
                cls = getattr(importlib.import_module(mod_name), cls_name)
                page = cls(self.ctx, spec)
            except Exception:
                log.exception("Failed to build page %s", section_id)
                from ui.base_page import ErrorPage
                page = ErrorPage(self.ctx, spec, traceback.format_exc())
            if hasattr(page, "crumbs_changed"):
                page.crumbs_changed.connect(lambda crumbs, sid=section_id: self._page_crumbs(sid, crumbs))
            self.pages[section_id] = page
            self.stack.addWidget(page)
            log.info("Built page %s in %.0f ms", section_id, (time.perf_counter() - t0) * 1000)
        return self.pages[section_id]

    def navigate(self, section_id: str, params: dict | None = None, *, record: bool = True) -> None:
        if section_id not in SECTION_BY_ID:
            log.warning("Unknown section %s", section_id)
            return
        params = params or {}
        page = self.page(section_id)
        restyled = self.ctx.theme.style_widget(page)
        changed = section_id != self.current
        previous = self.current_page()
        self.current = section_id
        if changed:
            self._transition(previous, page)
        if restyled and hasattr(page, "on_theme_changed"):
            page.on_theme_changed()
        if hasattr(page, "on_navigate"):
            page.on_navigate(params)
        if hasattr(page, "on_shown"):
            page.on_shown()
        if record:
            self._history = self._history[: self._index + 1]
            if not self._history or self._history[-1] != (section_id, params):
                self._history.append((section_id, params))
                if len(self._history) > 100:
                    self._history.pop(0)
            self._index = len(self._history) - 1
        self.history_changed.emit(self._index > 0, self._index < len(self._history) - 1)
        if changed:
            self.section_changed.emit(section_id)
            self.ctx.settings.last_section = section_id
        if hasattr(page, "current_crumbs"):
            self._page_crumbs(section_id, page.current_crumbs())
        else:
            self._page_crumbs(section_id, [])

    def back(self) -> None:
        if self._index > 0:
            self._index -= 1
            sid, params = self._history[self._index]
            self.navigate(sid, params, record=False)

    def forward(self) -> None:
        if self._index < len(self._history) - 1:
            self._index += 1
            sid, params = self._history[self._index]
            self.navigate(sid, params, record=False)

    def current_page(self) -> QWidget | None:
        return self.pages.get(self.current) if self.current else None

    # -------------------------------------------------------------- helpers
    def _page_crumbs(self, section_id: str, crumbs: list) -> None:
        if section_id != self.current:
            return
        spec = SECTION_BY_ID[section_id]
        root = (spec.title, (lambda s=section_id: self.navigate(s, {"reset": True})) if crumbs else None)
        self.crumbs_changed.emit([root] + list(crumbs))

    def _transition(self, old: QWidget | None, new: QWidget) -> None:
        """Cross-fade: a snapshot of the outgoing page fades and drifts away above the new page.

        Animating a pixmap is cheap and smooth; animating an opacity effect on a live page would re-render the whole
        page (lesson text, charts, editors) every frame."""
        self._finish_transition()
        if self.ctx.settings.reduce_motion or old is None or old is new or not self.stack.isVisible():
            self.stack.setCurrentWidget(new)
            return
        snapshot = old.grab()
        self.stack.setCurrentWidget(new)
        overlay = QLabel(self.stack)
        overlay.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        overlay.setPixmap(snapshot)
        overlay.setGeometry(0, 0, self.stack.width(), self.stack.height())
        effect = QGraphicsOpacityEffect(overlay)
        overlay.setGraphicsEffect(effect)
        overlay.show()
        overlay.raise_()
        group = QParallelAnimationGroup(self)
        fade = QPropertyAnimation(effect, b"opacity")
        fade.setDuration(230)
        fade.setStartValue(1.0)
        fade.setEndValue(0.0)
        fade.setEasingCurve(QEasingCurve.Type.OutCubic)
        drift = QPropertyAnimation(overlay, b"pos")
        drift.setDuration(230)
        drift.setStartValue(QPoint(0, 0))
        drift.setEndValue(QPoint(-24, 0))
        drift.setEasingCurve(QEasingCurve.Type.InOutCubic)
        group.addAnimation(fade)
        group.addAnimation(drift)
        group.finished.connect(self._finish_transition)
        self._anim, self._overlay = group, overlay
        group.start()

    def _finish_transition(self) -> None:
        anim, overlay = self._anim, self._overlay
        self._anim = self._overlay = None
        if anim is not None:
            anim.stop()
        if overlay is not None:
            overlay.hide()
            overlay.deleteLater()

    def _on_theme_changed(self, _theme) -> None:
        page = self.current_page()
        if page is not None and self.ctx.theme.style_widget(page) and hasattr(page, "on_theme_changed"):
            page.on_theme_changed()
