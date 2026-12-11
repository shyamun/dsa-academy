"""Reusable quiz runner: one question at a time, immediate feedback, explanation, retake."""
from __future__ import annotations

import time

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QButtonGroup, QCheckBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QRadioButton,
                               QVBoxLayout, QWidget)

from exercises.quiz_engine import check, correct_answer_text
from ui.widgets.common import Callout, button, clear_layout, label, pill
from ui.widgets.markdown_view import MarkdownView
from ui.widgets.progress import AnimatedBar

DIFF_PILL = {"beginner": "success", "intermediate": "info", "advanced": "warning"}


class QuizWidget(QWidget):
    """Runs a list of question dicts. Emits ``finished(summary)`` at the end."""

    finished = Signal(dict)

    def __init__(self, ctx, *, scope: str, mode: str = "practice", compact: bool = False):
        super().__init__()
        self.ctx = ctx
        self.scope = scope
        self.mode = mode
        self.compact = compact
        self.questions: list[dict] = []
        self.index = 0
        self.attempt_id: int | None = None
        self.results: list[bool] = []
        self._answered = False
        self._t0 = 0.0
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(10)
        top = QHBoxLayout()
        self.counter = label("", "muted")
        self.diff = pill("", "neutral")
        self.score_label = label("", "muted")
        top.addWidget(self.counter)
        top.addWidget(self.diff)
        top.addStretch(1)
        top.addWidget(self.score_label)
        lay.addLayout(top)
        self.bar = AnimatedBar(5)
        lay.addWidget(self.bar)
        self.prompt = MarkdownView(ctx, auto_height=True)
        lay.addWidget(self.prompt)
        self.answer_box = QVBoxLayout()
        self.answer_box.setSpacing(6)
        lay.addLayout(self.answer_box)
        self.feedback_box = QVBoxLayout()
        lay.addLayout(self.feedback_box)
        actions = QHBoxLayout()
        self.check_btn = button("Check answer", variant="primary", on_click=self._check)
        self.next_btn = button("Next question →", on_click=self._next)
        self.revise_btn = button("Add to revision", variant="ghost", icon_name="mdi6.cards-outline",
                                 on_click=self._add_revision)
        actions.addWidget(self.check_btn)
        actions.addWidget(self.next_btn)
        actions.addWidget(self.revise_btn)
        actions.addStretch(1)
        lay.addLayout(actions)
        self.summary_box = QVBoxLayout()
        lay.addLayout(self.summary_box)
        self._apply_bar_colors()

    def _apply_bar_colors(self) -> None:
        t = self.ctx.theme.theme
        self.bar.set_colors(t.surface3, t.accent)
        self.bar.reduce_motion = self.ctx.settings.reduce_motion

    # --------------------------------------------------------------- flow
    def start(self, questions: list[dict]) -> None:
        self.questions = list(questions)
        self.index = 0
        self.results = []
        clear_layout(self.summary_box)
        if not self.questions:
            self.prompt.set_markdown("_No questions available for this selection yet._")
            for w in (self.check_btn, self.next_btn, self.revise_btn):
                w.hide()
            return
        self.attempt_id = self.ctx.repos.quiz.start_attempt(self.scope, self.mode)
        self._show()

    def _show(self) -> None:
        q = self.questions[self.index]
        self._answered = False
        self._t0 = time.perf_counter()
        self.counter.setText(f"Question {self.index + 1} of {len(self.questions)}")
        self.diff.setText(q.get("difficulty", "").capitalize())
        self.diff.setProperty("pill", DIFF_PILL.get(q.get("difficulty"), "neutral"))
        self.diff.style().unpolish(self.diff)
        self.diff.style().polish(self.diff)
        self.score_label.setText(f"Score: {sum(self.results)}/{len(self.results)}" if self.results else "")
        self.bar.set_target(100 * self.index / len(self.questions))
        text = q["prompt"]
        if q.get("code"):
            lang = "python"
            text += f"\n\n```{lang}\n{q['code']}\n```"
        self.prompt.set_markdown(text)
        clear_layout(self.answer_box)
        clear_layout(self.feedback_box)
        self._inputs = []
        qtype = q["type"]
        if qtype in ("mcq", "truefalse") or (qtype == "code_output" and q.get("options")):
            group = QButtonGroup(self)
            for i, opt in enumerate(q["options"]):
                rb = QRadioButton(opt)
                rb.setCursor(Qt.CursorShape.PointingHandCursor)
                group.addButton(rb, i)
                self.answer_box.addWidget(rb)
                self._inputs.append(rb)
            self._group = group
        elif qtype == "multi":
            self.answer_box.addWidget(label("Select all that apply.", "faint"))
            for opt in q["options"]:
                cb = QCheckBox(opt)
                self.answer_box.addWidget(cb)
                self._inputs.append(cb)
        else:
            le = QLineEdit()
            le.setPlaceholderText("Type the exact output" if qtype == "code_output" else "Enter a number")
            le.returnPressed.connect(self._check)
            if qtype == "code_output":
                le.setFont(self.ctx.theme.code_qfont())
                self.answer_box.addWidget(label("Multi-line output: separate lines with \\n.", "faint"))
            self.answer_box.addWidget(le)
            self._inputs.append(le)
        self.check_btn.show()
        self.check_btn.setEnabled(True)
        self.next_btn.hide()
        self.revise_btn.hide()

    def _given(self) -> dict | None:
        q = self.questions[self.index]
        qtype = q["type"]
        if qtype in ("mcq",) or (qtype == "code_output" and q.get("options")):
            idx = self._group.checkedId()
            return None if idx < 0 else {"index": idx}
        if qtype == "truefalse":
            idx = self._group.checkedId()
            return None if idx < 0 else {"value": idx == 0}
        if qtype == "multi":
            return {"indices": [i for i, cb in enumerate(self._inputs) if cb.isChecked()]}
        text = self._inputs[0].text()
        if not text.strip():
            return None
        if qtype == "code_output":
            return {"text": text.replace("\\n", "\n")}
        return {"value": text}

    def _check(self) -> None:
        if self._answered:
            return
        given = self._given()
        if given is None:
            self.ctx.toast("Choose or type an answer first", "warning")
            return
        q = self.questions[self.index]
        ok = check(q, given)
        self._answered = True
        self.results.append(ok)
        elapsed = int((time.perf_counter() - self._t0) * 1000)
        if self.attempt_id is not None:
            self.ctx.repos.quiz.record_response(self.attempt_id, q, given, ok, elapsed)
        for w in self._inputs:
            w.setEnabled(False)
        verdict = "✅ Correct!" if ok else f"❌ Not quite. Correct answer: <b>{_esc(correct_answer_text(q))}</b>"
        self.feedback_box.addWidget(Callout(verdict, "success" if ok else "danger"))
        expl = MarkdownView(self.ctx, auto_height=True)
        expl.set_markdown("**Explanation.** " + q.get("explanation", ""))
        self.feedback_box.addWidget(expl)
        self.check_btn.hide()
        self.next_btn.setText("Next question →" if self.index + 1 < len(self.questions) else "See results")
        self.next_btn.show()
        self.revise_btn.setVisible(not self.ctx.repos.revision.has_item("question", q["id"]))
        self.score_label.setText(f"Score: {sum(self.results)}/{len(self.results)}")

    def _next(self) -> None:
        if self.index + 1 < len(self.questions):
            self.index += 1
            self._show()
        else:
            self._finish()

    def _add_revision(self) -> None:
        q = self.questions[self.index]
        back = f"Answer: {correct_answer_text(q)}\n\n{q.get('explanation', '')}"
        front = q["prompt"] + (f"\n\n```\n{q['code']}\n```" if q.get("code") else "")
        self.ctx.repos.revision.add_item(front, back, item_type="question", item_ref=q["id"],
                                         topic_id=q.get("topic_id"))
        self.ctx.bus.revision_changed.emit()
        self.revise_btn.hide()
        self.ctx.toast("Added to your revision deck", "success")

    def _finish(self) -> None:
        summary = self.ctx.repos.quiz.finish_attempt(self.attempt_id) if self.attempt_id else {}
        self.bar.set_target(100)
        clear_layout(self.answer_box)
        clear_layout(self.feedback_box)
        for w in (self.check_btn, self.next_btn, self.revise_btn):
            w.hide()
        pct = summary.get("percent", 0)
        self.counter.setText("Quiz complete")
        self.diff.setText("")
        self.prompt.set_markdown(
            f"### You scored {summary.get('correct', 0)} / {summary.get('total', 0)} ({pct:.0f}%)\n\n"
            + ("Excellent – this topic looks solid." if pct >= 80 else
               "Good progress. Review the explanations above and retake to lock it in." if pct >= 50 else
               "This topic needs another pass. Re-read the lesson, then retake the quiz."))
        retake = button("Retake quiz", variant="primary", icon_name="mdi6.refresh",
                        on_click=lambda: self.start(_reshuffle(self.questions)))
        self.summary_box.addWidget(retake, 0, Qt.AlignmentFlag.AlignLeft)
        self.ctx.repos.activity.log("quiz", self.scope, section="quizzes", value=pct,
                                    domain_id=self.scope.split(":", 1)[-1].split(".")[0])
        self.ctx.bus.quiz_completed.emit(self.scope, float(pct))
        self.ctx.bus.progress_changed.emit()
        self.finished.emit(summary)


def _reshuffle(qs: list[dict]) -> list[dict]:
    import random
    out = list(qs)
    random.shuffle(out)
    return out


def _esc(s: str) -> str:
    import html
    return html.escape(s).replace("\n", "<br/>")
