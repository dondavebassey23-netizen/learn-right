"""
Shared FastAPI dependencies.

This file contains reusable dependencies used across multiple routers.
"""

"""
Shared FastAPI dependencies – including multi-role auth.
"""

from typing import Annotated, Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from learnright_backend.db.session import get_db
from learnright_backend.db.models.user import User, UserRole, ApprovalStatus
from learnright_backend.core.security import verify_access_token
from learnright_backend.core.rate_limit import rate_limit_dependency
from learnright_backend.services.student_service import StudentService
from learnright_backend.services.learning_service import LearningService
from learnright_backend.services.diagnostic_service import DiagnosticService
from learnright_backend.services.content_service import ContentService
from learnright_backend.services.auth_service import AuthService


# ======================
# Database
# ======================

DBSession = Annotated[AsyncSession, Depends(get_db)]

# ======================
# Rate Limiting
# ======================

RateLimited = Annotated[bool, Depends(rate_limit_dependency)]

# Stricter rate limit for sensitive endpoints (e.g. registration)
StrictRateLimited = Annotated[
    bool, 
    Depends(lambda: rate_limit_dependency(max_requests=10, window_seconds=60))
]

# ======================
# Security
# ======================

security = HTTPBearer(auto_error=False)


async def get_current_user(
    db: DBSession,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> User:
    """
    Get the currently authenticated user from JWT.
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    payload = verify_access_token(credentials.credentials)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    result = await db.execute(select(User).where(User.id == payload["user_id"]))
    user = result.scalar_one_or_none()

    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )

    return user


async def get_current_active_student(user: User = Depends(get_current_user)) -> User:
    if user.role != UserRole.STUDENT:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Students only")
    return user


async def get_current_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != UserRole.ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admins only")
    if user.approval_status != ApprovalStatus.APPROVED:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin not approved yet")
    return user


async def get_current_super_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != UserRole.SUPER_ADMIN:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Super Admins only")
    return user


async def get_current_admin_or_super(user: User = Depends(get_current_user)) -> User:
    if user.role not in (UserRole.ADMIN, UserRole.SUPER_ADMIN):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    if user.role == UserRole.ADMIN and user.approval_status != ApprovalStatus.APPROVED:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin not approved yet")
    return user


# Type aliases
CurrentUser = Annotated[User, Depends(get_current_user)]
CurrentStudent = Annotated[User, Depends(get_current_active_student)]
CurrentAdmin = Annotated[User, Depends(get_current_admin)]
CurrentSuperAdmin = Annotated[User, Depends(get_current_super_admin)]
CurrentAdminOrSuper = Annotated[User, Depends(get_current_admin_or_super)]


# ======================
# Service Dependencies
# ======================

async def get_auth_service_dep(db: DBSession) -> AuthService:
    return AuthService(db)


async def get_student_service_dep(db: DBSession) -> StudentService:
    return StudentService(db)


async def get_learning_service_dep(db: DBSession) -> LearningService:
    return LearningService(db)


async def get_diagnostic_service_dep(db: DBSession) -> DiagnosticService:
    return DiagnosticService(db)


async def get_content_service_dep(db: DBSession) -> ContentService:
    return ContentService(db)


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service_dep)]
StudentServiceDep = Annotated[StudentService, Depends(get_student_service_dep)]
LearningServiceDep = Annotated[LearningService, Depends(get_learning_service_dep)]
DiagnosticServiceDep = Annotated[DiagnosticService, Depends(get_diagnostic_service_dep)]
ContentServiceDep = Annotated[ContentService, Depends(get_content_service_dep)]