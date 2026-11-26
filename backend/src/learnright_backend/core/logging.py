"""
Logging configuration for LearnRight backend.

We use Loguru because it is simpler and more powerful than the standard
logging module, while still being production-ready.
"""

import sys
from loguru import logger

from learnright_backend.core.config import get_settings

settings = get_settings()


def setup_logging() -> None:
    """
    Configure Loguru for the application.
    - Removes the default handler
    - Adds a clean console handler
    - Sets log level based on DEBUG setting
    """

    # Remove the default Loguru handler
    logger.remove()

    # Determine log level
    log_level = "DEBUG" if settings.DEBUG else "INFO"

    # Console logging format
    log_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
        "<level>{message}</level>"
    )

    # Add console handler
    logger.add(
        sys.stdout,
        format=log_format,
        level=log_level,
        colorize=True,
        backtrace=True,
        diagnose=settings.DEBUG,  # Show detailed error info only in development
    )

    # Optional: Add file logging later if needed
    # logger.add("logs/app.log", rotation="10 MB", retention="7 days", level="INFO")

    logger.info(f"Logging is configured | Level: {log_level} | Environment: {settings.ENVIRONMENT}")