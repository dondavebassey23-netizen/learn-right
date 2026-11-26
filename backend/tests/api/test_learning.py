"""
Tests for Learning endpoints (with mocked LLM).
"""

import pytest
from httpx import AsyncClient
from unittest.mock import AsyncMock, patch
from sqlalchemy.ext.asyncio import AsyncSession

from learnright_backend.services.auth_service import AuthService
from learnright_backend.services.student_service import StudentService


async def _create_student(db: AsyncSession, email: str = "learner@test.com"):
    auth = AuthService(db)
    result = await auth.student_signup_email(
        full_name="Learning Student",
        email=email,
        password="password123",
        preferred_language="english",
    )
    student_service = StudentService(db)
    student = await student_service.get_by_user_id(result["user_id"])
    return student


@pytest.mark.asyncio
async def test_generate_explanation_success(client: AsyncClient, db_session: AsyncSession):
    student = await _create_student(db_session, "explain@test.com")

    mock_explanation = "A linear equation has the highest power of 1."

    with patch(
        "learnright_backend.services.learning_service.llm_service.generate",
        new_callable=AsyncMock,
    ) as mock_llm:
        mock_llm.return_value = mock_explanation

        payload = {
            "student_id": student.id,
            "topic_id": "algebra-linear-equations",
            "topic_title": "Linear Equations",
            "concept": "Solving for x",
        }

        response = await client.post("/api/v1/learning/explain", json=payload)

        assert response.status_code == 200
        data = response.json()
        assert data["explanation"] == mock_explanation
        assert data["topic_id"] == "algebra-linear-equations"
        mock_llm.assert_called_once()


@pytest.mark.asyncio
async def test_generate_explanation_student_not_found(client: AsyncClient):
    payload = {
        "student_id": 99999,
        "topic_id": "algebra-linear-equations",
        "topic_title": "Linear Equations",
    }

    response = await client.post("/api/v1/learning/explain", json=payload)
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_record_practice_result(client: AsyncClient, db_session: AsyncSession):
    student = await _create_student(db_session, "practice@test.com")

    payload = {
        "student_id": student.id,
        "topic_id": "algebra-linear-equations",
        "is_correct": True,
    }

    response = await client.post("/api/v1/learning/practice/result", json=payload)

    assert response.status_code == 200
    data = response.json()
    assert data["student_id"] == student.id
    assert data["questions_attempted"] == 1
    assert data["questions_correct"] == 1
    assert data["mastery_score"] == 100.0