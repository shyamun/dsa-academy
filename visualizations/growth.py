"""Growth of the common complexity classes, drawn from the functions themselves."""
from __future__ import annotations

import math

from .engine import MplViz, Param, Step

# (label, function, plain-English name). Each curve is computed, never sketched.
CLASSES = (
    ("1", lambda n: 1.0, "constant"),
    ("log2 n", lambda n: math.log2(n), "logarithmic"),
    ("n", lambda n: float(n), "linear"),
    ("n log2 n", lambda n: n * math.log2(n), "linearithmic"),
    ("n^2", lambda n: float(n) ** 2, "quadratic"),
    ("2^n", lambda n: 2.0 ** n, "exponential"),
)
TEX = {"1": "1", "log2 n": r"\log_2 n", "n": "n", "n log2 n": r"n \log_2 n", "n^2": "n^2", "2^n": "2^n"}


class GrowthCurves(MplViz):
    title = "Growth of Common Complexity Classes"
    theory = ("Each curve is the number of basic steps \\( f(n) \\) for an input of size \\( n \\). "
              "Doubling \\( n \\) adds 1 step for \\( \\log_2 n \\), doubles \\( n \\), multiplies \\( n^2 \\) by 4 "
              "and squares \\( 2^n \\)."
              "\n\n$$\\frac{f(2n)}{f(n)} = 2^k \\quad \\mathrm{for} \\quad f(n) = n^k$$")
    base_interval_ms = 900

    def params(self):
        return [Param("n_max", "Largest n", "int", 32, 4, 64, 1,
                      tooltip="The right edge of the chart. Try 16, then 64, and watch 2^n leave the chart."),
                Param("log_y", "Logarithmic y axis", "bool", False,
                      tooltip="On a log scale every power n^k becomes a straight line of slope k.")]

    def compute(self, p):
        n_max = int(p["n_max"])
        ns = list(range(1, n_max + 1))
        steps = []
        for k, (name, fn, plain) in enumerate(CLASSES):
            ys = [fn(n) for n in ns]
            at = fn(n_max)
            ratio = fn(n_max) / fn(max(1, n_max // 2)) if n_max >= 2 else 1.0
            caption = (f"**{plain.capitalize()}: \\( {TEX[name]} \\)**\n\n"
                       f"At n = {n_max} this is **{at:,.0f}** steps"
                       + (f" (exactly {at:.3f})" if at < 100 and at != int(at) else "")
                       + f". Halving n to {max(1, n_max // 2)} would divide it by **{ratio:,.2f}**.")
            steps.append(Step({"upto": k, "ns": ns, "log_y": bool(p["log_y"])}, caption))
        last = CLASSES[-1][1](n_max) / CLASSES[-2][1](n_max)
        steps.append(Step({"upto": len(CLASSES) - 1, "ns": ns, "log_y": bool(p["log_y"]), "final": True},
                          f"**All six together.** At n = {n_max}, \\( 2^n \\) is **{last:,.0f}** times \\( n^2 \\). "
                          "Constants matter for small n, but the order of the curves for large n never changes."))
        return steps

    def render(self, step, index):
        ax = self.fresh_axes()
        st = step.state
        ns = st["ns"]
        top = max(CLASSES[4][1](ns[-1]), 10.0)          # keep n^2 on the chart; 2^n may leave it
        for k in range(st["upto"] + 1):
            name, fn, _ = CLASSES[k]
            ys = [fn(n) for n in ns]
            ax.plot(ns, ys, color=self.theme.color(k), linewidth=2.2 if k == st["upto"] else 1.5,
                    label=f"${TEX[name]}$")
        if st["log_y"]:
            ax.set_yscale("log")
            ax.set_ylim(0.5, max(top, 2.0 ** min(ns[-1], 60)) * 1.5)
        else:
            ax.set_ylim(0, top * 1.05)
        ax.set_xlim(1, ns[-1])
        ax.set_xlabel("input size n")
        ax.set_ylabel("steps f(n)")
        ax.legend(loc="upper left", fontsize=9)
        self.style_ax(ax)
