"""
Subtopics (lessons) under a topic.
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    String, Integer, Boolean, DateTime, Text, ForeignKey, UniqueConstraint, func
)
from sqlalchemy.orm import Mapped, mapped_column

from learnright_backend.db.base import Base


class Subtopic(Base):
    __tablename__ = "subtopics"
    __table_args__ = (
        UniqueConstraint("topic_id", "subtopic_id", name="uq_topic_subtopic"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    # matches topics.topic_id (string slug), e.g. algebra-linear-equations
    topic_id: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    subtopic_id: Mapped[str] = mapped_column(String(100), index=True, nullable=False)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    order_index: Mapped[int] = mapped_column(Integer, default=1)
    is_required: Mapped[bool] = mapped_column(Boolean, default=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )


class SubtopicProgress(Base):
    """Per-student progress on a single subtopic/lesson."""

    __tablename__ = "subtopic_progress"
    __table_args__ = (
        UniqueConstraint(
            "student_id", "subtopic_id", name="uq_student_subtopic_progress"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id", ondelete="CASCADE"), index=True
    )
    topic_id: Mapped[str] = mapped_column(String(100), index=True)
    subtopic_id: Mapped[str] = mapped_column(String(100), index=True)
    # not_started | in_progress | completed
    status: Mapped[str] = mapped_column(String(30), default="not_started")
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )