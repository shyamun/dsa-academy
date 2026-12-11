"""Saved ML/DL/RL experiments."""
from __future__ import annotations

from sqlalchemy import delete, select

from ..database import Database
from ..models import Experiment, utcnow


class ExperimentRepository:
    def __init__(self, db: Database):
        self.db = db

    def save(self, *, name: str, kind: str, task: str = "", dataset: str = "", target: str = "",
             features: list | None = None, algorithm: str = "", params: dict | None = None,
             metrics: dict | None = None, artifact_path: str = "", duration_s: float = 0.0, notes: str = "") -> int:
        with self.db.session() as s:
            e = Experiment(user_id=self.db.user_id, name=name, kind=kind, task=task, dataset=dataset, target=target,
                           features=features or [], algorithm=algorithm, params=_jsonable(params or {}),
                           metrics=_jsonable(metrics or {}), artifact_path=artifact_path,
                           duration_s=float(duration_s), notes=notes, created_at=utcnow())
            s.add(e)
            s.flush()
            return e.id

    def list(self, kind: str | None = None, limit: int = 200) -> list[dict]:
        with self.db.session() as s:
            q = select(Experiment).where(Experiment.user_id == self.db.user_id)
            if kind:
                q = q.where(Experiment.kind == kind)
            rows = s.scalars(q.order_by(Experiment.created_at.desc()).limit(limit)).all()
            return [_exp(e) for e in rows]

    def get(self, exp_id: int) -> dict | None:
        with self.db.session() as s:
            e = s.get(Experiment, exp_id)
            return _exp(e) if e else None

    def update_notes(self, exp_id: int, notes: str) -> None:
        with self.db.session() as s:
            e = s.get(Experiment, exp_id)
            if e:
                e.notes = notes

    def delete(self, exp_id: int) -> None:
        with self.db.session() as s:
            s.execute(delete(Experiment).where(Experiment.id == exp_id, Experiment.user_id == self.db.user_id))


def _jsonable(d: dict) -> dict:
    out = {}
    for k, v in d.items():
        if isinstance(v, (str, int, float, bool)) or v is None:
            out[str(k)] = v
        elif isinstance(v, dict):
            out[str(k)] = _jsonable(v)
        elif isinstance(v, (list, tuple)):
            out[str(k)] = [x if isinstance(x, (str, int, float, bool)) or x is None else str(x) for x in v]
        else:
            try:
                out[str(k)] = float(v)
            except (TypeError, ValueError):
                out[str(k)] = str(v)
    return out


def _exp(e: Experiment) -> dict:
    return {"id": e.id, "name": e.name, "kind": e.kind, "task": e.task, "dataset": e.dataset, "target": e.target,
            "features": list(e.features or []), "algorithm": e.algorithm, "params": dict(e.params or {}),
            "metrics": dict(e.metrics or {}), "artifact_path": e.artifact_path, "duration_s": e.duration_s,
            "notes": e.notes, "created_at": e.created_at}
