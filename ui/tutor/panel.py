"""Side panel for the optional AI tutor. Every answer is labelled as AI-generated."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QFrame, QHBoxLayout, QPlainTextEdit, QScrollArea, QVBoxLayout,
                               QWidget)

from core.ai_tutor import TASKS, TutorClient, TutorError, progress_digest
from ui.widgets.common import Callout, Card, button, clear_layout, label
from ui.widgets.markdown_view import MarkdownView
from ui.widgets.progress import Spinner

TASK_LABELS = {"chat": "Free question", "explain_simple": "Explain simply", "explain_math": "Explain the maths",
               "more_examples": "More examples", "quiz_me": "Quiz me", "debug_code": "Debug my code",
               "explain_complexity": "Explain the complexity", "practice_questions": "Practice questions",
               "revision_plan": "Plan my revision (uses my progress data)"}


class TutorPanel(QWidget):
    def __init__(self, ctx):
        super().__init__()
        self.ctx = ctx
        self.setProperty("page", True)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setMinimumWidth(360)
        self.history: list[dict] = []
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 14, 14, 14)
        lay.setSpacing(10)
        head = QHBoxLayout()
        head.addWidget(label("AI tutor", "h2"), 1)
        head.addWidget(button("Clear", variant="ghost", on_click=self.clear))
        lay.addLayout(head)
        self.status = label("", "faint", wrap=True)
        lay.addWidget(self.status)
        lay.addWidget(Callout("Answers are <b>AI-generated</b> and <b>not verified course material</b>. "
                              "Cross-check anything important against the lessons and official docs.", "ai"))
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        inner = QWidget()
        self.thread = QVBoxLayout(inner)
        self.thread.setContentsMargins(0, 0, 4, 0)
        self.thread.setSpacing(10)
        self.thread.addStretch(1)
        self.scroll.setWidget(inner)
        lay.addWidget(self.scroll, 1)
        row = QHBoxLayout()
        self.task = QComboBox()
        for key, text in TASK_LABELS.items():
            self.task.addItem(text, key)
        row.addWidget(self.task, 1)
        self.spinner = Spinner(20)
        row.addWidget(self.spinner)
        lay.addLayout(row)
        self.input = QPlainTextEdit()
        self.input.setPlaceholderText("Ask a question, or paste code / a query / a derivation…")
        self.input.setFixedHeight(96)
        lay.addWidget(self.input)
        self.send_btn = button("Send", variant="primary", icon_name="mdi6.send", icon_color="#FFFFFF",
                               on_click=self._send)
        lay.addWidget(self.send_btn, 0, Qt.AlignmentFlag.AlignRight)
        self.on_theme_changed()

    def on_theme_changed(self) -> None:
        self.spinner.set_color(self.ctx.theme.theme.accent)
        self.status.setText(TutorClient(self.ctx.settings).describe())

    def clear(self) -> None:
        self.history = []
        clear_layout(self.thread)
        self.thread.addStretch(1)

    def _bubble(self, role: str, text: str) -> None:
        card = Card(flat=role == "user", padding=10, spacing=4)
        card.add(label("You" if role == "user" else "AI tutor · AI-generated, unverified",
                       "faint" if role == "user" else "eyebrow"))
        view = MarkdownView(self.ctx, auto_height=True)
        view.set_markdown(text)
        card.add(view)
        self.thread.insertWidget(self.thread.count() - 1, card)
        bar = self.scroll.verticalScrollBar()
        bar.rangeChanged.connect(lambda *_: bar.setValue(bar.maximum()))

    def run_task(self, task: str, context: str) -> None:
        idx = self.task.findData(task)
        if idx >= 0:
            self.task.setCurrentIndex(idx)
        self._ask(task, context, shown=f"**{TASK_LABELS.get(task, task)}**\n\n" + context[:600]
                  + ("…" if len(context) > 600 else ""))

    def _send(self) -> None:
        text = self.input.toPlainText().strip()
        task = self.task.currentData()
        if task == "revision_plan":
            text = progress_digest(self.ctx) + ("\n\n" + text if text else "")
        if not text:
            return
        self.input.clear()
        self._ask(task, text, shown=text)

    def _ask(self, task: str, context: str, shown: str) -> None:
        client = TutorClient(self.ctx.settings)
        ok, why = client.configured()
        self._bubble("user", shown)
        if not ok:
            self.thread.insertWidget(self.thread.count() - 1, Callout(why, "warning"))
            return
        self.send_btn.setEnabled(False)
        self.spinner.start()
        history = list(self.history[-8:])

        def work():
            return client.run_task(task, context, history)

        def done(answer: str):
            self.history += [{"role": "user", "content": TASKS.get(task, "") + "\n" + context},
                             {"role": "assistant", "content": answer}]
            self.ctx.repos.tutor.add("user", context, task=task, provider=client.describe())
            self.ctx.repos.tutor.add("assistant", answer, task=task, provider=client.describe())
            self._bubble("assistant", answer or "_(empty response)_")

        def fail(msg: str, _tb: str):
            self.thread.insertWidget(self.thread.count() - 1, Callout(f"Tutor error: {msg}", "danger"))

        def finished():
            self.send_btn.setEnabled(True)
            self.spinner.stop()
        self.ctx.tasks.run(work, on_result=done, on_error=fail, on_finished=finished)
