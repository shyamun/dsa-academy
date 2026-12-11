"""Expandable DOMAIN → MODULE → TOPIC tree with live status, filters and a context menu."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QAction, QBrush, QColor, QGuiApplication
from PySide6.QtWidgets import QHeaderView, QMenu, QTreeWidget, QTreeWidgetItem

from .common import icon

STATUS_ICON = {"completed": "mdi6.check-circle", "in_progress": "mdi6.circle-half-full",
               "not_started": "mdi6.circle-outline"}
ROLE_ID = Qt.ItemDataRole.UserRole
ROLE_KIND = Qt.ItemDataRole.UserRole + 1

FILTERS = ("All topics", "Lessons available", "Not started", "In progress",
           "Completed", "Difficult", "Bookmarked")


class CurriculumTree(QTreeWidget):
    topic_activated = Signal(str)
    module_activated = Signal(str)

    def __init__(self, ctx, domain_id: str | None = None):
        super().__init__()
        self.ctx = ctx
        self.domain_id = domain_id
        self.setColumnCount(3)
        self.setHeaderLabels(["Topic", "Level", "Content"])
        hdr = self.header()
        hdr.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for c in (1, 2):
            hdr.setSectionResizeMode(c, QHeaderView.ResizeMode.ResizeToContents)
        self.setUniformRowHeights(True)
        self.setAnimated(not ctx.settings.reduce_motion)
        self.setIndentation(18)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self._menu)
        self.itemActivated.connect(self._activated)
        self.itemClicked.connect(self._clicked)
        self._expanded_modules: set[str] = set()

    # --------------------------------------------------------------- data
    def populate(self, *, text: str = "", mode: str = "All topics", expand_all: bool = False) -> int:
        c = self.ctx.curriculum
        t = self.ctx.theme.theme
        statuses = self.ctx.repos.progress.statuses()
        difficult = set(self.ctx.repos.notes.difficult_topics()) if mode == "Difficult" else set()
        bookmarked = {b["target_id"] for b in self.ctx.repos.notes.bookmarks("topic")} if mode == "Bookmarked" else set()
        q = text.strip().lower()
        self.setUpdatesEnabled(False)
        self.clear()
        shown = 0
        domains = [c.domain(self.domain_id)] if self.domain_id else c.domains
        muted = QBrush(QColor(t.text_muted))
        for d in domains:
            d_item = None
            if not self.domain_id:
                d_item = QTreeWidgetItem([d.title, "", ""])
                d_item.setIcon(0, icon(d.icon, d.color))
                d_item.setData(0, ROLE_KIND, "domain")
                d_item.setData(0, ROLE_ID, d.id)
                f = d_item.font(0)
                f.setBold(True)
                d_item.setFont(0, f)
                self.addTopLevelItem(d_item)
            d_count = 0
            for m in d.modules:
                m_item = QTreeWidgetItem([m.title, m.level.capitalize(), ""])
                m_item.setData(0, ROLE_KIND, "module")
                m_item.setData(0, ROLE_ID, m.id)
                m_item.setIcon(0, icon("mdi6.folder-outline", t.text_muted))
                m_count = done = 0
                for topic in m.topics:
                    canon = c.canonical(topic.id)
                    st = statuses.get(canon.id, "not_started")
                    has_lesson = c.has_lesson(topic.id)
                    if not self._match(topic, q, mode, st, has_lesson, difficult, bookmarked, canon.id):
                        continue
                    content = "Full lesson" if has_lesson else ("See " + canon.title if topic.alias_of else "Overview")
                    it = QTreeWidgetItem([topic.title, topic.level.capitalize(), content])
                    it.setData(0, ROLE_KIND, "topic")
                    it.setData(0, ROLE_ID, topic.id)
                    color = t.success if st == "completed" else (t.accent_text if st == "in_progress" else t.text_faint)
                    it.setIcon(0, icon(STATUS_ICON[st], color))
                    it.setToolTip(0, topic.summary or topic.title)
                    if not has_lesson:
                        it.setForeground(2, muted)
                    if topic.alias_of:
                        it.setForeground(0, muted)
                    m_item.addChild(it)
                    m_count += 1
                    done += st == "completed"
                if m_count == 0:
                    continue
                m_item.setText(2, f"{done}/{m_count} done")
                (d_item.addChild(m_item) if d_item else self.addTopLevelItem(m_item))
                if expand_all or q or mode != "All topics" or m.id in self._expanded_modules:
                    m_item.setExpanded(True)
                d_count += m_count
                shown += m_count
            if d_item is not None:
                if d_count == 0:
                    self.takeTopLevelItem(self.indexOfTopLevelItem(d_item))
                else:
                    d_item.setText(3, f"{d_count} topics")
                    d_item.setExpanded(bool(q) or mode != "All topics" or expand_all or len(domains) == 1)
        self.setUpdatesEnabled(True)
        return shown

    @staticmethod
    def _match(topic, q, mode, st, has_lesson, difficult, bookmarked, canon_id) -> bool:
        if q and q not in topic.title.lower() and q not in topic.summary.lower():
            return False
        if mode == "Lessons available":
            return has_lesson
        if mode == "Not started":
            return st == "not_started" and not topic.alias_of
        if mode == "In progress":
            return st == "in_progress"
        if mode == "Completed":
            return st == "completed"
        if mode == "Difficult":
            return canon_id in difficult
        if mode == "Bookmarked":
            return canon_id in bookmarked
        return True

    def expand_module(self, module_id: str) -> None:
        self._expanded_modules.add(module_id)
        it = self._find(module_id)
        if it:
            it.setExpanded(True)
            self.scrollToItem(it, QTreeWidget.ScrollHint.PositionAtTop)

    def _find(self, item_id: str) -> QTreeWidgetItem | None:
        stack = [self.topLevelItem(i) for i in range(self.topLevelItemCount())]
        while stack:
            it = stack.pop()
            if it.data(0, ROLE_ID) == item_id:
                return it
            stack.extend(it.child(i) for i in range(it.childCount()))
        return None

    # ------------------------------------------------------------ events
    def _clicked(self, item: QTreeWidgetItem, _col: int) -> None:
        if item.data(0, ROLE_KIND) == "topic":
            self.topic_activated.emit(item.data(0, ROLE_ID))

    def _activated(self, item: QTreeWidgetItem, _col: int) -> None:
        kind = item.data(0, ROLE_KIND)
        if kind == "topic":
            self.topic_activated.emit(item.data(0, ROLE_ID))
        elif kind == "module":
            self.module_activated.emit(item.data(0, ROLE_ID))

    def _menu(self, pos) -> None:
        item = self.itemAt(pos)
        if not item or item.data(0, ROLE_KIND) != "topic":
            return
        tid = item.data(0, ROLE_ID)
        canon = self.ctx.curriculum.canonical(tid).id
        repos = self.ctx.repos
        menu = QMenu(self)
        st = (repos.progress.get(canon) or {}).get("status", "not_started")
        acts = [
            ("Open", lambda: self.topic_activated.emit(tid)),
            ("Mark as not completed" if st == "completed" else "Mark as completed",
             lambda: self._toggle_complete(canon, st != "completed")),
            ("Remove bookmark" if repos.notes.is_bookmarked("topic", canon) else "Bookmark",
             lambda: self._bookmark(canon)),
            ("Unmark difficult" if repos.notes.mark(canon)["difficult"] else "Mark as difficult",
             lambda: self._difficult(canon)),
            ("Add to revision deck", lambda: self._revision(canon)),
            ("Copy topic id", lambda: QGuiApplication.clipboard().setText(canon)),
        ]
        for text, fn in acts:
            a = QAction(text, menu)
            a.triggered.connect(fn)
            menu.addAction(a)
        menu.exec(self.viewport().mapToGlobal(pos))

    def _toggle_complete(self, tid: str, done: bool) -> None:
        self.ctx.repos.progress.set_completed(tid, done)
        if done:
            self.ctx.repos.activity.log("lesson_complete", tid, section="learn", domain_id=tid.split(".")[0])
        self.ctx.bus.progress_changed.emit()

    def _bookmark(self, tid: str) -> None:
        topic = self.ctx.curriculum.topic(tid)
        self.ctx.repos.notes.toggle_bookmark("topic", tid, topic.title)
        self.ctx.bus.bookmarks_changed.emit()

    def _difficult(self, tid: str) -> None:
        cur = self.ctx.repos.notes.mark(tid)["difficult"]
        self.ctx.repos.notes.set_mark(tid, difficult=not cur)
        self.ctx.bus.marks_changed.emit(tid)

    def _revision(self, tid: str) -> None:
        topic = self.ctx.curriculum.topic(tid)
        self.ctx.repos.revision.add_item(f"Explain: {topic.title}", topic.summary, item_type="topic",
                                         item_ref=tid, topic_id=tid)
        self.ctx.bus.revision_changed.emit()
        self.ctx.toast("Added to your revision deck", "success")
