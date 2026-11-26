"""
Diagnostic API Router
"""

from typing import Dict, Any
from fastapi import APIRouter
from pydantic import BaseModel

from learnright_backend.api.deps import (
    RateLimited,
    StudentServiceDep,
    DiagnosticServiceDep,
)
from learnright_backend.core.exceptions import NotFoundException
from learnright_backend.schemas.learning import DiagnosticResult

router = APIRouter()


class DiagnosticRequest(BaseModel):
    student_id: int
    answers: Dict[str, Any]


@router.post(
    "/run",
    response_model=DiagnosticResult,
    summary="Run diagnostic assessment"
)
async def run_diagnostic(
    payload: DiagnosticRequest,
    student_service: StudentServiceDep,
    diagnostic_service: DiagnosticServiceDep,
    _: RateLimited,
):
    """
    Run a diagnostic test for a student and recommend a learning level.
    """
    student = await student_service.get_by_id(payload.student_id)
    if not student:
        raise NotFoundException(message="Student not found")

    result = await diagnostic_service.run_diagnostic(
        student=student,
        answers=payload.answers
    )
    return result