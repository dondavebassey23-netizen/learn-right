"""
Topic assessments and daily quizzes.
"""

from datetime import datetime, date
from typing import Optional, Any

from sqlalchemy import (
    String, Integer, Float, Boolean, DateTime, Date, Text, ForeignKey, func, JSON
)
from sqlalchemy.orm import Mapped, mapped_column

from learnright_backend.db.base import Base


class TopicAssessment(Base):
    """
    One end-of-topic assessment attempt.
    Questions + results stored as JSON for MVP speed.
    """

    __tablename__ = "topic_assessments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id", ondelete="CASCADE"), index=True)
    topic_id: Mapped[str] = mapped_column(String(100), index=True)
    subject: Mapped[str] = mapped_column(String(50), default="mathematics")

    # [{ "id": "q1", "question": "...", "options": ["A","B","C","D"], "correct_index": 0 }]
    questions: Mapped[Any] = mapped_column(JSON, nullable=False)

    # { "q1": 0, "q2": 2 }  student selected option indexes
    answers: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)

    score_percent: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    passed: Mapped[bool] = mapped_column(Boolean, default=False)
    is_submitted: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    submitted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


class DailyQuiz(Base):
    """
    One daily quiz attempt per student per day (MVP).
    """

    __tablename__ = "daily_quizzes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id", ondelete="CASCADE"), index=True)
    quiz_date: Mapped[date] = mapped_column(Date, index=True)
    subject: Mapped[str] = mapped_column(String(50), default="mathematics")

    questions: Mapped[Any] = mapped_column(JSON, nullable=False)
    answers: Mapped[Optional[Any]] = mapped_column(JSON, nullable=True)

    score_percent: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    is_submitted: Mapped[bool] = mapped_column(Boolean, default=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    submitted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)