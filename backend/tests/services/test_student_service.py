"""
Unit tests for StudentService (new User + Student model)
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from learnright_backend.services.auth_service import AuthService
from learnright_backend.services.student_service import StudentService
from learnright_backend.schemas.student import StudentUpdate


async def _create_student(db: AsyncSession, email: str, name: str = "Test Student"):
    auth = AuthService(db)
    result = await auth.student_signup_email(
        full_name=name,
        email=email,
        password="password123",
        preferred_language="english",
    )
    service = StudentService(db)
    return await service.get_by_user_id(result["user_id"])


@pytest.mark.asyncio
async def test_get_by_id(db_session: AsyncSession):
    student = await _create_student(db_session, "getbyid@test.com")
    service = StudentService(db_session)

    found = await service.get_by_id(student.id)
    assert found is not None
    assert found.id == student.id
    assert found.user is not None
    assert found.user.full_name == "Test Student"


@pytest.mark.asyncio
async def test_get_by_user_id(db_session: AsyncSession):
    student = await _create_student(db_session, "getbyuser@test.com")
    service = StudentService(db_session)

    found = await service.get_by_user_id(student.user_id)
    assert found is not None
    assert found.id == student.id


@pytest.mark.asyncio
async def test_update_student(db_session: AsyncSession):
    student = await _create_student(db_session, "update@test.com", name="Original Name")
    service = StudentService(db_session)

    updated = await service.update(
        student.id,
        StudentUpdate(full_name="Updated Name", current_level="intermediate"),
    )

    assert updated.user.full_name == "Updated Name"
    assert updated.current_level == "intermediate"


@pytest.mark.asyncio
async def test_deactivate_student(db_session: AsyncSession):
    student = await _create_student(db_session, "deactivate@test.com")
    service = StudentService(db_session)

    deactivated = await service.deactivate(student.id)
    assert deactivated.is_active is False
    assert deactivated.user.is_active is False


@pytest.mark.asyncio
async def test_get_all(db_session: AsyncSession):
    await _create_student(db_session, "all1@test.com")
    await _create_student(db_session, "all2@test.com")

    service = StudentService(db_session)
    students = await service.get_all()
    assert len(students) >= 2