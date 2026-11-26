"""
AI Response Review Service – for Admins.
"""

from datetime import datetime, timezone
from typing import Optional, Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from learnright_backend.db.models.ai_review import AIResponseReview, ReviewStatus
from learnright_backend.core.exceptions import NotFoundException
from learnright_backend.schemas.ai_review import AIReviewCreate, AIReviewUpdate


class AIReviewService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, data: AIReviewCreate) -> AIResponseReview:
        review = AIResponseReview(
            student_id=data.student_id,
            topic_id=data.topic_id,
            student_question=data.student_question,
            ai_response=data.ai_response,
            status=ReviewStatus.PENDING,
        )
        self.db.add(review)
        await self.db.commit()
        await self.db.refresh(review)
        logger.info(f"AI review created | ID: {review.id}")
        return review

    async def get_by_id(self, review_id: int) -> Optional[AIResponseReview]:
        result = await self.db.execute(
            select(AIResponseReview).where(AIResponseReview.id == review_id)
        )
        return result.scalar_one_or_none()

    async def list_reviews(
        self,
        status_filter: Optional[ReviewStatus] = None,
        skip: int = 0,
        limit: int = 50,
    ) -> Sequence[AIResponseReview]:
        query = select(AIResponseReview).order_by(AIResponseReview.created_at.desc())

        if status_filter:
            query = query.where(AIResponseReview.status == status_filter)

        query = query.offset(skip).limit(limit)
        result = await self.db.execute(query)
        return result.scalars().all()

    async def review(
        self,
        review_id: int,
        admin_id: int,
        data: AIReviewUpdate,
    ) -> AIResponseReview:
        review = await self.get_by_id(review_id)
        if not review:
            raise NotFoundException("Review not found")

        review.status = data.status
        review.admin_comment = data.admin_comment
        review.admin_id = admin_id
        review.reviewed_at = datetime.now(timezone.utc)

        self.db.add(review)
        await self.db.commit()
        await self.db.refresh(review)

        logger.info(f"AI review updated | ID: {review.id} | Status: {review.status}")
        return review