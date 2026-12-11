"""The 23-section lesson reader."""
from __future__ import annotations

import logging

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QListWidget, QListWidgetItem, QScrollArea, QVBoxLayout,
                               QWidget)

from core.content_index import related
from curriculum.lesson_loader import LESSON_SECTIONS, Lesson
from ui.widgets.common import Callout, Card, button, clear_layout, icon, label, pill
from ui.widgets.markdown_view import MarkdownView

from .topic_header import TopicHeader

log = logging.getLogger(__name__)


class SectionBlock(QFrame):
    def __init__(self, number: int, title: str):
        super().__init__()
        self.setProperty("card", True)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(22, 16, 22, 16)
        lay.setSpacing(8)
        head = QHBoxLayout()
        head.addWidget(label(f"{number:02d}", "eyebrow"))
        head.addWidget(label(title, "h2"), 1)
        lay.addLayout(head)
        self.content = QVBoxLayout()
        self.content.setSpacing(8)
        lay.addLayout(self.content)


class LessonReader(QWidget):
    def __init__(self, ctx, topic_id: str, lesson: Lesson):
        super().__init__()
        self.ctx = ctx
        self.topic_id = topic_id
        self.lesson = lesson
        self.related = related(ctx, topic_id)
        self.blocks: dict[str, SectionBlock] = {}
        self.views: list[MarkdownView] = []
        self._viewed: set[str] = set((ctx.repos.progress.get(topic_id) or {}).get("sections_viewed", []))
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(16)
        self.nav = QListWidget()
        self.nav.setProperty("nav", "sections")
        self.nav.setFixedWidth(236)
        self.nav.itemClicked.connect(self._jump)
        body.addWidget(self.nav)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        inner = QWidget()
        self.column = QVBoxLayout(inner)
        self.column.setContentsMargins(0, 0, 10, 24)
        self.column.setSpacing(14)
        self.header = TopicHeader(ctx, topic_id, has_lesson=True, minutes=lesson.minutes,
                                  tutor_context=self._tutor_text)
        self.column.addWidget(self.header)
        if lesson.prerequisite_ids:
            names = []
            for pid in lesson.prerequisite_ids:
                if ctx.curriculum.has_topic(pid):
                    names.append(f'<a href="topic:{pid}">{ctx.curriculum.topic(pid).title}</a>')
            if names:
                self.column.addWidget(Callout("Before this lesson: " + ", ".join(names), "info"))
        self.scroll.setWidget(inner)
        body.addWidget(self.scroll, 1)
        root.addLayout(body)

        for n, (key, title, _src) in enumerate(LESSON_SECTIONS, start=1):
            blk = SectionBlock(n, title)
            self.blocks[key] = blk
            self.column.addWidget(blk)
            item = QListWidgetItem(f"{n:02d}  {title}")
            item.setData(Qt.ItemDataRole.UserRole, key)
            self.nav.addItem(item)
        for title, content in lesson.extra_sections:
            blk = SectionBlock(len(self.blocks) + 1, title)
            self.column.addWidget(blk)
            self._add_markdown(blk, content)
        self.column.addWidget(self._footer())
        self.column.addStretch(1)
        self._mark_nav()
        self._pending = list(LESSON_SECTIONS)
        QTimer.singleShot(0, self._render_next)
        self._scroll_timer = QTimer(self)
        self._scroll_timer.setSingleShot(True)
        self._scroll_timer.setInterval(500)
        self._scroll_timer.timeout.connect(self._track_viewed)
        self.scroll.verticalScrollBar().valueChanged.connect(lambda *_: self._scroll_timer.start())
        ctx.repos.progress.open_topic(topic_id)
        ctx.repos.activity.log("lesson_open", topic_id, section="learn", domain_id=topic_id.split(".")[0])

    # ------------------------------------------------------------ rendering
    def _render_next(self) -> None:
        """Fill sections a few at a time so the page appears instantly."""
        for _ in range(4):
            if not self._pending:
                self._scroll_timer.start()
                return
            key, _title, src = self._pending.pop(0)
            try:
                self._fill(key, src)
            except Exception:
                log.exception("Section %s failed", key)
                self.blocks[key].content.addWidget(Callout("This section failed to render (see log).", "danger"))
        QTimer.singleShot(0, self._render_next)

    def _fill(self, key: str, src: str) -> None:
        blk = self.blocks[key]
        text = self.lesson.sections.get(key, "").strip()
        if key == "animations":
            if text:
                self._add_markdown(blk, text)
            self._fill_animations(blk)
        elif key == "quiz":
            if text:
                self._add_markdown(blk, text)
            self._fill_quiz(blk)
        elif key == "exercise":
            if text:
                self._add_markdown(blk, text)
            self._fill_exercises(blk)
        elif text:
            self._add_markdown(blk, text)
        else:
            blk.content.addWidget(label("This section has not been written for this lesson yet.", "faint"))

    def _add_markdown(self, blk: SectionBlock, text: str) -> None:
        view = MarkdownView(self.ctx, auto_height=True)
        view.default_link_handling = False
        view.run_time_hint_s = self.lesson.runtime_s
        view.link_activated.connect(self._on_link)
        view.set_markdown(text)
        blk.content.addWidget(view)
        self.views.append(view)

    def _fill_animations(self, blk: SectionBlock) -> None:
        ids = list(dict.fromkeys(self.lesson.visualizations + [v for v, _ in self.related.get("viz", [])]))
        try:
            from visualizations.registry import get_spec
        except Exception:
            get_spec = None
        shown = 0
        for vid in ids:
            spec = get_spec(vid) if get_spec else None
            if spec is None:
                continue
            shown += 1
            card = Card(flat=True, padding=12)
            row = QHBoxLayout()
            ic = label()
            ic.setPixmap(icon("mdi6.animation-play-outline", self.ctx.theme.theme.accent_text).pixmap(22, 22))
            row.addWidget(ic)
            col = QVBoxLayout()
            col.addWidget(label(spec.title, "h3"))
            col.addWidget(label(spec.description, "muted", wrap=True))
            row.addLayout(col, 1)
            holder = QVBoxLayout()
            run = button("Run here", variant="primary", icon_name="mdi6.play", icon_color="#FFFFFF")
            full = button("Open full screen", variant="ghost",
                          on_click=lambda _=False, v=vid: self.ctx.navigate("visualizations", viz=v))
            run.clicked.connect(lambda _=False, v=vid, h=holder, b=run: self._embed_viz(v, h, b))
            row.addWidget(run)
            row.addWidget(full)
            card.body.addLayout(row)
            card.body.addLayout(holder)
            blk.content.addWidget(card)
        if not shown:
            blk.content.addWidget(label("No interactive visualisation is linked to this lesson yet.", "faint"))

    def _embed_viz(self, viz_id: str, holder: QVBoxLayout, btn) -> None:
        from visualizations.registry import create_visualization
        btn.setEnabled(False)
        w = create_visualization(viz_id, self.ctx)
        w.setMinimumHeight(560)
        holder.addWidget(w)
        self.ctx.repos.activity.log("visualization", viz_id, section="learn")

    def _fill_quiz(self, blk: SectionBlock) -> None:
        qs = self.ctx.repos.quiz.questions(topic_ids=[self.topic_id], shuffle=True)
        if not qs:
            blk.content.addWidget(label("No quiz questions exist for this topic yet.", "faint"))
            return
        scores = self.ctx.repos.quiz.topic_scores().get(self.topic_id)
        info = f"{len(qs)} questions with instant feedback and explanations."
        if scores:
            info += f"  Your accuracy so far: {scores['percent']:.0f}% over {scores['total']} answers."
        blk.content.addWidget(label(info, "muted", wrap=True))
        holder = QVBoxLayout()
        start = button("Start quiz", variant="primary", icon_name="mdi6.play", icon_color="#FFFFFF")

        def go():
            from ui.quizzes.quiz_widget import QuizWidget
            start.hide()
            qw = QuizWidget(self.ctx, scope=f"topic:{self.topic_id}", mode="lesson")
            holder.addWidget(qw)
            qw.finished.connect(lambda *_: self.header.refresh())
            qw.start(self.ctx.repos.quiz.questions(topic_ids=[self.topic_id], shuffle=True))
        start.clicked.connect(go)
        blk.content.addWidget(start, 0, Qt.AlignmentFlag.AlignLeft)
        blk.content.addLayout(holder)

    def _fill_exercises(self, blk: SectionBlock) -> None:
        try:
            from exercises.python_challenges import CHALLENGE_BY_ID
        except Exception:
            CHALLENGE_BY_ID = {}
        ids = list(dict.fromkeys(self.lesson.exercises + [e for e, _ in self.related.get("exercises", [])]))
        best = self.ctx.repos.history.best_scores()
        shown = 0
        for eid in ids:
            ch = CHALLENGE_BY_ID.get(eid)
            if not ch:
                continue
            shown += 1
            card = Card(flat=True, padding=12)
            row = QHBoxLayout()
            col = QVBoxLayout()
            title_row = QHBoxLayout()
            title_row.addWidget(label(ch["title"], "h3"))
            title_row.addWidget(pill(ch.get("difficulty", "beginner").capitalize(), "neutral"))
            if best.get(eid, 0) >= 1.0:
                title_row.addWidget(pill("Solved", "success"))
            title_row.addStretch(1)
            col.addLayout(title_row)
            col.addWidget(label(ch["prompt"].split("\n")[0][:220], "muted", wrap=True))
            row.addLayout(col, 1)
            row.addWidget(button("Solve in Python Playground", variant="primary", icon_name="mdi6.code-tags",
                                 icon_color="#FFFFFF",
                                 on_click=lambda _=False, e=eid: self.ctx.navigate("python", challenge=e)))
            card.body.addLayout(row)
            blk.content.addWidget(card)
        if not shown:
            blk.content.addWidget(label("No auto-checked coding exercise is linked to this topic yet. "
                                        "Use the Mini Assignment below.", "faint", wrap=True))

    def _footer(self) -> QWidget:
        w = QWidget()
        row = QHBoxLayout(w)
        row.setContentsMargins(0, 6, 0, 0)
        c = self.ctx.curriculum
        prev_t = c.previous_topic(self.topic_id, with_lesson=True)
        next_t = c.next_topic(self.topic_id, with_lesson=True)
        if prev_t:
            row.addWidget(button(f"← {prev_t.title}", variant="ghost",
                                 on_click=lambda: self.ctx.navigate("learn", topic=prev_t.id)))
        row.addStretch(1)
        row.addWidget(button("Mark lesson complete", variant="primary", icon_name="mdi6.check",
                             icon_color="#FFFFFF", on_click=self._complete))
        if next_t:
            row.addWidget(button(f"Next lesson: {next_t.title} →",
                                 on_click=lambda: self.ctx.navigate("learn", topic=next_t.id)))
        return w

    # -------------------------------------------------------------- events
    def _complete(self) -> None:
        prog = self.ctx.repos.progress.get(self.topic_id) or {}
        if prog.get("status") != "completed":
            self.header._toggle_complete()

    def _jump(self, item: QListWidgetItem) -> None:
        key = item.data(Qt.ItemDataRole.UserRole)
        blk = self.blocks.get(key)
        if blk:
            self.scroll.verticalScrollBar().setValue(blk.y() - 6)

    def _on_link(self, scheme: str, target: str) -> None:
        if scheme == "topic":
            self.ctx.navigate("learn", topic=target)
        elif scheme == "viz":
            self.ctx.navigate("visualizations", viz=target)

    def _track_viewed(self) -> None:
        vp = self.scroll.viewport()
        top = self.scroll.verticalScrollBar().value()
        bottom = top + vp.height()
        new = False
        for key, blk in self.blocks.items():
            if key in self._viewed:
                continue
            y0, y1 = blk.y(), blk.y() + blk.height()
            visible = max(0, min(y1, bottom) - max(y0, top))
            if visible >= min(blk.height() * 0.6, vp.height() * 0.5):
                self._viewed.add(key)
                self.ctx.repos.progress.mark_section_viewed(self.topic_id, key, len(LESSON_SECTIONS))
                new = True
        if new:
            self._mark_nav()
            self.header.refresh()
            self.ctx.bus.progress_changed.emit()

    def _mark_nav(self) -> None:
        t = self.ctx.theme.theme
        for i in range(self.nav.count()):
            it = self.nav.item(i)
            key = it.data(Qt.ItemDataRole.UserRole)
            it.setIcon(icon("mdi6.check-circle" if key in self._viewed else "mdi6.circle-small",
                            t.success if key in self._viewed else t.text_faint))

    def _tutor_text(self) -> str:
        s = self.lesson.sections
        return "\n\n".join(s.get(k, "") for k in ("introduction", "explanation", "math", "derivation"))[:10000]

    def rerender(self) -> None:
        for v in self.views:
            v.rerender_if_needed()
        self.header.refresh()
        self._mark_nav()
