"""Synchronise authored content (question bank, exercises) into the database.

Content lives in Python/Markdown source files; the database only stores copies
needed for joins and history. A fingerprint in ``app_meta`` skips work when
nothing changed, so normal start-up costs a few milliseconds.
"""
from __future__ import annotations

import hashlib
import json
import logging

log = logging.getLogger(__name__)


def _fp(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()[:16]


def sync_all_content(ctx, force: bool = False) -> dict:
    report = {}
    try:
        from exercises.question_bank import all_questions
        questions = all_questions()
        fp = _fp(questions)
        if force or ctx.db.get_meta("questions_fp") != fp:
            ctx.repos.quiz.sync_questions(questions)
            ctx.db.set_meta("questions_fp", fp)
        report["questions"] = len(questions)
    except Exception:
        log.exception("Question bank sync failed")
    try:
        from exercises.python_challenges import CHALLENGES
        fp = _fp([c["id"] for c in CHALLENGES])
        if force or ctx.db.get_meta("exercises_fp") != fp:
            ctx.repos.history.sync_exercises(CHALLENGES)
            ctx.db.set_meta("exercises_fp", fp)
        report["exercises"] = len(CHALLENGES)
    except Exception:
        log.exception("Exercise sync failed")
    return report
