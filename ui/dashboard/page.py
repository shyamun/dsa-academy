"""Dashboard: progress, streaks, study time and recommendations – all from real activity."""
from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QGridLayout, QHBoxLayout, QScrollArea, QVBoxLayout, QWidget

from ui.base_page import BasePage
from ui.widgets.bar_chart import BarChart
from ui.widgets.common import (Card, StatTile, button, clear_layout, fmt_duration, icon, label, level_pill, pill)
from ui.widgets.progress import AnimatedBar, ProgressRing

FLOW = [("LEARN", "learn"), ("VISUALIZE", "visualizations"), ("CODE", "python"), ("PRACTICE", "quizzes"),
        ("REVISE", "revision"), ("INTERVIEW", "interview")]


class DashboardPage(BasePage):
    def __init__(self, ctx, spec):
        super().__init__(ctx, spec)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        body = QWidget()
        self.col = QVBoxLayout(body)
        self.col.setContentsMargins(28, 22, 28, 28)
        self.col.setSpacing(16)
        scroll.setWidget(body)
        outer.addWidget(scroll)

        # header -------------------------------------------------------------
        head = QHBoxLayout()
        tcol = QVBoxLayout()
        tcol.setSpacing(2)
        self.greeting = label("", "h1")
        self.subline = label("", "muted")
        tcol.addWidget(self.greeting)
        tcol.addWidget(self.subline)
        head.addLayout(tcol, 1)
        self.streak_pill = pill("", "accent")
        head.addWidget(self.streak_pill, 0, Qt.AlignmentFlag.AlignBottom)
        self.col.addLayout(head)

        # flow stepper -------------------------------------------------------
        flow = QHBoxLayout()
        flow.setSpacing(4)
        for i, (word, section) in enumerate(FLOW):
            b = button(word, variant="chip", on_click=lambda _=False, s=section: ctx.navigate(s))
            b.setToolTip(f"Go to {section.replace('_', ' ').title()}")
            flow.addWidget(b)
            if i < len(FLOW) - 1:
                flow.addWidget(label("→", "faint"))
        flow.addStretch(1)
        self.col.addLayout(flow)

        # stat tiles ---------------------------------------------------------
        tiles = QGridLayout()
        tiles.setSpacing(14)
        ring_card = Card(padding=14)
        rl = QHBoxLayout()
        self.ring = ProgressRing(112, 10)
        rl.addWidget(self.ring)
        rcol = QVBoxLayout()
        rcol.addWidget(label("Curriculum progress", "muted"))
        self.ring_detail = label("", "faint", wrap=True)
        rcol.addWidget(self.ring_detail)
        rcol.addStretch(1)
        rl.addLayout(rcol, 1)
        ring_card.body.addLayout(rl)
        tiles.addWidget(ring_card, 0, 0, 1, 2)
        self.t_lessons = StatTile("Topics completed", icon_name="mdi6.check-decagram-outline")
        self.t_time = StatTile("Study time (7 days)", icon_name="mdi6.timer-outline")
        self.t_quiz = StatTile("Quiz accuracy", icon_name="mdi6.clipboard-check-outline")
        self.t_rev = StatTile("Revision due", icon_name="mdi6.cards-outline")
        for i, tile in enumerate((self.t_lessons, self.t_time, self.t_quiz, self.t_rev)):
            tiles.addWidget(tile, 0, 2 + i)
        for c in range(6):
            tiles.setColumnStretch(c, 1)
        self.col.addLayout(tiles)

        # middle row ---------------------------------------------------------
        mid = QHBoxLayout()
        mid.setSpacing(14)
        self.continue_card = Card()
        mid.addWidget(self.continue_card, 3)
        act_card = Card()
        act_card.add(label("Weekly activity (minutes of active study)", "h3"))
        self.week_chart = BarChart(height=170)
        act_card.add(self.week_chart)
        mid.addWidget(act_card, 2)
        self.col.addLayout(mid)

        # lower row ----------------------------------------------------------
        low = QHBoxLayout()
        low.setSpacing(14)
        self.domains_card = Card()
        low.addWidget(self.domains_card, 3)
        right = QVBoxLayout()
        right.setSpacing(14)
        self.weak_card = Card()
        self.quiz_card = Card()
        right.addWidget(self.weak_card)
        right.addWidget(self.quiz_card)
        right.addStretch(1)
        low.addLayout(right, 2)
        self.col.addLayout(low)
        self.col.addStretch(1)

        for sig in (ctx.bus.progress_changed, ctx.bus.quiz_completed, ctx.bus.revision_changed,
                    ctx.bus.marks_changed, ctx.bus.activity_logged):
            sig.connect(self.mark_stale)

    def on_shown(self) -> None:
        self._stale = True      # dashboard always reflects the latest activity
        super().on_shown()

    def on_theme_changed(self) -> None:
        self.refresh()

    # ---------------------------------------------------------------- data
    def refresh(self) -> None:
        ctx = self.ctx
        t = ctx.theme.theme
        repos = ctx.repos
        c = ctx.curriculum
        summary = repos.progress.summary(c)
        streaks = repos.activity.streaks()
        week = repos.activity.study_seconds_by_day(7)
        quiz_scores = repos.quiz.topic_scores()
        rev = repos.revision.stats()

        hour = datetime.now().hour
        part = "morning" if hour < 12 else "afternoon" if hour < 17 else "evening"
        self.greeting.setText(f"Good {part}")
        ov = summary["overall"]
        self.subline.setText(f"{datetime.now():%A, %d %B %Y} · {ov['completed']} of {ov['total']} topics completed · "
                             f"{summary['completed_modules']} modules and {summary['completed_domains']} domains finished")
        self.streak_pill.setText(f"🔥 {streaks['current']}-day streak · best {streaks['longest']}")

        self.ring.set_colors(t.surface3, t.accent, t.text, t.text_muted)
        self.ring.reduce_motion = ctx.settings.reduce_motion
        self.ring.set_caption("complete")
        self.ring.set_target(ov["percent"])
        self.ring_detail.setText(f"{ov['completed']} completed · {ov['in_progress']} in progress · "
                                 f"{ov['total'] - ov['completed'] - ov['in_progress']} not started\n"
                                 f"{len(c.lesson_topic_ids)} topics currently have full lessons")
        self.t_lessons.set(str(ov["completed"]), f"{ov['in_progress']} in progress")
        week_total = sum(s for _d, s in week)
        goal = ctx.settings.daily_goal_minutes
        today_min = week[-1][1] // 60
        self.t_time.set(fmt_duration(week_total), f"Today {today_min} / {goal} min goal")
        answered = sum(v["total"] for v in quiz_scores.values())
        correct = sum(v["correct"] for v in quiz_scores.values())
        self.t_quiz.set(f"{100 * correct / answered:.0f}%" if answered else "–",
                        f"{answered} questions answered" if answered else "No quizzes taken yet")
        self.t_rev.set(str(rev["due"]), f"{rev['total']} cards · {rev['reviewed_today']} reviewed today")

        self.week_chart.set_colors(t.series[0], t.chart_muted, t.chart_grid, t.chart_text)
        self.week_chart.set_data([d.strftime("%a") for d, _ in week], [s / 60 for _, s in week],
                                 fmt=lambda v: f"{v:.0f} min")
        self.week_chart.empty_text = "No study time recorded this week yet – time counts while you actively use the app"
        self._fill_continue(summary)
        self._fill_domains(summary)
        self._fill_weak(quiz_scores)
        self._fill_quizzes()

    def _fill_continue(self, summary) -> None:
        ctx, c, t = self.ctx, self.ctx.curriculum, self.ctx.theme.theme
        clear_layout(self.continue_card.body)
        card = self.continue_card
        recent = [r for r in ctx.repos.progress.recent(3) if c.has_topic(r["topic_id"]) and r["status"] != "completed"]
        if recent:
            r = recent[0]
            topic = c.topic(r["topic_id"])
            card.add(label("Continue where you left off", "eyebrow"))
            row = QHBoxLayout()
            col = QVBoxLayout()
            col.addWidget(label(topic.title, "h2"))
            col.addWidget(label(f"{c.domain(topic.domain_id).title} › {c.module(topic.module_id).title}", "muted"))
            bar = AnimatedBar(6)
            bar.set_colors(t.surface3, t.accent)
            bar.set_target(r["percent"])
            col.addWidget(bar)
            row.addLayout(col, 1)
            row.addWidget(button("Resume", variant="primary", icon_name="mdi6.play", icon_color="#FFFFFF",
                                 on_click=lambda: ctx.navigate("learn", topic=topic.id)))
            card.add(row)
        else:
            card.add(label("Start learning", "eyebrow"))
        statuses = ctx.repos.progress.statuses()
        nxt = []
        for tid in c.lesson_topic_ids:
            if statuses.get(tid) != "completed" and (not recent or tid != recent[0]["topic_id"]):
                nxt.append(c.topic(tid))
            if len(nxt) == 4:
                break
        if nxt:
            card.add(label("Recommended next lessons (in learning-path order)", "h3"))
            for topic in nxt:
                row = QHBoxLayout()
                row.addWidget(level_pill(topic.level))
                b = button(topic.title, variant="link", on_click=lambda _=False, tid=topic.id: ctx.navigate("learn", topic=tid))
                row.addWidget(b, 1)
                row.addWidget(label(c.domain(topic.domain_id).title, "faint"))
                card.add(row)
        card.add("stretch")

    def _fill_domains(self, summary) -> None:
        ctx, c, t = self.ctx, self.ctx.curriculum, self.ctx.theme.theme
        clear_layout(self.domains_card.body)
        self.domains_card.add(label("Domain progress", "h3"))
        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(8)
        for i, d in enumerate(c.domains):
            st = summary["domains"].get(d.id, {"completed": 0, "total": 0, "percent": 0})
            ic = label()
            ic.setPixmap(icon(d.icon, d.color).pixmap(18, 18))
            name = button(d.title, variant="link", on_click=lambda _=False, did=d.id: ctx.navigate("learn", domain=did))
            bar = AnimatedBar(6)
            bar.reduce_motion = ctx.settings.reduce_motion
            bar.set_colors(t.surface3, d.color)
            bar.set_target(st["percent"])
            grid.addWidget(ic, i, 0)
            grid.addWidget(name, i, 1)
            grid.addWidget(bar, i, 2)
            grid.addWidget(label(f"{st['completed']}/{st['total']}", "faint"), i, 3)
        grid.setColumnStretch(2, 1)
        self.domains_card.add(grid)

    def _fill_weak(self, quiz_scores) -> None:
        ctx, c = self.ctx, self.ctx.curriculum
        clear_layout(self.weak_card.body)
        self.weak_card.add(label("Needs attention", "h3"))
        weak = [(tid, sc) for tid, sc in ctx.repos.quiz.weak_topics(min_answers=3, threshold=60) if c.has_topic(tid)]
        difficult = [tid for tid in ctx.repos.notes.difficult_topics() if c.has_topic(tid)]
        if not weak and not difficult:
            self.weak_card.add(label("Nothing flagged yet. Weak topics appear here when your quiz accuracy on a "
                                     "topic drops below 60%, or when you mark a topic as difficult.", "muted", wrap=True))
            return
        for tid, sc in weak[:5]:
            row = QHBoxLayout()
            row.addWidget(pill(f"{sc['percent']:.0f}%", "danger"))
            row.addWidget(button(c.topic(tid).title, variant="link",
                                 on_click=lambda _=False, x=tid: ctx.navigate("learn", topic=x)), 1)
            self.weak_card.add(row)
        for tid in difficult[:5]:
            row = QHBoxLayout()
            row.addWidget(pill("difficult", "warning"))
            row.addWidget(button(c.topic(tid).title, variant="link",
                                 on_click=lambda _=False, x=tid: ctx.navigate("learn", topic=x)), 1)
            self.weak_card.add(row)

    def _fill_quizzes(self) -> None:
        ctx = self.ctx
        clear_layout(self.quiz_card.body)
        self.quiz_card.add(label("Recent assessments", "h3"))
        attempts = ctx.repos.quiz.attempts(5)
        if not attempts:
            self.quiz_card.add(label("No quizzes yet.", "muted"))
            self.quiz_card.add(button("Take a quiz", variant="primary", on_click=lambda: ctx.navigate("quizzes")))
            return
        for a in attempts:
            row = QHBoxLayout()
            scope = a["scope"].split(":", 1)[-1]
            name = ctx.curriculum.topic(scope).title if ctx.curriculum.has_topic(scope) else scope.replace("_", " ")
            row.addWidget(label(name, wrap=True), 1)
            kind = "success" if a["percent"] >= 80 else "warning" if a["percent"] >= 50 else "danger"
            row.addWidget(pill(f"{a['correct']}/{a['total']}", kind))
            self.quiz_card.add(row)
