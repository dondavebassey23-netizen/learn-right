"""
Admin AI Review Router
"""

from typing import List, Optional
from fastapi import APIRouter, Query

from learnright_backend.api.deps import (
    RateLimited,
    DBSession,
    CurrentAdminOrSuper,
)
from learnright_backend.services.ai_review_service import AIReviewService
from learnright_backend.schemas.ai_review import (
    AIReviewCreate,
    AIReviewUpdate,
    AIReviewRead,
    ReviewStatus,
)

router = APIRouter()


@router.post("/", response_model=AIReviewRead, summary="Submit AI response for review")
async def create_review(
    payload: AIReviewCreate,
    db: DBSession,
    current_user: CurrentAdminOrSuper,
    _: RateLimited,
):
    """
    Create a review record for an AI response.
    (Can also be called internally after generating explanations.)
    """
    service = AIReviewService(db)
    return await service.create(payload)


@router.get("/", response_model=List[AIReviewRead], summary="List AI reviews")
async def list_reviews(
    db: DBSession,
    current_user: CurrentAdminOrSuper,
    _: RateLimited,
    status_filter: Optional[ReviewStatus] = Query(None, alias="status"),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
):
    service = AIReviewService(db)
    return await service.list_reviews(status_filter=status_filter, skip=skip, limit=limit)


@router.patch("/{review_id}", response_model=AIReviewRead, summary="Review an AI response")
async def review_ai_response(
    review_id: int,
    payload: AIReviewUpdate,
    db: DBSession,
    current_user: CurrentAdminOrSuper,
    _: RateLimited,
):
    """
    Admin marks an AI response as approved / needs improvement / incorrect.
    """
    service = AIReviewService(db)
    return await service.review(review_id, current_user.id, payload)