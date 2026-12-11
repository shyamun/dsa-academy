"""Interactive Visualizations: gallery + full-size viewer."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QLineEdit, QScrollArea, QStackedWidget, QVBoxLayout,
                               QWidget)

from ui.base_page import BasePage, page_header, page_layout
from ui.widgets.common import Card, ResponsiveGrid, button, clear_layout, icon, label, pill
from visualizations.registry import all_visualizations, create_visualization, get_spec

CATEGORY_ICONS = {"Foundations": "mdi6.speedometer", "Linear Structures": "mdi6.format-list-numbered",
                  "Searching & Sorting": "mdi6.sort-ascending", "Trees": "mdi6.file-tree-outline",
                  "Graphs": "mdi6.graph-outline", "Algorithm Design": "mdi6.puzzle-outline"}


class VisualizationsPage(BasePage):
    def __init__(self, ctx, spec):
        super().__init__(ctx, spec)
        lay = page_layout(self, margins=(24, 18, 24, 12))
        self.stack = QStackedWidget()
        lay.addWidget(self.stack)
        # gallery ---------------------------------------------------------------
        gallery = QWidget()
        gl = QVBoxLayout(gallery)
        gl.setContentsMargins(0, 0, 0, 0)
        gl.setSpacing(12)
        specs = all_visualizations()
        gl.addWidget(page_header("Interactive Visualizations",
                                 f"{len(specs)} step-through animations computed from the real algorithms. Every one "
                                 "has play/pause, step back/forward, speed control, parameters and the equations "
                                 "alongside.", eyebrow="Visualise"))
        row = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search visualisations…")
        self.search.setProperty("search", True)
        self.search.textChanged.connect(lambda *_: self._fill())
        row.addWidget(self.search, 1)
        gl.addLayout(row)
        chips = QHBoxLayout()
        chips.setSpacing(6)
        self.cat_group = QButtonGroup(self)
        self.category = "All"
        for cat in ["All"] + sorted({s.category for s in specs}):
            b = button(cat, variant="chip", checkable=True)
            b.setChecked(cat == "All")
            b.clicked.connect(lambda _=False, c=cat: self._set_cat(c))
            self.cat_group.addButton(b)
            chips.addWidget(b)
        chips.addStretch(1)
        gl.addLayout(chips)
        self.grid = ResponsiveGrid(min_col_width=300)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        holder = QWidget()
        hl = QVBoxLayout(holder)
        hl.setContentsMargins(0, 0, 6, 0)
        hl.addWidget(self.grid)
        hl.addStretch(1)
        scroll.setWidget(holder)
        gl.addWidget(scroll, 1)
        self.stack.addWidget(gallery)
        # viewer ----------------------------------------------------------------
        self.viewer = QWidget()
        self.viewer_lay = QVBoxLayout(self.viewer)
        self.viewer_lay.setContentsMargins(0, 0, 0, 0)
        self.viewer_lay.setSpacing(10)
        self.stack.addWidget(self.viewer)
        self.current_viz = None
        self._fill()
        ctx.search_providers.append(self._search_provider)

    def _search_provider(self, q: str):
        out = []
        for s in all_visualizations():
            if q in s.title.lower() or q in s.description.lower():
                out.append(("Visualisation", s.title, s.category, "mdi6.animation-play-outline",
                            lambda vid=s.id: self.ctx.navigate("visualizations", viz=vid)))
        return out

    def _set_cat(self, cat: str) -> None:
        self.category = cat
        self._fill()

    def _fill(self) -> None:
        q = self.search.text().strip().lower()
        t = self.theme
        cards = []
        for s in all_visualizations():
            if self.category != "All" and s.category != self.category:
                continue
            if q and q not in s.title.lower() and q not in s.description.lower():
                continue
            card = Card(interactive=True, padding=14, spacing=6)
            top = QHBoxLayout()
            ic = label()
            ic.setPixmap(icon(CATEGORY_ICONS.get(s.category, "mdi6.animation-play-outline"), t.accent_text).pixmap(22, 22))
            top.addWidget(ic)
            top.addWidget(label(s.title, "h3"), 1)
            card.body.addLayout(top)
            card.body.addWidget(label(s.description, "muted", wrap=True))
            meta = QHBoxLayout()
            meta.addWidget(pill(s.category, "accent"))
            meta.addWidget(pill(f"{len(s.topics)} linked topics", "neutral"))
            meta.addStretch(1)
            card.body.addLayout(meta)
            card.clicked.connect(lambda vid=s.id: self.open_viz(vid))
            cards.append(card)
        self.grid.set_widgets(cards)

    # --------------------------------------------------------------- routing
    def on_navigate(self, params: dict) -> None:
        if params.get("viz") and get_spec(params["viz"]):
            self.open_viz(params["viz"], **({"code": params["code"]} if params.get("code") else {}))
        elif params.get("reset"):
            self.show_gallery()

    def show_gallery(self) -> None:
        if self.current_viz is not None:
            self.current_viz.pause()
        self.stack.setCurrentIndex(0)
        self.set_crumbs([])

    def open_viz(self, viz_id: str, **kwargs) -> None:
        spec = get_spec(viz_id)
        clear_layout(self.viewer_lay)
        head = QHBoxLayout()
        head.addWidget(button("All visualisations", variant="ghost", icon_name="mdi6.arrow-left",
                              on_click=self.show_gallery))
        col = QVBoxLayout()
        col.setSpacing(0)
        col.addWidget(label(spec.category.upper(), "eyebrow"))
        col.addWidget(label(spec.title, "h1"))
        head.addLayout(col, 1)
        self.viewer_lay.addLayout(head)
        self.viewer_lay.addWidget(label(spec.description, "muted", wrap=True))
        links = QHBoxLayout()
        links.setSpacing(4)
        links.addWidget(label("Related lessons:", "faint"))
        for tid in spec.topics[:6]:
            if self.ctx.curriculum.has_topic(tid):
                links.addWidget(button(self.ctx.curriculum.topic(tid).title, variant="link",
                                       on_click=lambda _=False, x=tid: self.ctx.navigate("learn", topic=x)))
        links.addStretch(1)
        self.viewer_lay.addLayout(links)
        self.current_viz = create_visualization(viz_id, self.ctx, **kwargs)
        self.viewer_lay.addWidget(self.current_viz, 1)
        self.stack.setCurrentIndex(1)
        self.current_viz.setFocus()
        self.set_crumbs([(spec.title, None)])
        self.ctx.repos.activity.log("visualization", viz_id, section="visualizations",
                                    domain_id=spec.topics[0].split(".")[0] if spec.topics else "")
