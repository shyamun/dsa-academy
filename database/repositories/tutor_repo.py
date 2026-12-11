"""Optional AI-tutor transcript storage."""
from __future__ import annotations

from sqlalchemy import delete, select

from ..database import Database
from ..models import TutorMessage, utcnow


class TutorRepository:
    def __init__(self, db: Database):
        self.db = db

    def add(self, role: str, content: str, *, task: str = "chat", topic_id: str | None = None,
            provider: str = "") -> None:
        with self.db.session() as s:
            s.add(TutorMessage(user_id=self.db.user_id, role=role, content=content, task=task,
                               topic_id=topic_id, provider=provider, created_at=utcnow()))

    def recent(self, limit: int = 50) -> list[dict]:
        with self.db.session() as s:
            rows = s.scalars(select(TutorMessage).where(TutorMessage.user_id == self.db.user_id)
                             .order_by(TutorMessage.created_at.desc()).limit(limit)).all()
            return [{"role": r.role, "content": r.content, "task": r.task, "topic_id": r.topic_id,
                     "provider": r.provider, "created_at": r.created_at} for r in reversed(rows)]

    def clear(self) -> None:
        with self.db.session() as s:
            s.execute(delete(TutorMessage).where(TutorMessage.user_id == self.db.user_id))
