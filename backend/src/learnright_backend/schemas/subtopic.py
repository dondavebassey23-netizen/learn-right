from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel


class SubtopicRead(BaseModel):
    id: int
    topic_id: str
    subtopic_id: str
    title: str
    description: Optional[str] = None
    order_index: int
    is_required: bool
    status: str = "not_started"  # filled for the current student


class TopicOutline(BaseModel):
    topic_id: str
    title: str
    total_required: int
    completed_required: int
    assessment_unlocked: bool
    subtopics: List[SubtopicRead]