"""Reusable animation/visualisation engine.

A visualisation declares parameters, computes a *trace* (list of :class:`Step`)
from the real algorithm, and draws one step at a time. The engine supplies:

* playback controls – play/pause, step forward/back, reset, scrubbing, speed
* auto-generated parameter controls (sliders, spin boxes, combos, checkboxes) with tooltips
* a side panel with the current step's explanation and the governing equations
* keyboard control: Space (play/pause), ←/→ (step), Home (reset)
* theme awareness and re-computation (debounced) when parameters change

Because every frame comes from a precomputed trace of the actual algorithm,
stepping backwards is exact and animations never drift from the mathematics.
"""
from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Any

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtGui import QPainter
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDoubleSpinBox, QFormLayout, QFrame, QHBoxLayout, QLabel,
                               QScrollArea, QSizePolicy, QSlider, QSpinBox, QVBoxLayout, QWidget)

from ui.widgets.common import icon, label, tool_button
from ui.widgets.markdown_view import MarkdownView

log = logging.getLogger(__name__)


@dataclass
class Param:
    name: str
    label: str
    kind: str = "float"            # float | int | choice | bool
    default: Any = 0
    min: float = 0.0
    max: float = 1.0
    step: float = 0.1
    choices: tuple = ()
    tooltip: str = ""
    slider: bool = True            # numeric params: slider (True) or spin box


@dataclass
class Step:
    state: dict = field(default_factory=dict)
    caption: str = ""              # markdown explanation of this step


class ParamPanel(QWidget):
    """Builds controls for a list of Param and reports changes."""

    def __init__(self, params: list[Param], on_change):
        super().__init__()
        self._params = {p.name: p for p in params}
        self._widgets: dict[str, QWidget] = {}
        self._labels: dict[str, QLabel] = {}
        self._on_change = on_change
        form = QFormLayout(self)
        form.setContentsMargins(0, 0, 0, 0)
        form.setVerticalSpacing(8)
        for p in params:
            w = self._make(p)
            lab = QLabel(p.label)
            lab.setToolTip(p.tooltip)
            w.setToolTip(p.tooltip)
            form.addRow(lab, w)

    def _make(self, p: Param) -> QWidget:
        if p.kind == "choice":
            w = QComboBox()
            w.addItems([str(c) for c in p.choices])
            w.setCurrentText(str(p.default))
            w.currentTextChanged.connect(lambda *_: self._on_change())
        elif p.kind == "bool":
            w = QCheckBox()
            w.setChecked(bool(p.default))
            w.toggled.connect(lambda *_: self._on_change())
        elif p.slider:
            box = QWidget()
            row = QHBoxLayout(box)
            row.setContentsMargins(0, 0, 0, 0)
            s = QSlider(Qt.Orientation.Horizontal)
            n = max(1, int(round((p.max - p.min) / p.step)))
            s.setRange(0, n)
            s.setValue(int(round((p.default - p.min) / p.step)))
            val = QLabel()
            val.setMinimumWidth(52)
            val.setProperty("role", "muted")
            row.addWidget(s, 1)
            row.addWidget(val)
            self._labels[p.name] = val

            def changed(_v=None, p=p, s=s, val=val):
                val.setText(self._fmt(p, self._slider_value(p, s)))
                self._on_change()
            s.valueChanged.connect(changed)
            val.setText(self._fmt(p, p.default))
            box.slider = s  # type: ignore[attr-defined]
            w = box
        elif p.kind == "int":
            w = QSpinBox()
            w.setRange(int(p.min), int(p.max))
            w.setSingleStep(int(p.step) or 1)
            w.setValue(int(p.default))
            w.valueChanged.connect(lambda *_: self._on_change())
        else:
            w = QDoubleSpinBox()
            w.setRange(p.min, p.max)
            w.setSingleStep(p.step)
            w.setDecimals(4 if p.step < 0.01 else 3)
            w.setValue(float(p.default))
            w.valueChanged.connect(lambda *_: self._on_change())
        self._widgets[p.name] = w
        return w

    @staticmethod
    def _slider_value(p: Param, s: QSlider):
        v = p.min + s.value() * p.step
        return int(round(v)) if p.kind == "int" else round(v, 10)

    @staticmethod
    def _fmt(p: Param, v) -> str:
        if p.kind == "int":
            return str(int(v))
        return f"{v:.4g}"

    def values(self) -> dict:
        out = {}
        for name, p in self._params.items():
            w = self._widgets[name]
            if p.kind == "choice":
                txt = w.currentText()
                out[name] = next((c for c in p.choices if str(c) == txt), txt)
            elif p.kind == "bool":
                out[name] = w.isChecked()
            elif p.slider and p.kind in ("int", "float"):
                out[name] = self._slider_value(p, w.slider)
            else:
                out[name] = w.value()
        return out

    def set_value(self, name: str, value) -> None:
        p, w = self._params[name], self._widgets[name]
        if p.kind == "choice":
            w.setCurrentText(str(value))
        elif p.kind == "bool":
            w.setChecked(bool(value))
        elif p.slider:
            w.slider.setValue(int(round((value - p.min) / p.step)))
        else:
            w.setValue(value)


class PainterCanvas(QWidget):
    """QPainter canvas that delegates painting to the visualisation."""

    def __init__(self, viz: "VizBase"):
        super().__init__()
        self.viz = viz
        self.setMinimumSize(QSize(420, 320))
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setMouseTracking(True)

    def paintEvent(self, _e):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        t = self.viz.ctx.theme.theme
        from PySide6.QtGui import QColor
        p.fillRect(self.rect(), QColor(t.chart_surface))
        try:
            self.viz.paint(p, self.rect(), self.viz.current_step())
        except Exception:
            log.exception("Visualisation paint failed")
        finally:
            p.end()

    def mousePressEvent(self, e):  # noqa: N802
        self.viz.on_canvas_click(e.position().x(), e.position().y(), e.button())


class VizBase(QWidget):
    """Base class. Subclasses set ``title``, ``theory`` and implement params/compute/render."""

    title = "Visualisation"
    theory = ""                     # markdown with the governing equations
    canvas_kind = "mpl"             # "mpl" | "painter"
    base_interval_ms = 700
    autoplay = False

    def __init__(self, ctx, **kwargs):
        super().__init__()
        self.ctx = ctx
        self.kwargs = kwargs
        self.steps: list[Step] = []
        self.index = 0
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(8)
        body = QHBoxLayout()
        body.setSpacing(12)
        canvas_box = QFrame()
        canvas_box.setProperty("card", True)
        cl = QVBoxLayout(canvas_box)
        cl.setContentsMargins(6, 6, 6, 6)
        self.canvas = self._make_canvas()
        cl.addWidget(self.canvas)
        body.addWidget(canvas_box, 1)

        side = QFrame()
        side.setProperty("card", True)
        side.setFixedWidth(350)
        sl = QVBoxLayout(side)
        sl.setContentsMargins(14, 12, 14, 12)
        sl.setSpacing(8)
        sl.addWidget(label(self.title, "h3"))
        self.param_panel = ParamPanel(self.params(), self._params_changed)
        if self.params():
            sl.addWidget(label("PARAMETERS", "eyebrow"))
            sl.addWidget(self.param_panel)
        sl.addWidget(label("WHAT IS HAPPENING", "eyebrow"))
        self.caption = MarkdownView(ctx, auto_height=True)
        sl.addWidget(self.caption)
        if self.theory:
            sl.addWidget(label("THE MATHEMATICS", "eyebrow"))
            self.theory_view = MarkdownView(ctx, auto_height=True)
            self.theory_view.set_markdown(self.theory)
            sl.addWidget(self.theory_view)
        else:
            self.theory_view = None
        sl.addStretch(1)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setFixedWidth(372)
        scroll.setWidget(side)
        body.addWidget(scroll)
        root.addLayout(body, 1)
        root.addWidget(self._controls())

        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self._recompute_timer = QTimer(self)
        self._recompute_timer.setSingleShot(True)
        self._recompute_timer.setInterval(150)
        self._recompute_timer.timeout.connect(self.recompute)
        ctx.theme.theme_changed.connect(self._theme_changed)
        self.setup()
        self.recompute()
        if self.autoplay and not ctx.settings.reduce_motion:
            QTimer.singleShot(400, self.play)

    # -------------------------------------------------------------- hooks
    def params(self) -> list[Param]:
        return []

    def setup(self) -> None:
        """Create persistent artists/axes (called once)."""

    def compute(self, p: dict) -> list[Step]:
        raise NotImplementedError

    def render(self, step: Step, index: int) -> None:
        """Draw ``step`` (matplotlib canvases); painter canvases implement ``paint``."""

    def build_frame(self) -> None:
        """Optional fast path: create axes and artists once (called after every recompute/theme change)."""

    def update_frame(self, step: Step, index: int) -> None:
        """Optional fast path: update existing artists for ``step`` (override together with build_frame)."""

    def paint(self, painter: QPainter, rect, step: Step | None) -> None:
        pass

    def on_canvas_click(self, x: float, y: float, button) -> None:
        pass

    # ------------------------------------------------------------- canvas
    def _make_canvas(self) -> QWidget:
        if self.canvas_kind == "painter":
            return PainterCanvas(self)
        from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
        from matplotlib.figure import Figure
        self.fig = Figure(figsize=(6, 4), dpi=100)
        canvas = FigureCanvasQTAgg(self.fig)
        canvas.setMinimumSize(QSize(420, 320))
        canvas.mpl_connect("button_press_event", self._mpl_click)
        return canvas

    def _mpl_click(self, event) -> None:
        if event.inaxes is not None and event.xdata is not None:
            self.on_data_click(event.inaxes, event.xdata, event.ydata)

    def on_data_click(self, ax, x: float, y: float) -> None:
        pass

    @property
    def theme(self):
        return self.ctx.theme.theme

    def style_ax(self, ax, grid: bool = True) -> None:
        from .mpl_theme import style_axes
        style_axes(ax, self.theme, grid=grid)

    # ----------------------------------------------------------- controls
    def _controls(self) -> QWidget:
        bar = QFrame()
        bar.setProperty("card", "flat")
        row = QHBoxLayout(bar)
        row.setContentsMargins(10, 6, 10, 6)
        c = self.theme.text_muted
        self.btn_reset = tool_button("mdi6.restart", "Reset (Home)", color=c, on_click=self.reset)
        self.btn_back = tool_button("mdi6.step-backward", "Step back (←)", color=c, on_click=self.step_back)
        self.btn_play = tool_button("mdi6.play", "Play / pause (Space)", color=c, on_click=self.toggle_play, size=22)
        self.btn_fwd = tool_button("mdi6.step-forward", "Step forward (→)", color=c, on_click=self.step_forward)
        for b in (self.btn_reset, self.btn_back, self.btn_play, self.btn_fwd):
            row.addWidget(b)
        self.pos_slider = QSlider(Qt.Orientation.Horizontal)
        self.pos_slider.setToolTip("Scrub through the steps")
        self.pos_slider.valueChanged.connect(self._scrub)
        row.addWidget(self.pos_slider, 1)
        self.step_label = QLabel("")
        self.step_label.setMinimumWidth(90)
        row.addWidget(self.step_label)
        row.addWidget(QLabel("Speed"))
        self.speed = QSlider(Qt.Orientation.Horizontal)
        self.speed.setRange(1, 16)      # 0.25× … 4×
        self.speed.setValue(4)
        self.speed.setFixedWidth(110)
        self.speed.setToolTip("Playback speed")
        self.speed.valueChanged.connect(self._speed_changed)
        row.addWidget(self.speed)
        self.speed_label = QLabel("1×")
        self.speed_label.setMinimumWidth(36)
        row.addWidget(self.speed_label)
        return bar

    def _speed_changed(self, v: int) -> None:
        mult = v / 4
        self.speed_label.setText(f"{mult:g}×")
        self.timer.setInterval(max(15, int(self.base_interval_ms / mult)))

    def keyPressEvent(self, e):  # noqa: N802
        k = e.key()
        if k == Qt.Key.Key_Space:
            self.toggle_play()
        elif k == Qt.Key.Key_Right:
            self.step_forward()
        elif k == Qt.Key.Key_Left:
            self.step_back()
        elif k == Qt.Key.Key_Home:
            self.reset()
        else:
            super().keyPressEvent(e)

    # ----------------------------------------------------------- playback
    def current_step(self) -> Step | None:
        return self.steps[self.index] if self.steps else None

    def values(self) -> dict:
        return self.param_panel.values()

    def _params_changed(self) -> None:
        self._recompute_timer.start()

    def recompute(self, keep_index: bool = False) -> None:
        was_playing = self.timer.isActive()
        self.pause()
        try:
            self.steps = self.compute(self.values()) or [Step(caption="Nothing to show for these parameters.")]
        except Exception as exc:
            log.exception("Visualisation compute failed")
            self.steps = [Step(caption=f"**Could not compute:** {exc}")]
        self.index = min(self.index, len(self.steps) - 1) if keep_index else 0
        self.pos_slider.blockSignals(True)
        self.pos_slider.setRange(0, len(self.steps) - 1)
        self.pos_slider.setValue(self.index)
        self.pos_slider.blockSignals(False)
        self.show_step(self.index)
        if was_playing:
            self.play()

    def show_step(self, i: int) -> None:
        if not self.steps:
            return
        self.index = max(0, min(i, len(self.steps) - 1))
        step = self.steps[self.index]
        try:
            if self.canvas_kind == "painter":
                self.canvas.update()
            elif type(self).update_frame is not VizBase.update_frame:
                # persistent-artist path: build axes/artists once per trace + theme, then only update data
                key = (id(self.steps), self.ctx.theme.version)
                if getattr(self, "_built_key", None) != key:
                    self.fig.clear()
                    self.fig.set_facecolor(self.theme.chart_surface)
                    self.build_frame()
                    self._built_key = key
                self.update_frame(step, self.index)
                self.canvas.draw_idle()
            else:
                self.render(step, self.index)
                self.canvas.draw_idle()
        except Exception:
            log.exception("Visualisation render failed")
        self.caption.set_markdown(step.caption or " ")
        self.step_label.setText(f"Step {self.index + 1} / {len(self.steps)}")
        self.pos_slider.blockSignals(True)
        self.pos_slider.setValue(self.index)
        self.pos_slider.blockSignals(False)

    def _scrub(self, v: int) -> None:
        self.pause()
        self.show_step(v)

    def step_forward(self) -> None:
        self.pause()
        self.show_step(self.index + 1)

    def step_back(self) -> None:
        self.pause()
        self.show_step(self.index - 1)

    def reset(self) -> None:
        self.pause()
        self.show_step(0)

    def play(self) -> None:
        if self.index >= len(self.steps) - 1:
            self.show_step(0)
        self._speed_changed(self.speed.value())
        self.timer.start()
        self.btn_play.setIcon(icon("mdi6.pause", self.theme.text_muted))

    def pause(self) -> None:
        self.timer.stop()
        self.btn_play.setIcon(icon("mdi6.play", self.theme.text_muted))

    def toggle_play(self) -> None:
        self.pause() if self.timer.isActive() else self.play()

    def _tick(self) -> None:
        if self.index >= len(self.steps) - 1:
            self.pause()
            return
        self.show_step(self.index + 1)

    def _theme_changed(self, *_):
        try:
            if self.canvas_kind == "mpl":
                self.fig.set_facecolor(self.theme.chart_surface)
            self.show_step(self.index)
            self.caption.rerender_if_needed()
            if self.theory_view:
                self.theory_view.rerender_if_needed()
        except RuntimeError:
            pass   # widget already deleted

    def hideEvent(self, e):  # noqa: N802
        self.pause()
        super().hideEvent(e)


class MplViz(VizBase):
    canvas_kind = "mpl"

    def fresh_axes(self, nrows: int = 1, ncols: int = 1, **kw):
        """Clear the figure and return new themed axes (cheap enough for step animations)."""
        self.fig.clear()
        self.fig.set_facecolor(self.theme.chart_surface)
        axes = self.fig.subplots(nrows, ncols, **kw)
        return axes


class PainterViz(VizBase):
    canvas_kind = "painter"
