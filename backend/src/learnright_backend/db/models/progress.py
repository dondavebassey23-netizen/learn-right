"""
Progress model – tracks a student's performance on topics.
"""

from datetime import datetime
from typing import Optional

from sqlalchemy import String, Integer, Float, DateTime, ForeignKey, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from learnright_backend.db.base import Base


class Progress(Base):
    __tablename__ = "progress"
    """
    Tracks mastery and activity for each student on each topic.
    """

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    
    student_id: Mapped[int] = mapped_column(ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    topic_id: Mapped[str] = mapped_column(String(100), nullable=False, index=True)  # e.g. "algebra-linear-equations"
    
    # Performance
    mastery_score: Mapped[float] = mapped_column(Float, default=0.0)  # 0.0 to 100.0
    questions_attempted: Mapped[int] = mapped_column(Integer, default=0)
    questions_correct: Mapped[int] = mapped_column(Integer, default=0)
    
    # Status
    status: Mapped[str] = mapped_column(String(30), default="not_started")  # not_started | in_progress | mastered
    
    last_practiced_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), 
        server_default=func.now(), 
        onupdate=func.now()
    )

    # Relationships
    student = relationship("Student", back_populates="progress_records")