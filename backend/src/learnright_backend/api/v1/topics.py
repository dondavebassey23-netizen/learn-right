"""
Topics API Router
"""

from typing import List, Optional
from fastapi import APIRouter, Query

from learnright_backend.api.deps import RateLimited, DBSession, CurrentStudent
from learnright_backend.core.exceptions import NotFoundException
from learnright_backend.services.content_service import ContentService
from learnright_backend.db.models.content import Topic
from learnright_backend.schemas.subtopic import TopicOutline
from learnright_backend.services.student_service import StudentService
from pydantic import BaseModel, ConfigDict
from datetime import datetime


class TopicRead(BaseModel):
    id: int
    topic_id: str
    title: str
    subject: str
    description: Optional[str]
    difficulty: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


router = APIRouter()


@router.get(
    "/",
    response_model=List[TopicRead],
    summary="List all topics"
)
async def list_topics(
    db: DBSession,
    _: RateLimited,
    subject: Optional[str] = Query("mathematics"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
):
    """
    Retrieve available learning topics.
    """
    service = ContentService(db)
    topics = await service.get_all_topics(
        subject=subject,
        skip=skip,
        limit=limit,
    )
    return topics


@router.get(
    "/{topic_id}",
    response_model=TopicRead,
    summary="Get a single topic"
)
async def get_topic(
    topic_id: str,
    db: DBSession,
    _: RateLimited,
):
    """
    Get details of a specific topic by its topic_id.
    """
    service = ContentService(db)
    topic = await service.get_topic_or_404(topic_id)
    return topic

@router.get("/{topic_id}/outline", response_model=TopicOutline)
async def get_topic_outline(
    topic_id: str,
    db: DBSession,
    current_user: CurrentStudent,
    _: RateLimited,
):
    student_service = StudentService(db)
    student = await student_service.get_by_user_id(current_user.id)
    if not student:
        raise NotFoundException("Student profile not found")

    # Use ContentService / SubtopicService method you added
    service = ContentService(db)  # or SubtopicService(db)
    return await service.get_topic_outline(student.id, topic_id)

@router.post("/{topic_id}/subtopics/{subtopic_id}/complete")
async def complete_subtopic(
    topic_id: str,
    subtopic_id: str,
    db: DBSession,
    current_user: CurrentStudent,
    _: RateLimited,
):
    student_service = StudentService(db)
    student = await student_service.get_by_user_id(current_user.id)
    if not student:
        raise NotFoundException("Student profile not found")

    service = ContentService(db)
    row = await service.mark_subtopic_complete(
        student_id=student.id,
        topic_id=topic_id,
        subtopic_id=subtopic_id,
    )
    return {
        "topic_id": row.topic_id,
        "subtopic_id": row.subtopic_id,
        "status": row.status,
        "completed_at": row.completed_at,
    }