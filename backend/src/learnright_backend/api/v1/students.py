"""
Student API Router
"""

from typing import List
from fastapi import APIRouter, status, Query

from learnright_backend.api.deps import (
    RateLimited,
    StudentServiceDep,
    CurrentAdminOrSuper,
    CurrentStudent,
)
from learnright_backend.schemas.student import StudentUpdate, StudentRead
from learnright_backend.schemas.common import MessageResponse
from learnright_backend.core.exceptions import NotFoundException

router = APIRouter()


@router.get(
    "/me",
    response_model=StudentRead,
    summary="Get my student profile"
)
async def get_my_profile(
    current_user: CurrentStudent,
    service: StudentServiceDep,
    _: RateLimited,
):
    """Get the logged-in student's profile."""
    student = await service.get_by_user_id(current_user.id)
    if not student:
        raise NotFoundException("Student profile not found")
    return StudentRead.from_student(student)


@router.get(
    "/",
    response_model=List[StudentRead],
    summary="List students (Admin)"
)
async def list_students(
    service: StudentServiceDep,
    current_user: CurrentAdminOrSuper,
    _: RateLimited,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    is_active: bool | None = Query(None),
):
    """Admin/Super Admin: list students."""
    students = await service.get_all(skip=skip, limit=limit, is_active=is_active)
    return [StudentRead.from_student(s) for s in students]


@router.get(
    "/{student_id}",
    response_model=StudentRead,
    summary="Get student by ID (Admin)"
)
async def get_student(
    student_id: int,
    service: StudentServiceDep,
    current_user: CurrentAdminOrSuper,
    _: RateLimited,
):
    student = await service.get_by_id(student_id)
    if not student:
        raise NotFoundException("Student not found")
    return StudentRead.from_student(student)


@router.patch(
    "/{student_id}",
    response_model=StudentRead,
    summary="Update student"
)
async def update_student(
    student_id: int,
    student_in: StudentUpdate,
    service: StudentServiceDep,
    current_user: CurrentAdminOrSuper,
    _: RateLimited,
):
    student = await service.update(student_id, student_in)
    return StudentRead.from_student(student)


@router.delete(
    "/{student_id}",
    response_model=MessageResponse,
    summary="Deactivate student"
)
async def deactivate_student(
    student_id: int,
    service: StudentServiceDep,
    current_user: CurrentAdminOrSuper,
    _: RateLimited,
):
    await service.deactivate(student_id)
    return MessageResponse(message="Student deactivated successfully")