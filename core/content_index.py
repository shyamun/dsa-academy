"""Cross-references between curriculum topics and every content registry.

Each registry (visualisations, questions, exercises, interview bank) declares
the topic ids it covers; this module answers "what can I use for topic X right
now?" for lesson and topic pages and the curriculum tracker.
"""
from __future__ import annotations

import logging
from collections import defaultdict

log = logging.getLogger(__name__)


def _safe(fn, default):
    try:
        return fn()
    except Exception:
        log.exception("Content registry failed to load")
        return default


def build_index(ctx) -> dict[str, dict[str, list]]:
    """topic_id -> {"viz": [...], "exercises": [...], "interview": [...], "questions": [...]}"""
    idx: dict[str, dict] = defaultdict(lambda: defaultdict(list))

    def viz():
        from visualizations.registry import all_visualizations
        for v in all_visualizations():
            for tid in v.topics:
                idx[tid]["viz"].append((v.id, v.title))
    _safe(viz, None)

    def exercises():
        from exercises.python_challenges import CHALLENGES
        for c in CHALLENGES:
            for tid in [c["topic"]] + c.get("also", []):
                idx[tid]["exercises"].append((c["id"], c["title"]))
    _safe(exercises, None)

    def interview():
        from exercises.interview_bank import all_interview_questions
        for q in all_interview_questions():
            for tid in q.get("topics", []):
                idx[tid]["interview"].append((q["id"], q["question"]))
    _safe(interview, None)

    def questions():
        from exercises.question_bank import all_questions
        for q in all_questions():
            idx[q["topic"]]["questions"].append(q["id"])
    _safe(questions, None)
    return idx


def related(ctx, topic_id: str) -> dict[str, list]:
    index = ctx.cached("content_index", lambda: build_index(ctx))
    canon = ctx.curriculum.canonical(topic_id).id
    merged: dict[str, list] = defaultdict(list)
    for tid in {topic_id, canon}:
        for k, v in index.get(tid, {}).items():
            for item in v:
                if item not in merged[k]:
                    merged[k].append(item)
    return merged
