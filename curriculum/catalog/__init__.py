"""The ordered list of curriculum domains (learning path order)."""
from __future__ import annotations

from . import (advanced_topics, algorithm_design, foundations, graphs, interview_prep, linear_structures,
               searching_sorting, trees)

DOMAIN_MODULES = [foundations, linear_structures, searching_sorting, trees, graphs, algorithm_design,
                  advanced_topics, interview_prep]


def load_domains():
    """Fresh domain specs (the Curriculum mutates ids/order on them)."""
    import copy
    return [copy.deepcopy(m.DOMAIN) for m in DOMAIN_MODULES]
