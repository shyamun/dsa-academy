"""Roadmaps mapped onto curriculum topics.

DSA Academy has no roadmap yet, so these hooks are empty. ``Curriculum`` still calls them, so a roadmap can be
added later without changing the engine.
"""
from __future__ import annotations

ROADMAPS: tuple = ()


def iter_mapped_topic_ids():
    """Yield (roadmap code, topic id) for every roadmap item: nothing until a roadmap is added."""
    yield from ()
