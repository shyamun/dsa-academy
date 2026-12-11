"""Learning-activity log: study time, streaks and history (all from real events)."""
from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timedelta, timezone

from sqlalchemy import select

from ..database import Database
from ..models import LearningActivity, utcnow


def to_local_date(ts: datetime) -> date:
    return ts.replace(tzinfo=timezone.utc).astimezone().date()


class ActivityRepository:
    def __init__(self, db: Database):
        self.db = db

    def log(self, kind: str, ref_id: str = "", *, section: str = "", domain_id: str = "",
            duration_s: int = 0, value: float | None = None, meta: dict | None = None) -> None:
        with self.db.session() as s:
            s.add(LearningActivity(user_id=self.db.user_id, ts=utcnow(), kind=kind, ref_id=ref_id,
                                   section=section, domain_id=domain_id, duration_s=int(duration_s),
                                   value=value, meta=meta or {}))

    def _rows_since(self, since_utc: datetime | None = None) -> list[LearningActivity]:
        with self.db.session() as s:
            q = select(LearningActivity).where(LearningActivity.user_id == self.db.user_id)
            if since_utc is not None:
                q = q.where(LearningActivity.ts >= since_utc)
            return list(s.scalars(q.order_by(LearningActivity.ts)).all())

    def study_seconds_by_day(self, days: int = 7) -> list[tuple[date, int]]:
        today = datetime.now().astimezone().date()
        start = today - timedelta(days=days - 1)
        rows = self._rows_since(utcnow() - timedelta(days=days + 1))
        totals: dict[date, int] = defaultdict(int)
        for r in rows:
            if r.kind == "study_time":
                totals[to_local_date(r.ts)] += r.duration_s
        return [(start + timedelta(days=i), totals.get(start + timedelta(days=i), 0)) for i in range(days)]

    def study_seconds_by_section(self, days: int | None = None) -> dict[str, int]:
        since = utcnow() - timedelta(days=days) if days else None
        out: dict[str, int] = defaultdict(int)
        for r in self._rows_since(since):
            if r.kind == "study_time":
                out[r.section or "other"] += r.duration_s
        return dict(out)

    def study_seconds_by_domain(self) -> dict[str, int]:
        out: dict[str, int] = defaultdict(int)
        for r in self._rows_since(None):
            if r.kind == "study_time" and r.domain_id:
                out[r.domain_id] += r.duration_s
        return dict(out)

    def total_study_seconds(self, days: int | None = None) -> int:
        since = utcnow() - timedelta(days=days) if days else None
        return sum(r.duration_s for r in self._rows_since(since) if r.kind == "study_time")

    def active_days(self) -> set[date]:
        return {to_local_date(r.ts) for r in self._rows_since(None)}

    def streaks(self) -> dict:
        days = self.active_days()
        today = datetime.now().astimezone().date()
        current = 0
        cursor = today if today in days else today - timedelta(days=1)
        while cursor in days:
            current += 1
            cursor -= timedelta(days=1)
        longest = run = 0
        prev: date | None = None
        for d in sorted(days):
            run = run + 1 if prev and d - prev == timedelta(days=1) else 1
            longest = max(longest, run)
            prev = d
        return {"current": current, "longest": longest, "active_days": len(days),
                "active_today": today in days}

    def counts_by_kind(self, days: int | None = None) -> dict[str, int]:
        since = utcnow() - timedelta(days=days) if days else None
        out: dict[str, int] = defaultdict(int)
        for r in self._rows_since(since):
            out[r.kind] += 1
        return dict(out)

    def by_kind(self, kind: str, limit: int = 500) -> list[dict]:
        """Most recent activities of one kind (newest first)."""
        with self.db.session() as s:
            rows = s.scalars(select(LearningActivity).where(LearningActivity.user_id == self.db.user_id,
                                                            LearningActivity.kind == kind)
                             .order_by(LearningActivity.ts.desc()).limit(limit)).all()
            return [{"ts": r.ts, "ref_id": r.ref_id, "value": r.value, "duration_s": r.duration_s,
                     "meta": r.meta or {}} for r in rows]

    def history(self, limit: int = 100, exclude_study_time: bool = True) -> list[dict]:
        with self.db.session() as s:
            q = select(LearningActivity).where(LearningActivity.user_id == self.db.user_id)
            if exclude_study_time:
                q = q.where(LearningActivity.kind != "study_time")
            rows = s.scalars(q.order_by(LearningActivity.ts.desc()).limit(limit)).all()
            return [{"ts": r.ts, "kind": r.kind, "ref_id": r.ref_id, "section": r.section,
                     "value": r.value, "meta": r.meta or {}} for r in rows]

    def heatmap(self, weeks: int = 16) -> dict[date, int]:
        """Activity events per local day for the last ``weeks`` weeks."""
        rows = self._rows_since(utcnow() - timedelta(weeks=weeks, days=1))
        out: dict[date, int] = defaultdict(int)
        for r in rows:
            out[to_local_date(r.ts)] += max(1, r.duration_s // 60) if r.kind == "study_time" else 1
        return dict(out)
