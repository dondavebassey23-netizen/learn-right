"""
Custom exceptions and global exception handlers for LearnRight.
"""

from typing import Any, Dict, Optional
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from loguru import logger


# ======================
# Custom Exceptions
# ======================

class LearnRightException(Exception):
    """Base exception for the application."""
    def __init__(
        self,
        message: str = "An unexpected error occurred",
        status_code: int = status.HTTP_400_BAD_REQUEST,
        details: Optional[Dict[str, Any]] = None
    ):
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class NotFoundException(LearnRightException):
    def __init__(self, message: str = "Resource not found", details: Optional[Dict] = None):
        super().__init__(message=message, status_code=status.HTTP_404_NOT_FOUND, details=details)


class AlreadyExistsException(LearnRightException):
    def __init__(self, message: str = "Resource already exists", details: Optional[Dict] = None):
        super().__init__(message=message, status_code=status.HTTP_409_CONFLICT, details=details)


class UnauthorizedException(LearnRightException):
    def __init__(self, message: str = "Not authenticated", details: Optional[Dict] = None):
        super().__init__(message=message, status_code=status.HTTP_401_UNAUTHORIZED, details=details)


class ForbiddenException(LearnRightException):
    def __init__(self, message: str = "Not enough permissions", details: Optional[Dict] = None):
        super().__init__(message=message, status_code=status.HTTP_403_FORBIDDEN, details=details)


class RateLimitException(LearnRightException):
    def __init__(self, message: str = "Too many requests. Please try again later."):
        super().__init__(message=message, status_code=status.HTTP_429_TOO_MANY_REQUESTS)


class LLMServiceException(LearnRightException):
    def __init__(self, message: str = "AI service is temporarily unavailable"):
        super().__init__(message=message, status_code=status.HTTP_503_SERVICE_UNAVAILABLE)


# ======================
# Exception Handlers
# ======================

async def learnright_exception_handler(request: Request, exc: LearnRightException):
    """Handle all custom LearnRight exceptions."""
    logger.warning(f"{exc.__class__.__name__}: {exc.message} | Path: {request.url.path}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.message,
            "details": exc.details
        }
    )


async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    """Handle standard FastAPI / Starlette HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.detail,
            "details": {}
        }
    )


async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Handle request validation errors (Pydantic)."""
    errors = []
    for error in exc.errors():
        errors.append({
            "field": " -> ".join([str(loc) for loc in error["loc"]]),
            "message": error["msg"]
        })

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "message": "Validation error",
            "details": {"errors": errors}
        }
    )


async def unhandled_exception_handler(request: Request, exc: Exception):
    """Catch-all for unexpected errors."""
    logger.exception(f"Unhandled exception on {request.url.path}: {str(exc)}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "message": "Internal server error. Please try again later.",
            "details": {}
        }
    )