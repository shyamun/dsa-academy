"""Project library sync and per-project progress/checklists."""
from __future__ import annotations

from sqlalchemy import select, update
from sqlalchemy.dialects.sqlite import insert

from ..database import Database
from ..models import Project, ProjectProgress, utcnow


class ProjectRepository:
    def __init__(self, db: Database):
        self.db = db

    def sync(self, projects: list[dict]) -> None:
        with self.db.session() as s:
            s.execute(update(Project).values(active=False))
            if not projects:
                return
            rows = [dict(id=p["id"], title=p["title"], level=p.get("level", "beginner"),
                         domain_id=p.get("domain", ""), summary=p.get("summary", ""),
                         content_hash=p.get("hash", ""), active=True) for p in projects]
            stmt = insert(Project)
            cols = {c.name: getattr(stmt.excluded, c.name) for c in Project.__table__.columns if c.name != "id"}
            s.execute(stmt.on_conflict_do_update(index_elements=["id"], set_=cols), rows)

    def progress(self, project_id: str) -> dict:
        with self.db.session() as s:
            row = s.scalars(select(ProjectProgress).where(ProjectProgress.user_id == self.db.user_id,
                                                          ProjectProgress.project_id == project_id)).first()
            if not row:
                return {"status": "not_started", "checklist": {}, "notes": ""}
            return {"status": row.status, "checklist": dict(row.checklist or {}), "notes": row.notes,
                    "started_at": row.started_at, "completed_at": row.completed_at}

    def all_progress(self) -> dict[str, dict]:
        with self.db.session() as s:
            rows = s.scalars(select(ProjectProgress).where(ProjectProgress.user_id == self.db.user_id)).all()
            return {r.project_id: {"status": r.status, "checklist": dict(r.checklist or {})} for r in rows}

    def update(self, project_id: str, *, status: str | None = None, checklist: dict | None = None,
               notes: str | None = None) -> None:
        with self.db.session() as s:
            row = s.scalars(select(ProjectProgress).where(ProjectProgress.user_id == self.db.user_id,
                                                          ProjectProgress.project_id == project_id)).first()
            if not row:
                row = ProjectProgress(user_id=self.db.user_id, project_id=project_id, status="not_started",
                                      checklist={}, notes="")
                s.add(row)
            now = utcnow()
            if checklist is not None:
                row.checklist = {str(k): bool(v) for k, v in checklist.items()}
                if row.status == "not_started" and any(row.checklist.values()):
                    row.status = "in_progress"
                    row.started_at = row.started_at or now
            if status is not None:
                row.status = status
                if status == "in_progress":
                    row.started_at = row.started_at or now
                if status == "completed":
                    row.completed_at = now
                    row.started_at = row.started_at or now
            if notes is not None:
                row.notes = notes
            row.updated_at = now
