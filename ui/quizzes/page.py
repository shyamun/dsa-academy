"""Quizzes & Assessments: topic / domain / mixed / weak-topic / mistake quizzes, history and topic scores."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QCompleter, QHBoxLayout, QHeaderView, QSpinBox, QSplitter, QTabWidget,
                               QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from ui.base_page import BasePage
from ui.widgets.common import Card, button, clear_layout, label

from .quiz_widget import QuizWidget

MODES = ("Topic", "Domain", "Mixed – everything", "Weak topics (< 70%)", "My recent mistakes")


class QuizzesPage(BasePage):
    def __init__(self, ctx, spec):
        super().__init__(ctx, spec)
        root = QHBoxLayout(self)
        root.setContentsMargins(18, 14, 18, 14)
        split = QSplitter(Qt.Orientation.Horizontal)
        root.addWidget(split)
        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(0, 0, 8, 0)
        ll.addWidget(label("Quizzes & Assessments", "h2"))
        self.bank_info = label("", "faint", wrap=True)
        ll.addWidget(self.bank_info)
        card = Card()
        self.mode = QComboBox()
        self.mode.addItems(MODES)
        self.mode.currentIndexChanged.connect(self._mode_changed)
        card.add(label("Quiz type", "muted"), self.mode)
        self.topic = QComboBox()
        self.topic.setEditable(True)
        self.topic.setInsertPolicy(QComboBox.InsertPolicy.NoInsert)
        self.topic.completer().setFilterMode(Qt.MatchFlag.MatchContains)
        self.topic.completer().setCompletionMode(QCompleter.CompletionMode.PopupCompletion)
        self.domain = QComboBox()
        for d in ctx.curriculum.domains:
            self.domain.addItem(d.title, d.id)
        card.add(label("Topic", "muted"), self.topic, label("Domain", "muted"), self.domain)
        self.difficulty = QComboBox()
        self.difficulty.addItems(["Any difficulty", "beginner", "intermediate", "advanced"])
        self.count = QSpinBox()
        self.count.setRange(3, 50)
        self.count.setValue(10)
        row = QHBoxLayout()
        row.addWidget(self.difficulty, 1)
        row.addWidget(label("Questions", "muted"))
        row.addWidget(self.count)
        card.add(row)
        card.add(button("Start quiz", variant="primary", icon_name="mdi6.play", icon_color="#FFFFFF", on_click=self.start))
        ll.addWidget(card)
        self.side_tabs = QTabWidget()
        self.history = QTableWidget(0, 3)
        self.history.setHorizontalHeaderLabels(["When", "Scope", "Score"])
        self.history.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.history.verticalHeader().setVisible(False)
        self.scores = QTableWidget(0, 3)
        self.scores.setHorizontalHeaderLabels(["Topic", "Accuracy", "Answers"])
        self.scores.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.scores.verticalHeader().setVisible(False)
        self.side_tabs.addTab(self.history, "History")
        self.side_tabs.addTab(self.scores, "Topic scores")
        ll.addWidget(self.side_tabs, 1)
        split.addWidget(left)
        right = QWidget()
        self.quiz_area = QVBoxLayout(right)
        self.quiz_area.setContentsMargins(8, 0, 0, 0)
        self.quiz_area.addWidget(label("Choose a quiz on the left. Every question gives immediate feedback, the correct "
                                       "answer and an explanation; wrong answers can be sent to your revision deck.",
                                       "muted", wrap=True))
        self.quiz_area.addStretch(1)
        split.addWidget(right)
        split.setSizes([380, 900])
        self._mode_changed()
        ctx.bus.quiz_completed.connect(self.mark_stale)

    def on_navigate(self, params: dict) -> None:
        tid = params.get("topic")
        if tid and self.ctx.curriculum.has_topic(tid):
            self.mode.setCurrentIndex(0)
            self._fill_topics()
            idx = self.topic.findData(self.ctx.curriculum.canonical(tid).id)
            if idx >= 0:
                self.topic.setCurrentIndex(idx)
                self.start()

    def refresh(self) -> None:
        counts = self.ctx.repos.quiz.counts_by_topic()
        self.bank_info.setText(f"Question bank: {sum(counts.values())} questions across {len(counts)} topics "
                               "(growing as lessons are written).")
        self._fill_topics(counts)
        c = self.ctx.curriculum
        attempts = self.ctx.repos.quiz.attempts(100)
        self.history.setRowCount(len(attempts))
        for i, a in enumerate(attempts):
            scope = a["scope"].split(":", 1)[-1]
            name = c.topic(scope).title if c.has_topic(scope) else (c.domain(scope).title if scope in c.domain_by_id else scope)
            for j, v in enumerate([f"{a['finished_at']:%d %b %H:%M}", name, f"{a['correct']}/{a['total']} ({a['percent']:.0f}%)"]):
                self.history.setItem(i, j, QTableWidgetItem(v))
        scores = sorted(self.ctx.repos.quiz.topic_scores().items(), key=lambda kv: kv[1]["percent"])
        self.scores.setRowCount(len(scores))
        for i, (tid, s) in enumerate(scores):
            name = c.topic(tid).title if c.has_topic(tid) else tid
            for j, v in enumerate([name, f"{s['percent']:.0f}%", str(s["total"])]):
                self.scores.setItem(i, j, QTableWidgetItem(v))

    def _fill_topics(self, counts=None) -> None:
        counts = counts if counts is not None else self.ctx.repos.quiz.counts_by_topic()
        current = self.topic.currentData()
        self.topic.blockSignals(True)
        self.topic.clear()
        c = self.ctx.curriculum
        for t in c.ordered_topics:
            if counts.get(t.id):
                self.topic.addItem(f"{t.title}  ({counts[t.id]} questions)", t.id)
        if current:
            idx = self.topic.findData(current)
            if idx >= 0:
                self.topic.setCurrentIndex(idx)
        self.topic.blockSignals(False)

    def _mode_changed(self, *_):
        i = self.mode.currentIndex()
        self.topic.setVisible(i == 0)
        self.domain.setVisible(i == 1)

    def start(self) -> None:
        repo = self.ctx.repos.quiz
        i = self.mode.currentIndex()
        diff = self.difficulty.currentText()
        diff = None if diff.startswith("Any") else diff
        n = self.count.value()
        if i == 0:
            tid = self.topic.currentData()
            if not tid:
                self.ctx.toast("No topic with questions selected", "warning")
                return
            qs, scope = repo.questions(topic_ids=[tid], difficulty=diff, limit=n), f"topic:{tid}"
        elif i == 1:
            did = self.domain.currentData()
            qs, scope = repo.questions(domain_id=did, difficulty=diff, limit=n), f"domain:{did}"
        elif i == 2:
            qs, scope = repo.questions(difficulty=diff, limit=n), "mixed"
        elif i == 3:
            weak = [tid for tid, _ in repo.weak_topics(min_answers=2, threshold=70)]
            if not weak:
                self.ctx.toast("No weak topics yet – take a few quizzes first", "info")
                return
            qs, scope = repo.questions(topic_ids=weak, difficulty=diff, limit=n), "weak"
        else:
            ids = repo.recent_mistakes(n * 2)
            if not ids:
                self.ctx.toast("No mistakes recorded yet", "info")
                return
            qs, scope = repo.questions(ids=ids, limit=n), "mistakes"
        if not qs:
            self.ctx.toast("No questions match that selection yet", "warning")
            return
        clear_layout(self.quiz_area)
        qw = QuizWidget(self.ctx, scope=scope, mode="practice")
        self.quiz_area.addWidget(qw)
        self.quiz_area.addStretch(1)
        qw.start(qs)
