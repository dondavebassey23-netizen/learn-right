"""
Authentication Service – multi-role (Student, Admin, Super Admin).
"""

import random
import string
from datetime import datetime, timedelta, timezone
from typing import Dict, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from learnright_backend.db.models.user import User, UserRole, ApprovalStatus
from learnright_backend.db.models.student import Student
from learnright_backend.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)
from learnright_backend.core.exceptions import (
    UnauthorizedException,
    AlreadyExistsException,
    NotFoundException,
    ForbiddenException,
    LearnRightException,
)
from learnright_backend.utils.phone import validate_and_normalize_phone
from learnright_backend.utils.email import validate_email_for_signup, normalize_email


# In-memory OTP store (replace with Redis in production)
# Keys: phone number OR "email:user@example.com"
otp_store: Dict[str, Dict] = {}


class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db

    def _generate_otp(self, length: int = 6) -> str:
        return "".join(random.choices(string.digits, k=length))

    def _token_response(self, user: User) -> dict:
        token = create_access_token(subject=user.id, role=user.role.value)
        return {
            "access_token": token,
            "token_type": "bearer",
            "user_id": user.id,
            "role": user.role,
            "full_name": user.full_name,
            "email": user.email,
            "phone_number": user.phone_number,
            "approval_status": user.approval_status,
        }

    # ======================
    # Student – Phone OTP
    # ======================

    async def request_otp(self, phone_number: str) -> dict:
        phone = validate_and_normalize_phone(phone_number)
        otp = self._generate_otp()
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)

        otp_store[phone] = {"otp": otp, "expires_at": expires_at}
        logger.info(f"[DEV] OTP for {phone}: {otp}")

        return {
            "message": "OTP sent successfully",
            "phone_number": phone,
            "expires_in_seconds": 600,
        }

    async def verify_otp_and_login(self, phone_number: str, otp: str) -> dict:
        phone = validate_and_normalize_phone(phone_number)
        stored = otp_store.get(phone)

        if not stored:
            raise UnauthorizedException("OTP not found or expired. Request a new one.")
        if datetime.now(timezone.utc) > stored["expires_at"]:
            del otp_store[phone]
            raise UnauthorizedException("OTP has expired. Request a new one.")
        if stored["otp"] != otp:
            raise UnauthorizedException("Invalid OTP")

        del otp_store[phone]

        result = await self.db.execute(select(User).where(User.phone_number == phone))
        user = result.scalar_one_or_none()

        if not user:
            user = User(
                full_name="New Student",
                phone_number=phone,
                role=UserRole.STUDENT,
                approval_status=ApprovalStatus.APPROVED,
                is_phone_verified=True,
            )
            self.db.add(user)
            await self.db.flush()

            student = Student(user_id=user.id)
            self.db.add(student)
            await self.db.commit()
            await self.db.refresh(user)
            logger.info(f"Auto-registered student via phone: {phone}")
        else:
            if user.role != UserRole.STUDENT:
                raise ForbiddenException("This phone number is registered under another role.")
            user.is_phone_verified = True
            await self.db.commit()

        return self._token_response(user)

    async def student_signup_phone(
        self,
        full_name: str,
        phone_number: str,
        preferred_language: str = "english",
    ) -> dict:
        phone = validate_and_normalize_phone(phone_number)

        existing = await self.db.execute(select(User).where(User.phone_number == phone))
        if existing.scalar_one_or_none():
            raise AlreadyExistsException("Phone number already registered.")

        user = User(
            full_name=full_name,
            phone_number=phone,
            role=UserRole.STUDENT,
            approval_status=ApprovalStatus.APPROVED,
            is_phone_verified=False,
        )
        self.db.add(user)
        await self.db.flush()

        student = Student(user_id=user.id, preferred_language=preferred_language)
        self.db.add(student)
        await self.db.commit()
        await self.db.refresh(user)

        await self.request_otp(phone)

        return {
            "message": "Account created. Please verify with the OTP sent to your phone.",
            "user_id": user.id,
            "phone_number": phone,
        }

    # ======================
    # Student – Email OTP
    # ======================

    async def request_email_otp(self, email: str) -> dict:
        try:
            email = validate_email_for_signup(email)
        except ValueError as e:
            raise LearnRightException(message=str(e), status_code=400)

        otp = self._generate_otp()
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=10)
        key = f"email:{email}"

        otp_store[key] = {"otp": otp, "expires_at": expires_at}
        logger.info(f"[DEV] Email OTP for {email}: {otp}")

        return {
            "message": "OTP sent to your email",
            "email": email,
            "expires_in_seconds": 600,
        }

    async def student_signup_email(
        self,
        full_name: str,
        email: str,
        password: str,
        preferred_language: str = "english",
    ) -> dict:
        try:
            email = validate_email_for_signup(email)
        except ValueError as e:
            raise LearnRightException(message=str(e), status_code=400)

        existing = await self.db.execute(select(User).where(User.email == email))
        if existing.scalar_one_or_none():
            raise AlreadyExistsException("Email already registered.")

        user = User(
            full_name=full_name,
            email=email,
            hashed_password=hash_password(password),
            role=UserRole.STUDENT,
            approval_status=ApprovalStatus.APPROVED,
            is_email_verified=False,
        )
        self.db.add(user)
        await self.db.flush()

        student = Student(user_id=user.id, preferred_language=preferred_language)
        self.db.add(student)
        await self.db.commit()
        await self.db.refresh(user)

        await self.request_email_otp(email)

        return {
            "message": "Account created. Please verify the OTP sent to your email before logging in.",
            "user_id": user.id,
            "email": email,
            "email_verified": False,
        }

    async def verify_email_otp(self, email: str, otp: str) -> dict:
        email = normalize_email(email)
        key = f"email:{email}"
        stored = otp_store.get(key)

        if not stored:
            raise UnauthorizedException("OTP not found or expired. Request a new one.")
        if datetime.now(timezone.utc) > stored["expires_at"]:
            del otp_store[key]
            raise UnauthorizedException("OTP has expired. Request a new one.")
        if stored["otp"] != otp:
            raise UnauthorizedException("Invalid OTP")

        del otp_store[key]

        result = await self.db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if not user:
            raise NotFoundException("No account found with this email.")

        user.is_email_verified = True
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)

        logger.info(f"Email verified: {email}")
        return self._token_response(user)

    async def login_with_email(self, email: str, password: str) -> dict:
        email = normalize_email(email)
        result = await self.db.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()

        if not user or not user.hashed_password:
            raise UnauthorizedException("Invalid email or password.")

        if not verify_password(password, user.hashed_password):
            raise UnauthorizedException("Invalid email or password.")

        if not user.is_active:
            raise ForbiddenException("Account is deactivated.")

        if user.role == UserRole.ADMIN and user.approval_status != ApprovalStatus.APPROVED:
            raise ForbiddenException("Your admin account is pending approval.")

        # Students must verify email first
        if user.role == UserRole.STUDENT and not user.is_email_verified:
            raise ForbiddenException(
                "Please verify your email first. Request an OTP with /auth/email/request-otp"
            )

        return self._token_response(user)

    # ======================
    # Admin
    # ======================

    async def admin_signup(
        self,
        full_name: str,
        email: str,
        password: str,
        phone_number: Optional[str] = None,
    ) -> dict:
        try:
            email = validate_email_for_signup(email)
        except ValueError as e:
            raise LearnRightException(message=str(e), status_code=400)

        existing = await self.db.execute(select(User).where(User.email == email))
        if existing.scalar_one_or_none():
            raise AlreadyExistsException("Email already registered.")

        phone = None
        if phone_number:
            phone = validate_and_normalize_phone(phone_number)

        user = User(
            full_name=full_name,
            email=email,
            phone_number=phone,
            hashed_password=hash_password(password),
            role=UserRole.ADMIN,
            approval_status=ApprovalStatus.PENDING,
            is_email_verified=False,
        )
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)

        logger.info(f"Admin signup pending approval: {email}")

        return {
            "message": "Admin account created. Waiting for Super Admin approval.",
            "user_id": user.id,
            "approval_status": user.approval_status,
        }

    # ======================
    # Super Admin actions
    # ======================

    async def approve_admin(self, admin_id: int, approve: bool = True) -> User:
        result = await self.db.execute(select(User).where(User.id == admin_id))
        user = result.scalar_one_or_none()

        if not user:
            raise NotFoundException("User not found.")
        if user.role != UserRole.ADMIN:
            raise ForbiddenException("User is not an admin.")

        user.approval_status = ApprovalStatus.APPROVED if approve else ApprovalStatus.REJECTED
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)

        logger.info(f"Admin {admin_id} set to {user.approval_status.value}")
        return user

    async def list_pending_admins(self) -> list[User]:
        result = await self.db.execute(
            select(User).where(
                User.role == UserRole.ADMIN,
                User.approval_status == ApprovalStatus.PENDING,
            )
        )
        return list(result.scalars().all())

    async def list_all_admins(self) -> list[User]:
        result = await self.db.execute(
            select(User)
            .where(User.role == UserRole.ADMIN)
            .order_by(User.created_at.desc())
        )
        return list(result.scalars().all())

    async def revoke_admin(self, admin_id: int) -> User:
        """
        Revoke an approved admin (set status back to rejected + deactivate).
        """
        result = await self.db.execute(select(User).where(User.id == admin_id))
        user = result.scalar_one_or_none()

        if not user:
            raise NotFoundException("User not found.")
        if user.role != UserRole.ADMIN:
            raise ForbiddenException("User is not an admin.")

        user.approval_status = ApprovalStatus.REJECTED
        user.is_active = False
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)

        logger.info(f"Admin {admin_id} revoked by Super Admin")
        return user

    async def reactivate_admin(self, admin_id: int) -> User:
        """
        Re-approve and reactivate a previously revoked admin.
        """
        result = await self.db.execute(select(User).where(User.id == admin_id))
        user = result.scalar_one_or_none()

        if not user:
            raise NotFoundException("User not found.")
        if user.role != UserRole.ADMIN:
            raise ForbiddenException("User is not an admin.")

        user.approval_status = ApprovalStatus.APPROVED
        user.is_active = True
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)

        logger.info(f"Admin {admin_id} reactivated by Super Admin")
        return user