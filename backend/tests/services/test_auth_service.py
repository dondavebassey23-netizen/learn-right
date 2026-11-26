"""
Unit tests for AuthService
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from learnright_backend.services.auth_service import AuthService, otp_store
from learnright_backend.core.exceptions import UnauthorizedException


@pytest.mark.asyncio
async def test_request_otp(db_session: AsyncSession):
    service = AuthService(db_session)
    phone = "08044445555"

    result = await service.request_otp(phone)

    assert result["message"] == "OTP sent successfully"
    assert "expires_in_seconds" in result
    assert len(otp_store) > 0


@pytest.mark.asyncio
async def test_verify_otp_success(db_session: AsyncSession):
    service = AuthService(db_session)
    phone = "08066667777"

    await service.request_otp(phone)

    # OTP is stored under normalized phone (+234...)
    stored_otp = None
    for key, value in otp_store.items():
        if "8066667777" in key:
            stored_otp = value["otp"]
            break

    if not stored_otp:
        stored_otp = list(otp_store.values())[0]["otp"]

    result = await service.verify_otp_and_login(phone, stored_otp)

    assert "access_token" in result
    assert result["token_type"] == "bearer"
    assert result["role"] == "student"
    assert "user_id" in result


@pytest.mark.asyncio
async def test_verify_otp_invalid(db_session: AsyncSession):
    service = AuthService(db_session)
    phone = "08088889999"

    await service.request_otp(phone)

    with pytest.raises(UnauthorizedException):
        await service.verify_otp_and_login(phone, "000000")