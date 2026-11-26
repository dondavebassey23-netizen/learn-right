"""
Student Service

This module contains all business logic related to students.
It sits between the API layer (routers) and the database layer (models).
"""

"""
Student Service

Works with the new User + Student profile structure.
"""

from typing import Optional, Sequence

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from learnright_backend.db.models.user import User, UserRole
from learnright_backend.db.models.student import Student
from learnright_backend.schemas.student import StudentUpdate


class StudentService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, student_id: int) -> Optional[Student]:
        result = await self.db.execute(
            select(Student)
            .options(selectinload(Student.user))
            .where(Student.id == student_id)
        )
        return result.scalar_one_or_none()

    async def get_by_user_id(self, user_id: int) -> Optional[Student]:
        result = await self.db.execute(
            select(Student)
            .options(selectinload(Student.user))
            .where(Student.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def get_by_phone(self, phone_number: str) -> Optional[Student]:
        result = await self.db.execute(
            select(Student)
            .join(User)
            .options(selectinload(Student.user))
            .where(User.phone_number == phone_number)
        )
        return result.scalar_one_or_none()

    async def get_all(
        self,
        skip: int = 0,
        limit: int = 50,
        is_active: Optional[bool] = None,
    ) -> Sequence[Student]:
        query = (
            select(Student)
            .options(selectinload(Student.user))
            .offset(skip)
            .limit(limit)
            .order_by(Student.created_at.desc())
        )

        if is_active is not None:
            query = query.where(Student.is_active == is_active)

        result = await self.db.execute(query)
        return result.scalars().all()

    async def update(self, student_id: int, student_in: StudentUpdate) -> Student:
        student = await self.get_by_id(student_id)
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student not found.",
            )

        update_data = student_in.model_dump(exclude_unset=True)

        # Learning fields stay on Student
        for field in ("preferred_language", "current_level", "is_active"):
            if field in update_data:
                setattr(student, field, update_data[field])

        # Name lives on User
        if "full_name" in update_data and student.user:
            student.user.full_name = update_data["full_name"]

        self.db.add(student)
        await self.db.commit()
        await self.db.refresh(student)

        logger.info(f"Student updated | ID: {student.id}")
        return student

    async def deactivate(self, student_id: int) -> Student:
        student = await self.get_by_id(student_id)
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Student not found.",
            )

        student.is_active = False
        if student.user:
            student.user.is_active = False

        self.db.add(student)
        await self.db.commit()
        await self.db.refresh(student)

        logger.info(f"Student deactivated | ID: {student.id}")
        return student