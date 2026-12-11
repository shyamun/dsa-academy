"""Matplotlib styling that follows the active app theme (and the data-viz rules).

Recessive axes and grid, text in text inks (never series colours), categorical
colours in fixed order, secondary marker encoding when more than three
categories share a scatter plot.
"""
from __future__ import annotations

from core.theme_manager import MARKERS, SEQ_BLUE


def style_figure(fig, theme) -> None:
    fig.set_facecolor(theme.chart_surface)
    for ax in fig.get_axes():
        style_axes(ax, theme)


def style_axes(ax, theme, grid: bool = True) -> None:
    ax.set_facecolor(theme.chart_surface)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(theme.chart_axis)
        ax.spines[side].set_linewidth(0.8)
    ax.tick_params(colors=theme.chart_muted, labelsize=9, length=3)
    ax.minorticks_off()   # minor ticks (esp. on log axes) dominate draw time in animations
    ax.xaxis.label.set_color(theme.chart_muted)
    ax.yaxis.label.set_color(theme.chart_muted)
    ax.title.set_color(theme.chart_text)
    ax.title.set_fontsize(11)
    if grid:
        ax.grid(True, color=theme.chart_grid, linewidth=0.6, alpha=0.9)
        ax.set_axisbelow(True)
    leg = ax.get_legend()
    if leg is not None:
        style_legend(leg, theme)


def style_legend(leg, theme) -> None:
    leg.get_frame().set_facecolor(theme.chart_surface)
    leg.get_frame().set_edgecolor(theme.chart_grid)
    for text in leg.get_texts():
        text.set_color(theme.chart_text)


def legend(ax, theme, **kw):
    kw.setdefault("fontsize", 8)
    kw.setdefault("frameon", True)
    leg = ax.legend(**kw)
    if leg is not None:
        style_legend(leg, theme)
    return leg


def series_color(theme, i: int) -> str:
    return theme.series[i % len(theme.series)]


def marker_for(i: int, n_categories: int) -> str:
    """Secondary encoding: distinct markers once more than three categories are plotted."""
    return MARKERS[i % len(MARKERS)] if n_categories > 3 else "o"


def sequential_cmap(theme, name: str = "academy_seq"):
    """Single-hue blue ramp, light (low) → dark (high), in both themes."""
    from matplotlib.colors import LinearSegmentedColormap
    return LinearSegmentedColormap.from_list(name, list(SEQ_BLUE))


def ink_on(value: float, vmax: float) -> str:
    """Readable label colour for a cell of the sequential ramp."""
    return "#0b0b0b" if vmax == 0 or value / vmax < 0.55 else "#ffffff"


def diverging_cmap(theme, name: str = "academy_div"):
    from matplotlib.colors import LinearSegmentedColormap
    return LinearSegmentedColormap.from_list(name + theme.name,
                                             [theme.series[0], theme.diverging_mid, theme.series[7]])


def region_cmap(theme, n: int):
    """Light tints of the first n categorical colours for decision-region backgrounds."""
    from matplotlib.colors import ListedColormap, to_rgb
    base = to_rgb(theme.chart_surface)
    cols = []
    for i in range(n):
        c = to_rgb(series_color(theme, i))
        a = 0.28 if theme.is_dark else 0.22
        cols.append(tuple(base[k] * (1 - a) + c[k] * a for k in range(3)))
    return ListedColormap(cols)
