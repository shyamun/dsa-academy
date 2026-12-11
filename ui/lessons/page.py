"""Learn: domain catalogue → domain curriculum tree → lesson / topic page."""
from __future__ import annotations

import logging

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QFrame, QHBoxLayout, QLineEdit, QScrollArea, QStackedWidget,
                               QVBoxLayout, QWidget)

from curriculum.lesson_loader import load_lesson
from ui.base_page import BasePage, page_header, page_layout
from ui.widgets.common import Card, ResponsiveGrid, button, icon, label, pill
from ui.widgets.curriculum_tree import FILTERS, CurriculumTree
from ui.widgets.progress import AnimatedBar

log = logging.getLogger(__name__)


class DomainCard(Card):
    def __init__(self, ctx, d, stats: dict, lessons: int):
        super().__init__(interactive=True, padding=16, spacing=6)
        t = ctx.theme.theme
        top = QHBoxLayout()
        ic = label()
        ic.setPixmap(icon(d.icon, d.color).pixmap(26, 26))
        top.addWidget(ic)
        top.addWidget(label(d.title, "h3"), 1)
        self.body.addLayout(top)
        self.body.addWidget(label(d.summary, "muted", wrap=True))
        n_topics = stats.get("total", 0)
        self.body.addWidget(label(f"{len(d.modules)} modules · {n_topics} topics · {lessons} full lessons", "faint"))
        bar = AnimatedBar(5)
        bar.reduce_motion = ctx.settings.reduce_motion
        bar.set_colors(t.surface3, d.color)
        bar.set_target(stats.get("percent", 0))
        row = QHBoxLayout()
        row.addWidget(bar, 1)
        row.addWidget(label(f"{stats.get('percent', 0):.0f}%", "faint"))
        self.body.addLayout(row)


class LearnPage(BasePage):
    def __init__(self, ctx, spec):
        super().__init__(ctx, spec)
        lay = page_layout(self, margins=(24, 18, 24, 12))
        self.stack = QStackedWidget()
        lay.addWidget(self.stack)
        # --- catalogue view -------------------------------------------------
        self.catalog = QWidget()
        cl = QVBoxLayout(self.catalog)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(14)
        st = ctx.curriculum.stats()
        cl.addWidget(page_header(
            "Learn", f"{st['domains']} domains · {st['modules']} modules · {st['canonical_topics']} topics "
                     f"({st['lessons']} with full lessons so far). Start anywhere – prerequisites are linked.",
            eyebrow="Curriculum"))
        search_row = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Filter all topics…  (e.g. 'gradient', 'joins', 'attention')")
        self.search.setProperty("search", True)
        self.search.textChanged.connect(self._search_changed)
        search_row.addWidget(self.search, 1)
        cl.addLayout(search_row)
        self.continue_box = QHBoxLayout()
        self.continue_box.setSpacing(10)
        cl.addLayout(self.continue_box)
        self.grid = ResponsiveGrid(min_col_width=300)
        self.search_tree = CurriculumTree(ctx)
        self.search_tree.topic_activated.connect(self.open_topic)
        self.search_tree.hide()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        holder = QWidget()
        hl = QVBoxLayout(holder)
        hl.setContentsMargins(0, 0, 6, 0)
        hl.addWidget(self.grid)
        hl.addStretch(1)
        scroll.setWidget(holder)
        self.catalog_scroll = scroll
        cl.addWidget(scroll, 1)
        cl.addWidget(self.search_tree, 1)
        self.stack.addWidget(self.catalog)
        # --- domain view ----------------------------------------------------
        self.domain_view = QWidget()
        dl = QVBoxLayout(self.domain_view)
        dl.setContentsMargins(0, 0, 0, 0)
        dl.setSpacing(12)
        self.domain_head = QVBoxLayout()
        dl.addLayout(self.domain_head)
        frow = QHBoxLayout()
        self.domain_filter = QComboBox()
        self.domain_filter.addItems(FILTERS)
        self.domain_filter.currentTextChanged.connect(lambda *_: self._populate_domain())
        self.domain_search = QLineEdit()
        self.domain_search.setPlaceholderText("Filter topics in this domain…")
        self.domain_search.textChanged.connect(lambda *_: self._populate_domain())
        frow.addWidget(self.domain_search, 1)
        frow.addWidget(self.domain_filter)
        frow.addWidget(button("All domains", variant="ghost", icon_name="mdi6.view-grid-outline",
                              on_click=self.show_catalog))
        dl.addLayout(frow)
        self.tree = CurriculumTree(ctx)
        self.tree.topic_activated.connect(self.open_topic)
        dl.addWidget(self.tree, 1)
        self.stack.addWidget(self.domain_view)
        # --- topic view -----------------------------------------------------
        self.topic_host = QWidget()
        self.topic_layout = QVBoxLayout(self.topic_host)
        self.topic_layout.setContentsMargins(0, 0, 0, 0)
        self.stack.addWidget(self.topic_host)
        self.current_domain: str | None = None
        self.current_topic: str | None = None
        self.topic_widget: QWidget | None = None
        for sig in (ctx.bus.progress_changed, ctx.bus.bookmarks_changed, ctx.bus.marks_changed):
            sig.connect(self.mark_stale)

    # ------------------------------------------------------------ routing
    def on_navigate(self, params: dict) -> None:
        if params.get("topic"):
            self.open_topic(params["topic"])
        elif params.get("module"):
            mid = params["module"]
            self.open_domain(mid.split(".")[0])
            self.tree.expand_module(mid)
        elif params.get("domain"):
            self.open_domain(params["domain"])
        elif params.get("reset"):
            self.show_catalog()
        elif self.stack.currentWidget() is self.catalog:
            self.show_catalog()

    def refresh(self) -> None:
        w = self.stack.currentWidget()
        if w is self.catalog:
            self._populate_catalog()
        elif w is self.domain_view:
            self._populate_domain()
        elif self.topic_widget is not None and hasattr(self.topic_widget, "header"):
            self.topic_widget.header.refresh()

    def study_topic(self):
        if self.stack.currentWidget() is self.topic_host and self.current_topic:
            return self.current_topic, self.current_topic.split(".")[0]
        return None, self.current_domain

    def on_theme_changed(self) -> None:
        if self.topic_widget is not None and hasattr(self.topic_widget, "rerender"):
            self.topic_widget.rerender()
        self.refresh()

    # -------------------------------------------------------------- views
    def show_catalog(self) -> None:
        self.stack.setCurrentWidget(self.catalog)
        self.current_topic = None
        self._populate_catalog()
        self.set_crumbs([])
        self.ctx.timer and self.ctx.timer.set_context("learn")

    def _populate_catalog(self) -> None:
        c = self.ctx.curriculum
        summary = self.ctx.repos.progress.summary(c)
        lesson_ids = set(c.lesson_topic_ids)
        cards = []
        for d in c.domains:
            n_lessons = sum(1 for t in c.topics_in_domain(d.id) if t.id in lesson_ids)
            card = DomainCard(self.ctx, d, summary["domains"].get(d.id, {}), n_lessons)
            card.clicked.connect(lambda did=d.id: self.open_domain(did))
            cards.append(card)
        self.grid.set_widgets(cards)
        while self.continue_box.count():
            it = self.continue_box.takeAt(0)
            if it.widget():
                it.widget().deleteLater()
        recent = [r for r in self.ctx.repos.progress.recent(4) if c.has_topic(r["topic_id"])]
        if recent:
            self.continue_box.addWidget(label("Continue:", "muted"))
            for r in recent:
                t = c.topic(r["topic_id"])
                b = button(t.title, variant="chip", icon_name="mdi6.play-circle-outline",
                           icon_color=self.ctx.theme.theme.accent_text,
                           on_click=lambda _=False, tid=t.id: self.open_topic(tid))
                self.continue_box.addWidget(b)
            self.continue_box.addStretch(1)

    def _search_changed(self, text: str) -> None:
        searching = bool(text.strip())
        self.catalog_scroll.setVisible(not searching)
        self.search_tree.setVisible(searching)
        if searching:
            self.search_tree.populate(text=text)

    def open_domain(self, domain_id: str) -> None:
        if domain_id not in self.ctx.curriculum.domain_by_id:
            return
        self.current_domain = domain_id
        self.current_topic = None
        d = self.ctx.curriculum.domain(domain_id)
        while self.domain_head.count():
            it = self.domain_head.takeAt(0)
            if it.widget():
                it.widget().deleteLater()
        stats = self.ctx.repos.progress.summary(self.ctx.curriculum)["domains"].get(domain_id, {})
        self.domain_head.addWidget(page_header(
            d.title, f"{d.summary}  ·  {stats.get('completed', 0)}/{stats.get('total', 0)} topics completed",
            eyebrow="Domain"))
        self.tree.domain_id = domain_id
        self.stack.setCurrentWidget(self.domain_view)
        self._populate_domain()
        self.set_crumbs([(d.title, None)])
        self.ctx.timer and self.ctx.timer.set_context("learn", None, domain_id)

    def _populate_domain(self) -> None:
        if self.current_domain:
            self.tree.populate(text=self.domain_search.text(), mode=self.domain_filter.currentText())

    def open_topic(self, topic_id: str) -> None:
        c = self.ctx.curriculum
        if not c.has_topic(topic_id):
            self.ctx.toast(f"Unknown topic {topic_id}", "warning")
            return
        canon = c.canonical(topic_id)
        listed_as = topic_id if canon.id != topic_id else None
        if self.topic_widget is not None:
            self.topic_layout.removeWidget(self.topic_widget)
            self.topic_widget.deleteLater()
            self.topic_widget = None
        path = c.lesson_path(canon.id)
        try:
            if path is not None:
                from .reader import LessonReader
                self.topic_widget = LessonReader(self.ctx, canon.id, load_lesson(path, canon.id))
            else:
                from .topic_overview import TopicOverview
                self.topic_widget = TopicOverview(self.ctx, canon.id, listed_as)
        except Exception:
            log.exception("Failed to open topic %s", canon.id)
            from .topic_overview import TopicOverview
            self.topic_widget = TopicOverview(self.ctx, canon.id, listed_as)
        self.topic_layout.addWidget(self.topic_widget)
        self.stack.setCurrentWidget(self.topic_host)
        self.current_topic = canon.id
        self.current_domain = canon.domain_id
        d = c.domain(canon.domain_id)
        m = c.module(canon.module_id)
        self.set_crumbs([(d.title, lambda did=d.id: self.open_domain(did)),
                         (m.title, lambda mid=m.id: (self.open_domain(mid.split('.')[0]), self.tree.expand_module(mid))),
                         (canon.title, None)])
        self.ctx.timer and self.ctx.timer.set_context("learn", canon.id, canon.domain_id)
        self.ctx.bus.lesson_opened.emit(canon.id)
