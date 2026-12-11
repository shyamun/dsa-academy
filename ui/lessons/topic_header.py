"""Header shared by lesson and topic-overview pages: title, badges, progress and actions."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QHBoxLayout, QLineEdit, QMenu,
                               QPlainTextEdit, QPushButton, QVBoxLayout, QWidget)

from ui.widgets.common import Card, button, label, level_pill, pill
from ui.widgets.progress import AnimatedBar

TUTOR_TASKS = [("explain_simple", "Explain this in simpler language"),
               ("explain_math", "Explain the mathematics step by step"),
               ("more_examples", "Give me more worked examples"),
               ("quiz_me", "Ask me questions about this lesson")]


class QuickNoteDialog(QDialog):
    def __init__(self, ctx, topic_id: str | None, parent=None, *, kind: str = "note", body: str = ""):
        super().__init__(parent)
        self.ctx = ctx
        self.topic_id = topic_id
        self.setWindowTitle("New note")
        self.resize(620, 440)
        lay = QVBoxLayout(self)
        self.title = QLineEdit()
        self.title.setPlaceholderText("Title")
        if topic_id:
            self.title.setText(ctx.curriculum.topic(topic_id).title)
        self.kind = QComboBox()
        self.kind.addItems(["note", "explanation", "highlight", "snippet"])
        self.kind.setCurrentText(kind)
        self.body = QPlainTextEdit(body)
        self.body.setPlaceholderText("Write in Markdown. Code fences (```python) and $$maths$$ are supported.")
        row = QHBoxLayout()
        row.addWidget(self.title, 1)
        row.addWidget(self.kind)
        lay.addLayout(row)
        lay.addWidget(self.body, 1)
        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Save | QDialogButtonBox.StandardButton.Cancel)
        btns.accepted.connect(self._save)
        btns.rejected.connect(self.reject)
        lay.addWidget(btns)
        ctx.theme.style_widget(self, force=True)

    def _save(self) -> None:
        if not self.body.toPlainText().strip():
            self.ctx.toast("The note is empty", "warning")
            return
        self.ctx.repos.notes.create_note(title=self.title.text(), body=self.body.toPlainText(),
                                         kind=self.kind.currentText(), topic_id=self.topic_id,
                                         language="python" if self.kind.currentText() == "snippet" else "")
        self.ctx.repos.activity.log("note", self.topic_id or "", section="notes")
        self.ctx.bus.notes_changed.emit()
        self.ctx.toast("Note saved", "success")
        self.accept()


class TopicHeader(Card):
    completion_changed = Signal(bool)

    def __init__(self, ctx, topic_id: str, *, has_lesson: bool, minutes: int | None = None,
                 tutor_context=None):
        super().__init__(padding=18, spacing=10)
        self.ctx = ctx
        self.topic_id = topic_id
        self.tutor_context = tutor_context
        c = ctx.curriculum
        topic = c.topic(topic_id)
        dom = c.domain(topic.domain_id)
        mod = c.module(topic.module_id)
        crumbs = QHBoxLayout()
        crumbs.setSpacing(6)
        crumbs.addWidget(label(f"{dom.title}  ›  {mod.title}", "eyebrow"))
        crumbs.addStretch(1)
        self.body.addLayout(crumbs)
        title_row = QHBoxLayout()
        title_row.addWidget(label(topic.title, "h1"), 1)
        self.body.addLayout(title_row)
        badges = QHBoxLayout()
        badges.setSpacing(6)
        badges.addWidget(level_pill(topic.level))
        badges.addWidget(pill("Full lesson" if has_lesson else "Topic overview", "accent" if has_lesson else "neutral"))
        if minutes:
            badges.addWidget(pill(f"≈ {minutes} min", "neutral"))
        badges.addStretch(1)
        self.body.addLayout(badges)
        if topic.summary:
            self.body.addWidget(label(topic.summary, "muted", wrap=True))

        prog = QHBoxLayout()
        self.bar = AnimatedBar(6)
        self.bar.reduce_motion = ctx.settings.reduce_motion
        self.progress_label = label("", "faint")
        prog.addWidget(self.bar, 1)
        prog.addWidget(self.progress_label)
        self.body.addLayout(prog)

        actions = QHBoxLayout()
        actions.setSpacing(6)
        self.complete_btn = button("Mark complete", variant="primary", icon_name="mdi6.check",
                                   icon_color="#FFFFFF", on_click=self._toggle_complete)
        self.bookmark_btn = button("Bookmark", icon_name="mdi6.bookmark-outline", checkable=True,
                                   on_click=self._toggle_bookmark)
        self.difficult_btn = button("Difficult", icon_name="mdi6.alert-outline", checkable=True,
                                    tooltip="Flag this topic as difficult (shown on the dashboard and in Notes)",
                                    on_click=self._toggle_difficult)
        self.revise_btn = button("Add to revision", icon_name="mdi6.cards-outline", on_click=self._add_revision)
        self.note_btn = button("Note", icon_name="mdi6.note-plus-outline",
                               on_click=lambda: QuickNoteDialog(ctx, self.topic_id, self).exec())
        self.tutor_btn = QPushButton("Ask AI tutor")
        self.tutor_btn.setToolTip("Optional – AI-generated explanations are clearly labelled and not verified")
        menu = QMenu(self.tutor_btn)
        for task, text in TUTOR_TASKS:
            a = QAction(text, menu)
            a.triggered.connect(lambda _=False, tk=task: self._ask_tutor(tk))
            menu.addAction(a)
        self.tutor_btn.setMenu(menu)
        for b in (self.complete_btn, self.bookmark_btn, self.difficult_btn, self.revise_btn, self.note_btn,
                  self.tutor_btn):
            actions.addWidget(b)
        actions.addStretch(1)
        self.body.addLayout(actions)
        self.refresh()

    def refresh(self) -> None:
        t = self.ctx.theme.theme
        self.bar.set_colors(t.surface3, t.success)
        prog = self.ctx.repos.progress.get(self.topic_id) or {}
        status = prog.get("status", "not_started")
        pct = prog.get("percent", 0.0)
        mins = (prog.get("time_spent_s", 0) or 0) // 60
        self.bar.set_target(pct)
        self.progress_label.setText(f"{pct:.0f}% · {mins} min studied" if status != "completed"
                                    else f"Completed · {mins} min studied")
        done = status == "completed"
        self.complete_btn.setText("Completed ✓ (undo)" if done else "Mark complete")
        self.complete_btn.setProperty("variant", "ghost" if done else "primary")
        self.complete_btn.style().unpolish(self.complete_btn)
        self.complete_btn.style().polish(self.complete_btn)
        self.bookmark_btn.setChecked(self.ctx.repos.notes.is_bookmarked("topic", self.topic_id))
        self.difficult_btn.setChecked(self.ctx.repos.notes.mark(self.topic_id)["difficult"])
        self.revise_btn.setEnabled(not self.ctx.repos.revision.has_item("topic", self.topic_id))

    def _toggle_complete(self) -> None:
        prog = self.ctx.repos.progress.get(self.topic_id) or {}
        done = prog.get("status") != "completed"
        self.ctx.repos.progress.set_completed(self.topic_id, done)
        if done:
            self.ctx.repos.activity.log("lesson_complete", self.topic_id, section="learn",
                                        domain_id=self.topic_id.split(".")[0])
            self.ctx.toast("Marked complete – nice work!", "success")
        self.ctx.bus.progress_changed.emit()
        self.refresh()
        self.completion_changed.emit(done)

    def _toggle_bookmark(self) -> None:
        topic = self.ctx.curriculum.topic(self.topic_id)
        self.ctx.repos.notes.toggle_bookmark("topic", self.topic_id, topic.title)
        self.ctx.bus.bookmarks_changed.emit()
        self.refresh()

    def _toggle_difficult(self) -> None:
        cur = self.ctx.repos.notes.mark(self.topic_id)["difficult"]
        self.ctx.repos.notes.set_mark(self.topic_id, difficult=not cur)
        self.ctx.bus.marks_changed.emit(self.topic_id)
        self.refresh()

    def _add_revision(self) -> None:
        topic = self.ctx.curriculum.topic(self.topic_id)
        back = topic.summary
        if topic.subtopics:
            back += "\n\nKey points: " + "; ".join(topic.subtopics)
        self.ctx.repos.revision.add_item(f"Explain “{topic.title}” in your own words. What problem does it solve?",
                                         back, item_type="topic", item_ref=self.topic_id, topic_id=self.topic_id)
        self.ctx.bus.revision_changed.emit()
        self.ctx.toast("Added to your spaced-repetition deck", "success")
        self.refresh()

    def _ask_tutor(self, task: str) -> None:
        text = self.tutor_context() if callable(self.tutor_context) else ""
        topic = self.ctx.curriculum.topic(self.topic_id)
        self.ctx.bus.tutor_requested.emit(task, f"Topic: {topic.title}\n\n{text}"[:12000])
