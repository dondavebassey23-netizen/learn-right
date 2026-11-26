"""
User & role-related schemas.
"""

from datetime import datetime
from typing import Optional
from enum import Enum

from pydantic import BaseModel, EmailStr, Field, field_validator, ConfigDict


class UserRole(str, Enum):
    STUDENT = "student"
    ADMIN = "admin"
    SUPER_ADMIN = "super_admin"


class ApprovalStatus(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


class UserBase(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=150)
    email: Optional[EmailStr] = None
    phone_number: Optional[str] = None


class UserRead(UserBase):
    id: int
    role: UserRole
    approval_status: ApprovalStatus
    is_active: bool
    is_email_verified: bool
    is_phone_verified: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)