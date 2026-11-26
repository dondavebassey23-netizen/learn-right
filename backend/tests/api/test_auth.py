"""
Tests for Authentication endpoints (OTP flow).
"""

"""
Tests for multi-role Authentication.
"""

import pytest
from httpx import AsyncClient
from learnright_backend.services.auth_service import otp_store


@pytest.mark.asyncio
async def test_student_signup_email(client: AsyncClient):
    payload = {
        "full_name": "Test Student",
        "email": "student1@test.com",
        "password": "password123",
        "preferred_language": "english",
    }
    response = await client.post("/api/v1/auth/student/signup/email", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert data["role"] == "student"
    assert "password" not in data
    assert "hashed_password" not in data


@pytest.mark.asyncio
async def test_login_email(client: AsyncClient):
    # signup first
    await client.post(
        "/api/v1/auth/student/signup/email",
        json={
            "full_name": "Login Student",
            "email": "login@test.com",
            "password": "password123",
            "preferred_language": "english",
        },
    )

    response = await client.post(
        "/api/v1/auth/login/email",
        json={"email": "login@test.com", "password": "password123"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["role"] == "student"


@pytest.mark.asyncio
async def test_request_and_verify_otp(client: AsyncClient):
    phone = "08011112222"

    r1 = await client.post(
        "/api/v1/auth/student/request-otp",
        json={"phone_number": phone},
    )
    assert r1.status_code == 200

    stored_otp = None
    for key, value in otp_store.items():
        stored_otp = value["otp"]
        break

    assert stored_otp is not None

    r2 = await client.post(
        "/api/v1/auth/student/verify-otp",
        json={"phone_number": phone, "otp": stored_otp},
    )
    assert r2.status_code == 200
    data = r2.json()
    assert "access_token" in data
    assert data["role"] == "student"


@pytest.mark.asyncio
async def test_admin_signup_pending(client: AsyncClient):
    response = await client.post(
        "/api/v1/auth/admin/signup",
        json={
            "full_name": "Pending Admin",
            "email": "admin1@test.com",
            "password": "password123",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["approval_status"] == "pending"