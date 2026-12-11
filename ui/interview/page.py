"""Interview preparation: question bank by category/level/kind, self-assessment, timed mock interviews, readiness."""
from __future__ import annotations

import random
import time
from collections import defaultdict

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QComboBox, QHBoxLayout, QHeaderView, QLineEdit, QListWidget, QListWidgetItem,
                               QPlainTextEdit, QScrollArea, QSpinBox, QSplitter, QTableWidget, QTableWidgetItem,
                               QTabWidget, QVBoxLayout, QWidget)

from exercises.interview_bank import CATEGORIES, KINDS, LEVELS, all_interview_questions, question_by_id
from ui.base_page import BasePage, page_header
from ui.widgets.common import Card, StatTile, button, clear_layout, label, level_pill, pill
from ui.widgets.markdown_view import MarkdownView

SELF_GRADES = [("Need review", 0.0, "danger"), ("Partly", 0.5, None), ("Nailed it", 1.0, "primary")]
MOCK_GRADES = [("0 · No idea", 0), ("1 · Partial", 1), ("2 · Good", 2), ("3 · Excellent", 3)]


class QuestionView(QWidget):
    """Shows one question with reveal, practice link, topic links, draft answer and self-assessment."""

    def __init__(self, ctx, *, self_assess: bool = True):
        super().__init__()
        self.ctx = ctx
        self.q: dict | None = None
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        body = QWidget()
        self.col = QVBoxLayout(body)
        self.col.setContentsMargins(4, 4, 8, 8)
        self.col.setAlignment(Qt.AlignmentFlag.AlignTop)
        scroll.setWidget(body)
        lay.addWidget(scroll)
        self.self_assess = self_assess

    def show_question(self, q: dict, *, reveal: bool = False) -> None:
        self.q = q
        clear_layout(self.col)
        meta = QHBoxLayout()
        meta.addWidget(pill(CATEGORIES[q["category"]], "accent"))
        meta.addWidget(pill(KINDS[q["kind"]], "info"))
        meta.addWidget(level_pill(q["level"]))
        meta.addStretch(1)
        self.col.addLayout(meta)
        self.col.addWidget(label(q["question"], "h2", wrap=True, selectable=True))
        self.draft = QPlainTextEdit()
        self.draft.setPlaceholderText("Answer out loud or type your answer here first – then reveal the model answer.")
        self.draft.setMaximumHeight(130)
        self.col.addWidget(self.draft)
        row = QHBoxLayout()
        self.reveal_btn = button("Reveal model answer", variant="primary", on_click=self.reveal)
        row.addWidget(self.reveal_btn)
        pr = q.get("practice") or {}
        if "python" in pr:
            row.addWidget(button("Practice in Python Playground", icon_name="mdi6.language-python",
                                 on_click=lambda: self.ctx.navigate("python", challenge=pr["python"])))
        row.addWidget(button("Save draft as note", variant="ghost", on_click=self._save_note))
        row.addStretch(1)
        self.col.addLayout(row)
        self.answer_box = QVBoxLayout()
        self.col.addLayout(self.answer_box)
        links = QHBoxLayout()
        links.addWidget(label("Study:", "faint"))
        c = self.ctx.curriculum
        for tid in q["topics"][:5]:
            if c.has_topic(tid):
                links.addWidget(button(c.topic(tid).title, variant="link",
                                       on_click=lambda _=False, x=tid: self.ctx.navigate("learn", topic=x)))
        links.addStretch(1)
        self.col.addLayout(links)
        if reveal:
            self.reveal()

    def reveal(self) -> None:
        if self.q is None or self.answer_box.count():
            return
        q = self.q
        md = MarkdownView(self.ctx, auto_height=True)
        text = q["answer"]
        if q["followups"]:
            text += "\n\n**Likely follow-ups:** " + " · ".join(q["followups"])
        md.set_markdown(text)
        card = Card()
        card.add(label("Model answer", "eyebrow"))
        card.add(md)
        self.answer_box.addWidget(card)
        if self.self_assess:
            row = QHBoxLayout()
            row.addWidget(label("How did you do?", "muted"))
            for text_, val, variant in SELF_GRADES:
                row.addWidget(button(text_, variant=variant, on_click=lambda _=False, v=val: self._assess(v)))
            row.addStretch(1)
            self.answer_box.addLayout(row)
        self.reveal_btn.setEnabled(False)

    def _assess(self, value: float) -> None:
        q = self.q
        self.ctx.repos.activity.log("interview_answer", q["id"], section="interview", value=value,
                                    meta={"category": q["category"], "level": q["level"]})
        if value < 0.5:
            if not self.ctx.repos.revision.has_item("interview", q["id"]):
                self.ctx.repos.revision.add_item(q["question"], q["answer"], item_type="interview", item_ref=q["id"],
                                                 topic_id=q["topics"][0] if q["topics"] else None)
                self.ctx.bus.revision_changed.emit()
            self.ctx.toast("Added to your revision deck", "info")
        else:
            self.ctx.toast("Self-assessment saved", "success")
        self.ctx.bus.activity_logged.emit()

    def _save_note(self) -> None:
        if self.q is None or not self.draft.toPlainText().strip():
            return
        q = self.q
        self.ctx.repos.notes.create_note(title=f"Interview: {q['question'][:80]}", body=self.draft.toPlainText(),
                                         kind="explanation", topic_id=q["topics"][0] if q["topics"] else None,
                                         tags=f"interview,{q['category']}")
        self.ctx.bus.notes_changed.emit()
        self.ctx.toast("Draft saved to Notes", "success")


class InterviewPage(BasePage):
    def __init__(self, ctx, spec):
        super().__init__(ctx, spec)
        self.questions = all_interview_questions()
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 18, 24, 12)
        root.addWidget(page_header(
            "Interview Preparation",
            f"{len(self.questions)} questions with model answers across {len(CATEGORIES)} areas – conceptual, coding, "
            "complexity analysis, approach comparisons and scenarios. Self-assess, practise in the Python Playground "
            "and run timed mock interviews.", eyebrow="Career"))
        self.tabs = QTabWidget()
        root.addWidget(self.tabs, 1)
        self.tabs.addTab(self._build_bank(), "Question bank")
        self.tabs.addTab(self._build_mock(), "Mock interview")
        self.tabs.addTab(self._build_readiness(), "Readiness & history")
        self.mock: dict | None = None
        self._timer = QTimer(self)
        self._timer.setInterval(1000)
        self._timer.timeout.connect(self._tick)
        ctx.bus.activity_logged.connect(self.mark_stale)

    # ----------------------------------------------------------------- bank
    def _build_bank(self) -> QWidget:
        w = QWidget()
        lay = QHBoxLayout(w)
        lay.setContentsMargins(0, 8, 0, 0)
        split = QSplitter(Qt.Orientation.Horizontal)
        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(0, 0, 0, 0)
        counts = defaultdict(int)
        for q in self.questions:
            counts[q["category"]] += 1
        self.f_cat = QComboBox()
        self.f_cat.addItem(f"All areas ({len(self.questions)})", None)
        for key, name in CATEGORIES.items():
            self.f_cat.addItem(f"{name} ({counts[key]})", key)
        self.f_level = QComboBox()
        self.f_level.addItem("All levels", None)
        for lv in LEVELS:
            self.f_level.addItem(lv.capitalize(), lv)
        self.f_kind = QComboBox()
        self.f_kind.addItem("All question types", None)
        for k, v in KINDS.items():
            self.f_kind.addItem(v, k)
        self.f_search = QLineEdit()
        self.f_search.setPlaceholderText("Search questions and answers…")
        self.f_search.setProperty("search", True)
        for wdg in (self.f_cat, self.f_level, self.f_kind):
            wdg.currentIndexChanged.connect(lambda *_: self._fill_list())
            ll.addWidget(wdg)
        self.f_search.textChanged.connect(lambda *_: self._fill_list())
        ll.addWidget(self.f_search)
        self.list = QListWidget()
        self.list.currentItemChanged.connect(
            lambda cur, _p: cur and self.view.show_question(question_by_id(cur.data(Qt.ItemDataRole.UserRole))))
        ll.addWidget(self.list, 1)
        self.list_info = label("", "faint")
        ll.addWidget(self.list_info)
        left.setMinimumWidth(320)
        split.addWidget(left)
        self.view = QuestionView(self.ctx)
        split.addWidget(self.view)
        split.setSizes([360, 900])
        lay.addWidget(split)
        return w

    def _fill_list(self) -> None:
        cat, lv, kind = self.f_cat.currentData(), self.f_level.currentData(), self.f_kind.currentData()
        text = self.f_search.text().strip().lower()
        graded = {r["ref_id"]: r["value"] for r in reversed(self.ctx.repos.activity.by_kind("interview_answer"))}
        self.list.blockSignals(True)
        self.list.clear()
        n = 0
        for q in self.questions:
            if (cat and q["category"] != cat) or (lv and q["level"] != lv) or (kind and q["kind"] != kind):
                continue
            if text and text not in (q["question"] + q["answer"]).lower():
                continue
            mark = {1.0: "✔ ", 0.5: "◐ ", 0.0: "✖ "}.get(graded.get(q["id"]), "   ")
            it = QListWidgetItem(f"{mark}{q['question']}")
            it.setToolTip(f"{CATEGORIES[q['category']]} · {KINDS[q['kind']]} · {q['level']}")
            it.setData(Qt.ItemDataRole.UserRole, q["id"])
            self.list.addItem(it)
            n += 1
        self.list.blockSignals(False)
        self.list_info.setText(f"{n} question(s) · ✔ nailed  ◐ partly  ✖ needs review")
        if n and self.view.q is None:
            self.list.setCurrentRow(0)

    # ----------------------------------------------------------------- mock
    def _build_mock(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 8, 0, 0)
        self.mock_setup = Card()
        self.mock_setup.add(label("Set up a mock interview", "h3"))
        self.mock_setup.add(label("Questions are drawn at random from the areas you tick. Answer each one before revealing "
                                  "the model answer, then grade yourself honestly from 0 to 3.", "muted", wrap=True))
        row = QHBoxLayout()
        self.m_cats = QListWidget()
        for key, name in CATEGORIES.items():
            it = QListWidgetItem(name)
            it.setData(Qt.ItemDataRole.UserRole, key)
            it.setFlags(it.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            it.setCheckState(Qt.CheckState.Checked if key in ("arrays", "hashing", "trees", "graphs")
                             else Qt.CheckState.Unchecked)
            self.m_cats.addItem(it)
        self.m_cats.setMaximumHeight(220)
        row.addWidget(self.m_cats, 2)
        opts = QVBoxLayout()
        self.m_level = QComboBox()
        self.m_level.addItem("Mixed levels", None)
        for lv in LEVELS:
            self.m_level.addItem(lv.capitalize(), lv)
        self.m_count = QSpinBox()
        self.m_count.setRange(3, 20)
        self.m_count.setValue(6)
        self.m_count.setPrefix("Questions: ")
        self.m_minutes = QSpinBox()
        self.m_minutes.setRange(1, 15)
        self.m_minutes.setValue(4)
        self.m_minutes.setPrefix("Minutes per question: ")
        for wdg in (self.m_level, self.m_count, self.m_minutes):
            opts.addWidget(wdg)
        opts.addWidget(button("Start mock interview", variant="primary", icon_name="mdi6.timer-outline",
                              icon_color="#FFFFFF", on_click=self.start_mock))
        opts.addStretch(1)
        row.addLayout(opts, 1)
        self.mock_setup.add(row)
        lay.addWidget(self.mock_setup)
        bar = QHBoxLayout()
        self.m_progress = label("", "h3")
        self.m_clock = label("", "stat")
        bar.addWidget(self.m_progress)
        bar.addStretch(1)
        bar.addWidget(self.m_clock)
        lay.addLayout(bar)
        self.m_view = QuestionView(self.ctx, self_assess=False)
        lay.addWidget(self.m_view, 1)
        self.m_grade_row = QHBoxLayout()
        lay.addLayout(self.m_grade_row)
        return w

    def start_mock(self) -> None:
        cats = [self.m_cats.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self.m_cats.count())
                if self.m_cats.item(i).checkState() == Qt.CheckState.Checked]
        lv = self.m_level.currentData()
        pool = [q for q in self.questions if q["category"] in cats and (lv is None or q["level"] == lv)]
        if not pool:
            self.ctx.toast("No questions match – tick more areas or choose mixed levels", "warning")
            return
        rng = random.Random(time.time_ns())
        picked = rng.sample(pool, min(self.m_count.value(), len(pool)))
        self.mock = {"questions": picked, "i": 0, "grades": [], "start": time.monotonic(),
                     "limit": self.m_minutes.value() * 60, "q_start": time.monotonic(), "cats": cats, "level": lv}
        self.mock_setup.setVisible(False)
        self._show_mock_question()
        self._timer.start()

    def _show_mock_question(self) -> None:
        m = self.mock
        q = m["questions"][m["i"]]
        m["q_start"] = time.monotonic()
        self.m_progress.setText(f"Question {m['i'] + 1} of {len(m['questions'])}")
        self.m_view.show_question(q)
        self.m_view.reveal_btn.clicked.connect(self._show_grades)
        clear_layout(self.m_grade_row)
        self._tick()

    def _show_grades(self) -> None:
        clear_layout(self.m_grade_row)
        self.m_grade_row.addWidget(label("Grade your answer:", "muted"))
        for text, g in MOCK_GRADES:
            self.m_grade_row.addWidget(button(text, variant="primary" if g == 2 else None,
                                              on_click=lambda _=False, v=g: self._grade(v)))
        self.m_grade_row.addStretch(1)
        self.m_grade_row.addWidget(button("End interview", variant="ghost", on_click=self._finish))

    def _tick(self) -> None:
        if not self.mock:
            return
        left = int(self.mock["limit"] - (time.monotonic() - self.mock["q_start"]))
        self.m_clock.setText(f"{max(left, 0) // 60}:{max(left, 0) % 60:02d}" if left > 0 else "time's up – wrap up")
        self.m_clock.setProperty("role", "stat" if left > 30 else "h3")

    def _grade(self, g: int) -> None:
        m = self.mock
        q = m["questions"][m["i"]]
        m["grades"].append((q, g, time.monotonic() - m["q_start"]))
        self.ctx.repos.activity.log("interview_answer", q["id"], section="interview", value=g / 3,
                                    meta={"category": q["category"], "level": q["level"], "mock": True})
        m["i"] += 1
        if m["i"] >= len(m["questions"]):
            self._finish()
        else:
            self._show_mock_question()

    def _finish(self) -> None:
        m, self.mock = self.mock, None
        self._timer.stop()
        clear_layout(self.m_grade_row)
        if not m or not m["grades"]:
            self.mock_setup.setVisible(True)
            return
        score = 100 * sum(g for _, g, _ in m["grades"]) / (3 * len(m["grades"]))
        minutes = (time.monotonic() - m["start"]) / 60
        by_cat = defaultdict(list)
        for q, g, _ in m["grades"]:
            by_cat[CATEGORIES[q["category"]]].append(g)
        self.ctx.repos.activity.log("mock_interview", "mock", section="interview", value=score,
                                    duration_s=int(minutes * 60),
                                    meta={"n": len(m["grades"]), "categories": m["cats"], "level": m["level"] or "mixed"})
        weak = [q for q, g, _ in m["grades"] if g <= 1]
        md = [f"# Mock interview result: {score:.0f} %", "",
              f"{len(m['grades'])} questions in {minutes:.1f} minutes.", "", "| Area | Average grade (0–3) |", "|---|---|"]
        md += [f"| {c} | {sum(v) / len(v):.1f} |" for c, v in sorted(by_cat.items())]
        if weak:
            md += ["", "## Review these", *[f"* {q['question']}" for q in weak]]
            for q in weak:
                if not self.ctx.repos.revision.has_item("interview", q["id"]):
                    self.ctx.repos.revision.add_item(q["question"], q["answer"], item_type="interview",
                                                     item_ref=q["id"], topic_id=q["topics"][0] if q["topics"] else None)
            self.ctx.bus.revision_changed.emit()
            md += ["", f"_{len(weak)} question(s) were added to your revision deck._"]
        self.m_progress.setText("Finished")
        self.m_clock.setText("")
        clear_layout(self.m_view.col)
        view = MarkdownView(self.ctx, auto_height=True)
        view.set_markdown("\n".join(md))
        self.m_view.col.addWidget(view)
        self.m_view.col.addWidget(button("New mock interview", variant="primary",
                                         on_click=lambda: self.mock_setup.setVisible(True)))
        self.ctx.bus.activity_logged.emit()

    # ------------------------------------------------------------ readiness
    def _build_readiness(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(0, 8, 0, 0)
        tiles = QHBoxLayout()
        self.t_assessed = StatTile("Questions self-assessed")
        self.t_ready = StatTile("Average self-grade")
        self.t_mocks = StatTile("Mock interviews")
        self.t_best = StatTile("Best mock score")
        for t in (self.t_assessed, self.t_ready, self.t_mocks, self.t_best):
            tiles.addWidget(t)
        lay.addLayout(tiles)
        lay.addWidget(label("Readiness by area (latest self-grade per question)", "h3"))
        self.ready_table = QTableWidget(0, 4)
        self.ready_table.setHorizontalHeaderLabels(["Area", "Questions", "Assessed", "Average grade"])
        self.ready_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.ready_table.verticalHeader().setVisible(False)
        lay.addWidget(self.ready_table, 1)
        lay.addWidget(label("Mock interview history", "h3"))
        self.mock_table = QTableWidget(0, 5)
        self.mock_table.setHorizontalHeaderLabels(["When", "Score", "Questions", "Minutes", "Areas"])
        self.mock_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.mock_table.verticalHeader().setVisible(False)
        lay.addWidget(self.mock_table, 1)
        return w

    def refresh(self) -> None:
        self._fill_list()
        answers = self.ctx.repos.activity.by_kind("interview_answer", 5000)
        latest: dict[str, dict] = {}
        for r in reversed(answers):                   # oldest → newest, so newest wins
            latest[r["ref_id"]] = r
        by_cat = defaultdict(list)
        for qid, r in latest.items():
            by_cat[r["meta"].get("category", "")].append(r["value"] or 0)
        totals = defaultdict(int)
        for q in self.questions:
            totals[q["category"]] += 1
        self.ready_table.setRowCount(len(CATEGORIES))
        for i, (key, name) in enumerate(CATEGORIES.items()):
            vals = by_cat.get(key, [])
            cells = [name, str(totals[key]), str(len(vals)), f"{100 * sum(vals) / len(vals):.0f} %" if vals else "–"]
            for j, v in enumerate(cells):
                self.ready_table.setItem(i, j, QTableWidgetItem(v))
        allv = [r["value"] or 0 for r in latest.values()]
        self.t_assessed.set(f"{len(latest)} / {len(self.questions)}")
        self.t_ready.set(f"{100 * sum(allv) / len(allv):.0f} %" if allv else "–")
        mocks = self.ctx.repos.activity.by_kind("mock_interview", 200)
        self.t_mocks.set(str(len(mocks)))
        self.t_best.set(f"{max(r['value'] or 0 for r in mocks):.0f} %" if mocks else "–")
        self.mock_table.setRowCount(len(mocks))
        for i, r in enumerate(mocks):
            meta = r["meta"]
            cells = [f"{r['ts']:%d %b %Y %H:%M}", f"{r['value'] or 0:.0f} %", str(meta.get("n", "")),
                     f"{(r['duration_s'] or 0) / 60:.1f}", ", ".join(CATEGORIES.get(c, c) for c in meta.get("categories", []))]
            for j, v in enumerate(cells):
                self.mock_table.setItem(i, j, QTableWidgetItem(v))

    def on_navigate(self, params: dict) -> None:
        qid = params.get("question")
        if qid and question_by_id(qid):
            self.tabs.setCurrentIndex(0)
            self.view.show_question(question_by_id(qid))
