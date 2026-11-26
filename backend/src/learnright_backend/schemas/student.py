"""
Pydantic schemas for Student (linked to User).
"""

from datetime import datetime
from typing import Optional
import re

from learnright_backend.db.models.student import Student
from pydantic import BaseModel, Field, field_validator, ConfigDict


class StudentUpdate(BaseModel):
    full_name: Optional[str] = None
    preferred_language: Optional[str] = None
    current_level: Optional[str] = None
    is_active: Optional[bool] = None

    @field_validator("full_name")
    @classmethod
    def validate_full_name(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        v = v.strip()
        if not v:
            raise ValueError("Full name cannot be empty")
        if v.isdigit():
            raise ValueError("Full name cannot be only numbers")
        if re.fullmatch(r"[\d\s]+", v):
            raise ValueError("Full name cannot consist only of numbers")
        if not re.search(r"[a-zA-Z]", v):
            raise ValueError("Full name must contain letters")
        return v

    @field_validator("current_level")
    @classmethod
    def validate_level(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        allowed = {"beginner", "intermediate", "advanced"}
        if v.lower() not in allowed:
            raise ValueError(f"current_level must be one of: {', '.join(allowed)}")
        return v.lower()

    @field_validator("preferred_language")
    @classmethod
    def validate_language(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        allowed = {"english", "pidgin", "yoruba", "igbo", "hausa"}
        if v.lower() not in allowed:
            raise ValueError(f"preferred_language must be one of: {', '.join(allowed)}")
        return v.lower()


class StudentRead(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: Optional[str] = None
    phone_number: Optional[str] = None
    preferred_language: str
    current_level: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)

    @classmethod
    def from_student(cls, student: "Student") -> "StudentRead":
        user = student.user
        return cls(
            id=student.id,
            user_id=student.user_id,
            full_name=user.full_name if user else "",
            email=user.email if user else None,
            phone_number=user.phone_number if user else None,
            preferred_language=student.preferred_language,
            current_level=student.current_level,
            is_active=student.is_active,
            created_at=student.created_at,
            updated_at=student.updated_at,
        )