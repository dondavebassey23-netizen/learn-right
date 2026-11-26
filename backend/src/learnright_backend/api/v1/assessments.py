from fastapi import APIRouter, Query

from learnright_backend.api.deps import DBSession, RateLimited, CurrentStudent
from learnright_backend.services.student_service import StudentService
from learnright_backend.services.assessment_service import AssessmentService
from learnright_backend.schemas.assessment import (
    TopicAssessmentStartResponse,
    TopicAssessmentSubmitRequest,
    TopicAssessmentResult,
    DailyQuizStartResponse,
    DailyQuizSubmitRequest,
    DailyQuizResult,
)
from learnright_backend.core.exceptions import NotFoundException

router = APIRouter()


async def _student_or_404(db, user):
    svc = StudentService(db)
    student = await svc.get_by_user_id(user.id)
    if not student:
        raise NotFoundException("Student profile not found")
    return student


@router.post(
    "/topic/{topic_id}/start",
    response_model=TopicAssessmentStartResponse,
)
async def start_topic_assessment(
    topic_id: str,
    db: DBSession,
    current_user: CurrentStudent,
    _: RateLimited,
):
    student = await _student_or_404(db, current_user)
    service = AssessmentService(db)
    assessment = await service.start_topic_assessment(
        student_id=student.id,
        topic_id=topic_id,
        level=student.current_level,
    )
    return {
        "assessment_id": assessment.id,
        "topic_id": assessment.topic_id,
        "questions": service._strip_correct(assessment.questions),
    }


@router.post(
    "/topic/{assessment_id}/submit",
    response_model=TopicAssessmentResult,
)
async def submit_topic_assessment(
    assessment_id: int,
    payload: TopicAssessmentSubmitRequest,
    db: DBSession,
    current_user: CurrentStudent,
    _: RateLimited,
):
    student = await _student_or_404(db, current_user)
    service = AssessmentService(db)
    assessment = await service.submit_topic_assessment(
        student_id=student.id,
        assessment_id=assessment_id,
        answers=payload.answers,
    )
    correct = 0
    total = len(assessment.questions)
    for q in assessment.questions:
        if assessment.answers and assessment.answers.get(q["id"]) == q["correct_index"]:
            correct += 1
    return {
        "assessment_id": assessment.id,
        "topic_id": assessment.topic_id,
        "score_percent": assessment.score_percent,
        "passed": assessment.passed,
        "total_questions": total,
        "correct_count": correct,
    }


@router.post("/daily/start", response_model=DailyQuizStartResponse)
async def start_daily_quiz(
    db: DBSession,
    current_user: CurrentStudent,
    _: RateLimited,
    subject: str = Query("mathematics"),
):
    student = await _student_or_404(db, current_user)
    service = AssessmentService(db)
    quiz = await service.start_daily_quiz(
        student_id=student.id,
        subject=subject,
        level=student.current_level,
    )
    return {
        "quiz_id": quiz.id,
        "quiz_date": quiz.quiz_date,
        "questions": service._strip_correct(quiz.questions),
    }


@router.post("/daily/{quiz_id}/submit", response_model=DailyQuizResult)
async def submit_daily_quiz(
    quiz_id: int,
    payload: DailyQuizSubmitRequest,
    db: DBSession,
    current_user: CurrentStudent,
    _: RateLimited,
):
    student = await _student_or_404(db, current_user)
    service = AssessmentService(db)
    quiz = await service.submit_daily_quiz(
        student_id=student.id,
        quiz_id=quiz_id,
        answers=payload.answers,
    )
    correct = 0
    total = len(quiz.questions)
    for q in quiz.questions:
        if quiz.answers and quiz.answers.get(q["id"]) == q["correct_index"]:
            correct += 1
    return {
        "quiz_id": quiz.id,
        "quiz_date": quiz.quiz_date,
        "score_percent": quiz.score_percent,
        "total_questions": total,
        "correct_count": correct,
    }