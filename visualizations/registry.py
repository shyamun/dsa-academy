"""Registry of interactive visualisations (lazy-imported, linked to curriculum topics).

Add entries to ``VISUALIZATIONS`` with :func:`_v`. ``factory`` is ``"<module in this package>:<Class>"``; the class
subclasses ``visualizations.engine.MplViz`` or ``PainterViz``.
"""
from __future__ import annotations

import importlib
from dataclasses import dataclass, field


@dataclass(frozen=True)
class VizSpec:
    id: str
    title: str
    category: str
    description: str
    factory: str                    # "module:Class"
    topics: tuple[str, ...] = field(default_factory=tuple)


def _v(id, title, category, description, factory, *topics):
    return VizSpec(id, title, category, description, "visualizations." + factory, tuple(topics))


VISUALIZATIONS: tuple[VizSpec, ...] = ()

_BY_ID = {v.id: v for v in VISUALIZATIONS}


def all_visualizations() -> tuple[VizSpec, ...]:
    return VISUALIZATIONS


def get_spec(viz_id: str) -> VizSpec | None:
    return _BY_ID.get(viz_id)


def create_visualization(viz_id: str, ctx, **kwargs):
    spec = _BY_ID[viz_id]
    mod_name, cls_name = spec.factory.split(":")
    cls = getattr(importlib.import_module(mod_name), cls_name)
    widget = cls(ctx, **kwargs)
    ctx.theme.style_widget(widget)
    return widget
