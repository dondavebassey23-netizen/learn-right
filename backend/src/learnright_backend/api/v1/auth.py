"""
Authentication API Router – Students, Admins, Super Admins.
"""

from typing import List
from fastapi import APIRouter, status

from learnright_backend.api.deps import (
    RateLimited,
    AuthServiceDep,
    CurrentSuperAdmin,
)
from learnright_backend.schemas.auth import (
    StudentSignupPhone,
    StudentSignupEmail,
    OTPRequest,
    OTPVerify,
    EmailLogin,
    AdminSignup,
    AdminLogin,
    ApproveAdminRequest,
    TokenResponse,
    EmailOTPRequest, 
    EmailOTPVerify,
    AdminIdRequest
)
from learnright_backend.schemas.user import UserRead
from learnright_backend.schemas.common import MessageResponse

router = APIRouter()


# ======================
# Student – Phone
# ======================

@router.post("/student/signup/phone", status_code=status.HTTP_201_CREATED)
async def student_signup_phone(
    payload: StudentSignupPhone,
    service: AuthServiceDep,
    _: RateLimited,
):
    """
    Student signs up with phone number.
    An OTP will be sent for verification.
    """
    return await service.student_signup_phone(
        full_name=payload.full_name,
        phone_number=payload.phone_number,
        preferred_language=payload.preferred_language,
    )


@router.post("/student/request-otp")
async def request_otp(
    payload: OTPRequest,
    service: AuthServiceDep,
    _: RateLimited,
):
    """Request OTP for phone login / verification."""
    return await service.request_otp(payload.phone_number)


@router.post("/student/verify-otp", response_model=TokenResponse)
async def verify_otp(
    payload: OTPVerify,
    service: AuthServiceDep,
    _: RateLimited,
):
    """Verify OTP and receive access token."""
    return await service.verify_otp_and_login(payload.phone_number, payload.otp)


# ======================
# Student – Email
# ======================

@router.post("/student/signup/email", status_code=status.HTTP_201_CREATED)
async def student_signup_email(
    payload: StudentSignupEmail,
    service: AuthServiceDep,
    _: RateLimited,
):
    """Student signs up with email + password."""
    return await service.student_signup_email(
        full_name=payload.full_name,
        email=payload.email,
        password=payload.password,
        preferred_language=payload.preferred_language,
    )


@router.post("/login/email", response_model=TokenResponse)
async def login_with_email(
    payload: EmailLogin,
    service: AuthServiceDep,
    _: RateLimited,
):
    """
    Login with email + password.
    Works for Student, Admin, and Super Admin.
    """
    return await service.login_with_email(payload.email, payload.password)

@router.post("/email/request-otp")
async def request_email_otp(
    payload: EmailOTPRequest,
    service: AuthServiceDep,
    _: RateLimited,
):
    """Request OTP to verify or re-verify an email address."""
    return await service.request_email_otp(payload.email)


@router.post("/email/verify-otp", response_model=TokenResponse)
async def verify_email_otp(
    payload: EmailOTPVerify,
    service: AuthServiceDep,
    _: RateLimited,
):
    """Verify email OTP and receive access token."""
    return await service.verify_email_otp(payload.email, payload.otp)

# ======================
# Admin
# ======================

@router.post("/admin/signup", status_code=status.HTTP_201_CREATED)
async def admin_signup(
    payload: AdminSignup,
    service: AuthServiceDep,
    _: RateLimited,
):
    """
    Admin signup. Account stays pending until Super Admin approves.
    """
    return await service.admin_signup(
        full_name=payload.full_name,
        email=payload.email,
        password=payload.password,
        phone_number=payload.phone_number,
    )


@router.post("/admin/login", response_model=TokenResponse)
async def admin_login(
    payload: AdminLogin,
    service: AuthServiceDep,
    _: RateLimited,
):
    """Admin login (only works after approval)."""
    return await service.login_with_email(payload.email, payload.password)


# ======================
# Super Admin
# ======================

@router.get("/admin/pending", response_model=List[UserRead])
async def list_pending_admins(
    service: AuthServiceDep,
    current_user: CurrentSuperAdmin,
    _: RateLimited,
):
    """List admins waiting for approval. Super Admin only."""
    return await service.list_pending_admins()


@router.post("/admin/approve", response_model=UserRead)
async def approve_admin(
    payload: ApproveAdminRequest,
    service: AuthServiceDep,
    current_user: CurrentSuperAdmin,
    _: RateLimited,
):
    """Approve or reject an admin. Super Admin only."""
    return await service.approve_admin(payload.admin_id, payload.approve)

@router.get("/admin/all", response_model=List[UserRead])
async def list_all_admins(
    service: AuthServiceDep,
    current_user: CurrentSuperAdmin,
    _: RateLimited,
):
    """List all admins (pending, approved, rejected). Super Admin only."""
    return await service.list_all_admins()


@router.post("/admin/revoke", response_model=UserRead)
async def revoke_admin(
    payload: ApproveAdminRequest,  # reuse: { admin_id, approve? } or make RevokeAdminRequest
    service: AuthServiceDep,
    current_user: CurrentSuperAdmin,
    _: RateLimited,
):
    """Revoke an admin account. Super Admin only."""
    return await service.revoke_admin(payload.admin_id)

@router.post("/admin/reactivate", response_model=UserRead)
async def reactivate_admin(
    payload: AdminIdRequest,
    service: AuthServiceDep,
    current_user: CurrentSuperAdmin,
    _: RateLimited,
):
    return await service.reactivate_admin(payload.admin_id)