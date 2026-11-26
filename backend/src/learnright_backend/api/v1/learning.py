"""
Learning API Router
Handles explanations and practice.
"""

from fastapi import APIRouter, status
from pydantic import BaseModel, Field

from learnright_backend.api.deps import (
    RateLimited,
    LearningServiceDep,
    StudentServiceDep,
)
from learnright_backend.core.exceptions import NotFoundException
from learnright_backend.schemas.learning import ProgressRead

router = APIRouter()


class ExplanationRequest(BaseModel):
    student_id: int
    topic_id: str
    topic_title: str
    concept: str | None = None


class ExplanationResponse(BaseModel):
    explanation: str
    topic_id: str


class PracticeResultRequest(BaseModel):
    student_id: int
    topic_id: str
    is_correct: bool = Field(..., description="Whether the student answered correctly")


@router.post(
    "/explain",
    response_model=ExplanationResponse,
    summary="Generate personalized explanation"
)
async def generate_explanation(
    payload: ExplanationRequest,
    learning_service: LearningServiceDep,
    student_service: StudentServiceDep,
    _: RateLimited,
):
    """
    Generate a personalized explanation for a student on a given topic.
    """
    student = await student_service.get_by_id(payload.student_id)
    if not student:
        raise NotFoundException(message="Student not found")

    explanation = await learning_service.generate_explanation(
        student=student,
        topic_id=payload.topic_id,
        topic_title=payload.topic_title,
        concept=payload.concept,
    )

    return ExplanationResponse(
        explanation=explanation,
        topic_id=payload.topic_id
    )


@router.post(
    "/practice/result",
    response_model=ProgressRead,
    summary="Record practice question result"
)
async def record_practice_result(
    payload: PracticeResultRequest,
    learning_service: LearningServiceDep,
    _: RateLimited,
):
    """
    Record the result of a practice question and update mastery score.
    """
    progress = await learning_service.record_practice_result(
        student_id=payload.student_id,
        topic_id=payload.topic_id,
        is_correct=payload.is_correct,
    )
    return progress