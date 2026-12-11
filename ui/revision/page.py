"""Revision: spaced repetition (SM-2) review sessions, deck management, forecast and suggestions."""
from __future__ import annotations

from datetime import timedelta

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QHBoxLayout, QHeaderView, QLineEdit, QPlainTextEdit, QTabWidget, QTableWidget,
                               QTableWidgetItem, QVBoxLayout, QWidget)

from core.ai_tutor import progress_digest
from ui.base_page import BasePage, page_header, page_layout
from ui.widgets.bar_chart import BarChart
from ui.widgets.common import Card, StatTile, button, clear_layout, label, pill
from ui.widgets.markdown_view import MarkdownView

GRADES = [("Again", 1, "Forgot – see it again tomorrow"), ("Hard", 3, "Recalled with serious effort"),
          ("Good", 4, "Recalled after some thought"), ("Easy", 5, "Instant, perfect recall")]


class RevisionPage(BasePage):
    def __init__(self, ctx, spec):
        super().__init__(ctx, spec)
        lay = page_layout(self, margins=(24, 18, 24, 12))
        lay.addWidget(page_header("Revision", "Spaced repetition with the SM-2 algorithm: cards come back just before "
                                              "you would forget them. Grades below 3 reset the interval.", eyebrow="Remember"))
        tiles = QHBoxLayout()
        self.t_due, self.t_total = StatTile("Due now", icon_name="mdi6.cards-outline"), StatTile("Cards in deck")
        self.t_today, self.t_mature = StatTile("Reviewed today"), StatTile("Mature (≥ 21 days)")
        for tl in (self.t_due, self.t_total, self.t_today, self.t_mature):
            tiles.addWidget(tl)
        lay.addLayout(tiles)
        self.tabs = QTabWidget()
        lay.addWidget(self.tabs, 1)
        # review ------------------------------------------------------------------
        rev = QWidget()
        rl = QVBoxLayout(rev)
        rl.setContentsMargins(0, 10, 0, 0)
        self.card = Card(padding=18)
        rl.addWidget(self.card)
        rl.addStretch(1)
        self.tabs.addTab(rev, "Review session")
        # deck --------------------------------------------------------------------
        deck = QWidget()
        dl = QVBoxLayout(deck)
        dl.setContentsMargins(0, 10, 0, 0)
        add = QHBoxLayout()
        self.new_front = QLineEdit()
        self.new_front.setPlaceholderText("Front (question)")
        self.new_back = QLineEdit()
        self.new_back.setPlaceholderText("Back (answer)")
        add.addWidget(self.new_front, 1)
        add.addWidget(self.new_back, 1)
        add.addWidget(button("Add card", variant="primary", on_click=self._add_card))
        dl.addLayout(add)
        self.deck = QTableWidget(0, 6)
        self.deck.setHorizontalHeaderLabels(["Front", "Type", "Due", "Interval (d)", "Ease", "Reviews"])
        self.deck.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.deck.verticalHeader().setVisible(False)
        dl.addWidget(self.deck, 1)
        drow = QHBoxLayout()
        drow.addWidget(button("Suspend / resume", on_click=self._toggle_suspend))
        drow.addWidget(button("Delete card", variant="danger", on_click=self._delete))
        drow.addStretch(1)
        dl.addLayout(drow)
        self.tabs.addTab(deck, "Deck")
        # forecast + suggestions ----------------------------------------------------
        plan = QWidget()
        pl = QVBoxLayout(plan)
        pl.setContentsMargins(0, 10, 0, 0)
        fc = Card()
        fc.add(label("Cards due over the next 14 days", "h3"))
        self.forecast = BarChart(height=170)
        fc.add(self.forecast)
        pl.addWidget(fc)
        self.suggest = Card()
        pl.addWidget(self.suggest)
        pl.addStretch(1)
        self.tabs.addTab(plan, "Plan & suggestions")
        # history -----------------------------------------------------------------
        self.log = QTableWidget(0, 4)
        self.log.setHorizontalHeaderLabels(["When", "Card", "Grade", "Next interval (d)"])
        self.log.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.log.verticalHeader().setVisible(False)
        self.tabs.addTab(self.log, "History")
        self.queue: list[dict] = []
        self.showing_answer = False
        ctx.bus.revision_changed.connect(self.mark_stale)

    # ------------------------------------------------------------------- data
    def refresh(self) -> None:
        r = self.ctx.repos.revision
        st = r.stats()
        self.t_due.set(str(st["due"]))
        self.t_total.set(str(st["total"]))
        self.t_today.set(str(st["reviewed_today"]))
        self.t_mature.set(str(st["mature"]))
        self.queue = r.due_items()
        self._show_card()
        items = r.all_items()
        self.deck.setRowCount(len(items))
        for i, it in enumerate(items):
            vals = [it["front"][:140].replace("\n", " "), it["item_type"] + (" (suspended)" if it["suspended"] else ""),
                    f"{it['due_at']:%d %b %Y}", f"{it['interval_days']:.1f}", f"{it['ease']:.2f}", str(it["repetitions"])]
            for j, v in enumerate(vals):
                cell = QTableWidgetItem(v)
                cell.setData(Qt.ItemDataRole.UserRole, it["id"])
                self.deck.setItem(i, j, cell)
        t = self.theme
        fc = r.forecast(14)
        self.forecast.set_colors(t.series[0], t.chart_muted, t.chart_grid, t.chart_text)
        self.forecast.set_data(["today"] + [f"+{d}" for d in range(1, 14)], fc, fmt=lambda v: f"{v:.0f} cards")
        logs = r.log(200)
        self.log.setRowCount(len(logs))
        for i, lg in enumerate(logs):
            for j, v in enumerate([f"{lg['reviewed_at']:%d %b %H:%M}", lg["front"][:120].replace("\n", " "),
                                   str(lg["grade"]), f"{lg['interval_after']:.1f}"]):
                self.log.setItem(i, j, QTableWidgetItem(v))
        self._fill_suggestions()

    def on_theme_changed(self) -> None:
        self.mark_stale()  # repaint charts with the new palette (only refreshes now if visible)

    # ----------------------------------------------------------------- review
    def _show_card(self) -> None:
        clear_layout(self.card.body)
        if not self.queue:
            self.card.add(label("Nothing due right now 🎉", "h2"))
            self.card.add(label("Add cards from lessons (“Add to revision”), quiz questions you got wrong, notes, or the "
                                "Deck tab. Cards reappear here on their due date.", "muted", wrap=True))
            return
        it = self.queue[0]
        self.showing_answer = False
        head = QHBoxLayout()
        head.addWidget(pill(it["item_type"], "accent"))
        head.addWidget(label(f"{len(self.queue)} card(s) due", "faint"))
        head.addStretch(1)
        self.card.add(head)
        front = MarkdownView(self.ctx, auto_height=True)
        front.set_markdown(it["front"])
        self.card.add(front)
        self.answer_holder = QVBoxLayout()
        self.card.add(self.answer_holder)
        self.card.add(button("Show answer", variant="primary", on_click=self._reveal))

    def _reveal(self) -> None:
        if not self.queue or self.showing_answer:
            return
        self.showing_answer = True
        it = self.queue[0]
        back = MarkdownView(self.ctx, auto_height=True)
        back.set_markdown(it["back"] or "_No answer stored – grade how well you could explain it yourself._")
        self.answer_holder.addWidget(back)
        row = QHBoxLayout()
        for text, grade, tip in GRADES:
            b = button(text, variant="primary" if grade == 4 else None, tooltip=tip,
                       on_click=lambda _=False, g=grade: self._grade(g))
            row.addWidget(b)
        row.addStretch(1)
        self.answer_holder.addLayout(row)

    def _grade(self, grade: int) -> None:
        it = self.queue.pop(0)
        new = self.ctx.repos.revision.review(it["id"], grade)
        self.ctx.repos.activity.log("revision", str(it["id"]), section="revision", value=grade)
        self.ctx.toast(f"Next review in {new['interval_days']:.0f} day(s)", "info")
        self.ctx.bus.revision_changed.emit()

    # ------------------------------------------------------------------- deck
    def _add_card(self) -> None:
        front, back = self.new_front.text().strip(), self.new_back.text().strip()
        if not front:
            return
        self.ctx.repos.revision.add_item(front, back, item_type="custom")
        self.new_front.clear()
        self.new_back.clear()
        self.ctx.bus.revision_changed.emit()

    def _selected_id(self):
        row = self.deck.currentRow()
        return self.deck.item(row, 0).data(Qt.ItemDataRole.UserRole) if row >= 0 else None

    def _toggle_suspend(self) -> None:
        cid = self._selected_id()
        if cid is None:
            return
        item = next(i for i in self.ctx.repos.revision.all_items() if i["id"] == cid)
        self.ctx.repos.revision.set_suspended(cid, not item["suspended"])
        self.ctx.bus.revision_changed.emit()

    def _delete(self) -> None:
        cid = self._selected_id()
        if cid is not None:
            self.ctx.repos.revision.delete_item(cid)
            self.ctx.bus.revision_changed.emit()

    # ------------------------------------------------------------ suggestions
    def _fill_suggestions(self) -> None:
        c = self.ctx.curriculum
        clear_layout(self.suggest.body)
        self.suggest.add(label("Suggested revision topics (from your real data)", "h3"))
        weak = [(tid, s) for tid, s in self.ctx.repos.quiz.weak_topics(min_answers=2, threshold=70) if c.has_topic(tid)]
        diff = [tid for tid in self.ctx.repos.notes.difficult_topics() if c.has_topic(tid)]
        stale = []
        for p in self.ctx.repos.progress.all():
            if p["status"] == "completed" and p["completed_at"] and c.has_topic(p["topic_id"]):
                from database.models import utcnow
                if utcnow() - p["completed_at"] > timedelta(days=14):
                    stale.append(p["topic_id"])
        rows = [(tid, f"quiz accuracy {s['percent']:.0f}%") for tid, s in weak[:6]]
        rows += [(tid, "you marked it difficult") for tid in diff[:6]]
        rows += [(tid, "completed over 2 weeks ago") for tid in stale[:6]]
        if not rows:
            self.suggest.add(label("No signals yet. Suggestions appear once you take quizzes, mark difficult topics or "
                                   "complete lessons.", "muted", wrap=True))
        for tid, why in rows:
            row = QHBoxLayout()
            row.addWidget(button(c.topic(tid).title, variant="link",
                                 on_click=lambda _=False, x=tid: self.ctx.navigate("learn", topic=x)), 1)
            row.addWidget(label(why, "faint"))
            row.addWidget(button("Card", variant="ghost", tooltip="Add a spaced-repetition card for this topic",
                                 on_click=lambda _=False, x=tid: self._card_for(x)))
            self.suggest.add(row)
        self.suggest.add(button("Ask the optional AI tutor for a revision plan (uses this data)", variant="ghost",
                                icon_name="mdi6.robot-happy-outline",
                                on_click=lambda: self.ctx.bus.tutor_requested.emit("revision_plan", progress_digest(self.ctx))))

    def _card_for(self, tid: str) -> None:
        t = self.ctx.curriculum.topic(tid)
        self.ctx.repos.revision.add_item(f"Explain “{t.title}” and when you would use it.", t.summary, item_type="topic",
                                         item_ref=tid, topic_id=tid)
        self.ctx.bus.revision_changed.emit()
        self.ctx.toast("Card added", "success")
