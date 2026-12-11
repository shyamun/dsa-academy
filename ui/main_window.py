"""Main window: sidebar navigation, header (breadcrumbs, search, theme), page stack."""
from __future__ import annotations

import logging
from itertools import groupby

from PySide6.QtCore import QEasingCurve, QPropertyAnimation, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import (QButtonGroup, QDialog, QFrame, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                               QListWidgetItem, QMainWindow, QPushButton, QScrollArea, QSplitter,
                               QStackedWidget, QVBoxLayout, QWidget)

from config.settings import APP_NAME, APP_VERSION
from core.logging_setup import add_error_listener
from core.navigation import SECTION_BY_ID, SECTIONS, NavigationController
from core.study_timer import StudyTimer

from .widgets.common import icon, label, tool_button
from .widgets.toast import ToastManager
from .widgets.wheel_guard import install_wheel_guard

log = logging.getLogger(__name__)

SIDEBAR_W, SIDEBAR_COLLAPSED_W = 252, 62


class Sidebar(QFrame):
    section_clicked = Signal(str)

    def __init__(self, ctx):
        super().__init__()
        self.ctx = ctx
        self.setObjectName("Sidebar")
        self.setFixedWidth(SIDEBAR_W)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(10, 14, 10, 10)
        outer.setSpacing(6)
        head = QHBoxLayout()
        head.setContentsMargins(6, 0, 0, 6)
        self.logo = QLabel()
        head.addWidget(self.logo)
        tbox = QVBoxLayout()
        tbox.setSpacing(0)
        self.title = QLabel("DSA Academy")
        self.title.setObjectName("AppTitle")
        self.subtitle = QLabel("Learn → Code → Practise")
        self.subtitle.setObjectName("AppSubtitle")
        tbox.addWidget(self.title)
        tbox.addWidget(self.subtitle)
        head.addLayout(tbox, 1)
        outer.addLayout(head)

        inner = QWidget()
        nav = QVBoxLayout(inner)
        nav.setContentsMargins(0, 0, 0, 0)
        nav.setSpacing(2)
        self.group = QButtonGroup(self)
        self.group.setExclusive(True)
        self.buttons: dict[str, QPushButton] = {}
        self.group_labels: list[QLabel] = []
        for group, specs in groupby(SECTIONS, key=lambda s: s.group):
            gl = QLabel(group.upper())
            gl.setProperty("navgroup", True)
            self.group_labels.append(gl)
            nav.addWidget(gl)
            for spec in specs:
                b = QPushButton(spec.title)
                b.setProperty("nav", True)
                b.setCheckable(True)
                b.setIconSize(QSize(18, 18))
                tip = spec.description + (f"   ({spec.shortcut})" if spec.shortcut else "")
                b.setToolTip(tip)
                b.setCursor(Qt.CursorShape.PointingHandCursor)
                b.clicked.connect(lambda _=False, sid=spec.id: self.section_clicked.emit(sid))
                self.group.addButton(b)
                self.buttons[spec.id] = b
                nav.addWidget(b)
        nav.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setWidget(inner)
        outer.addWidget(scroll, 1)

        self.collapse_btn = tool_button("mdi6.chevron-double-left", "Collapse sidebar (Ctrl+B)")
        outer.addWidget(self.collapse_btn, 0, Qt.AlignmentFlag.AlignLeft)
        self.collapsed = False
        self._anim_min = QPropertyAnimation(self, b"minimumWidth", self)
        self._anim_max = QPropertyAnimation(self, b"maximumWidth", self)
        for a in (self._anim_min, self._anim_max):
            a.setDuration(180)
            a.setEasingCurve(QEasingCurve.Type.OutCubic)
        self.apply_icons()

    def apply_icons(self) -> None:
        t = self.ctx.theme.theme
        for sid, b in self.buttons.items():
            b.setIcon(icon(SECTION_BY_ID[sid].icon, t.accent_text if b.isChecked() else t.text_muted))
        self.logo.setPixmap(icon("mdi6.school-outline", t.accent_text).pixmap(28, 28))
        self.collapse_btn.setIcon(icon("mdi6.chevron-double-right" if self.collapsed else "mdi6.chevron-double-left",
                                       t.text_muted))

    def set_current(self, section_id: str) -> None:
        b = self.buttons.get(section_id)
        if b:
            b.setChecked(True)
        self.apply_icons()

    def set_collapsed(self, collapsed: bool, animate: bool = True) -> None:
        self.collapsed = collapsed
        target = SIDEBAR_COLLAPSED_W if collapsed else SIDEBAR_W
        for sid, b in self.buttons.items():
            b.setText("" if collapsed else SECTION_BY_ID[sid].title)
        for gl in self.group_labels:
            gl.setVisible(not collapsed)
        self.title.setVisible(not collapsed)
        self.subtitle.setVisible(not collapsed)
        self.apply_icons()
        if not animate:
            self.setFixedWidth(target)
            return
        start = self.width()
        for a in (self._anim_min, self._anim_max):
            a.stop()
            a.setStartValue(start)
            a.setEndValue(target)
            a.start()


class Header(QFrame):
    def __init__(self, ctx):
        super().__init__()
        self.ctx = ctx
        self.setObjectName("Header")
        self.setFixedHeight(54)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(14, 8, 14, 8)
        lay.setSpacing(6)
        self.back_btn = tool_button("mdi6.arrow-left", "Back (Alt+Left)")
        self.fwd_btn = tool_button("mdi6.arrow-right", "Forward (Alt+Right)")
        lay.addWidget(self.back_btn)
        lay.addWidget(self.fwd_btn)
        lay.addSpacing(6)
        self.crumb_box = QHBoxLayout()
        self.crumb_box.setSpacing(2)
        lay.addLayout(self.crumb_box)
        lay.addStretch(1)
        self.search_btn = QPushButton("  Search topics, sections, notes…        Ctrl+K")
        self.search_btn.setObjectName("SearchLauncher")
        self.search_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.search_btn.setMinimumWidth(320)
        lay.addWidget(self.search_btn)
        lay.addSpacing(8)
        self.timer_label = QLabel("0 min studied")
        self.timer_label.setObjectName("SessionTimer")
        self.timer_label.setToolTip("Active study time this session (pauses when you are idle or away)")
        lay.addWidget(self.timer_label)
        self.tutor_btn = tool_button("mdi6.robot-happy-outline", "AI tutor panel (Ctrl+Shift+T) – optional",
                                     checkable=True)
        self.help_btn = tool_button("mdi6.keyboard-outline", "Keyboard shortcuts (F1)")
        self.theme_btn = tool_button("mdi6.weather-night", "Toggle dark/light theme (Ctrl+Shift+L)")
        for b in (self.tutor_btn, self.help_btn, self.theme_btn):
            lay.addWidget(b)

    def apply_icons(self) -> None:
        t = self.ctx.theme.theme
        c = t.text_muted
        self.back_btn.setIcon(icon("mdi6.arrow-left", c))
        self.fwd_btn.setIcon(icon("mdi6.arrow-right", c))
        self.tutor_btn.setIcon(icon("mdi6.robot-happy-outline", t.accent_text if self.tutor_btn.isChecked() else c))
        self.help_btn.setIcon(icon("mdi6.keyboard-outline", c))
        self.theme_btn.setIcon(icon("mdi6.white-balance-sunny" if t.is_dark else "mdi6.weather-night", c))
        self.search_btn.setIcon(icon("mdi6.magnify", c))

    def set_crumbs(self, crumbs: list) -> None:
        while self.crumb_box.count():
            item = self.crumb_box.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for i, (text, action) in enumerate(crumbs):
            if i:
                sep = QLabel("›")
                sep.setProperty("crumbsep", True)
                self.crumb_box.addWidget(sep)
            b = QPushButton(_elide(text, 46))
            b.setToolTip(text)
            last = i == len(crumbs) - 1
            b.setProperty("crumb", "last" if last else True)
            if action and not last:
                b.setCursor(Qt.CursorShape.PointingHandCursor)
                b.clicked.connect(action)
            else:
                b.setEnabled(not last or True)
            self.crumb_box.addWidget(b)


def _elide(text: str, n: int) -> str:
    return text if len(text) <= n else text[: n - 1] + "…"


class CommandPalette(QDialog):
    """Ctrl+K: fuzzy search across sections, topics and registered providers."""

    def __init__(self, window: "MainWindow"):
        super().__init__(window)
        self.window_ = window
        self.ctx = window.ctx
        self.setWindowTitle("Search")
        self.setModal(True)
        self.resize(660, 460)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 14, 14, 14)
        self.input = QLineEdit()
        self.input.setPlaceholderText("Search sections, topics, notes…")
        self.input.setProperty("search", True)
        self.list = QListWidget()
        lay.addWidget(self.input)
        lay.addWidget(self.list, 1)
        hint = label("↑↓ to move · Enter to open · Esc to close", "faint")
        lay.addWidget(hint)
        self.input.textChanged.connect(self._update)
        self.input.returnPressed.connect(self._activate_current)
        self.list.itemActivated.connect(self._activate)
        self.input.installEventFilter(self)
        self._actions: list = []
        self.ctx.theme.style_widget(self, force=True)
        self._update("")

    def eventFilter(self, obj, e):  # noqa: N802
        from PySide6.QtCore import QEvent
        if obj is self.input and e.type() == QEvent.Type.KeyPress:
            if e.key() in (Qt.Key.Key_Down, Qt.Key.Key_Up):
                row = self.list.currentRow() + (1 if e.key() == Qt.Key.Key_Down else -1)
                self.list.setCurrentRow(max(0, min(self.list.count() - 1, row)))
                return True
        return super().eventFilter(obj, e)

    def _update(self, text: str) -> None:
        self.list.clear()
        self._actions = []
        q = text.strip().lower()
        results = []
        for spec in SECTIONS:
            if not q or q in spec.title.lower() or q in spec.description.lower():
                results.append(("Section", spec.title, spec.description, spec.icon,
                                lambda s=spec.id: self.ctx.navigate(s)))
        if q:
            for hit in self.ctx.curriculum.search(q, limit=25):
                kind = {"topic": "Topic", "module": "Module", "domain": "Domain"}[hit.kind]
                if hit.kind == "topic":
                    act = lambda tid=hit.id: self.ctx.navigate("learn", topic=tid)
                elif hit.kind == "module":
                    act = lambda mid=hit.id: self.ctx.navigate("learn", module=mid)
                else:
                    act = lambda did=hit.id: self.ctx.navigate("learn", domain=did)
                results.append((kind, hit.title, hit.subtitle, "mdi6.book-outline", act))
            for provider in self.ctx.search_providers:
                try:
                    results.extend(provider(q))
                except Exception:
                    log.exception("Search provider failed")
        t = self.ctx.theme.theme
        for kind, title, sub, ic, act in results[:80]:
            item = QListWidgetItem(icon(ic, t.text_muted), f"{title}    ·  {kind}" + (f"  —  {sub}" if sub else ""))
            self.list.addItem(item)
            self._actions.append(act)
        if self.list.count():
            self.list.setCurrentRow(0)

    def _activate_current(self) -> None:
        item = self.list.currentItem()
        if item:
            self._activate(item)

    def _activate(self, item: QListWidgetItem) -> None:
        idx = self.list.row(item)
        self.accept()
        if 0 <= idx < len(self._actions):
            QTimer.singleShot(0, self._actions[idx])


SHORTCUTS_HELP = [
    ("Ctrl+K", "Search everything (command palette)"),
    ("Ctrl+1 … Ctrl+4", "Dashboard, Learn, Visualisations, Python"),
    ("Alt+Left / Alt+Right", "Back / forward"),
    ("Ctrl+B", "Collapse / expand the sidebar"),
    ("Ctrl+Shift+L", "Toggle dark / light theme"),
    ("Ctrl+Shift+T", "Toggle the optional AI tutor panel"),
    ("Ctrl+Enter / F5", "Run code in the Python Playground"),
    ("Ctrl+/", "Comment / uncomment lines in code editors"),
    ("Ctrl+S", "Save the current note"),
    ("Space / → / ←", "Play-pause / step forward / step back in visualisations (when focused)"),
    ("F1", "This help"),
]


class ShortcutsDialog(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.setWindowTitle("Keyboard shortcuts")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 18, 20, 18)
        lay.addWidget(label("Keyboard shortcuts", "h2"))
        for keys, desc in SHORTCUTS_HELP:
            row = QHBoxLayout()
            k = label(keys, "code")
            k.setMinimumWidth(170)
            row.addWidget(k)
            row.addWidget(label(desc, wrap=True), 1)
            lay.addLayout(row)
        lay.addWidget(label(f"{APP_NAME} {APP_VERSION}", "faint"))
        window.ctx.theme.style_widget(self, force=True)


class MainWindow(QMainWindow):
    def __init__(self, ctx):
        super().__init__()
        install_wheel_guard()               # wheel scrolls pages, never silently changes dropdowns/spin boxes/sliders
        from .widgets.smooth_scroll import install_smooth_scroll
        install_smooth_scroll(lambda: not ctx.settings.reduce_motion)
        self.setProperty("smoothScroll", True)   # opt this window's scroll areas into eased wheel scrolling
        self.ctx = ctx
        self.setWindowTitle(APP_NAME)
        self.resize(1440, 900)
        self.setMinimumSize(1060, 680)
        central = QWidget()
        central.setObjectName("Shell")
        h = QHBoxLayout(central)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(0)
        self.sidebar = Sidebar(ctx)
        h.addWidget(self.sidebar)
        right = QWidget()
        v = QVBoxLayout(right)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        self.header = Header(ctx)
        v.addWidget(self.header)
        self.splitter = QSplitter(Qt.Orientation.Horizontal)
        self.splitter.setChildrenCollapsible(False)
        self.stack = QStackedWidget()
        self.splitter.addWidget(self.stack)
        self.tutor_panel = None
        v.addWidget(self.splitter, 1)
        h.addWidget(right, 1)
        self.setCentralWidget(central)

        self.nav = NavigationController(ctx, self.stack)
        ctx.nav = self.nav
        self.toasts = ToastManager(self, ctx.theme, lambda: ctx.settings.reduce_motion)
        self.timer = StudyTimer(ctx)
        ctx.timer = self.timer

        # wiring --------------------------------------------------------------
        self.sidebar.section_clicked.connect(lambda sid: self.nav.navigate(sid))
        self.sidebar.collapse_btn.clicked.connect(self.toggle_sidebar)
        self.nav.section_changed.connect(self.sidebar.set_current)
        self.nav.crumbs_changed.connect(self.header.set_crumbs)
        self.nav.history_changed.connect(self._history_changed)
        self.header.back_btn.clicked.connect(self.nav.back)
        self.header.fwd_btn.clicked.connect(self.nav.forward)
        self.header.search_btn.clicked.connect(self.open_palette)
        self.header.theme_btn.clicked.connect(self.toggle_theme)
        self.header.help_btn.clicked.connect(lambda: ShortcutsDialog(self).exec())
        self.header.tutor_btn.toggled.connect(self.set_tutor_visible)
        ctx.bus.toast_requested.connect(self.toasts.show)
        ctx.bus.navigate_requested.connect(lambda sid, params: self.nav.navigate(sid, params))
        ctx.bus.tutor_requested.connect(self._tutor_requested)
        ctx.theme.theme_changed.connect(self._apply_shell_theme)
        self.timer.tick.connect(self._on_tick)
        add_error_listener(lambda msg: QTimer.singleShot(0, lambda: ctx.toast(f"Unexpected error: {msg}", "error")))
        self._install_shortcuts()

        self._apply_shell_theme()
        if ctx.settings.sidebar_collapsed:
            self.sidebar.set_collapsed(True, animate=False)
        start = ctx.settings.last_section if ctx.settings.last_section in SECTION_BY_ID else "dashboard"
        self.nav.navigate(start)
        self.timer.start()

    # ------------------------------------------------------------ actions
    def _install_shortcuts(self) -> None:
        def sc(seq, fn):
            s = QShortcut(QKeySequence(seq), self)
            s.setContext(Qt.ShortcutContext.ApplicationShortcut)
            s.activated.connect(fn)
        sc("Ctrl+K", self.open_palette)
        sc("Ctrl+B", self.toggle_sidebar)
        sc("Ctrl+Shift+L", self.toggle_theme)
        sc("Ctrl+Shift+T", lambda: self.header.tutor_btn.toggle())
        sc("Alt+Left", self.nav.back)
        sc("Alt+Right", self.nav.forward)
        sc("F1", lambda: ShortcutsDialog(self).exec())
        for spec in SECTIONS:
            if spec.shortcut:
                sc(spec.shortcut, lambda sid=spec.id: self.nav.navigate(sid))

    def open_palette(self) -> None:
        CommandPalette(self).exec()

    def toggle_sidebar(self) -> None:
        collapsed = not self.sidebar.collapsed
        self.sidebar.set_collapsed(collapsed, animate=not self.ctx.settings.reduce_motion)
        self.ctx.settings_store.update(sidebar_collapsed=collapsed)

    def toggle_theme(self) -> None:
        name = self.ctx.theme.toggle()
        self.ctx.settings_store.update(theme=name)
        self.ctx.bus.theme_changed.emit(name)

    def set_tutor_visible(self, visible: bool) -> None:
        if visible and self.tutor_panel is None:
            from ui.tutor.panel import TutorPanel
            self.tutor_panel = TutorPanel(self.ctx)
            self.splitter.addWidget(self.tutor_panel)
            self.splitter.setStretchFactor(0, 1)
            self.splitter.setSizes([max(600, self.width() - 700), 420])
        if self.tutor_panel is not None:
            self.ctx.theme.style_widget(self.tutor_panel)
            self.tutor_panel.setVisible(visible)
        self.header.apply_icons()

    def _tutor_requested(self, task: str, context: str) -> None:
        if not self.header.tutor_btn.isChecked():
            self.header.tutor_btn.setChecked(True)
        if self.tutor_panel is not None:
            self.tutor_panel.run_task(task, context)

    def _apply_shell_theme(self, *_args) -> None:
        qss = self.ctx.theme.shell_qss()
        self.sidebar.setStyleSheet(qss)
        self.header.setStyleSheet(qss)
        self.sidebar.apply_icons()
        self.header.apply_icons()
        if self.tutor_panel is not None and self.tutor_panel.isVisible():
            self.ctx.theme.style_widget(self.tutor_panel)
            self.tutor_panel.on_theme_changed()

    def _history_changed(self, can_back: bool, can_fwd: bool) -> None:
        self.header.back_btn.setEnabled(can_back)
        self.header.fwd_btn.setEnabled(can_fwd)

    def _on_tick(self, seconds: int) -> None:
        if seconds % 60 == 0 or seconds < 2:
            self.header.timer_label.setText(f"{seconds // 60} min studied")

    def closeEvent(self, e):  # noqa: N802
        try:
            self.timer.flush()
        finally:
            super().closeEvent(e)
