"""Application-wide event bus.

Components publish domain events here instead of holding references to each
other (e.g. the quiz engine emits ``quiz_completed`` and the dashboard, revision
page and analytics page refresh themselves when they are next shown).
"""
from __future__ import annotations

from PySide6.QtCore import QObject, Signal


class EventBus(QObject):
    # learning progress
    lesson_opened = Signal(str)            # topic id
    lesson_completed = Signal(str)         # topic id
    progress_changed = Signal()
    # assessments & practice
    quiz_completed = Signal(str, float)    # scope, percent
    exercise_submitted = Signal(str, bool)  # exercise id, passed
    revision_changed = Signal()
    # personal knowledge
    notes_changed = Signal()
    bookmarks_changed = Signal()
    marks_changed = Signal(str)            # topic id
    # experiments / labs
    experiment_saved = Signal(int)
    activity_logged = Signal()
    # UI
    theme_changed = Signal(str)
    toast_requested = Signal(str, str)     # message, kind (info/success/warning/error)
    navigate_requested = Signal(str, dict)  # section id, params
    send_to_python_playground = Signal(str, str)  # code, title
    python_time_hint = Signal(float)              # seconds the next code sent to the playground needs (0 = default)
    tutor_requested = Signal(str, str)     # task, context text
