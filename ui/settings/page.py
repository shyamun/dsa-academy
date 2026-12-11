"""Settings: appearance, learning goals, sandbox limits, optional AI tutor, dependencies, data."""
from __future__ import annotations

import json
import platform
import sys

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices, QGuiApplication
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDoubleSpinBox, QFileDialog, QFormLayout, QFrame,
                               QHBoxLayout, QInputDialog, QLineEdit, QMessageBox, QScrollArea, QSlider, QSpinBox,
                               QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget, QHeaderView)

from config.settings import APP_NAME, APP_VERSION
from core import optional_deps
from core.ai_tutor import TutorClient, TutorError
from ui.base_page import BasePage, page_header
from ui.widgets.common import Callout, Card, button, label


class SettingsPage(BasePage):
    def __init__(self, ctx, spec):
        super().__init__(ctx, spec)
        s = ctx.settings
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        body = QWidget()
        col = QVBoxLayout(body)
        col.setContentsMargins(28, 22, 28, 28)
        col.setSpacing(14)
        col.addWidget(page_header("Settings", "Changes are saved immediately.", eyebrow="Preferences"))

        # appearance ---------------------------------------------------------
        card = Card()
        card.add(label("Appearance", "h3"))
        form = QFormLayout()
        self.theme_box = QComboBox()
        self.theme_box.addItems(["dark", "light"])
        self.theme_box.setCurrentText(s.theme)
        self.theme_box.currentTextChanged.connect(self._set_theme)
        form.addRow("Theme", self.theme_box)
        self.font_slider = QSlider(Qt.Orientation.Horizontal)
        self.font_slider.setRange(12, 18)
        self.font_slider.setValue(s.font_size)
        self.font_label = label(f"{s.font_size}px", "muted")
        frow = QHBoxLayout()
        frow.addWidget(self.font_slider, 1)
        frow.addWidget(self.font_label)
        self.font_slider.valueChanged.connect(lambda v: self.font_label.setText(f"{v}px"))
        self.font_slider.sliderReleased.connect(self._set_font)
        form.addRow("Base font size", frow)
        self.motion = QCheckBox("Reduce motion (no page transitions or progress animations)")
        self.motion.setChecked(s.reduce_motion)
        self.motion.toggled.connect(lambda v: ctx.settings_store.update(reduce_motion=v))
        form.addRow("", self.motion)
        card.add(form)
        col.addWidget(card)

        # learning -----------------------------------------------------------
        card = Card()
        card.add(label("Learning", "h3"))
        form = QFormLayout()
        self.goal = QSpinBox()
        self.goal.setRange(5, 600)
        self.goal.setSuffix(" min / day")
        self.goal.setValue(s.daily_goal_minutes)
        self.goal.valueChanged.connect(lambda v: ctx.settings_store.update(daily_goal_minutes=v))
        form.addRow("Daily study goal", self.goal)
        card.add(form)
        col.addWidget(card)

        # code execution -----------------------------------------------------
        card = Card()
        card.add(label("Code execution", "h3"))
        card.add(Callout(
            "Python code from the playground and exercises runs in a <b>separate process</b> with a time limit, "
            "a memory cap and a process-count cap (Windows Job Object), in a fresh temporary folder. "
            "<b>This is not a security sandbox:</b> the code runs with your Windows account's permissions and can "
            "read or write your files and use the network. Only run code you understand.", "warning"))
        form = QFormLayout()
        self.timeout = QSpinBox()
        self.timeout.setRange(1, 120)
        self.timeout.setSuffix(" s")
        self.timeout.setValue(s.sandbox_timeout_s)
        self.timeout.valueChanged.connect(lambda v: ctx.settings_store.update(sandbox_timeout_s=v))
        form.addRow("Python time limit", self.timeout)
        self.memory = QSpinBox()
        self.memory.setRange(128, 8192)
        self.memory.setSingleStep(128)
        self.memory.setSuffix(" MB")
        self.memory.setValue(s.sandbox_memory_mb)
        self.memory.valueChanged.connect(lambda v: ctx.settings_store.update(sandbox_memory_mb=v))
        form.addRow("Python memory cap", self.memory)
        card.add(form)
        col.addWidget(card)

        # AI tutor -----------------------------------------------------------
        card = Card()
        card.add(label("AI tutor (optional)", "h3"))
        card.add(label("The academy works fully without an AI tutor. If you enable one, AI answers are always "
                       "labelled as AI-generated. Text sent to an external API leaves your computer.", "muted", wrap=True))
        form = QFormLayout()
        self.provider = QComboBox()
        for key, text in (("none", "Off"), ("ollama", "Ollama (local, free)"),
                          ("openai_compatible", "OpenAI-compatible API"), ("anthropic", "Anthropic API")):
            self.provider.addItem(text, key)
        self.provider.setCurrentIndex(max(0, self.provider.findData(s.tutor_provider)))
        self.provider.currentIndexChanged.connect(self._save_tutor)
        form.addRow("Provider", self.provider)
        self.ollama_url = QLineEdit(s.ollama_url)
        self.ollama_model = QComboBox()
        self.ollama_model.setEditable(True)
        self.ollama_model.setCurrentText(s.ollama_model)
        orow = QHBoxLayout()
        orow.addWidget(self.ollama_model, 1)
        orow.addWidget(button("Detect models", variant="ghost", on_click=self._detect_ollama))
        form.addRow("Ollama URL", self.ollama_url)
        form.addRow("Ollama model", orow)
        self.api_base = QLineEdit(s.api_base_url)
        self.api_model = QLineEdit(s.api_model)
        self.api_model.setPlaceholderText("model id, e.g. as listed in your provider's docs")
        self.api_key_env = QLineEdit(s.api_key_env)
        form.addRow("API base URL (OpenAI-compatible)", self.api_base)
        form.addRow("API model", self.api_model)
        form.addRow("API key environment variable", self.api_key_env)
        self.temperature = QDoubleSpinBox()
        self.temperature.setRange(0.0, 1.5)
        self.temperature.setSingleStep(0.1)
        self.temperature.setValue(s.tutor_temperature)
        form.addRow("Temperature", self.temperature)
        for w in (self.ollama_url, self.api_base, self.api_model, self.api_key_env):
            w.editingFinished.connect(self._save_tutor)
        self.ollama_model.currentTextChanged.connect(lambda *_: self._save_tutor())
        self.temperature.valueChanged.connect(lambda *_: self._save_tutor())
        card.add(form)
        trow = QHBoxLayout()
        trow.addWidget(button("Test connection", on_click=self._test_tutor))
        self.tutor_status = label("", "muted", wrap=True)
        trow.addWidget(self.tutor_status, 1)
        card.add(trow)
        col.addWidget(card)

        # dependencies -------------------------------------------------------
        card = Card()
        card.add(label("Optional libraries", "h3"))
        card.add(label("Core features need none of these. Features that do will explain what to install.", "muted",
                       wrap=True))
        rows = optional_deps.status_table()
        table = QTableWidget(len(rows), 4)
        table.setHorizontalHeaderLabels(["Package", "Status", "Used for", "Install"])
        table.verticalHeader().setVisible(False)
        table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        for i, r in enumerate(rows):
            table.setItem(i, 0, QTableWidgetItem(r["package"]))
            st = QTableWidgetItem(f"✓ {r['version']}" if r["available"] else "not installed")
            st.setToolTip(r["note"])
            table.setItem(i, 1, st)
            table.setItem(i, 2, QTableWidgetItem(r["purpose"]))
            inst = QTableWidgetItem(r["install"])
            inst.setToolTip(r["install"] + ("\n" + r["note"] if r["note"] else ""))
            table.setItem(i, 3, inst)
        table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        table.setMinimumHeight(360)
        card.add(table)
        col.addWidget(card)

        # data ---------------------------------------------------------------
        card = Card()
        card.add(label("Your data", "h3"))
        card.add(label(f"All progress, notes and code history are stored locally in:\n{ctx.paths.data_dir}", "muted",
                       wrap=True, selectable=True))
        drow = QHBoxLayout()
        drow.addWidget(button("Open data folder", on_click=lambda: QDesktopServices.openUrl(
            QUrl.fromLocalFile(str(ctx.paths.data_dir)))))
        drow.addWidget(button("Back up database now", on_click=self._backup))
        drow.addWidget(button("Export progress (JSON)", on_click=self._export))
        drow.addStretch(1)
        drow.addWidget(button("Reset all progress…", variant="danger", on_click=self._reset))
        card.add(drow)
        col.addWidget(card)

        card = Card()
        card.add(label("About", "h3"))
        st = ctx.curriculum.stats()
        card.add(label(f"{APP_NAME} {APP_VERSION} · Python {sys.version.split()[0]} · {platform.platform()}\n"
                       f"Curriculum: {st['domains']} domains, {st['modules']} modules, {st['topics']} topics "
                       f"({st['lessons']} full lessons)", "muted", wrap=True, selectable=True))
        col.addWidget(card)
        col.addStretch(1)
        scroll.setWidget(body)
        outer.addWidget(scroll)

    # ----------------------------------------------------------- handlers
    def _set_theme(self, name: str) -> None:
        self.ctx.theme.set_theme(name)
        self.ctx.settings_store.update(theme=name)
        self.ctx.bus.theme_changed.emit(name)

    def _set_font(self) -> None:
        v = self.font_slider.value()
        self.ctx.settings_store.update(font_size=v)
        self.ctx.theme.set_font_size(v)

    def _save_tutor(self) -> None:
        self.ctx.settings_store.update(
            tutor_provider=self.provider.currentData(), ollama_url=self.ollama_url.text().strip(),
            ollama_model=self.ollama_model.currentText().strip(), api_base_url=self.api_base.text().strip(),
            api_model=self.api_model.text().strip(), api_key_env=self.api_key_env.text().strip() or "ACADEMY_LLM_API_KEY",
            tutor_temperature=float(self.temperature.value()))

    def _detect_ollama(self) -> None:
        self._save_tutor()
        client = TutorClient(self.ctx.settings)
        self.tutor_status.setText("Contacting Ollama…")

        def ok(models):
            current = self.ollama_model.currentText()
            self.ollama_model.clear()
            self.ollama_model.addItems(models)
            self.ollama_model.setCurrentText(current if current in models or not models else models[0])
            self.tutor_status.setText(f"Found {len(models)} local model(s)." if models else
                                      "Ollama is running but has no models. Run: ollama pull llama3.2")
        self.ctx.tasks.run(client.list_ollama_models, on_result=ok,
                           on_error=lambda m, _t: self.tutor_status.setText(m))

    def _test_tutor(self) -> None:
        self._save_tutor()
        client = TutorClient(self.ctx.settings)
        ok, why = client.configured()
        if not ok:
            self.tutor_status.setText(why)
            return
        self.tutor_status.setText(f"Testing {client.describe()}…")
        self.ctx.tasks.run(lambda: client.chat([{"role": "user", "content": "Reply with exactly: ready"}]),
                           on_result=lambda r: self.tutor_status.setText(f"✓ Connected. Model replied: {r[:80]}"),
                           on_error=lambda m, _t: self.tutor_status.setText(f"✗ {m}"))

    def _backup(self) -> None:
        path = self.ctx.db.backup_to(self.ctx.paths.backups_dir)
        self.ctx.toast(f"Backup written to {path.name}", "success")

    def _export(self) -> None:
        target, _ = QFileDialog.getSaveFileName(self, "Export progress", "academy-progress.json", "JSON (*.json)")
        if not target:
            return
        repos = self.ctx.repos
        data = {
            "progress": repos.progress.all(),
            "quiz_attempts": repos.quiz.attempts(10000),
            "notes": repos.notes.list_notes(limit=100000),
            "bookmarks": repos.notes.bookmarks(),
            "revision_items": repos.revision.all_items(),
            "experiments": repos.experiments.list(limit=100000),
        }
        with open(target, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, default=str)
        self.ctx.toast("Progress exported", "success")

    def _reset(self) -> None:
        text, ok = QInputDialog.getText(self, "Reset progress",
                                        "This deletes lesson progress, quiz history, activity and revision "
                                        "scheduling (notes and experiments are kept). A backup is made first.\n\n"
                                        "Type RESET to confirm:")
        if not ok or text.strip() != "RESET":
            return
        self.ctx.db.backup_to(self.ctx.paths.backups_dir)
        from sqlalchemy import delete
        from database.models import (LearningActivity, LessonProgress, QuestionResponse, QuizAttempt, RevisionItem,
                                     RevisionLog)
        with self.ctx.db.session() as s:
            for model in (QuestionResponse, QuizAttempt, LessonProgress, LearningActivity, RevisionLog, RevisionItem):
                s.execute(delete(model))
        self.ctx.bus.progress_changed.emit()
        self.ctx.bus.revision_changed.emit()
        QMessageBox.information(self, "Reset complete", "Progress was reset. A backup was saved first.")
