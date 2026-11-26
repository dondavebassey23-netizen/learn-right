"""
Unit tests for LearningService
"""

import pytest
from unittest.mock import AsyncMock, patch
from sqlalchemy.ext.asyncio import AsyncSession

from learnright_backend.services.auth_service import AuthService
from learnright_backend.services.student_service import StudentService
from learnright_backend.services.learning_service import LearningService


async def _create_student(db: AsyncSession, email: str):
    auth = AuthService(db)
    result = await auth.student_signup_email(
        full_name="Service Student",
        email=email,
        password="password123",
    )
    student_service = StudentService(db)
    return await student_service.get_by_user_id(result["user_id"])


@pytest.mark.asyncio
async def test_get_or_create_progress(db_session: AsyncSession):
    student = await _create_student(db_session, "progress@test.com")
    learning_service = LearningService(db_session)

    progress = await learning_service.get_or_create_progress(
        student_id=student.id,
        topic_id="algebra-linear-equations",
    )

    assert progress.student_id == student.id
    assert progress.topic_id == "algebra-linear-equations"
    assert progress.status == "not_started"
    assert progress.mastery_score == 0.0


@pytest.mark.asyncio
async def test_record_practice_result(db_session: AsyncSession):
    student = await _create_student(db_session, "practice-svc@test.com")
    learning_service = LearningService(db_session)

    progress = await learning_service.record_practice_result(
        student_id=student.id,
        topic_id="algebra-linear-equations",
        is_correct=True,
    )

    assert progress.questions_attempted == 1
    assert progress.questions_correct == 1
    assert progress.mastery_score == 100.0
    assert progress.status == "in_progress"


@pytest.mark.asyncio
async def test_generate_explanation_calls_llm(db_session: AsyncSession):
    student = await _create_student(db_session, "llm@test.com")
    learning_service = LearningService(db_session)

    mock_response = "Mocked explanation about linear equations."

    with patch(
        "learnright_backend.services.learning_service.llm_service.generate",
        new_callable=AsyncMock,
    ) as mock_llm:
        mock_llm.return_value = mock_response

        explanation = await learning_service.generate_explanation(
            student=student,
            topic_id="algebra-linear-equations",
            topic_title="Linear Equations",
        )

        assert explanation == mock_response
        mock_llm.assert_called_once()