"""Theme tokens, Qt stylesheet generation and lazy per-widget restyling.

Performance note: calling ``QApplication.setStyleSheet`` after many widgets
exist re-polishes every widget (once per ancestor), which makes theme switches
take seconds. Instead the shell and each page get their *own* stylesheet, and
hidden pages are restyled lazily the next time they are shown
(:meth:`ThemeManager.style_widget`). Pop-ups (tooltips, menus, dialogs) are
covered by the application palette.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from PySide6.QtCore import QObject, Signal
from PySide6.QtGui import QColor, QFont, QPalette
from PySide6.QtWidgets import QApplication, QWidget

UI_FONT_FAMILIES = ["Segoe UI Variable Text", "Segoe UI", "Inter", "Helvetica Neue", "Arial"]
CODE_FONT_FAMILIES = ["Cascadia Code", "Cascadia Mono", "JetBrains Mono", "Consolas", "Courier New"]

# Validated categorical chart palettes (dataviz reference palette; checked against
# this app's dark card surface #171A21 and the white light surface).
SERIES_LIGHT = ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647")
SERIES_DARK = ("#338ced", "#e76624", "#00a888", "#d28e05", "#e24d8b", "#0aac23", "#9887ef", "#eb6263")
SEQ_BLUE = ("#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac", "#0e3d7e")
STATUS = {"good": "#0aac23", "warning": "#fbb315", "serious": "#f18a59", "critical": "#dc3c3d"}
MARKERS = ("o", "s", "^", "D", "v", "P", "X", "*")  # secondary encoding for >3 categories


@dataclass(frozen=True)
class Theme:
    name: str
    is_dark: bool
    bg: str
    sidebar: str
    surface: str
    surface2: str
    surface3: str
    border: str
    border_strong: str
    text: str
    text_muted: str
    text_faint: str
    accent: str
    accent_hover: str
    accent_text: str
    accent_soft: str
    on_accent: str
    success: str
    warning: str
    danger: str
    info: str
    code_bg: str
    selection: str
    chart_surface: str
    chart_text: str
    chart_muted: str
    chart_grid: str
    chart_axis: str
    diverging_mid: str
    series: tuple = field(default_factory=tuple)
    syntax: dict = field(default_factory=dict)

    def color(self, i: int) -> str:
        """Categorical colour for series ``i`` (fixed order, never cycled silently)."""
        return self.series[i % len(self.series)]


DARK = Theme(
    name="dark", is_dark=True,
    bg="#0F1115", sidebar="#12141A", surface="#171A21", surface2="#1D212A", surface3="#262B36",
    border="#272C37", border_strong="#3A4050",
    text="#E7EAF0", text_muted="#9AA3B2", text_faint="#7D8596",
    accent="#6D5DF6", accent_hover="#7E70FF", accent_text="#A99FFF",
    accent_soft="rgba(124, 108, 255, 0.18)", on_accent="#FFFFFF",
    success="#34D399", warning="#FBBF24", danger="#F87171", info="#38BDF8",
    code_bg="#12151B", selection="#3A3470",
    chart_surface="#171A21", chart_text="#EFEFEF", chart_muted="#9C9C9C",
    chart_grid="#2A2F3A", chart_axis="#4A505C", diverging_mid="#383838",
    series=SERIES_DARK,
    syntax={
        "keyword": "#C792EA", "builtin": "#82AAFF", "string": "#C3E88D", "number": "#F78C6C",
        "comment": "#7F889A", "function": "#82AAFF", "class": "#FFCB6B", "decorator": "#89DDFF",
        "operator": "#89DDFF", "self": "#F07178", "text": "#E7EAF0", "error": "#F87171",
        "line_number": "#5C6475", "current_line": "#1A1E27",
    },
)

LIGHT = Theme(
    name="light", is_dark=False,
    bg="#F5F6F8", sidebar="#FFFFFF", surface="#FFFFFF", surface2="#F1F3F6", surface3="#E6E9EF",
    border="#E2E5EB", border_strong="#C9CFD9",
    text="#1A1D24", text_muted="#5B6472", text_faint="#6B7484",
    accent="#5B4BDB", accent_hover="#4E3FC8", accent_text="#4A3BC4",
    accent_soft="rgba(91, 75, 219, 0.11)", on_accent="#FFFFFF",
    success="#047857", warning="#B45309", danger="#DC2626", info="#0369A1",
    code_bg="#F7F8FA", selection="#D9D4FF",
    chart_surface="#FFFFFF", chart_text="#191919", chart_muted="#666666",
    chart_grid="#E7E7E7", chart_axis="#C2C2C2", diverging_mid="#EFEFEF",
    series=SERIES_LIGHT,
    syntax={
        "keyword": "#8B2FC9", "builtin": "#0550AE", "string": "#0A7A35", "number": "#B45309",
        "comment": "#6A737D", "function": "#0550AE", "class": "#953800", "decorator": "#8250DF",
        "operator": "#24292F", "self": "#CF222E", "text": "#1A1D24", "error": "#DC2626",
        "line_number": "#9AA2AE", "current_line": "#F3F4F8",
    },
)

THEMES = {"dark": DARK, "light": LIGHT}


def _first_installed(families: list[str]) -> str:
    try:
        from PySide6.QtGui import QFontDatabase
        installed = set(QFontDatabase.families())
        for fam in families:
            if fam in installed:
                return fam
    except Exception:
        pass
    return families[-1]


def build_qss(t: Theme, fs: int, ui_font: str) -> str:
    """Stylesheet for pages/dialogs. Variants are selected via dynamic properties."""
    return f"""
QWidget {{ color: {t.text}; font-family: "{ui_font}"; font-size: {fs}px; }}
QWidget[page="true"], QWidget#PageRoot {{ background: {t.bg}; }}
QScrollArea, QScrollArea > QWidget > QWidget {{ background: transparent; border: none; }}
QFrame[card="true"] {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: 12px; }}
QFrame[card="true"][interactive="true"]:hover {{ background: {t.surface2}; border-color: {t.border_strong}; }}
QFrame[card="flat"] {{ background: {t.surface2}; border: none; border-radius: 10px; }}
QFrame[divider="true"] {{ background: {t.border}; border: none; max-height: 1px; min-height: 1px; }}
QLabel {{ background: transparent; }}
QLabel[role="display"] {{ font-size: {fs + 16}px; font-weight: 700; }}
QLabel[role="h1"] {{ font-size: {fs + 10}px; font-weight: 700; }}
QLabel[role="h2"] {{ font-size: {fs + 5}px; font-weight: 600; }}
QLabel[role="h3"] {{ font-size: {fs + 2}px; font-weight: 600; }}
QLabel[role="muted"] {{ color: {t.text_muted}; }}
QLabel[role="faint"] {{ color: {t.text_faint}; font-size: {fs - 1}px; }}
QLabel[role="eyebrow"] {{ color: {t.accent_text}; font-size: {fs - 2}px; font-weight: 700; }}
QLabel[role="stat"] {{ font-size: {fs + 12}px; font-weight: 700; }}
QLabel[role="code"] {{ font-family: "Cascadia Mono", Consolas, monospace; background: {t.code_bg};
    border: 1px solid {t.border}; border-radius: 6px; padding: 6px; }}
QLabel[role="link"] {{ color: {t.accent_text}; }}
QLabel[pill="neutral"] {{ background: {t.surface3}; color: {t.text_muted}; border-radius: 9px; padding: 2px 9px; font-size: {fs - 2}px; font-weight: 600; }}
QLabel[pill="accent"] {{ background: {t.accent_soft}; color: {t.accent_text}; border-radius: 9px; padding: 2px 9px; font-size: {fs - 2}px; font-weight: 600; }}
QLabel[pill="success"] {{ background: transparent; color: {t.success}; border: 1px solid {t.success}; border-radius: 9px; padding: 1px 8px; font-size: {fs - 2}px; font-weight: 600; }}
QLabel[pill="warning"] {{ background: transparent; color: {t.warning}; border: 1px solid {t.warning}; border-radius: 9px; padding: 1px 8px; font-size: {fs - 2}px; font-weight: 600; }}
QLabel[pill="danger"] {{ background: transparent; color: {t.danger}; border: 1px solid {t.danger}; border-radius: 9px; padding: 1px 8px; font-size: {fs - 2}px; font-weight: 600; }}
QLabel[pill="info"] {{ background: transparent; color: {t.info}; border: 1px solid {t.info}; border-radius: 9px; padding: 1px 8px; font-size: {fs - 2}px; font-weight: 600; }}
QLabel[callout="info"] {{ background: {t.surface2}; border: 1px solid {t.border}; border-radius: 8px; padding: 10px 12px; color: {t.text_muted}; }}
QLabel[callout="warning"] {{ background: {t.surface2}; border: 1px solid {t.warning}; border-radius: 8px; padding: 10px 12px; }}
QLabel[callout="danger"] {{ background: {t.surface2}; border: 1px solid {t.danger}; border-radius: 8px; padding: 10px 12px; }}
QLabel[callout="success"] {{ background: {t.surface2}; border: 1px solid {t.success}; border-radius: 8px; padding: 10px 12px; }}
QLabel[callout="ai"] {{ background: {t.surface2}; border: 1px dashed {t.accent_text}; border-radius: 8px; padding: 10px 12px; }}

QPushButton {{ background: {t.surface2}; border: 1px solid {t.border}; border-radius: 8px; padding: 6px 14px; min-height: 20px; }}
QPushButton:hover {{ background: {t.surface3}; border-color: {t.border_strong}; }}
QPushButton:pressed {{ background: {t.border}; }}
QPushButton:disabled {{ color: {t.text_faint}; background: {t.surface}; }}
QPushButton:checked {{ background: {t.accent_soft}; border-color: {t.accent}; color: {t.text}; }}
QPushButton[variant="primary"] {{ background: {t.accent}; color: {t.on_accent}; border: 1px solid {t.accent}; font-weight: 600; }}
QPushButton[variant="primary"]:hover {{ background: {t.accent_hover}; border-color: {t.accent_hover}; }}
QPushButton[variant="primary"]:disabled {{ background: {t.surface3}; border-color: {t.surface3}; color: {t.text_faint}; }}
QPushButton[variant="ghost"] {{ background: transparent; border: 1px solid transparent; }}
QPushButton[variant="ghost"]:hover {{ background: {t.surface2}; border-color: {t.border}; }}
QPushButton[variant="danger"] {{ background: transparent; color: {t.danger}; border: 1px solid {t.danger}; }}
QPushButton[variant="danger"]:hover {{ background: {t.surface2}; }}
QPushButton[variant="chip"] {{ background: {t.surface2}; border: 1px solid {t.border}; border-radius: 13px; padding: 3px 11px; font-size: {fs - 1}px; }}
QPushButton[variant="chip"]:checked {{ background: {t.accent_soft}; border-color: {t.accent}; color: {t.accent_text}; font-weight: 600; }}
QPushButton[variant="link"] {{ background: transparent; border: none; color: {t.accent_text}; padding: 2px 4px; text-align: left; }}
QPushButton[variant="link"]:hover {{ text-decoration: underline; }}
QToolButton {{ background: transparent; border: 1px solid transparent; border-radius: 7px; padding: 4px; }}
QToolButton:hover {{ background: {t.surface2}; border-color: {t.border}; }}
QToolButton:checked {{ background: {t.accent_soft}; border-color: {t.accent}; }}
QToolButton:disabled {{ color: {t.text_faint}; }}

QLineEdit, QPlainTextEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox, QDateEdit {{
    background: {t.surface}; border: 1px solid {t.border}; border-radius: 8px; padding: 5px 8px;
    selection-background-color: {t.selection}; selection-color: {t.text}; }}
QLineEdit:focus, QPlainTextEdit:focus, QTextEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QComboBox:focus {{ border-color: {t.accent}; }}
QLineEdit[search="true"] {{ border-radius: 17px; padding: 6px 14px; background: {t.surface2}; }}
QComboBox::drop-down {{ border: none; width: 22px; }}
QComboBox QAbstractItemView {{ background: {t.surface}; border: 1px solid {t.border}; selection-background-color: {t.accent_soft}; selection-color: {t.text}; outline: none; }}
QSpinBox::up-button, QSpinBox::down-button, QDoubleSpinBox::up-button, QDoubleSpinBox::down-button {{ width: 16px; border: none; }}

QScrollBar:vertical {{ background: transparent; width: 11px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {t.surface3}; border-radius: 4px; min-height: 32px; }}
QScrollBar::handle:vertical:hover {{ background: {t.border_strong}; }}
QScrollBar:horizontal {{ background: transparent; height: 11px; margin: 2px; }}
QScrollBar::handle:horizontal {{ background: {t.surface3}; border-radius: 4px; min-width: 32px; }}
QScrollBar::handle:horizontal:hover {{ background: {t.border_strong}; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: none; }}

QTabWidget::pane {{ border: none; background: transparent; }}
QTabBar {{ background: transparent; }}
QTabBar::tab {{ background: transparent; color: {t.text_muted}; padding: 8px 14px; border: none; border-bottom: 2px solid transparent; margin-right: 2px; }}
QTabBar::tab:selected {{ color: {t.text}; border-bottom: 2px solid {t.accent}; font-weight: 600; }}
QTabBar::tab:hover {{ color: {t.text}; }}

QTableView, QTreeView, QListView, QListWidget, QTreeWidget, QTableWidget {{
    background: {t.surface}; border: 1px solid {t.border}; border-radius: 10px; gridline-color: {t.border};
    alternate-background-color: {t.surface2}; selection-background-color: {t.accent_soft}; selection-color: {t.text}; outline: none; }}
QTreeView::item, QListView::item {{ padding: 5px 4px; border-radius: 6px; }}
QTreeView::item:hover, QListView::item:hover {{ background: {t.surface2}; }}
QTreeView::item:selected, QListView::item:selected {{ background: {t.accent_soft}; color: {t.text}; }}
QListWidget[nav="sections"] {{ background: transparent; border: none; }}
QListWidget[nav="sections"]::item {{ padding: 6px 8px; color: {t.text_muted}; }}
QListWidget[nav="sections"]::item:selected {{ color: {t.text}; background: {t.accent_soft}; }}
QHeaderView {{ background: transparent; }}
QHeaderView::section {{ background: {t.surface2}; color: {t.text_muted}; border: none; border-bottom: 1px solid {t.border}; border-right: 1px solid {t.border}; padding: 6px 8px; font-weight: 600; }}
QTableCornerButton::section {{ background: {t.surface2}; border: none; }}

QSlider::groove:horizontal {{ height: 4px; background: {t.surface3}; border-radius: 2px; }}
QSlider::sub-page:horizontal {{ background: {t.accent}; border-radius: 2px; }}
QSlider::handle:horizontal {{ background: {t.text}; width: 14px; height: 14px; margin: -6px 0; border-radius: 7px; }}
QSlider::handle:horizontal:hover {{ background: {t.accent_text}; }}
QProgressBar {{ background: {t.surface3}; border: none; border-radius: 4px; max-height: 8px; text-align: center; color: transparent; }}
QProgressBar::chunk {{ background: {t.accent}; border-radius: 4px; }}
QGroupBox {{ border: 1px solid {t.border}; border-radius: 10px; margin-top: 16px; padding: 12px 10px 10px 10px; background: {t.surface}; }}
QGroupBox::title {{ subcontrol-origin: margin; left: 12px; padding: 0 4px; color: {t.text_muted}; font-weight: 600; }}
QSplitter::handle {{ background: {t.border}; }}
QSplitter::handle:horizontal {{ width: 1px; }}
QSplitter::handle:vertical {{ height: 1px; }}
QTextBrowser {{ background: transparent; border: none; }}
QTextBrowser[framed="true"] {{ background: {t.surface}; border: 1px solid {t.border}; border-radius: 10px; padding: 6px; }}
QPlainTextEdit[console="true"] {{ background: {t.code_bg}; font-family: "Cascadia Mono", Consolas, monospace; }}
QCheckBox, QRadioButton {{ spacing: 8px; background: transparent; }}
QMenu {{ background: {t.surface}; border: 1px solid {t.border}; padding: 4px; }}
QMenu::item {{ padding: 6px 18px; border-radius: 6px; }}
QMenu::item:selected {{ background: {t.accent_soft}; }}
"""


def build_shell_qss(t: Theme, fs: int, ui_font: str) -> str:
    """Stylesheet for the persistent shell (sidebar + header)."""
    return f"""
QWidget {{ color: {t.text}; font-family: "{ui_font}"; font-size: {fs}px; }}
QWidget#Shell {{ background: {t.bg}; }}
QFrame#Sidebar {{ background: {t.sidebar}; border: none; border-right: 1px solid {t.border}; }}
QFrame#Header {{ background: {t.bg}; border: none; border-bottom: 1px solid {t.border}; }}
QLabel {{ background: transparent; }}
QLabel#AppTitle {{ font-size: {fs + 2}px; font-weight: 700; }}
QLabel#AppSubtitle {{ color: {t.text_faint}; font-size: {fs - 2}px; }}
QLabel[navgroup="true"] {{ color: {t.text_faint}; font-size: {fs - 3}px; font-weight: 700; padding: 12px 12px 4px 14px; }}
QPushButton[nav="true"] {{ text-align: left; padding: 7px 10px; border-radius: 8px; border: none; background: transparent; color: {t.text_muted}; }}
QPushButton[nav="true"]:hover {{ background: {t.surface2}; color: {t.text}; }}
QPushButton[nav="true"]:checked {{ background: {t.accent_soft}; color: {t.text}; font-weight: 600; }}
QPushButton[crumb="true"] {{ background: transparent; border: none; color: {t.text_muted}; padding: 2px 4px; }}
QPushButton[crumb="true"]:hover {{ color: {t.text}; text-decoration: underline; }}
QPushButton[crumb="last"] {{ background: transparent; border: none; color: {t.text}; font-weight: 600; padding: 2px 4px; }}
QLabel[crumbsep="true"] {{ color: {t.text_faint}; }}
QToolButton {{ background: transparent; border: 1px solid transparent; border-radius: 8px; padding: 5px; }}
QToolButton:hover {{ background: {t.surface2}; border-color: {t.border}; }}
QToolButton:checked {{ background: {t.accent_soft}; border-color: {t.accent}; }}
QToolButton:disabled {{ color: {t.text_faint}; }}
QPushButton#SearchLauncher {{ background: {t.surface2}; border: 1px solid {t.border}; border-radius: 16px; padding: 6px 14px; color: {t.text_muted}; text-align: left; }}
QPushButton#SearchLauncher:hover {{ border-color: {t.border_strong}; color: {t.text}; }}
QLabel#SessionTimer {{ color: {t.text_muted}; font-size: {fs - 1}px; }}
QScrollArea {{ background: transparent; border: none; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}
QScrollBar:vertical {{ background: transparent; width: 8px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {t.surface3}; border-radius: 3px; min-height: 30px; }}
QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
QScrollBar::add-page, QScrollBar::sub-page {{ background: none; }}
"""


def build_palette(t: Theme) -> QPalette:
    p = QPalette()
    c = QColor
    p.setColor(QPalette.ColorRole.Window, c(t.bg))
    p.setColor(QPalette.ColorRole.WindowText, c(t.text))
    p.setColor(QPalette.ColorRole.Base, c(t.surface))
    p.setColor(QPalette.ColorRole.AlternateBase, c(t.surface2))
    p.setColor(QPalette.ColorRole.Text, c(t.text))
    p.setColor(QPalette.ColorRole.Button, c(t.surface2))
    p.setColor(QPalette.ColorRole.ButtonText, c(t.text))
    p.setColor(QPalette.ColorRole.BrightText, c("#FFFFFF"))
    p.setColor(QPalette.ColorRole.Highlight, c(t.accent))
    p.setColor(QPalette.ColorRole.HighlightedText, c(t.on_accent))
    p.setColor(QPalette.ColorRole.ToolTipBase, c(t.surface2))
    p.setColor(QPalette.ColorRole.ToolTipText, c(t.text))
    p.setColor(QPalette.ColorRole.PlaceholderText, c(t.text_faint))
    p.setColor(QPalette.ColorRole.Link, c(t.accent_text))
    p.setColor(QPalette.ColorRole.Mid, c(t.border))
    p.setColor(QPalette.ColorRole.Midlight, c(t.surface3))
    p.setColor(QPalette.ColorRole.Dark, c(t.border_strong))
    p.setColor(QPalette.ColorRole.Light, c(t.surface3))
    p.setColor(QPalette.ColorRole.Shadow, c("#000000"))
    for role in (QPalette.ColorRole.Text, QPalette.ColorRole.WindowText, QPalette.ColorRole.ButtonText):
        p.setColor(QPalette.ColorGroup.Disabled, role, c(t.text_faint))
    return p


class ThemeManager(QObject):
    """Holds the active theme and applies it lazily to registered widgets."""

    theme_changed = Signal(object)

    def __init__(self, name: str = "dark", font_size: int = 14):
        super().__init__()
        self._theme = THEMES.get(name, DARK)
        self._font_size = font_size
        self._version = 0
        self._qss_cache: tuple[int, str] | None = None
        self._shell_cache: tuple[int, str] | None = None
        self.ui_font = UI_FONT_FAMILIES[-1]
        self.code_font = CODE_FONT_FAMILIES[-1]

    # -- lifecycle -----------------------------------------------------------
    def install(self, app: QApplication) -> None:
        self.ui_font = _first_installed(UI_FONT_FAMILIES)
        self.code_font = _first_installed(CODE_FONT_FAMILIES)
        app.setStyle("Fusion")
        font = QFont(self.ui_font)
        font.setPixelSize(self._font_size)
        app.setFont(font)
        app.setPalette(build_palette(self._theme))

    @property
    def theme(self) -> Theme:
        return self._theme

    @property
    def version(self) -> int:
        return self._version

    @property
    def font_size(self) -> int:
        return self._font_size

    def code_qfont(self, size: int | None = None) -> QFont:
        f = QFont(self.code_font)
        f.setStyleHint(QFont.StyleHint.Monospace)
        f.setPixelSize(size or self._font_size)
        return f

    def set_theme(self, name: str) -> None:
        if name == self._theme.name or name not in THEMES:
            return
        self._theme = THEMES[name]
        self._bump()

    def set_font_size(self, px: int) -> None:
        px = int(min(20, max(11, px)))
        if px == self._font_size:
            return
        self._font_size = px
        app = QApplication.instance()
        if app:
            f = app.font()
            f.setPixelSize(px)
            app.setFont(f)
        self._bump()

    def toggle(self) -> str:
        self.set_theme("light" if self._theme.is_dark else "dark")
        return self._theme.name

    def _bump(self) -> None:
        self._version += 1
        app = QApplication.instance()
        if app:
            app.setPalette(build_palette(self._theme))
        self.theme_changed.emit(self._theme)

    # -- stylesheets ---------------------------------------------------------
    def page_qss(self) -> str:
        if not self._qss_cache or self._qss_cache[0] != self._version:
            self._qss_cache = (self._version, build_qss(self._theme, self._font_size, self.ui_font))
        return self._qss_cache[1]

    def shell_qss(self) -> str:
        if not self._shell_cache or self._shell_cache[0] != self._version:
            self._shell_cache = (self._version, build_shell_qss(self._theme, self._font_size, self.ui_font))
        return self._shell_cache[1]

    def style_widget(self, widget: QWidget, force: bool = False) -> bool:
        """Apply the page stylesheet if the widget's copy is stale. Returns True if restyled."""
        if not force and widget.property("_theme_v") == self._version:
            return False
        widget.setStyleSheet(self.page_qss())
        widget.setProperty("_theme_v", self._version)
        return True


def set_prop(widget: QWidget, name: str, value) -> None:
    """Set a dynamic property used by QSS selectors and re-polish the widget."""
    widget.setProperty(name, value)
    style = widget.style()
    style.unpolish(widget)
    style.polish(widget)
    widget.update()
