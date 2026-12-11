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
