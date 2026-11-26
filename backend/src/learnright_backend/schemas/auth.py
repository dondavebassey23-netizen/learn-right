"""
Authentication schemas – supports Student, Admin, Super Admin.
"""
import re
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator

from learnright_backend.schemas.user import UserRole, ApprovalStatus


# ======================
# Student Auth
# ======================

class StudentSignupPhone(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=150)
    phone_number: str = Field(..., min_length=10, max_length=20)
    preferred_language: str = "english"


class StudentSignupEmail(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    preferred_language: str = "english"


class OTPRequest(BaseModel):
    phone_number: str = Field(..., min_length=10, max_length=20)


class OTPVerify(BaseModel):
    phone_number: str = Field(..., min_length=10, max_length=20)
    otp: str = Field(..., min_length=4, max_length=8)


class EmailLogin(BaseModel):
    email: EmailStr
    password: str


# ======================
# Admin Auth
# ======================

class AdminSignup(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=150)
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    phone_number: Optional[str] = None


class AdminLogin(BaseModel):
    email: EmailStr
    password: str


# ======================
# Super Admin
# ======================

class SuperAdminLogin(BaseModel):
    email: EmailStr
    password: str


class ApproveAdminRequest(BaseModel):
    admin_id: int
    approve: bool = True  # False = reject


class AdminIdRequest(BaseModel):
    admin_id: int


# ======================
# Token Response
# ======================

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    role: UserRole
    full_name: str
    email: Optional[str] = None
    phone_number: Optional[str] = None
    approval_status: Optional[ApprovalStatus] = None


class EmailOTPRequest(BaseModel):
    email: EmailStr


class EmailOTPVerify(BaseModel):
    email: EmailStr
    otp: str = Field(..., min_length=4, max_length=8)

def validate_strong_password(password: str) -> str:
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long.")
    if not re.search(r"[A-Z]", password):
        raise ValueError("Password must contain at least one uppercase letter.")
    if not re.search(r"[a-z]", password):
        raise ValueError("Password must contain at least one lowercase letter.")
    if not re.search(r"\d", password):
        raise ValueError("Password must contain at least one number.")
    if not re.search(r"[@$!%*?&]", password):
        raise ValueError("Password must contain at least one special character (e.g., @$!%*?&).")
    return password

class StudentSignupEmail(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=150)
    email: str
    password: str
    preferred_language: str = "english"

    @field_validator("password")
    @classmethod
    def check_password_strength(cls, v: str) -> str:
        return validate_strong_password(v)