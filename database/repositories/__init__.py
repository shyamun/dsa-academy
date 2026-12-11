"""Repository objects: every database read/write the UI performs goes through these."""
from __future__ import annotations

from dataclasses import dataclass

from ..database import Database
from .activity_repo import ActivityRepository
from .curriculum_repo import CurriculumRepository
from .experiment_repo import ExperimentRepository
from .history_repo import HistoryRepository
from .notes_repo import NotesRepository
from .progress_repo import ProgressRepository
from .project_repo import ProjectRepository
from .quiz_repo import QuizRepository
from .revision_repo import RevisionRepository
from .tutor_repo import TutorRepository


@dataclass
class Repositories:
    curriculum: CurriculumRepository
    progress: ProgressRepository
    activity: ActivityRepository
    quiz: QuizRepository
    notes: NotesRepository
    revision: RevisionRepository
    experiments: ExperimentRepository
    history: HistoryRepository
    projects: ProjectRepository
    tutor: TutorRepository

    @classmethod
    def create(cls, db: Database) -> "Repositories":
        return cls(
            curriculum=CurriculumRepository(db),
            progress=ProgressRepository(db),
            activity=ActivityRepository(db),
            quiz=QuizRepository(db),
            notes=NotesRepository(db),
            revision=RevisionRepository(db),
            experiments=ExperimentRepository(db),
            history=HistoryRepository(db),
            projects=ProjectRepository(db),
            tutor=TutorRepository(db),
        )
