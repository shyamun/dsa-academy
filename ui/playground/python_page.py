"""Python Playground: editor, sandboxed runner, samples, auto-checked challenges, history."""
from __future__ import annotations

import difflib
import html
import threading

from PySide6.QtCore import Qt
from PySide6.QtGui import QGuiApplication, QImage, QPixmap
from PySide6.QtWidgets import (QComboBox, QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
                               QPlainTextEdit, QScrollArea, QSplitter, QTabWidget, QTableWidget, QTableWidgetItem,
                               QTextEdit, QVBoxLayout, QWidget, QHeaderView)

from core.sandbox import normalise_output, run_python, run_tests
from exercises.python_challenges import CHALLENGE_BY_ID, CHALLENGES, build_harness
from exercises.python_samples import SAMPLES
from exercises.timeout_feedback import timeout_report
from ui.base_page import BasePage
from ui.widgets.code_editor import CodeEditor
from ui.widgets.common import Callout, button, clear_layout, label, pill, tool_button
from ui.widgets.markdown_view import MarkdownView
from ui.widgets.progress import Spinner

ISOLATION_NOTE = ("Your code runs in a <b>separate Python process</b> (never inside this app) with a time limit, "
                  "a memory cap and a process cap, in a fresh temporary folder. <b>This is isolation, not a "
                  "security sandbox</b>: the code has your Windows account's permissions (files, network). "
                  "Only run code you understand.")

DEFAULT_CODE = '''# Welcome to the Python Playground.
# Ctrl+Enter or F5 runs the code in a separate, time-limited process.
numbers = [3, 1, 4, 1, 5, 9, 2, 6]
print("sorted:", sorted(numbers))
print("mean:", sum(numbers) / len(numbers))
'''


class PythonPlaygroundPage(BasePage):
    def __init__(self, ctx, spec):
        super().__init__(ctx, spec)
        self.challenge: dict | None = None
        self.original_code = DEFAULT_CODE
        self._cancel: threading.Event | None = None
        self._hint_index = 0
        self._attempted = False
        self._time_hint_s = 0.0           # longer time limit requested by the lesson the current code came from
        self._pending_time_hint_s = 0.0
        root = QHBoxLayout(self)
        root.setContentsMargins(18, 14, 18, 14)
        root.setSpacing(12)
        split = QSplitter(Qt.Orientation.Horizontal)
        root.addWidget(split)

        # ---------------------------------------------------------------- left
        left = QTabWidget()
        left.setMinimumWidth(270)
        self.samples = QListWidget()
        for cat, title, code in SAMPLES:
            it = QListWidgetItem(f"{title}")
            it.setToolTip(cat)
            it.setData(Qt.ItemDataRole.UserRole, (title, code))
            self.samples.addItem(it)
        self.samples.itemClicked.connect(lambda it: self.load_code(*it.data(Qt.ItemDataRole.UserRole)))
        left.addTab(self.samples, "Samples")
        chal = QWidget()
        cl = QVBoxLayout(chal)
        cl.setContentsMargins(0, 6, 0, 0)
        self.chal_filter = QComboBox()
        self.chal_filter.addItems(["All difficulties", "beginner", "intermediate", "advanced", "Unsolved"])
        self.chal_filter.currentTextChanged.connect(lambda *_: self._fill_challenges())
        cl.addWidget(self.chal_filter)
        self.chal_progress = label("", "faint")
        cl.addWidget(self.chal_progress)
        self.chal_list = QListWidget()
        self.chal_list.itemClicked.connect(lambda it: self.load_challenge(it.data(Qt.ItemDataRole.UserRole)))
        cl.addWidget(self.chal_list, 1)
        left.addTab(chal, "Challenges")
        self.history = QListWidget()
        self.history.itemClicked.connect(lambda it: self.load_code("From history", it.data(Qt.ItemDataRole.UserRole)))
        left.addTab(self.history, "History")
        self.left_tabs = left
        split.addWidget(left)

        # -------------------------------------------------------------- centre
        centre = QWidget()
        col = QVBoxLayout(centre)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(8)
        head = QHBoxLayout()
        self.title = label("Scratchpad", "h2")
        head.addWidget(self.title, 1)
        self.spinner = Spinner(20)
        head.addWidget(self.spinner)
        self.run_btn = button("Run", variant="primary", icon_name="mdi6.play", icon_color="#FFFFFF",
                              tooltip="Run (Ctrl+Enter / F5)", on_click=self.run)
        self.stop_btn = button("Stop", variant="danger", icon_name="mdi6.stop", on_click=self.stop)
        self.stop_btn.setEnabled(False)
        self.check_btn = button("Check solution", variant="primary", icon_name="mdi6.check-all",
                                icon_color="#FFFFFF", on_click=self.check_solution)
        head.addWidget(self.run_btn)
        head.addWidget(self.check_btn)
        head.addWidget(self.stop_btn)
        head.addWidget(tool_button("mdi6.restore", "Reset to the original code", on_click=self.reset))
        head.addWidget(tool_button("mdi6.content-copy", "Copy code",
                                   on_click=lambda: (QGuiApplication.clipboard().setText(self.editor.toPlainText()),
                                                     ctx.toast("Code copied", "success"))))
        head.addWidget(tool_button("mdi6.animation-play-outline", "Visualise execution step by step",
                                   on_click=self.visualise))
        head.addWidget(tool_button("mdi6.robot-happy-outline", "Ask the optional AI tutor to debug this code",
                                   on_click=self.ask_tutor))
        col.addLayout(head)

        self.challenge_box = QFrame()
        self.challenge_box.setProperty("card", True)
        cb = QVBoxLayout(self.challenge_box)
        cb.setContentsMargins(14, 10, 14, 10)
        self.challenge_md = MarkdownView(ctx, auto_height=True)
        cb.addWidget(self.challenge_md)
        hrow = QHBoxLayout()
        self.hint_btn = button("Show a hint", variant="ghost", icon_name="mdi6.lightbulb-outline", on_click=self.show_hint)
        self.solution_btn = button("Reveal solution", variant="ghost", icon_name="mdi6.eye-outline",
                                   on_click=self.reveal_solution)
        hrow.addWidget(self.hint_btn)
        hrow.addWidget(self.solution_btn)
        hrow.addStretch(1)
        cb.addLayout(hrow)
        self.hints_box = QVBoxLayout()
        cb.addLayout(self.hints_box)
        self.challenge_box.hide()
        col.addWidget(self.challenge_box)

        ed_split = QSplitter(Qt.Orientation.Vertical)
        self.editor = CodeEditor(ctx, "python")
        self.editor.setPlainText(DEFAULT_CODE)
        self.editor.run_requested.connect(self.run)
        ed_split.addWidget(self.editor)
        bottom = QWidget()
        bl = QVBoxLayout(bottom)
        bl.setContentsMargins(0, 6, 0, 0)
        srow = QHBoxLayout()
        srow.addWidget(label("stdin:", "muted"))
        self.stdin = QLineEdit()
        self.stdin.setPlaceholderText("Input passed to input() – use \\n to separate lines")
        srow.addWidget(self.stdin, 1)
        self.status = label("", "faint")
        srow.addWidget(self.status)
        bl.addLayout(srow)
        self.out_tabs = QTabWidget()
        self.console = QTextEdit()
        self.console.setReadOnly(True)
        self.console.setProperty("console", True)
        self.out_tabs.addTab(self.console, "Console")
        self.fig_area = QScrollArea()
        self.fig_area.setWidgetResizable(True)
        fig_inner = QWidget()
        self.fig_layout = QVBoxLayout(fig_inner)
        self.fig_area.setWidget(fig_inner)
        self.out_tabs.addTab(self.fig_area, "Figures")
        self.tests_table = QTableWidget(0, 3)
        self.tests_table.setHorizontalHeaderLabels(["Test", "Result", "Got / expected"])
        self.tests_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tests_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.tests_table.verticalHeader().setVisible(False)
        tests_tab = QWidget()
        tl = QVBoxLayout(tests_tab)
        tl.setContentsMargins(0, 4, 0, 0)
        self.timeout_note = Callout("", "warning")      # feature 12: explains a check that ran out of time
        self.timeout_note.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.timeout_note.hide()
        tl.addWidget(self.timeout_note)
        tl.addWidget(self.tests_table, 1)
        self.out_tabs.addTab(tests_tab, "Tests")
        self.diff_view = QTextEdit()
        self.diff_view.setReadOnly(True)
        self.out_tabs.addTab(self.diff_view, "Expected vs actual")
        bl.addWidget(self.out_tabs, 1)
        bl.addWidget(Callout(ISOLATION_NOTE, "warning"))
        ed_split.addWidget(bottom)
        ed_split.setSizes([460, 360])
        col.addWidget(ed_split, 1)
        split.addWidget(centre)
        split.setSizes([290, 1000])
        self.check_btn.hide()
        self._last_error = ""
        ctx.bus.python_time_hint.connect(self._set_pending_time_hint)
        ctx.bus.send_to_python_playground.connect(self._load_from_lesson)   # signal carries (code, title)
        self.on_theme_changed()

    # ------------------------------------------------------------ lifecycle
    def on_navigate(self, params: dict) -> None:
        if params.get("challenge") in CHALLENGE_BY_ID:
            self.load_challenge(params["challenge"])
            self.left_tabs.setCurrentIndex(1)

    def refresh(self) -> None:
        self._fill_challenges()
        self._fill_history()

    def on_theme_changed(self) -> None:
        self.editor.apply_theme()
        self.console.setFont(self.ctx.theme.code_qfont(self.ctx.theme.font_size - 1))
        self.spinner.set_color(self.ctx.theme.theme.accent)
        if self.challenge:
            self.challenge_md.rerender_if_needed()

    # --------------------------------------------------------------- lists
    def _fill_challenges(self) -> None:
        best = self.ctx.repos.history.best_scores()
        mode = self.chal_filter.currentText()
        self.chal_list.clear()
        solved = sum(1 for c in CHALLENGES if best.get(c["id"], 0) >= 1)
        self.chal_progress.setText(f"{solved} / {len(CHALLENGES)} solved")
        for c in CHALLENGES:
            done = best.get(c["id"], 0) >= 1
            if mode in ("beginner", "intermediate", "advanced") and c["difficulty"] != mode:
                continue
            if mode == "Unsolved" and done:
                continue
            it = QListWidgetItem(("✓ " if done else "○ ") + c["title"])
            it.setToolTip(f"{c['difficulty']} · {self.ctx.curriculum.topic(c['topic']).title}"
                          if self.ctx.curriculum.has_topic(c["topic"]) else c["difficulty"])
            it.setData(Qt.ItemDataRole.UserRole, c["id"])
            self.chal_list.addItem(it)

    def _fill_history(self) -> None:
        self.history.clear()
        for r in self.ctx.repos.history.runs("python", 60):
            first = next((ln for ln in r["code"].splitlines() if ln.strip() and not ln.startswith("#")), "(empty)")
            it = QListWidgetItem(f"{'✓' if r['ok'] else '✗'} {r['created_at']:%d %b %H:%M} · {first[:40]}")
            it.setData(Qt.ItemDataRole.UserRole, r["code"])
            it.setToolTip(r["output_preview"][:500])
            self.history.addItem(it)

    # -------------------------------------------------------------- loading
    def _set_pending_time_hint(self, seconds: float) -> None:
        self._pending_time_hint_s = max(0.0, float(seconds))

    def _load_from_lesson(self, code: str, title: str) -> None:
        self.load_code(title, code)
        self._time_hint_s, self._pending_time_hint_s = self._pending_time_hint_s, 0.0
        if self._time_hint_s > self.ctx.settings.sandbox_timeout_s:
            self.status.setText(f"This lesson example needs about {self._time_hint_s:.0f} s – the time limit is raised "
                                "to that for it.")

    def load_code(self, title: str, code: str) -> None:
        self._time_hint_s = 0.0
        self.challenge = None
        self.challenge_box.hide()
        self.check_btn.hide()
        self.title.setText(title)
        self.original_code = code
        self.editor.setPlainText(code)
        self.stdin.clear()

    def load_challenge(self, cid: str) -> None:
        c = CHALLENGE_BY_ID[cid]
        self._time_hint_s = 0.0
        self.challenge = c
        self._hint_index = 0
        self._attempted = False
        self.title.setText(f"Challenge · {c['title']}")
        mode = ("Your program's **printed output** must match the expected output exactly."
                if c["expected_output"] is not None else
                f"Hidden tests ({len(c['tests'])}) will call your code and compare results.")
        topic = self.ctx.curriculum.topic(c["topic"]).title if self.ctx.curriculum.has_topic(c["topic"]) else c["topic"]
        self.challenge_md.set_markdown(f"**{c['difficulty'].capitalize()} · {topic}**\n\n{c['prompt']}\n\n_{mode}_")
        clear_layout(self.hints_box)
        self.timeout_note.hide()
        self.tests_table.setRowCount(0)
        self.hint_btn.setEnabled(bool(c["hints"]))
        self.solution_btn.setEnabled(False)
        self.challenge_box.show()
        self.check_btn.show()
        self.original_code = c["starter"]
        self.editor.setPlainText(c["starter"])
        self.stdin.setText(c["stdin"].replace("\n", "\\n"))

    def reset(self) -> None:
        self.editor.setPlainText(self.original_code)

    def show_hint(self) -> None:
        if not self.challenge:
            return
        hints = self.challenge["hints"]
        if self._hint_index < len(hints):
            self.hints_box.addWidget(Callout(f"Hint {self._hint_index + 1}: {html.escape(hints[self._hint_index])}",
                                             "info"))
            self._hint_index += 1
        self.hint_btn.setEnabled(self._hint_index < len(hints))

    def reveal_solution(self) -> None:
        if not self.challenge:
            return
        c = self.challenge
        md = f"**Reference solution**\n\n```python\n{c['solution']}```"
        if c.get("explanation"):
            md += f"\n\n{c['explanation']}"
        view = MarkdownView(self.ctx, auto_height=True)
        view.set_markdown(md)
        self.hints_box.addWidget(view)
        self.solution_btn.setEnabled(False)

    # ------------------------------------------------------------- running
    def _limits(self) -> dict:
        s = self.ctx.settings
        return {"timeout_s": max(float(s.sandbox_timeout_s), self._time_hint_s), "memory_mb": s.sandbox_memory_mb,
                "mpl_cache": self.ctx.paths.cache_dir / "sandbox_mpl"}

    def _busy(self, busy: bool) -> None:
        self.run_btn.setEnabled(not busy)
        self.check_btn.setEnabled(not busy)
        self.stop_btn.setEnabled(busy)
        (self.spinner.start if busy else self.spinner.stop)()

    def run(self) -> None:
        if not self.run_btn.isEnabled():
            return
        code = self.editor.toPlainText()
        stdin = self.stdin.text().replace("\\n", "\n")
        self._busy(True)
        self.status.setText("Running…")
        self._cancel = threading.Event()
        cancel = self._cancel
        self.ctx.tasks.run(lambda: run_python(code, stdin=stdin, cancel=cancel, **self._limits()),
                           on_result=lambda r: self._show_run(code, r), on_error=self._task_error,
                           on_finished=lambda: self._busy(False))

    def stop(self) -> None:
        if self._cancel is not None:
            self._cancel.set()

    def _task_error(self, msg: str, _tb: str) -> None:
        self.console.setHtml(f"<pre style='color:{self.ctx.theme.theme.danger}'>{html.escape(msg)}</pre>")

    def _show_run(self, code: str, r, title: str = "") -> None:
        t = self.ctx.theme.theme
        parts = []
        if r.stdout:
            parts.append(f"<pre style='margin:0; color:{t.text}'>{html.escape(r.stdout)}</pre>")
        if r.stderr:
            parts.append(f"<pre style='margin:0; color:{t.danger}'>{html.escape(r.stderr)}</pre>")
        if r.truncated:
            parts.append(f"<p style='color:{t.warning}'>Output truncated for display.</p>")
        if not parts:
            parts.append(f"<p style='color:{t.text_muted}'>(no output)</p>")
        self.console.setHtml("".join(parts))
        self.status.setText(f"{r.summary()} · limits: {r.limits}")
        self._last_error = r.stderr
        clear_layout(self.fig_layout)
        for png in r.figures:
            img = QImage.fromData(png, "PNG")
            lab = QLabel()
            lab.setPixmap(QPixmap.fromImage(img))
            self.fig_layout.addWidget(lab)
        self.fig_layout.addStretch(1)
        self.out_tabs.setTabText(1, f"Figures ({len(r.figures)})" if r.figures else "Figures")
        if r.figures and not r.stderr:
            self.out_tabs.setCurrentIndex(1)
        else:
            self.out_tabs.setCurrentIndex(0)
        self.ctx.repos.history.add_run("python", code, r.ok, r.duration_ms, (r.stdout + r.stderr)[:2000], title)
        self.ctx.repos.activity.log("code_run", "python", section="python")
        self._fill_history()

    def check_solution(self) -> None:
        c = self.challenge
        if not c or not self.check_btn.isEnabled():
            return
        code = self.editor.toPlainText()
        self._busy(True)
        self.status.setText("Checking…")
        self._attempted = True
        self.solution_btn.setEnabled(True)
        limits = self._limits()
        if c["expected_output"] is not None:
            stdin = c["stdin"]
            self.ctx.tasks.run(lambda: run_python(code, stdin=stdin, **limits),
                               on_result=lambda r: self._show_output_check(code, r), on_error=self._task_error,
                               on_finished=lambda: self._busy(False))
        else:
            harness = build_harness(c)
            self.ctx.tasks.run(lambda: run_tests(code, harness, **limits),
                               on_result=lambda res: self._show_test_check(code, *res), on_error=self._task_error,
                               on_finished=lambda: self._busy(False))

    def _record(self, code: str, passed: bool, score: float, output: str, ms: int) -> None:
        c = self.challenge
        self.ctx.repos.history.add_submission(c["id"], code, passed, score, output, ms)
        self.ctx.repos.activity.log("exercise", c["id"], section="python", value=score,
                                    domain_id=c["topic"].split(".")[0])
        self.ctx.bus.exercise_submitted.emit(c["id"], passed)
        if passed:
            self.ctx.toast("All checks passed – challenge solved!", "success")
            if c.get("explanation"):
                self.hints_box.addWidget(Callout(html.escape(c["explanation"]), "success"))
        self._fill_challenges()

    def _show_timeout(self, code: str, r, results: list[dict]) -> str:
        """Show or hide the timeout explanation. Returns the status line prefix for a timed-out check."""
        if not r.timed_out:
            self.timeout_note.hide()
            return ""
        report = timeout_report(self.challenge, results, code, self._limits()["timeout_s"])
        self.timeout_note.setText(report.html)
        self.timeout_note.show()
        if report.slow_test is None:
            return "Ran out of time · "
        return f"Ran out of time on test {report.finished + 1} of {report.total} · "

    def _show_test_check(self, code: str, r, results: list[dict]) -> None:
        self._show_run(code, r, title=f"Check: {self.challenge['title']}")
        tests = [t[0] for t in self.challenge["tests"]]
        total = len(tests)
        passed = sum(1 for x in results if x.get("passed"))
        self.tests_table.setRowCount(max(total, len(results)))
        for i, x in enumerate(results):
            self.tests_table.setItem(i, 0, QTableWidgetItem(x["test"]))
            res = QTableWidgetItem("pass" if x["passed"] else "FAIL")
            res.setForeground(Qt.GlobalColor.green if x["passed"] else Qt.GlobalColor.red)
            self.tests_table.setItem(i, 1, res)
            took = f"  ·  {x['ms']} ms" if "ms" in x else ""
            self.tests_table.setItem(i, 2, QTableWidgetItem(
                (x["got"] if x["passed"] else f"got {x['got']}  ·  expected {x['expected']}") + took))
        prefix = self._show_timeout(code, r, results)
        if r.timed_out:
            for i in range(len(results), total):       # the running test, then the ones that never started
                self.tests_table.setItem(i, 0, QTableWidgetItem(tests[i]))
                res = QTableWidgetItem("TIMED OUT" if i == len(results) else "not run")
                res.setForeground(Qt.GlobalColor.darkYellow if i == len(results) else Qt.GlobalColor.gray)
                self.tests_table.setItem(i, 1, res)
                self.tests_table.setItem(i, 2, QTableWidgetItem(
                    "still running when the time limit was reached" if i == len(results) else ""))
        elif not results:
            self.tests_table.setRowCount(1)
            self.tests_table.setItem(0, 0, QTableWidgetItem("Your code raised an error before the tests ran – see Console."))
        self.out_tabs.setCurrentIndex(2)
        score = passed / total if total else 0.0
        self.status.setText(f"{prefix}{passed}/{total} tests passed · {r.summary()}")
        self._record(code, passed == total and total > 0, score, r.stdout + r.stderr, r.duration_ms)

    def _show_output_check(self, code: str, r) -> None:
        self._show_run(code, r, title=f"Check: {self.challenge['title']}")
        expected = normalise_output(self.challenge["expected_output"])
        got = normalise_output(r.stdout)
        ok = expected == got and not r.stderr.strip()
        t = self.ctx.theme.theme
        diff = difflib.unified_diff(expected.splitlines(), got.splitlines(), "expected", "your output", lineterm="")
        rows = []
        for line in diff:
            color = t.success if line.startswith("+") else t.danger if line.startswith("-") else t.text_muted
            rows.append(f"<span style='color:{color}'>{html.escape(line)}</span>")
        note = ""
        if r.timed_out:
            note = timeout_report(self.challenge, [], code, self._limits()["timeout_s"]).html
        self.diff_view.setHtml(
            (f"<p style='color:{t.warning}'>{note}</p>" if note else "") +
            f"<p><b>{'✓ Output matches exactly.' if ok else '✗ Output differs (- expected, + yours):'}</b></p>"
            f"<pre>{'<br/>'.join(rows) if rows else html.escape(got)}</pre>")
        self.out_tabs.setCurrentIndex(3)
        self.status.setText(("Output matches · " if ok else "Output differs · ") + r.summary())
        self._record(code, ok, 1.0 if ok else 0.0, r.stdout + r.stderr, r.duration_ms)

    # --------------------------------------------------------------- extras
    def visualise(self) -> None:
        self.ctx.navigate("visualizations", viz="python.execution", code=self.editor.toPlainText())

    def ask_tutor(self) -> None:
        ctx_text = f"```python\n{self.editor.toPlainText()}\n```"
        if self._last_error:
            ctx_text += f"\n\nError output:\n```\n{self._last_error[-3000:]}\n```"
        self.ctx.bus.tutor_requested.emit("debug_code", ctx_text)
