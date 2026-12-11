"""Spaced repetition with the SM-2 algorithm (Wozniak, 1987)."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, func, select

from ..database import Database
from ..models import RevisionItem, RevisionLog, utcnow


@dataclass
class SM2State:
    ease: float = 2.5
    interval_days: float = 0.0
    repetitions: int = 0
    lapses: int = 0


def sm2_update(state: SM2State, grade: int) -> SM2State:
    """One SM-2 step. ``grade`` is the self-assessed recall quality 0–5.

    * grade ≥ 3 (successful recall): interval 1 → 6 → interval × EF; repetitions += 1
    * grade < 3: repetitions reset, interval back to 1 day, lapse counted
    * EF' = EF + (0.1 − (5 − q)(0.08 + (5 − q)·0.02)), floored at 1.3
    """
    if not 0 <= grade <= 5:
        raise ValueError("grade must be 0..5")
    ease = max(1.3, state.ease + (0.1 - (5 - grade) * (0.08 + (5 - grade) * 0.02)))
    if grade >= 3:
        if state.repetitions == 0:
            interval = 1.0
        elif state.repetitions == 1:
            interval = 6.0
        else:
            interval = round(state.interval_days * state.ease, 1)
        return SM2State(ease=ease, interval_days=interval, repetitions=state.repetitions + 1, lapses=state.lapses)
    return SM2State(ease=ease, interval_days=1.0, repetitions=0, lapses=state.lapses + 1)


class RevisionRepository:
    def __init__(self, db: Database):
        self.db = db

    def add_item(self, front: str, back: str = "", *, item_type: str = "custom", item_ref: str = "",
                 topic_id: str | None = None, due_now: bool = True) -> int:
        with self.db.session() as s:
            if item_ref:
                existing = s.scalars(select(RevisionItem).where(RevisionItem.user_id == self.db.user_id,
                                                                RevisionItem.item_type == item_type,
                                                                RevisionItem.item_ref == item_ref)).first()
                if existing:
                    existing.suspended = False
                    return existing.id
            item = RevisionItem(user_id=self.db.user_id, item_type=item_type, item_ref=item_ref, topic_id=topic_id,
                                front=front, back=back, due_at=utcnow() if due_now else utcnow() + timedelta(days=1))
            s.add(item)
            s.flush()
            return item.id

    def has_item(self, item_type: str, item_ref: str) -> bool:
        with self.db.session() as s:
            return s.scalars(select(RevisionItem.id).where(RevisionItem.user_id == self.db.user_id,
                                                           RevisionItem.item_type == item_type,
                                                           RevisionItem.item_ref == item_ref,
                                                           RevisionItem.suspended.is_(False))).first() is not None

    def due_items(self, now: datetime | None = None, limit: int = 200) -> list[dict]:
        now = now or utcnow()
        with self.db.session() as s:
            rows = s.scalars(select(RevisionItem).where(RevisionItem.user_id == self.db.user_id,
                                                        RevisionItem.suspended.is_(False),
                                                        RevisionItem.due_at <= now)
                             .order_by(RevisionItem.due_at).limit(limit)).all()
            return [_item(r) for r in rows]

    def all_items(self) -> list[dict]:
        with self.db.session() as s:
            rows = s.scalars(select(RevisionItem).where(RevisionItem.user_id == self.db.user_id)
                             .order_by(RevisionItem.due_at)).all()
            return [_item(r) for r in rows]

    def review(self, item_id: int, grade: int, now: datetime | None = None) -> dict:
        now = now or utcnow()
        with self.db.session() as s:
            item = s.get(RevisionItem, item_id)
            before = item.interval_days
            new = sm2_update(SM2State(item.ease, item.interval_days, item.repetitions, item.lapses), grade)
            item.ease, item.interval_days, item.repetitions, item.lapses = (
                new.ease, new.interval_days, new.repetitions, new.lapses)
            item.last_reviewed_at = now
            item.due_at = now + timedelta(days=new.interval_days)
            s.add(RevisionLog(item_id=item.id, reviewed_at=now, grade=grade, interval_before=before,
                              interval_after=new.interval_days, ease_after=new.ease))
            return _item(item)

    def set_suspended(self, item_id: int, suspended: bool) -> None:
        with self.db.session() as s:
            item = s.get(RevisionItem, item_id)
            if item:
                item.suspended = suspended

    def delete_item(self, item_id: int) -> None:
        with self.db.session() as s:
            s.execute(delete(RevisionItem).where(RevisionItem.id == item_id,
                                                 RevisionItem.user_id == self.db.user_id))

    def stats(self) -> dict:
        now = utcnow()
        local_midnight = datetime.now().astimezone().replace(hour=0, minute=0, second=0, microsecond=0)
        start_utc = local_midnight.astimezone(timezone.utc).replace(tzinfo=None)
        with self.db.session() as s:
            total = s.scalar(select(func.count(RevisionItem.id)).where(RevisionItem.user_id == self.db.user_id,
                                                                       RevisionItem.suspended.is_(False))) or 0
            due = s.scalar(select(func.count(RevisionItem.id)).where(RevisionItem.user_id == self.db.user_id,
                                                                     RevisionItem.suspended.is_(False),
                                                                     RevisionItem.due_at <= now)) or 0
            reviewed_today = s.scalar(select(func.count(RevisionLog.id))
                                      .join(RevisionItem, RevisionItem.id == RevisionLog.item_id)
                                      .where(RevisionItem.user_id == self.db.user_id,
                                             RevisionLog.reviewed_at >= start_utc)) or 0
            mature = s.scalar(select(func.count(RevisionItem.id)).where(RevisionItem.user_id == self.db.user_id,
                                                                        RevisionItem.interval_days >= 21)) or 0
        return {"total": total, "due": due, "reviewed_today": reviewed_today, "mature": mature}

    def forecast(self, days: int = 14) -> list[int]:
        """Number of cards falling due on each of the next ``days`` days."""
        now = utcnow()
        counts = [0] * days
        for it in self.all_items():
            if it["suspended"]:
                continue
            delta = (it["due_at"] - now).total_seconds() / 86400
            idx = max(0, int(delta)) if delta > 0 else 0
            if idx < days:
                counts[idx] += 1
        return counts

    def log(self, limit: int = 200) -> list[dict]:
        with self.db.session() as s:
            rows = s.execute(select(RevisionLog, RevisionItem.front)
                             .join(RevisionItem, RevisionItem.id == RevisionLog.item_id)
                             .where(RevisionItem.user_id == self.db.user_id)
                             .order_by(RevisionLog.reviewed_at.desc()).limit(limit)).all()
            return [{"reviewed_at": lg.reviewed_at, "grade": lg.grade, "interval_after": lg.interval_after,
                     "front": front} for lg, front in rows]


def _item(r: RevisionItem) -> dict:
    return {"id": r.id, "item_type": r.item_type, "item_ref": r.item_ref, "topic_id": r.topic_id,
            "front": r.front, "back": r.back, "ease": r.ease, "interval_days": r.interval_days,
            "repetitions": r.repetitions, "lapses": r.lapses, "due_at": r.due_at,
            "last_reviewed_at": r.last_reviewed_at, "suspended": r.suspended}
