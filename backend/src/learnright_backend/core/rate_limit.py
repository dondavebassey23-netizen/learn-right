"""
Simple in-memory rate limiter for LearnRight.

For production at scale, replace this with Redis-based rate limiting.
This version is good for MVP and early growth.
"""

import time
from collections import defaultdict
from typing import Dict, Tuple

from fastapi import Request
from loguru import logger

from learnright_backend.core.exceptions import RateLimitException


class RateLimiter:
    """
    Fixed-window rate limiter.
    """

    def __init__(self):
        # Structure: {key: (request_count, window_start_timestamp)}
        self._requests: Dict[str, Tuple[int, float]] = defaultdict(lambda: (0, 0.0))

    def is_allowed(self, key: str, max_requests: int, window_seconds: int) -> bool:
        """
        Check whether a request is allowed under the rate limit.
        """
        current_time = time.time()
        count, window_start = self._requests[key]

        # If the window has expired, reset
        if current_time - window_start > window_seconds:
            self._requests[key] = (1, current_time)
            return True

        # Still inside the window
        if count < max_requests:
            self._requests[key] = (count + 1, window_start)
            return True

        return False

    def get_remaining(self, key: str, max_requests: int, window_seconds: int) -> int:
        current_time = time.time()
        count, window_start = self._requests[key]

        if current_time - window_start > window_seconds:
            return max_requests

        return max(0, max_requests - count)


# Global rate limiter instance
rate_limiter = RateLimiter()


async def rate_limit_dependency(
    request: Request,
    max_requests: int = 30,
    window_seconds: int = 60
):
    """
    FastAPI dependency for rate limiting.

    Usage example in a router:
        @router.get("/", dependencies=[Depends(rate_limit_dependency)])
    """
    # Prefer phone number or user ID if available later.
    # For now we use client IP.
    client_ip = request.client.host if request.client else "unknown"
    key = f"rate_limit:{client_ip}"

    if not rate_limiter.is_allowed(key, max_requests, window_seconds):
        logger.warning(f"Rate limit exceeded for {client_ip}")
        raise RateLimitException()

    return True