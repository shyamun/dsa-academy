"""Execution history (Python/SQL playgrounds) and coding-exercise submissions."""
from __future__ import annotations

import hashlib

from sqlalchemy import select
from sqlalchemy.dialects.sqlite import insert

from ..database import Database
from ..models import CodeRun, CodingExercise, ExerciseSubmission, utcnow


class HistoryRepository:
    def __init__(self, db: Database):
        self.db = db

    # ------------------------------------------------------------- code runs
    def add_run(self, language: str, code: str, ok: bool, duration_ms: int, output_preview: str = "",
                title: str = "") -> None:
        with self.db.session() as s:
            s.add(CodeRun(user_id=self.db.user_id, language=language, code=code, ok=ok,
                          duration_ms=int(duration_ms), output_preview=output_preview[:2000], title=title,
                          created_at=utcnow()))

    def runs(self, language: str, limit: int = 100) -> list[dict]:
        with self.db.session() as s:
            rows = s.scalars(select(CodeRun).where(CodeRun.user_id == self.db.user_id, CodeRun.language == language)
                             .order_by(CodeRun.created_at.desc()).limit(limit)).all()
            return [{"id": r.id, "code": r.code, "ok": r.ok, "duration_ms": r.duration_ms, "title": r.title,
                     "output_preview": r.output_preview, "created_at": r.created_at} for r in rows]

    # ------------------------------------------------------------- exercises
    def sync_exercises(self, exercises: list[dict]) -> None:
        if not exercises:
            return
        with self.db.session() as s:
            rows = [dict(id=e["id"], topic_id=e["topic"], language=e.get("language", "python"),
                         title=e["title"], difficulty=e.get("difficulty", "beginner"),
                         content_hash=hashlib.sha256(e.get("prompt", "").encode()).hexdigest()[:16],
                         active=True) for e in exercises]
            stmt = insert(CodingExercise)
            cols = {c.name: getattr(stmt.excluded, c.name) for c in CodingExercise.__table__.columns if c.name != "id"}
            s.execute(stmt.on_conflict_do_update(index_elements=["id"], set_=cols), rows)

    def add_submission(self, exercise_id: str, code: str, passed: bool, score: float, output: str,
                       duration_ms: int) -> None:
        with self.db.session() as s:
            s.add(ExerciseSubmission(user_id=self.db.user_id, exercise_id=exercise_id, code=code, passed=passed,
                                     score=score, output=output[:4000], duration_ms=duration_ms,
                                     submitted_at=utcnow()))

    def submissions(self, exercise_id: str | None = None, limit: int = 200) -> list[dict]:
        with self.db.session() as s:
            q = select(ExerciseSubmission).where(ExerciseSubmission.user_id == self.db.user_id)
            if exercise_id:
                q = q.where(ExerciseSubmission.exercise_id == exercise_id)
            rows = s.scalars(q.order_by(ExerciseSubmission.submitted_at.desc()).limit(limit)).all()
            return [{"exercise_id": r.exercise_id, "passed": r.passed, "score": r.score, "code": r.code,
                     "submitted_at": r.submitted_at} for r in rows]

    def best_scores(self) -> dict[str, float]:
        out: dict[str, float] = {}
        for sub in self.submissions(limit=100000):
            out[sub["exercise_id"]] = max(out.get(sub["exercise_id"], 0.0), sub["score"])
        return out
