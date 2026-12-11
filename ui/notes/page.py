"""Notes: personal notes, code snippets, explanations, highlights; bookmarks; difficult topics; revision lists."""
from __future__ import annotations

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (QComboBox, QCompleter, QHBoxLayout, QLineEdit, QListWidget, QListWidgetItem,
                               QPlainTextEdit, QSplitter, QTabWidget, QVBoxLayout, QWidget)

from database.repositories.notes_repo import NOTE_KINDS
from ui.base_page import BasePage
from ui.widgets.common import button, label
from ui.widgets.markdown_view import MarkdownView

KIND_ICON = {"note": "📝", "snippet": "⌨", "explanation": "💡", "highlight": "★"}


class NotesPage(BasePage):
    def __init__(self, ctx, spec):
        super().__init__(ctx, spec)
        self.note_id: int | None = None
        root = QHBoxLayout(self)
        root.setContentsMargins(18, 14, 18, 14)
        split = QSplitter(Qt.Orientation.Horizontal)
        root.addWidget(split)
        # ----------------------------------------------------------------- left
        self.left = QTabWidget()
        nl = QWidget()
        l1 = QVBoxLayout(nl)
        l1.setContentsMargins(0, 6, 0, 0)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search notes (title, body, tags)…")
        self.search.setProperty("search", True)
        self.search.textChanged.connect(lambda *_: self._fill_notes())
        self.kind_filter = QComboBox()
        self.kind_filter.addItems(["All kinds"] + list(NOTE_KINDS))
        self.kind_filter.currentIndexChanged.connect(lambda *_: self._fill_notes())
        l1.addWidget(self.search)
        l1.addWidget(self.kind_filter)
        self.list = QListWidget()
        self.list.itemClicked.connect(lambda it: self.open_note(it.data(Qt.ItemDataRole.UserRole)))
        l1.addWidget(self.list, 1)
        l1.addWidget(button("New note", variant="primary", icon_name="mdi6.plus", icon_color="#FFFFFF", on_click=self.new_note))
        self.left.addTab(nl, "Notes")
        self.bookmarks = QListWidget()
        self.bookmarks.itemActivated.connect(self._open_bookmark)
        self.bookmarks.itemClicked.connect(self._open_bookmark)
        self.left.addTab(self.bookmarks, "Bookmarks")
        self.difficult = QListWidget()
        self.difficult.itemClicked.connect(lambda it: ctx.navigate("learn", topic=it.data(Qt.ItemDataRole.UserRole)))
        self.left.addTab(self.difficult, "Difficult")
        rl = QWidget()
        l4 = QVBoxLayout(rl)
        l4.setContentsMargins(0, 6, 0, 0)
        l4.addWidget(label("Group topics into named revision lists (e.g. “Before interview”).", "faint", wrap=True))
        self.list_name = QComboBox()
        self.list_name.setEditable(True)
        self.list_name.setPlaceholderText("List name")
        self.list_topic = QComboBox()
        self.list_topic.setEditable(True)
        self.list_topic.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        for t in ctx.curriculum.canonical_topics():
            self.list_topic.addItem(t.title, t.id)
        self.list_topic.completer().setFilterMode(Qt.MatchFlag.MatchContains)
        self.list_topic.completer().setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        l4.addWidget(self.list_name)
        l4.addWidget(self.list_topic)
        l4.addWidget(button("Add topic to list", on_click=self._add_to_list))
        self.lists = QListWidget()
        self.lists.itemClicked.connect(self._list_clicked)
        l4.addWidget(self.lists, 1)
        l4.addWidget(button("Remove selected topic from its list", variant="ghost", on_click=self._remove_from_list))
        self.left.addTab(rl, "Revision lists")
        self.left.setMinimumWidth(300)
        split.addWidget(self.left)
        # ---------------------------------------------------------------- editor
        ed = QWidget()
        el = QVBoxLayout(ed)
        el.setContentsMargins(8, 0, 0, 0)
        row = QHBoxLayout()
        self.title = QLineEdit()
        self.title.setPlaceholderText("Title")
        self.kind = QComboBox()
        self.kind.addItems(list(NOTE_KINDS))
        self.topic = QComboBox()
        self.topic.setEditable(True)
        self.topic.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.topic.addItem("(no topic)", None)
        for t in ctx.curriculum.canonical_topics():
            self.topic.addItem(t.title, t.id)
        self.topic.completer().setFilterMode(Qt.MatchFlag.MatchContains)
        self.topic.completer().setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        row.addWidget(self.title, 2)
        row.addWidget(self.kind)
        row.addWidget(self.topic, 2)
        el.addLayout(row)
        self.tags = QLineEdit()
        self.tags.setPlaceholderText("Tags, comma separated")
        el.addWidget(self.tags)
        body_split = QSplitter(Qt.Orientation.Horizontal)
        self.body = QPlainTextEdit()
        self.body.setPlaceholderText("Markdown: **bold**, lists, ```python code```, $$maths$$, > [!TIP] callouts…")
        self.body.setFont(ctx.theme.code_qfont(ctx.theme.font_size))
        self.preview = MarkdownView(ctx)
        self.preview.setProperty("framed", True)
        body_split.addWidget(self.body)
        body_split.addWidget(self.preview)
        el.addWidget(body_split, 1)
        self._preview_timer = QTimer(self)
        self._preview_timer.setSingleShot(True)
        self._preview_timer.setInterval(350)
        self._preview_timer.timeout.connect(lambda: self.preview.set_markdown(self.body.toPlainText()))
        self.body.textChanged.connect(self._preview_timer.start)
        actions = QHBoxLayout()
        actions.addWidget(button("Save  (Ctrl+S)", variant="primary", icon_name="mdi6.content-save-outline",
                                 icon_color="#FFFFFF", on_click=self.save))
        self.pin_btn = button("Pin", icon_name="mdi6.pin-outline", checkable=True)
        actions.addWidget(self.pin_btn)
        actions.addWidget(button("Add to revision", icon_name="mdi6.cards-outline", on_click=self._to_revision))
        actions.addWidget(button("Open topic", variant="ghost", on_click=self._open_topic))
        actions.addStretch(1)
        actions.addWidget(button("Delete", variant="danger", on_click=self.delete))
        el.addLayout(actions)
        self.meta = label("", "faint")
        el.addWidget(self.meta)
        split.addWidget(ed)
        split.setSizes([320, 1000])
        sc = QShortcut(QKeySequence("Ctrl+S"), self)
        sc.activated.connect(self.save)
        for sig in (ctx.bus.notes_changed, ctx.bus.bookmarks_changed, ctx.bus.marks_changed):
            sig.connect(self.mark_stale)

    # ------------------------------------------------------------------ data
    def refresh(self) -> None:
        self._fill_notes()
        c = self.ctx.curriculum
        self.bookmarks.clear()
        for b in self.ctx.repos.notes.bookmarks():
            it = QListWidgetItem(f"[{b['type']}] {b['label'] or b['target_id']}")
            it.setData(Qt.ItemDataRole.UserRole, (b["type"], b["target_id"]))
            self.bookmarks.addItem(it)
        self.difficult.clear()
        for tid in self.ctx.repos.notes.difficult_topics():
            if c.has_topic(tid):
                it = QListWidgetItem(c.topic(tid).title)
                it.setData(Qt.ItemDataRole.UserRole, tid)
                self.difficult.addItem(it)
        lists = self.ctx.repos.notes.revision_lists()
        current = self.list_name.currentText()
        self.list_name.clear()
        self.list_name.addItems(sorted(lists))
        self.list_name.setCurrentText(current)
        self.lists.clear()
        for name, tids in sorted(lists.items()):
            head = QListWidgetItem(f"▸ {name} ({len(tids)})")
            head.setFlags(Qt.ItemFlag.ItemIsEnabled)
            self.lists.addItem(head)
            for tid in tids:
                if c.has_topic(tid):
                    it = QListWidgetItem(f"     {c.topic(tid).title}")
                    it.setData(Qt.ItemDataRole.UserRole, tid)
                    self.lists.addItem(it)

    def _fill_notes(self) -> None:
        kind = self.kind_filter.currentText()
        notes = self.ctx.repos.notes.list_notes(query=self.search.text(), kind=None if kind == "All kinds" else kind)
        self.list.clear()
        for n in notes:
            it = QListWidgetItem(f"{'📌 ' if n['pinned'] else ''}{KIND_ICON.get(n['kind'], '')} {n['title']}")
            it.setToolTip(f"{n['kind']} · updated {n['updated_at']:%d %b %Y %H:%M}" + (f" · tags: {n['tags']}" if n["tags"] else ""))
            it.setData(Qt.ItemDataRole.UserRole, n["id"])
            self.list.addItem(it)

    def on_navigate(self, params: dict) -> None:
        if params.get("note"):
            self.open_note(int(params["note"]))

    # ---------------------------------------------------------------- editor
    def new_note(self) -> None:
        self.note_id = None
        self.title.clear()
        self.body.clear()
        self.tags.clear()
        self.kind.setCurrentIndex(0)
        self.topic.setCurrentIndex(0)
        self.pin_btn.setChecked(False)
        self.meta.setText("New note – not saved yet")
        self.title.setFocus()

    def open_note(self, note_id: int) -> None:
        n = self.ctx.repos.notes.get_note(note_id)
        if not n:
            return
        self.note_id = note_id
        self.title.setText(n["title"])
        self.body.setPlainText(n["body"])
        self.tags.setText(n["tags"])
        self.kind.setCurrentText(n["kind"])
        idx = self.topic.findData(n["topic_id"]) if n["topic_id"] else 0
        self.topic.setCurrentIndex(max(0, idx))
        self.pin_btn.setChecked(bool(n["pinned"]))
        self.meta.setText(f"Created {n['created_at']:%d %b %Y %H:%M} · updated {n['updated_at']:%d %b %Y %H:%M}")
        self.preview.set_markdown(n["body"])

    def save(self) -> None:
        if not self.body.toPlainText().strip() and not self.title.text().strip():
            return
        fields = dict(title=self.title.text().strip() or "Untitled", body=self.body.toPlainText(),
                      kind=self.kind.currentText(), topic_id=self.topic.currentData(), tags=self.tags.text().strip(),
                      language="python" if self.kind.currentText() == "snippet" else "")
        repo = self.ctx.repos.notes
        if self.note_id is None:
            self.note_id = repo.create_note(**{k: v for k, v in fields.items()})
            self.ctx.repos.activity.log("note", fields["topic_id"] or "", section="notes")
        else:
            repo.update_note(self.note_id, **fields)
        repo.update_note(self.note_id, pinned=self.pin_btn.isChecked())
        self.ctx.bus.notes_changed.emit()
        self.ctx.toast("Note saved", "success")

    def delete(self) -> None:
        if self.note_id is not None:
            self.ctx.repos.notes.delete_note(self.note_id)
            self.ctx.bus.notes_changed.emit()
            self.new_note()

    def _to_revision(self) -> None:
        if not self.title.text().strip():
            return
        self.save()
        self.ctx.repos.revision.add_item(self.title.text(), self.body.toPlainText(), item_type="note",
                                         item_ref=str(self.note_id), topic_id=self.topic.currentData())
        self.ctx.bus.revision_changed.emit()
        self.ctx.toast("Note added to your revision deck", "success")

    def _open_topic(self) -> None:
        tid = self.topic.currentData()
        if tid:
            self.ctx.navigate("learn", topic=tid)

    def _open_bookmark(self, item: QListWidgetItem) -> None:
        kind, target = item.data(Qt.ItemDataRole.UserRole)
        if kind == "topic":
            self.ctx.navigate("learn", topic=target)
        elif kind == "viz":
            self.ctx.navigate("visualizations", viz=target)

    # --------------------------------------------------------- revision lists
    def _add_to_list(self) -> None:
        name = self.list_name.currentText().strip()
        tid = self.list_topic.currentData()
        if not name or not tid:
            self.ctx.toast("Enter a list name and choose a topic", "warning")
            return
        self.ctx.repos.notes.set_mark(tid, revision_list=name)
        self.ctx.bus.marks_changed.emit(tid)

    def _list_clicked(self, item: QListWidgetItem) -> None:
        tid = item.data(Qt.ItemDataRole.UserRole)
        if tid:
            self.list_topic.setCurrentIndex(max(0, self.list_topic.findData(tid)))

    def _remove_from_list(self) -> None:
        item = self.lists.currentItem()
        tid = item.data(Qt.ItemDataRole.UserRole) if item else None
        if tid:
            self.ctx.repos.notes.set_mark(tid, revision_list="")
            self.ctx.bus.marks_changed.emit(tid)
