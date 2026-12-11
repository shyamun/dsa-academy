"""Progress Analytics – every number is computed from recorded learning activity."""
from __future__ import annotations

from datetime import datetime, timedelta

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import (QFrame, QGridLayout, QHBoxLayout, QHeaderView, QScrollArea, QSizePolicy, QTableWidget,
                               QTableWidgetItem, QToolTip, QVBoxLayout, QWidget)

from ui.base_page import BasePage, page_header
from ui.widgets.bar_chart import BarChart
from ui.widgets.common import Card, StatTile, fmt_duration, label
from core.navigation import SECTION_BY_ID


class Heatmap(QWidget):
    """GitHub-style calendar of activity per day (last 16 weeks), single-hue sequential scale."""

    def __init__(self, ctx):
        super().__init__()
        self.ctx = ctx
        self.data: dict = {}
        self.setMinimumHeight(150)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        self.setMouseTracking(True)
        self._cells: list = []

    def set_data(self, data: dict) -> None:
        self.data = data
        self.update()

    def paintEvent(self, _e):  # noqa: N802
        from core.theme_manager import SEQ_BLUE
        t = self.ctx.theme.theme
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        today = datetime.now().date()
        start = today - timedelta(days=today.weekday() + 7 * 15)
        size = min(16.0, (self.width() - 40) / 16 - 3)
        vmax = max(self.data.values(), default=0) or 1
        self._cells = []
        for w in range(16):
            for d in range(7):
                day = start + timedelta(days=7 * w + d)
                if day > today:
                    continue
                v = self.data.get(day, 0)
                if v == 0:
                    col = QColor(t.surface3)
                else:
                    col = QColor(SEQ_BLUE[min(len(SEQ_BLUE) - 1, 1 + int((len(SEQ_BLUE) - 2) * v / vmax))])
                r = QRectF(30 + w * (size + 3), 8 + d * (size + 3), size, size)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(col)
                p.drawRoundedRect(r, 3, 3)
                self._cells.append((r, day, v))
        p.setPen(QColor(t.text_muted))
        for d, name in ((0, "Mon"), (2, "Wed"), (4, "Fri")):
            p.drawText(QRectF(0, 8 + d * (size + 3) - 2, 28, size + 4), Qt.AlignmentFlag.AlignVCenter, name)

    def mouseMoveEvent(self, e):  # noqa: N802
        for r, day, v in self._cells:
            if r.contains(e.position()):
                QToolTip.showText(e.globalPosition().toPoint(), f"{day:%a %d %b}: {v} activity unit(s)", self)
                return
        QToolTip.hideText()


class AnalyticsPage(BasePage):
    def __init__(self, ctx, spec):
        super().__init__(ctx, spec)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        body = QWidget()
        col = QVBoxLayout(body)
        col.setContentsMargins(28, 22, 28, 28)
        col.setSpacing(14)
        col.addWidget(page_header("Progress Analytics", "Computed from your recorded activity – study time only counts "
                                                        "while you are actively using the app.", eyebrow="Insights"))
        grid = QGridLayout()
        grid.setSpacing(12)
        self.tiles = {k: StatTile(title) for k, title in (
            ("overall", "Curriculum completed"), ("lessons", "Topics completed"), ("modules", "Modules completed"),
            ("domains", "Domains completed"), ("time", "Total study time"), ("streak", "Learning streak"),
            ("quiz", "Quiz accuracy"), ("code", "Exercises solved"), ("revision", "Revision cards"),
            ("notes", "Notes"), ("bookmarks", "Bookmarks"))}
        for i, tile in enumerate(self.tiles.values()):
            grid.addWidget(tile, i // 6, i % 6)
        col.addLayout(grid)
        row = QHBoxLayout()
        c1 = Card()
        c1.add(label("Study minutes per day – last 30 days", "h3"))
        self.daily = BarChart(height=190)
        c1.add(self.daily)
        row.addWidget(c1, 3)
        c2 = Card()
        c2.add(label("Activity calendar – last 16 weeks", "h3"))
        self.heat = Heatmap(ctx)
        c2.add(self.heat)
        row.addWidget(c2, 2)
        col.addLayout(row)
        row2 = QHBoxLayout()
        c3 = Card()
        c3.add(label("Study time by section", "h3"))
        self.by_section = BarChart(height=190)
        c3.add(self.by_section)
        row2.addWidget(c3, 1)
        c4 = Card()
        c4.add(label("Quiz scores over time (%)", "h3"))
        self.quiz_trend = BarChart(height=190)
        c4.add(self.quiz_trend)
        row2.addWidget(c4, 1)
        col.addLayout(row2)
        c5 = Card()
        c5.add(label("Module progress", "h3"))
        self.modules = QTableWidget(0, 5)
        self.modules.setHorizontalHeaderLabels(["Domain", "Module", "Completed", "In progress", "Progress"])
        self.modules.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.modules.verticalHeader().setVisible(False)
        self.modules.setMinimumHeight(320)
        c5.add(self.modules)
        col.addWidget(c5)
        c6 = Card()
        c6.add(label("Topic mastery (topics you have studied or been quizzed on)", "h3"))
        self.mastery = QTableWidget(0, 5)
        self.mastery.setHorizontalHeaderLabels(["Topic", "Status", "Quiz accuracy", "Time studied", "Mastery"])
        self.mastery.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.mastery.verticalHeader().setVisible(False)
        self.mastery.setMinimumHeight(280)
        c6.add(self.mastery)
        col.addWidget(c6)
        c7 = Card()
        c7.add(label("Learning history", "h3"))
        self.history = QTableWidget(0, 3)
        self.history.setHorizontalHeaderLabels(["When", "Activity", "Item"])
        self.history.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.history.verticalHeader().setVisible(False)
        self.history.setMinimumHeight(260)
        c7.add(self.history)
        col.addWidget(c7)
        scroll.setWidget(body)
        outer.addWidget(scroll)

    def on_shown(self) -> None:
        self._stale = True
        super().on_shown()

    def on_theme_changed(self) -> None:
        self.mark_stale()  # repaint charts with the new palette (only refreshes now if visible)

    def refresh(self) -> None:
        ctx, c, t = self.ctx, self.ctx.curriculum, self.ctx.theme.theme
        r = ctx.repos
        summary = r.progress.summary(c)
        ov = summary["overall"]
        streak = r.activity.streaks()
        scores = r.quiz.topic_scores()
        answered = sum(s["total"] for s in scores.values())
        correct = sum(s["correct"] for s in scores.values())
        best = r.history.best_scores()
        solved = sum(1 for v in best.values() if v >= 1)
        self.tiles["overall"].set(f"{ov['percent']:.1f}%", f"{ov['completed']} of {ov['total']} topics")
        self.tiles["lessons"].set(str(ov["completed"]), f"{ov['in_progress']} in progress")
        self.tiles["modules"].set(str(summary["completed_modules"]), f"of {len(c.module_by_id)}")
        self.tiles["domains"].set(str(summary["completed_domains"]), f"of {len(c.domains)}")
        self.tiles["time"].set(fmt_duration(r.activity.total_study_seconds()), f"last 7 days: {fmt_duration(r.activity.total_study_seconds(7))}")
        self.tiles["streak"].set(f"{streak['current']} days", f"longest {streak['longest']} · {streak['active_days']} active days")
        self.tiles["quiz"].set(f"{100 * correct / answered:.0f}%" if answered else "–", f"{answered} answers")
        self.tiles["code"].set(str(solved), "all checks passed")
        rev = r.revision.stats()
        self.tiles["revision"].set(str(rev["total"]), f"{rev['due']} due now")
        self.tiles["notes"].set(str(r.notes.count_notes()))
        self.tiles["bookmarks"].set(str(len(r.notes.bookmarks())))
        days = r.activity.study_seconds_by_day(30)
        self.daily.set_colors(t.series[0], t.chart_muted, t.chart_grid, t.chart_text)
        self.daily.set_data([d.strftime("%d") for d, _ in days], [s / 60 for _, s in days], fmt=lambda v: f"{v:.0f} min")
        self.heat.set_data(r.activity.heatmap(16))
        secs = sorted(r.activity.study_seconds_by_section().items(), key=lambda kv: -kv[1])[:10]
        self.by_section.set_colors(t.series[2], t.chart_muted, t.chart_grid, t.chart_text)
        self.by_section.set_data([SECTION_BY_ID[s].title.split()[0] if s in SECTION_BY_ID else s for s, _ in secs],
                                 [v / 60 for _, v in secs], fmt=lambda v: f"{v:.0f} min")
        attempts = list(reversed(r.quiz.attempts(20)))
        self.quiz_trend.set_colors(t.series[1], t.chart_muted, t.chart_grid, t.chart_text)
        self.quiz_trend.set_data([a["finished_at"].strftime("%d/%m") for a in attempts], [a["percent"] for a in attempts],
                                 fmt=lambda v: f"{v:.0f}%")
        self.quiz_trend.empty_text = "No quizzes taken yet"
        mods = summary["modules"]
        self.modules.setRowCount(len(mods))
        for i, (mid, s) in enumerate(sorted(mods.items(), key=lambda kv: (-kv[1]["percent"], kv[0]))):
            m = c.module(mid)
            vals = [c.domain(m.domain_id).title, m.title, f"{s['completed']}/{s['total']}", str(s["in_progress"]),
                    f"{s['percent']:.0f}%"]
            for j, v in enumerate(vals):
                self.modules.setItem(i, j, QTableWidgetItem(v))
        prog = {p["topic_id"]: p for p in r.progress.all()}
        tids = [tid for tid in set(prog) | set(scores) if c.has_topic(tid)]
        rows = []
        for tid in tids:
            p = prog.get(tid, {})
            s = scores.get(tid)
            status = p.get("status", "not_started")
            acc = s["percent"] if s else None
            # mastery blends completion, quiz accuracy and engagement; shown with its inputs for transparency
            m = 0.5 * (100 if status == "completed" else p.get("percent", 0)) + 0.5 * (acc if acc is not None else 0)
            if acc is None:
                m = 100 if status == "completed" else p.get("percent", 0)
            rows.append((c.topic(tid).title, status.replace("_", " "), "–" if acc is None else f"{acc:.0f}%",
                         fmt_duration(p.get("time_spent_s", 0)), f"{m:.0f}"))
        rows.sort(key=lambda x: -float(x[4]))
        self.mastery.setRowCount(len(rows))
        for i, vals in enumerate(rows):
            for j, v in enumerate(vals):
                self.mastery.setItem(i, j, QTableWidgetItem(v))
        hist = r.activity.history(150)
        self.history.setRowCount(len(hist))
        for i, h in enumerate(hist):
            ref = h["ref_id"]
            name = c.topic(ref).title if c.has_topic(ref) else ref
            for j, v in enumerate([f"{h['ts']:%d %b %H:%M}", h["kind"].replace("_", " "), name]):
                self.history.setItem(i, j, QTableWidgetItem(v))
