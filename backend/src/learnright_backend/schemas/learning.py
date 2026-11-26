"""
Schemas related to learning activities.
"""

from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


class ProgressBase(BaseModel):
    topic_id: str
    mastery_score: float = Field(ge=0.0, le=100.0)
    questions_attempted: int = 0
    questions_correct: int = 0
    status: str = "not_started"


class ProgressCreate(ProgressBase):
    student_id: int


class ProgressUpdate(BaseModel):
    mastery_score: Optional[float] = None
    questions_attempted: Optional[int] = None
    questions_correct: Optional[int] = None
    status: Optional[str] = None
    last_practiced_at: Optional[datetime] = None


class ProgressRead(ProgressBase):
    id: int
    student_id: int
    last_practiced_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DiagnosticResult(BaseModel):
    student_id: int
    recommended_level: str
    score: float
    message: str

class TopicProgressItem(BaseModel):
    topic_id: str
    title: str
    status: str  # not_started | in_progress | completed
    mastery_score: float
    questions_attempted: int
    questions_correct: int


class SubjectProgressSummary(BaseModel):
    subject: str
    total_topics: int
    completed_topics: int
    in_progress_topics: int
    not_started_topics: int
    percent_complete: float
    topics: List[TopicProgressItem]