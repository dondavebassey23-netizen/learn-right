from fastapi import APIRouter, Query

from learnright_backend.api.deps import DBSession, RateLimited, CurrentStudent, CurrentAdminOrSuper
from learnright_backend.services.student_service import StudentService
from learnright_backend.services.learning_service import LearningService
from learnright_backend.schemas.learning import SubjectProgressSummary
from learnright_backend.core.exceptions import NotFoundException

router = APIRouter()


@router.get("/summary", response_model=SubjectProgressSummary)
async def get_progress_summary(
    db: DBSession,
    current_user: CurrentStudent,
    _: RateLimited,
    subject: str = Query("mathematics"),
):
    student_service = StudentService(db)
    student = await student_service.get_by_user_id(current_user.id)
    if not student:
        raise NotFoundException("Student profile not found")

    learning_service = LearningService(db)
    return await learning_service.get_subject_progress(student.id, subject=subject)


@router.get("/{student_id}")
async def get_student_progress(
    student_id: int,
    db: DBSession,
    current_user: CurrentAdminOrSuper,  # or whatever you use
    _: RateLimited,
):
    learning_service = LearningService(db)
    return await learning_service.get_student_progress(student_id)