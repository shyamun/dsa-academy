"""Per-topic learning progress (always stored against the canonical topic id)."""
from __future__ import annotations

from sqlalchemy import select

from ..database import Database
from ..models import LessonProgress, utcnow

STATUSES = ("not_started", "in_progress", "completed")


class ProgressRepository:
    def __init__(self, db: Database):
        self.db = db

    def _row(self, s, topic_id: str, create: bool = True) -> LessonProgress | None:
        row = s.scalars(select(LessonProgress).where(LessonProgress.user_id == self.db.user_id,
                                                     LessonProgress.topic_id == topic_id)).first()
        if row is None and create:
            row = LessonProgress(user_id=self.db.user_id, topic_id=topic_id, status="not_started",
                                 percent=0.0, sections_viewed=[], time_spent_s=0)
            s.add(row)
        return row

    def get(self, topic_id: str) -> dict | None:
        with self.db.session() as s:
            row = self._row(s, topic_id, create=False)
            return _as_dict(row) if row else None

    def open_topic(self, topic_id: str) -> dict:
        with self.db.session() as s:
            row = self._row(s, topic_id)
            now = utcnow()
            if row.first_opened is None:
                row.first_opened = now
            row.last_opened = now
            if row.status == "not_started":
                row.status = "in_progress"
            s.flush()
            return _as_dict(row)

    def mark_section_viewed(self, topic_id: str, section: str, total_sections: int) -> float:
        with self.db.session() as s:
            row = self._row(s, topic_id)
            viewed = list(row.sections_viewed or [])
            if section not in viewed:
                viewed.append(section)
                row.sections_viewed = viewed
            if row.status != "completed":
                row.percent = round(min(99.0, 100.0 * len(viewed) / max(1, total_sections)), 1)
                if row.status == "not_started":
                    row.status = "in_progress"
            return row.percent

    def set_completed(self, topic_id: str, completed: bool = True) -> None:
        with self.db.session() as s:
            row = self._row(s, topic_id)
            if completed:
                row.status = "completed"
                row.percent = 100.0
                row.completed_at = utcnow()
                if row.first_opened is None:
                    row.first_opened = row.completed_at
            else:
                row.status = "in_progress"
                row.completed_at = None
                row.percent = min(row.percent, 99.0)

    def add_time(self, topic_id: str, seconds: int) -> None:
        if seconds <= 0:
            return
        with self.db.session() as s:
            row = self._row(s, topic_id)
            row.time_spent_s = (row.time_spent_s or 0) + int(seconds)

    def statuses(self) -> dict[str, str]:
        with self.db.session() as s:
            rows = s.execute(select(LessonProgress.topic_id, LessonProgress.status)
                             .where(LessonProgress.user_id == self.db.user_id)).all()
            return {tid: st for tid, st in rows}

    def all(self) -> list[dict]:
        with self.db.session() as s:
            rows = s.scalars(select(LessonProgress).where(LessonProgress.user_id == self.db.user_id)).all()
            return [_as_dict(r) for r in rows]

    def recent(self, limit: int = 5) -> list[dict]:
        with self.db.session() as s:
            rows = s.scalars(select(LessonProgress)
                             .where(LessonProgress.user_id == self.db.user_id,
                                    LessonProgress.last_opened.is_not(None))
                             .order_by(LessonProgress.last_opened.desc()).limit(limit)).all()
            return [_as_dict(r) for r in rows]

    # --------------------------------------------------------- aggregation
    def summary(self, curriculum) -> dict:
        """Domain/module/overall completion computed from real progress rows."""
        statuses = self.statuses()
        modules: dict[str, dict] = {}
        domains: dict[str, dict] = {}
        total = done = started = 0
        for t in curriculum.canonical_topics():
            st = statuses.get(t.id, "not_started")
            m = modules.setdefault(t.module_id, {"total": 0, "completed": 0, "in_progress": 0})
            d = domains.setdefault(t.domain_id, {"total": 0, "completed": 0, "in_progress": 0})
            for bucket in (m, d):
                bucket["total"] += 1
                if st == "completed":
                    bucket["completed"] += 1
                elif st == "in_progress":
                    bucket["in_progress"] += 1
            total += 1
            done += st == "completed"
            started += st == "in_progress"
        for bucket in list(modules.values()) + list(domains.values()):
            bucket["percent"] = round(100.0 * bucket["completed"] / bucket["total"], 1) if bucket["total"] else 0.0
        return {
            "overall": {"total": total, "completed": done, "in_progress": started,
                        "percent": round(100.0 * done / total, 1) if total else 0.0},
            "modules": modules,
            "domains": domains,
            "completed_modules": sum(1 for m in modules.values() if m["total"] and m["completed"] == m["total"]),
            "completed_domains": sum(1 for d in domains.values() if d["total"] and d["completed"] == d["total"]),
        }


def _as_dict(row: LessonProgress) -> dict:
    return {
        "topic_id": row.topic_id, "status": row.status, "percent": row.percent,
        "sections_viewed": list(row.sections_viewed or []), "time_spent_s": row.time_spent_s or 0,
        "first_opened": row.first_opened, "last_opened": row.last_opened, "completed_at": row.completed_at,
    }
