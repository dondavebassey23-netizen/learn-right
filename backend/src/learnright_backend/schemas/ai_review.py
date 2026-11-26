"""
Schemas for AI response reviews.
"""

from datetime import datetime
from typing import Optional
from enum import Enum

from pydantic import BaseModel, Field, ConfigDict


class ReviewStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    NEEDS_IMPROVEMENT = "needs_improvement"
    INCORRECT = "incorrect"


class AIReviewCreate(BaseModel):
    student_id: int
    topic_id: str
    student_question: Optional[str] = None
    ai_response: str = Field(..., min_length=1)


class AIReviewUpdate(BaseModel):
    status: ReviewStatus
    admin_comment: Optional[str] = None


class AIReviewRead(BaseModel):
    id: int
    student_id: int
    admin_id: Optional[int] = None
    topic_id: str
    student_question: Optional[str] = None
    ai_response: str
    status: ReviewStatus
    admin_comment: Optional[str] = None
    created_at: datetime
    reviewed_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)