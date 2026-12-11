"""Maths rendering, Markdown code blocks and every registered visualisation."""
import logging

import numpy as np
import pytest


def test_math_masks_are_transparent(qapp):
    """Regression: with Matplotlib 3.11 formulas rendered as opaque boxes."""
    from ui.widgets.math_render import MathRenderer
    mr = MathRenderer(None)
    key, w, h = mr.render(r"\int_0^1 x^2\,dx = \frac{1}{3}", "#E6E8EE")
    img = mr.image(key)
    alphas = [img.pixelColor(x, y).alpha() for x in range(0, img.width(), 2) for y in range(0, img.height(), 2)]
    assert min(alphas) == 0 and max(alphas) > 200
    assert np.mean(alphas) < 128


@pytest.mark.slow
@pytest.mark.gui
def test_every_visualisation_steps_through(ctx, caplog):
    from visualizations.registry import all_visualizations, create_visualization
    failures = []
    for spec in all_visualizations():
        caplog.clear()
        with caplog.at_level(logging.ERROR):
            try:
                viz = create_visualization(spec.id, ctx)
                viz.resize(900, 600)
                viz.recompute()
                if viz.steps[0].caption.startswith("**Could not compute"):
                    failures.append((spec.id, viz.steps[0].caption[:150]))
                for i in range(len(viz.steps)):
                    viz.show_step(i)
                viz.deleteLater()
            except Exception as exc:
                failures.append((spec.id, repr(exc)[:150]))
        failures += [(spec.id, r.getMessage()[:150]) for r in caplog.records if r.levelno >= logging.ERROR]
    assert not failures, failures


def test_markdown_reference_only_code_blocks_are_not_runnable(qapp):
    """```python-norun blocks are highlighted and copyable but never offered to the playground."""
    from core.theme_manager import THEMES
    from ui.widgets.markdown_view import MarkdownRenderer
    res = MarkdownRenderer(THEMES["dark"]).render(
        "```python\nprint(1)\n```\n\n```python-norun\nimport tensorflow as tf\n```\n")
    assert [lang for lang, _ in res.code_blocks] == ["python", "python-norun"]
    assert 'href="play:0"' in res.html and 'href="play:1"' not in res.html
    assert 'href="copy:1"' in res.html and "reference code" in res.html


def test_only_python_blocks_get_a_playground_link(qapp):
    """DSA Academy has no SQL playground, so other languages are shown and copyable but not runnable."""
    from core.theme_manager import THEMES
    from ui.widgets.markdown_view import MarkdownRenderer
    res = MarkdownRenderer(THEMES["dark"]).render("```sql\nSELECT 1;\n```\n\n```python\nprint(1)\n```\n")
    assert 'href="play:0"' not in res.html and 'href="play:1"' in res.html


def test_math_cases_environment_is_flattened_and_renders():
    """mathtext has no \\begin{cases}; normalize_tex flattens it into one line that renders."""
    from matplotlib.mathtext import MathTextParser
    from ui.widgets.math_render import normalize_tex
    bs = chr(92)
    tex = "f(x) = " + bs + "begin{cases} 1 & x > 0 " + bs + bs + " 0 & " + bs + "text{otherwise} " + bs + "end{cases}"
    out = normalize_tex(tex)
    assert "cases" not in out and bs + "left" + bs + "{" in out
    MathTextParser("path").parse("$" + out + "$")
