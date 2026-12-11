"""Offline LaTeX-style maths rendering via Matplotlib mathtext.

Each equation is rendered **once** (black glyphs on transparency, 2× resolution
for HiDPI) and cached in memory and on disk. Theme colours are applied by
recolouring the alpha mask with a ``SourceIn`` composite, so switching between
dark and light themes never re-runs mathtext.

Mathtext supports a large TeX subset (fractions, sums, integrals, Greek,
accents, \\mathbf, \\mathbb, \\sqrt, \\left/\\right…) but not environments such
as ``bmatrix`` or ``cases`` – lessons write matrices as tables instead.
"""
from __future__ import annotations

import hashlib
import io
import logging
import re
from pathlib import Path

from PySide6.QtGui import QColor, QImage, QPainter

log = logging.getLogger(__name__)

_SCALE = 2

_FONT_CMD = re.compile(r"\\(mathbf|boldsymbol|mathbb|mathrm|mathcal|mathit|mathsf|hat|tilde|bar|vec|dot|ddot|"
                       r"widehat|widetilde|overline)\s*(\\[A-Za-z]+|[A-Za-z0-9])")


def _brace_frac_args(tex: str) -> str:
    """Rewrite TeX shorthand such as \\frac12 or \\frac1{N_k} as \\frac{1}{2} / \\frac{1}{N_k} (recursively)."""
    out, i, n = [], 0, len(tex)
    while i < n:
        if tex.startswith("\\frac", i) and not tex[i + 5:i + 6].isalpha():
            out.append("\\frac")
            i += 5
            for _ in range(2):
                while i < n and tex[i] == " ":
                    i += 1
                if i >= n:
                    break
                if tex[i] == "{":
                    depth, j = 0, i
                    while j < n:
                        depth += tex[j] == "{"
                        depth -= tex[j] == "}"
                        if depth == 0:
                            break
                        j += 1
                    out.append("{" + _brace_frac_args(tex[i + 1:j]) + "}")
                    i = j + 1
                elif tex[i] == "\\":
                    m = re.match(r"\\[A-Za-z]+|\\.", tex[i:])
                    out.append("{" + m.group(0) + "}")
                    i += len(m.group(0))
                else:
                    out.append("{" + tex[i] + "}")
                    i += 1
        else:
            out.append(tex[i])
            i += 1
    return "".join(out)


_CASES = re.compile(r"\\begin\{cases\}(.*?)\\end\{cases\}", re.S)


def _flatten_cases(tex: str) -> str:
    """mathtext has no multi-row environments: write ``cases`` on one line as ``{ a, cond   b, cond``."""
    def one(m: re.Match) -> str:
        rows = [r.strip() for r in re.split(r"\\\\", m.group(1)) if r.strip()]
        cells = [r",\;".join(c.strip() for c in row.split("&")) for row in rows]
        return r"\left\{ " + r" \quad ".join(cells) + r" \right."
    return _CASES.sub(one, tex)


def normalize_tex(tex: str) -> str:
    """Adapt common LaTeX habits to Matplotlib mathtext (which needs braces after font commands, etc.)."""
    tex = _flatten_cases(tex)
    tex = tex.replace(r"\tfrac", r"\frac").replace(r"\dfrac", r"\frac")
    tex = _FONT_CMD.sub(lambda m: "\\" + m.group(1) + "{" + m.group(2) + "}", tex)
    tex = re.sub(r"\\ge(?![A-Za-z])", r"\\geq", tex)
    tex = re.sub(r"\\le(?![A-Za-z])", r"\\leq", tex)
    for latex, mathtext_name in _ALIASES:                # LaTeX synonyms mathtext does not know
        tex = re.sub(latex + r"(?![A-Za-z])", lambda _m, n=mathtext_name: n, tex)
    return _brace_frac_args(tex)


_ALIASES = ((r"\\lnot", r"\neg"), (r"\\land", r"\wedge"), (r"\\lor", r"\vee"), (r"\\gets", r"\leftarrow"),
            (r"\\implies", r"\Rightarrow"), (r"\\iff", r"\Leftrightarrow"),
            (r"\\bmod", r"\,\mathrm{mod}\,"), (r"\\mod", r"\;\mathrm{mod}\;"),
            (r"\\[lr]Vert", r"\Vert"), (r"\\[lr]vert", r"\vert"),   # amsmath norm/abs delimiters
            (r"\\[Bb]ig{1,2}[lr]?", ""))   # (regex, literal replacement); manual delimiter sizing is dropped


class MathRenderer:
    def __init__(self, cache_dir: Path | None = None):
        self.cache_dir = cache_dir / "math" if cache_dir else None
        if self.cache_dir:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._masks: dict[str, QImage] = {}
        self._colored: dict[str, tuple[QImage, int, int]] = {}
        self.failures: dict[str, str] = {}

    @staticmethod
    def base_key(tex: str, size: int) -> str:
        return hashlib.sha1(f"{tex}|{size}|v5".encode()).hexdigest()[:20]

    def _mask(self, tex: str, size: int) -> QImage | None:
        key = self.base_key(tex, size)
        if key in self._masks:
            return self._masks[key]
        path = self.cache_dir / f"{key}.png" if self.cache_dir else None
        data = path.read_bytes() if path is not None and path.exists() else None
        if data is None:
            data = self._render_png(tex, size)
            if data is None:
                return None
            if path is not None:
                try:
                    path.write_bytes(data)
                except OSError:
                    pass
        img = QImage.fromData(data, "PNG")
        if img.isNull():
            return None
        img = img.convertToFormat(QImage.Format.Format_ARGB32_Premultiplied)
        self._masks[key] = img
        return img

    def render(self, tex: str, color: str, size: int = 15) -> tuple[str, int, int] | None:
        """Return (key, logical_width, logical_height) for a coloured rendering, or None on failure."""
        key = self.base_key(tex, size) + color.lstrip("#").lower()
        if key in self._colored:
            _img, w, h = self._colored[key]
            return key, w, h
        mask = self._mask(tex, size)
        if mask is None:
            return None
        img = mask.copy()
        p = QPainter(img)
        p.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
        p.fillRect(img.rect(), QColor(color))
        p.end()
        img.setDevicePixelRatio(_SCALE)
        w, h = img.width() // _SCALE, img.height() // _SCALE
        self._colored[key] = (img, w, h)
        return key, w, h

    def image(self, key: str) -> QImage | None:
        entry = self._colored.get(key)
        return entry[0] if entry else None

    def _render_png(self, tex: str, size: int) -> bytes | None:
        """Render black ink on white with Agg, then turn ink coverage into an alpha mask.

        Deriving alpha from coverage does not depend on how a Matplotlib version handles transparent figures
        (``math_to_image`` produced fully opaque images with Matplotlib 3.11).
        """
        try:
            import matplotlib
            import numpy as np
            from matplotlib import mathtext
            from matplotlib.backends.backend_agg import FigureCanvasAgg
            from matplotlib.figure import Figure
            from matplotlib.font_manager import FontProperties
            from matplotlib.image import imsave
            text = f"${normalize_tex(tex)}$"
            prop = FontProperties(size=size, math_fontfamily="cm")
            with matplotlib.rc_context({"mathtext.fontset": "cm"}):
                width, height, depth, *_ = mathtext.MathTextParser("path").parse(text, dpi=72, prop=prop)
                fig = Figure(figsize=(max(width, 1) / 72.0, max(height, 1) / 72.0), dpi=72 * _SCALE)
                fig.patch.set_facecolor("white")
                fig.text(0, depth / height if height else 0, text, fontproperties=prop, color="black")
                canvas = FigureCanvasAgg(fig)
                canvas.draw()
                rgba = np.asarray(canvas.buffer_rgba())
            mask = np.zeros_like(rgba)
            mask[..., 3] = 255 - rgba[..., :3].min(axis=2)          # darkest channel = ink coverage
            buf = io.BytesIO()
            imsave(buf, mask, format="png")
            return buf.getvalue()
        except Exception as exc:
            self.failures[tex] = str(exc)
            log.warning("Math render failed for %r: %s", tex, exc)
            return None

    def validate(self, tex: str) -> str | None:
        """Return an error message if ``tex`` cannot be rendered (used by tests)."""
        try:
            import matplotlib
            from matplotlib import mathtext
            from matplotlib.font_manager import FontProperties
            with matplotlib.rc_context({"mathtext.fontset": "cm"}):
                mathtext.math_to_image(f"${normalize_tex(tex)}$", io.BytesIO(), prop=FontProperties(size=12), dpi=72,
                                       format="png")
            return None
        except Exception as exc:
            return str(exc)


_shared: MathRenderer | None = None


def shared_renderer() -> MathRenderer:
    global _shared
    if _shared is None:
        try:
            from config.settings import default_paths
            _shared = MathRenderer(default_paths().cache_dir)
        except Exception:
            _shared = MathRenderer(None)
    return _shared


def prewarm_imports() -> None:
    """Import the heavy rendering stack off the GUI thread (imports only – no rendering)."""
    import markdown  # noqa: F401
    import matplotlib.mathtext  # noqa: F401
    import matplotlib.font_manager  # noqa: F401
    from pygments.lexers import get_lexer_by_name
    for lang in ("python", "text", "bash"):
        get_lexer_by_name(lang)
    import pygments.formatters.html  # noqa: F401
    # visualisations and charts: the second-heaviest imports
    import matplotlib.figure  # noqa: F401
    import matplotlib.backends.backend_agg  # noqa: F401
    import matplotlib.backends.backend_qtagg  # noqa: F401
