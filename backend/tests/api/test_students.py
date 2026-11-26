"""
Student endpoint tests (new auth model).
"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_student_me_requires_auth(client: AsyncClient):
    response = await client.get("/api/v1/students/me")
    assert response.status_code in (401, 403)


@pytest.mark.asyncio
async def test_student_me_success(client: AsyncClient):
    signup = await client.post(
        "/api/v1/auth/student/signup/email",
        json={
            "full_name": "Me Student",
            "email": "me@test.com",
            "password": "password123",
            "preferred_language": "english",
        },
    )
    assert signup.status_code == 201
    token = signup.json()["access_token"]

    response = await client.get(
        "/api/v1/students/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["full_name"] == "Me Student"
    assert "password" not in data
    assert "hashed_password" not in data