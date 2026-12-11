"""Static, code-generated diagrams for lessons (``[[figure:<id>|caption]]``).

Every figure is computed from the actual mathematics (no hand-drawn
approximations), rendered with the active theme and cached per theme.
"""
from __future__ import annotations

import hashlib
import io
import logging
from typing import Callable

from .mpl_theme import style_axes

log = logging.getLogger(__name__)

FIGURES: dict[str, tuple[Callable, tuple[float, float]]] = {}
_images: dict[str, object] = {}


def figure(fig_id: str, size=(6.4, 3.0)):
    def deco(fn):
        FIGURES[fig_id] = (fn, size)
        return fn
    return deco


def render_figure(fig_id: str, theme) -> tuple[str, int, int] | None:
    if fig_id not in FIGURES:
        return None
    key = hashlib.sha1(f"{fig_id}|{theme.name}".encode()).hexdigest()[:20]
    if key in _images:
        img = _images[key]
        return key, img.width() // 2, img.height() // 2
    from matplotlib.figure import Figure
    from PySide6.QtGui import QImage
    fn, size = FIGURES[fig_id]
    try:
        fig = Figure(figsize=size, dpi=100)
        fig.set_facecolor(theme.chart_surface)
        fn(fig, theme)
        for ax in fig.get_axes():
            if getattr(ax, "_academy_styled", False) is False:
                style_axes(ax, theme, grid=getattr(ax, "_academy_grid", True))
        fig.tight_layout()
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=200, facecolor=theme.chart_surface)
    except Exception:
        log.exception("Figure %s failed", fig_id)
        return None
    img = QImage.fromData(buf.getvalue(), "PNG")
    img.setDevicePixelRatio(2)
    _images[key] = img
    return key, img.width() // 2, img.height() // 2


def figure_image(key: str):
    return _images.get(key)


# Register figures below with @figure("<id>"); lessons show them with [[figure:<id>|caption]].


# ---- foundations.complexity.asymptotic_notation ----

@figure("complexity.growth_rates", size=(6.4, 3.4))
def _growth_rates(fig, theme):
    """Common growth functions on the same axes, computed point by point."""
    import math
    from .mpl_theme import legend
    ax = fig.add_subplot(111)
    ns = [n / 4 for n in range(4, 81)]                           # n from 1 to 20
    curves = [("log₂ n", lambda n: math.log2(n)), ("n", lambda n: n), ("n log₂ n", lambda n: n * math.log2(n)),
              ("n²", lambda n: n * n), ("2ⁿ", lambda n: 2 ** n)]
    for i, (label, fn) in enumerate(curves):
        ax.plot(ns, [fn(n) for n in ns], color=theme.color(i), linewidth=1.8, label=label)
    ax.set_ylim(0, 400)
    ax.set_xlim(1, 20)
    ax.set_xlabel("input size n")
    ax.set_ylabel("basic operations")
    legend(ax, theme, loc="upper left")


@figure("complexity.big_o_witness", size=(6.4, 3.2))
def _big_o_witness(fig, theme):
    """f(n) = 3n² + 5n + 2 between 3n² (a lower bound) and 4n² (an upper bound from n0 = 6 on)."""
    from .mpl_theme import legend
    ax = fig.add_subplot(111)
    ns = [n / 10 for n in range(0, 121)]
    ax.plot(ns, [3 * n * n + 5 * n + 2 for n in ns], color=theme.color(0), linewidth=2.0,
            label="f(n) = 3n² + 5n + 2")
    ax.plot(ns, [4 * n * n for n in ns], color=theme.color(1), linewidth=1.6, linestyle="--",
            label="4n²  (upper bound for n ≥ 6)")
    ax.plot(ns, [3 * n * n for n in ns], color=theme.color(2), linewidth=1.6, linestyle=":",
            label="3n²  (lower bound for n ≥ 1)")
    ax.axvline(6, color=theme.chart_muted, linewidth=1.0)
    ax.annotate("n₀ = 6", xy=(6, 520), xytext=(6.3, 520), color=theme.chart_text, fontsize=9)
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 600)
    ax.set_xlabel("n")
    legend(ax, theme, loc="upper left")
