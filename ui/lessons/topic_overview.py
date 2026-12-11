"""Topic page for topics whose full 23-section lesson is not authored yet.

It never pretends a lesson exists: it states the status honestly and lists the
real, working content already linked to the topic (visualisations, quizzes,
exercises, interview items).
"""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QScrollArea, QVBoxLayout, QWidget

from core.content_index import related
from ui.widgets.common import Callout, Card, button, label

from .topic_header import TopicHeader


class TopicOverview(QWidget):
    def __init__(self, ctx, topic_id: str, listed_as: str | None = None):
        super().__init__()
        self.ctx = ctx
        self.topic_id = topic_id
        c = ctx.curriculum
        topic = c.topic(topic_id)
        rel = related(ctx, topic_id)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        inner = QWidget()
        col = QVBoxLayout(inner)
        col.setContentsMargins(0, 0, 10, 24)
        col.setSpacing(14)
        self.header = TopicHeader(ctx, topic_id, has_lesson=False, tutor_context=lambda: topic.summary)
        col.addWidget(self.header)
        if listed_as:
            alias = c.topic(listed_as)
            col.addWidget(Callout(f"You opened “{alias.title}” from <i>{c.module(alias.module_id).title}</i>. "
                                  f"It is taught once, here, to avoid duplicate lessons.", "info"))
        col.addWidget(Callout(
            "<b>Full lesson not yet authored.</b> This topic is part of the curriculum and tracked in "
            "<i>CURRICULUM_TRACKER.md</i>, but its 23-section lesson has not been written yet. "
            "Everything listed below is real, working content already linked to it.", "warning"))

        about = Card()
        about.add(label("About this topic", "h3"))
        about.add(label(topic.summary or "No summary yet.", wrap=True))
        if topic.subtopics:
            about.add(label("Key subtopics: " + " · ".join(topic.subtopics), "muted", wrap=True))
        col.addWidget(about)

        sections = [
            ("viz", "Interactive visualisations", "mdi6.animation-play-outline",
             lambda i: self.ctx.navigate("visualizations", viz=i)),
            ("exercises", "Coding exercises", "mdi6.code-tags", lambda i: self.ctx.navigate("python", challenge=i)),
            ("interview", "Interview questions", "mdi6.account-tie-voice-outline",
             lambda i: self.ctx.navigate("interview", question=i)),
        ]
        any_content = False
        for key, title, ic, action in sections:
            items = rel.get(key, [])
            if not items:
                continue
            any_content = True
            card = Card()
            card.add(label(f"{title} ({len(items)})", "h3"))
            for item_id, text in items[:12]:
                b = button(text if len(text) < 110 else text[:107] + "…", variant="link", icon_name=ic,
                           icon_color=self.ctx.theme.theme.accent_text,
                           on_click=lambda _=False, i=item_id, a=action: a(i))
                card.add(b)
            col.addWidget(card)
        n_q = len(rel.get("questions", []))
        if n_q:
            any_content = True
            card = Card()
            card.add(label(f"Quiz ({n_q} questions)", "h3"))
            card.add(button("Take the topic quiz", variant="primary",
                            on_click=lambda: self.ctx.navigate("quizzes", topic=topic_id)))
            col.addWidget(card)
        if not any_content:
            col.addWidget(Callout("No interactive content is linked to this topic yet. You can still track it, "
                                  "take notes, add it to revision, or ask the optional AI tutor for an "
                                  "explanation (clearly marked as AI-generated).", "info"))

        nav = QHBoxLayout()
        prev_t = c.previous_topic(topic_id)
        next_t = c.next_topic(topic_id)
        if prev_t:
            nav.addWidget(button(f"← {prev_t.title}", variant="ghost",
                                 on_click=lambda: self.ctx.navigate("learn", topic=prev_t.id)))
        nav.addStretch(1)
        nxt_lesson = c.next_topic(topic_id, with_lesson=True)
        if nxt_lesson:
            nav.addWidget(button(f"Next full lesson: {nxt_lesson.title}", variant="ghost",
                                 on_click=lambda: self.ctx.navigate("learn", topic=nxt_lesson.id)))
        if next_t:
            nav.addWidget(button(f"{next_t.title} →", on_click=lambda: self.ctx.navigate("learn", topic=next_t.id)))
        col.addLayout(nav)
        col.addStretch(1)
        scroll.setWidget(inner)
        root.addWidget(scroll)
        ctx.repos.progress.open_topic(topic_id)
        ctx.repos.activity.log("topic_open", topic_id, section="learn", domain_id=topic.domain_id)

    def rerender(self) -> None:
        self.header.refresh()
