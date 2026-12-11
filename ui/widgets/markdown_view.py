"""Markdown → themed HTML for QTextBrowser, with maths, code highlighting and directives.

Supported extras on top of Markdown (tables, fenced code, sane lists):

* ``$$ … $$`` display maths and ``\\( … \\)`` inline maths (Matplotlib mathtext)
* fenced code blocks with *Copy* / *Open in Playground* links; a ``-norun`` suffix (```` ```python-norun ````)
  marks reference code that needs software not installed here – highlighted, copyable, never sent to a playground
* GitHub-style callouts: ``> [!NOTE]``, ``> [!TIP]``, ``> [!WARNING]``, ``> [!IMPORTANT]``, ``> [!FACT]``,
  ``> [!SIMPLIFIED]`` (used to separate established facts from simplifications)
* directives on their own line: ``[[viz:<viz id>|Caption]]``, ``[[figure:<figure id>|Caption]]``,
  ``[[topic:<topic id>|Label]]``
* internal links ``[text](topic:…)``, ``[text](viz:…)``
"""
from __future__ import annotations

import html
import logging
import re
from dataclasses import dataclass, field

from PySide6.QtCore import QUrl, Qt, Signal
from PySide6.QtGui import QDesktopServices, QGuiApplication, QTextDocument
from PySide6.QtWidgets import QSizePolicy, QTextBrowser

from .math_render import shared_renderer

log = logging.getLogger(__name__)

_FENCE = re.compile(r"^```([\w+#.-]*)[^\n]*\n(.*?)^```[ \t]*$", re.S | re.M)
NORUN_SUFFIX = "-norun"
_INLINE_CODE = re.compile(r"(`+)(.+?)\1", re.S)
_MATH_BLOCK = re.compile(r"\$\$(.+?)\$\$", re.S)
_MATH_INLINE = re.compile(r"\\\((.+?)\\\)", re.S)
_DIRECTIVE = re.compile(r"^\[\[(viz|figure|topic):([\w.\-]+)(?:\|([^\]]*))?\]\][ \t]*$", re.M)
_CALLOUT = re.compile(r"^> \[!(NOTE|TIP|WARNING|IMPORTANT|FACT|SIMPLIFIED|EXAMPLE)\][ \t]*\n((?:>.*(?:\n|$))*)", re.M)
_PH = re.compile(r"@@(CODE|MATHB|MATHI|DIR|CALL|ICODE)(\d+)@@")

CALLOUT_STYLE = {
    "NOTE": ("info", "Note"), "TIP": ("success", "Tip"), "WARNING": ("warning", "Warning"),
    "IMPORTANT": ("danger", "Important"), "FACT": ("info", "Established fact"),
    "SIMPLIFIED": ("warning", "Simplified explanation"), "EXAMPLE": ("accent", "Example"),
}


@dataclass
class RenderResult:
    html: str
    code_blocks: list[tuple[str, str]] = field(default_factory=list)   # (language, code)


def _pygments_style(theme):
    from pygments.style import Style
    from pygments.token import (Comment, Error, Generic, Keyword, Name, Number, Operator, Punctuation, String,
                                Text)
    syn = theme.syntax

    class AcademyStyle(Style):
        background_color = theme.code_bg
        styles = {
            Text: syn["text"], Punctuation: syn["text"], Name: syn["text"],
            Keyword: syn["keyword"], Keyword.Constant: syn["keyword"], Operator.Word: syn["keyword"],
            Name.Builtin: syn["builtin"], Name.Builtin.Pseudo: syn["self"], Name.Function: syn["function"],
            Name.Class: syn["class"], Name.Decorator: syn["decorator"], Name.Exception: syn["class"],
            String: syn["string"], String.Doc: "italic " + syn["comment"], Number: syn["number"],
            Comment: "italic " + syn["comment"], Operator: syn["operator"], Error: syn["error"],
            Generic.Error: syn["error"], Generic.Output: syn["text"], Generic.Prompt: syn["comment"],
        }
    return AcademyStyle


_style_cache: dict = {}


def highlight_code(code: str, language: str, theme) -> str:
    """Return inline-styled HTML spans (no wrapper) for ``code``."""
    try:
        from pygments import highlight
        from pygments.formatters import HtmlFormatter
        from pygments.lexers import TextLexer, get_lexer_by_name
        try:
            lexer = get_lexer_by_name(language or "text")
        except Exception:
            lexer = TextLexer()
        key = (theme.name,)
        style = _style_cache.get(key)
        if style is None:
            style = _style_cache[key] = _pygments_style(theme)
        out = highlight(code, lexer, HtmlFormatter(nowrap=True, noclasses=True, style=style))
        return out.rstrip("\n")
    except Exception:
        return html.escape(code)


class MarkdownRenderer:
    def __init__(self, theme, font_px: int = 14, code_font: str = "Cascadia Mono", ui_font: str = "Segoe UI"):
        self.theme = theme
        self.fs = font_px
        self.code_font = code_font
        self.ui_font = ui_font
        self.math = shared_renderer()

    # --------------------------------------------------------------- css
    def css(self) -> str:
        t, fs = self.theme, self.fs
        return f"""
body {{ color: {t.text}; font-family: '{self.ui_font}'; font-size: {fs}px; }}
p {{ margin-top: 0px; margin-bottom: 10px; line-height: 150%; }}
li {{ margin-bottom: 4px; line-height: 145%; }}
ul, ol {{ margin-top: 2px; margin-bottom: 10px; margin-left: 2px; }}
h1 {{ font-size: {fs + 10}px; font-weight: 700; margin-top: 10px; margin-bottom: 10px; }}
h2 {{ font-size: {fs + 5}px; font-weight: 650; margin-top: 16px; margin-bottom: 8px; }}
h3 {{ font-size: {fs + 2}px; font-weight: 600; margin-top: 14px; margin-bottom: 6px; }}
h4 {{ font-size: {fs}px; font-weight: 600; margin-top: 10px; margin-bottom: 4px; color: {t.text_muted}; }}
a {{ color: {t.accent_text}; text-decoration: none; }}
code {{ font-family: '{self.code_font}'; background-color: {t.surface3}; color: {t.text}; font-size: {fs - 1}px; }}
pre {{ font-family: '{self.code_font}'; font-size: {fs - 1}px; margin: 0px; }}
th {{ background-color: {t.surface2}; color: {t.text}; font-weight: 600; text-align: left; }}
td, th {{ border-color: {t.border}; }}
blockquote {{ color: {t.text_muted}; margin-left: 14px; }}
hr {{ color: {t.border}; }}
.muted {{ color: {t.text_muted}; }}
"""

    # ------------------------------------------------------------ render
    def render(self, text: str) -> RenderResult:
        import markdown as md

        stash: dict[str, list] = {"CODE": [], "MATHB": [], "MATHI": [], "DIR": [], "CALL": [], "ICODE": []}

        def put(kind, value):
            stash[kind].append(value)
            return f"@@{kind}{len(stash[kind]) - 1}@@"

        text = text.replace("\r\n", "\n")
        text = _FENCE.sub(lambda m: "\n" + put("CODE", (m.group(1).lower(), m.group(2).rstrip("\n"))) + "\n", text)
        text = _CALLOUT.sub(lambda m: put("CALL", (m.group(1), re.sub(r"^> ?", "", m.group(2), flags=re.M))) + "\n",
                            text)
        text = _INLINE_CODE.sub(lambda m: put("ICODE", m.group(0)), text)
        text = _MATH_BLOCK.sub(lambda m: "\n" + put("MATHB", m.group(1).strip()) + "\n", text)
        text = _MATH_INLINE.sub(lambda m: put("MATHI", m.group(1).strip()), text)
        text = re.sub(r"@@ICODE(\d+)@@", lambda m: stash["ICODE"][int(m.group(1))], text)
        text = _DIRECTIVE.sub(lambda m: "\n" + put("DIR", (m.group(1), m.group(2), m.group(3) or "")) + "\n", text)

        body = md.markdown(text, extensions=["tables", "sane_lists", "fenced_code"], output_format="html")
        body = self._decorate_tables(body)
        code_blocks: list[tuple[str, str]] = []

        def restore(m):
            kind, idx = m.group(1), int(m.group(2))
            value = stash[kind][idx]
            if kind == "CODE":
                code_blocks.append(value)
                return self._code_html(value[0], value[1], len(code_blocks) - 1)
            if kind == "MATHB":
                return self._math_html(value, display=True)
            if kind == "MATHI":
                return self._math_html(value, display=False)
            if kind == "DIR":
                return self._directive_html(*value)
            if kind == "CALL":
                inner = MarkdownRenderer(self.theme, self.fs, self.code_font, self.ui_font).render(value[1])
                offset = len(code_blocks)
                code_blocks.extend(inner.code_blocks)
                inner_html = re.sub(r'href="(copy|play):(\d+)"',
                                    lambda mm: f'href="{mm.group(1)}:{int(mm.group(2)) + offset}"', inner.html)
                return self._callout_html(value[0], inner_html)
            return value

        # placeholders may be wrapped in <p> by markdown – unwrap block-level ones
        body = re.sub(r"<p>\s*(@@(?:CODE|MATHB|DIR|CALL)\d+@@)\s*</p>", r"\1", body)
        for _ in range(2):  # nested placeholders (e.g. math inside callouts) resolve in a second pass
            body = _PH.sub(restore, body)
        return RenderResult(html=body, code_blocks=code_blocks)

    def full_html(self, text: str) -> RenderResult:
        res = self.render(text)
        res.html = f"<html><body>{res.html}</body></html>"
        return res

    # ----------------------------------------------------------- pieces
    def _decorate_tables(self, body: str) -> str:
        t = self.theme
        return body.replace(
            "<table>",
            f'<table width="100%" cellspacing="0" cellpadding="7" border="1" '
            f'style="border-collapse: collapse; border-color: {t.border}; margin-bottom: 12px;">')

    def _code_html(self, lang: str, code: str, idx: int) -> str:
        t = self.theme
        reference_only = lang.endswith(NORUN_SUFFIX)          # e.g. ```python-norun: needs software not installed
        base = lang[: -len(NORUN_SUFFIX)] if reference_only else lang
        spans = highlight_code(code, base, t)
        lang_label = {"py": "python", "": "text"}.get(base, base)
        runnable = lang_label == "python" and not reference_only
        action = f' &nbsp;&nbsp; <a href="play:{idx}">Open in Python Playground ▸</a>' if runnable else ""
        note = " &nbsp;·&nbsp; reference code – needs software that is not installed here" if reference_only else ""
        return (
            f'<table width="100%" cellspacing="0" cellpadding="0" border="0" '
            f'style="margin-top: 4px; margin-bottom: 14px; background-color: {t.code_bg};">'
            f'<tr><td style="padding: 5px 12px; background-color: {t.surface2}; color: {t.text_muted}; '
            f'font-size: {self.fs - 2}px;">{html.escape(lang_label)}{note} &nbsp;·&nbsp; '
            f'<a href="copy:{idx}">Copy</a>{action}</td></tr>'
            f'<tr><td style="padding: 10px 14px;"><pre style="font-family: \'{self.code_font}\'; '
            f'font-size: {self.fs - 1}px; color: {t.syntax["text"]};">{spans}</pre></td></tr></table>')

    def _math_html(self, tex: str, display: bool) -> str:
        t = self.theme
        size = self.fs + (4 if display else 2)
        res = self.math.render(tex, t.text, size)
        if res is None:
            return (f'<span style="font-family: \'{self.code_font}\'; color: {t.danger};">'
                    f'{html.escape(tex)}</span>')
        key, w, h = res
        img = f'<img src="math://{key}" width="{w}" height="{h}" style="vertical-align: middle;" />'
        if display:
            return f'<p align="center" style="margin-top: 6px; margin-bottom: 12px;">{img}</p>'
        return img

    def _directive_html(self, kind: str, target: str, caption: str) -> str:
        t = self.theme
        if kind == "figure":
            from visualizations.figures import render_figure
            res = render_figure(target, t)
            if res is None:
                return f'<p class="muted">[figure “{html.escape(target)}” unavailable]</p>'
            key, w, h = res
            cap = f'<br/><span style="color: {t.text_muted}; font-size: {self.fs - 2}px;">{html.escape(caption)}</span>' \
                if caption else ""
            return f'<p align="center"><img src="fig://{key}" width="{w}" height="{h}" />{cap}</p>'
        if kind == "viz":
            label_text = caption or "Open interactive visualisation"
            return (
                f'<table width="100%" cellspacing="0" cellpadding="10" border="0" '
                f'style="margin-bottom: 12px; background-color: {t.surface2};"><tr>'
                f'<td width="6" style="background-color: {t.accent};"></td>'
                f'<td><b>▶ Interactive visualisation</b><br/>'
                f'<a href="viz:{target}">{html.escape(label_text)}</a></td></tr></table>')
        if kind == "topic":
            return f'<p>↪ <a href="topic:{target}">{html.escape(caption or target)}</a></p>'
        return ""

    def _callout_html(self, kind: str, inner_html: str) -> str:
        t = self.theme
        style, title = CALLOUT_STYLE.get(kind, ("info", kind.title()))
        color = {"info": t.info, "success": t.success, "warning": t.warning, "danger": t.danger,
                 "accent": t.accent_text}[style]
        return (
            f'<table width="100%" cellspacing="0" cellpadding="10" border="0" '
            f'style="margin-top: 4px; margin-bottom: 14px; background-color: {t.surface2};"><tr>'
            f'<td width="5" style="background-color: {color};"></td>'
            f'<td><b style="color: {color};">{title}</b><br/>{inner_html}</td></tr></table>')


class MarkdownView(QTextBrowser):
    """QTextBrowser that renders academy Markdown and handles internal links.

    ``auto_height=True`` makes the browser exactly as tall as its content so
    several of them can be stacked inside one scroll area (lesson sections).
    """

    link_activated = Signal(str, str)   # scheme, target (topic/viz)

    def __init__(self, ctx, *, auto_height: bool = False, parent=None):
        super().__init__(parent)
        self.ctx = ctx
        self.auto_height = auto_height
        self.default_link_handling = True   # hosts that handle topic/viz links set this False
        self.run_time_hint_s = 0.0          # lessons whose examples need longer than the default time limit set this
        self.setOpenLinks(False)
        self.setOpenExternalLinks(False)
        self.anchorClicked.connect(self._on_anchor)
        self._source = ""
        self._code_blocks: list[tuple[str, str]] = []
        self._rendered_theme = -1
        if auto_height:
            self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
            self.document().documentLayout().documentSizeChanged.connect(self._fit)
        self.document().setDocumentMargin(2)

    # ------------------------------------------------------------- content
    def set_markdown(self, text: str) -> None:
        self._source = text
        self._render()

    def markdown_source(self) -> str:
        return self._source

    def rerender_if_needed(self) -> None:
        if self._rendered_theme != self.ctx.theme.version:
            self._render()

    def _render(self) -> None:
        tm = self.ctx.theme
        renderer = MarkdownRenderer(tm.theme, tm.font_size, tm.code_font, tm.ui_font)
        res = renderer.full_html(self._source)
        self._code_blocks = res.code_blocks
        self.document().setDefaultStyleSheet(renderer.css())
        self.setHtml(res.html)
        self._rendered_theme = tm.version
        if self.auto_height:
            self._fit()

    # --------------------------------------------------------------- sizing
    def _fit(self, *_):
        if not self.auto_height:
            return
        self.document().setTextWidth(self.viewport().width())
        h = int(self.document().size().height()) + 6
        if h != self.height():
            self.setFixedHeight(h)

    def resizeEvent(self, e):  # noqa: N802
        super().resizeEvent(e)
        if self.auto_height:
            self._fit()

    # ------------------------------------------------------------ resources
    def loadResource(self, rtype, url: QUrl):  # noqa: N802
        scheme = url.scheme()
        if scheme == "math":
            img = shared_renderer().image(url.host() or url.path().lstrip("/"))
            if img is not None:
                return img
        elif scheme == "fig":
            from visualizations.figures import figure_image
            img = figure_image(url.host() or url.path().lstrip("/"))
            if img is not None:
                return img
        return super().loadResource(rtype, url)

    # ----------------------------------------------------------------- links
    def _on_anchor(self, url: QUrl) -> None:
        scheme = url.scheme()
        target = url.toString()[len(scheme) + 1:]
        if scheme in ("http", "https", "mailto"):
            QDesktopServices.openUrl(url)
        elif scheme == "copy":
            idx = int(target)
            if 0 <= idx < len(self._code_blocks):
                QGuiApplication.clipboard().setText(self._code_blocks[idx][1])
                self.ctx.toast("Code copied to clipboard", "success")
        elif scheme == "play":
            idx = int(target)
            if 0 <= idx < len(self._code_blocks):
                _lang, code = self._code_blocks[idx]
                self.ctx.bus.python_time_hint.emit(float(self.run_time_hint_s))   # always sent: no stale hints
                self.ctx.bus.send_to_python_playground.emit(code, "From lesson")
                self.ctx.navigate("python")
        elif scheme in ("topic", "viz"):
            self.link_activated.emit(scheme, target)
            if not self.default_link_handling:
                return
            if scheme == "topic":
                self.ctx.navigate("learn", topic=target)
            else:
                self.ctx.navigate("visualizations", viz=target)
