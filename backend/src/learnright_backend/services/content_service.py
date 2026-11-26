"""
Content Service

Handles learning topics and content retrieval.
For MVP we primarily use a curated content bank + database topics.
"""

from datetime import datetime, timezone
from typing import List, Optional, Sequence

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from learnright_backend.db.models.content import Topic
from learnright_backend.db.models.subtopic import Subtopic, SubtopicProgress
from learnright_backend.core.exceptions import NotFoundException
from learnright_backend.services.learning_service import LearningService


class ContentService:
    """
    Service for managing and retrieving learning content/topics.
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all_topics(
        self,
        subject: Optional[str] = "mathematics",
        is_active: bool = True,
        skip: int = 0,
        limit: int = 50,
    ) -> Sequence[Topic]:
        query = select(Topic)

        if subject:
            query = query.where(Topic.subject == subject)

        if is_active is not None:
            query = query.where(Topic.is_active == is_active)

        query = query.offset(skip).limit(limit).order_by(Topic.id)

        result = await self.db.execute(query)
        return result.scalars().all()

    async def get_topic_by_id(self, topic_id: str) -> Optional[Topic]:
        result = await self.db.execute(
            select(Topic).where(Topic.topic_id == topic_id)
        )
        return result.scalar_one_or_none()

    async def get_topic_or_404(self, topic_id: str) -> Topic:
        topic = await self.get_topic_by_id(topic_id)
        if not topic:
            raise NotFoundException(message=f"Topic '{topic_id}' not found")
        return topic

    async def create_topic(
        self,
        topic_id: str,
        title: str,
        subject: str = "mathematics",
        description: Optional[str] = None,
        difficulty: str = "beginner",
    ) -> Topic:
        existing = await self.get_topic_by_id(topic_id)
        if existing:
            logger.warning(f"Topic already exists: {topic_id}")
            return existing

        topic = Topic(
            topic_id=topic_id,
            title=title,
            subject=subject,
            description=description,
            difficulty=difficulty,
            is_active=True,
        )

        self.db.add(topic)
        await self.db.commit()
        await self.db.refresh(topic)

        logger.info(f"Topic created: {topic_id}")
        return topic

    async def get_topic_outline(self, student_id: int, topic_id: str) -> dict:
        """
        Topic + subtopics + per-student status + assessment unlock flag.
        """
        topic = await self.get_topic_or_404(topic_id)

        subs_result = await self.db.execute(
            select(Subtopic)
            .where(Subtopic.topic_id == topic_id)
            .order_by(Subtopic.order_index)
        )
        subs = list(subs_result.scalars().all())
        logger.info(f"Outline {topic_id}: {len(subs)} subtopics")

        prog_result = await self.db.execute(
            select(SubtopicProgress).where(
                SubtopicProgress.student_id == student_id,
                SubtopicProgress.topic_id == topic_id,
            )
        )
        prog_map = {p.subtopic_id: p for p in prog_result.scalars().all()}

        items = []
        total_required = 0
        completed_required = 0

        for s in subs:
            st = prog_map.get(s.subtopic_id)
            status = st.status if st else "not_started"

            if s.is_required:
                total_required += 1
                if status == "completed":
                    completed_required += 1

            items.append(
                {
                    "id": s.id,
                    "topic_id": s.topic_id,
                    "subtopic_id": s.subtopic_id,
                    "title": s.title,
                    "description": s.description,
                    "order_index": s.order_index,
                    "is_required": s.is_required,
                    "status": status,
                }
            )

        return {
            "topic_id": topic.topic_id,
            "title": topic.title,
            "total_required": total_required,
            "completed_required": completed_required,
            "assessment_unlocked": (
                total_required > 0 and completed_required >= total_required
            ),
            "subtopics": items,
        }

    async def mark_subtopic_complete(
        self,
        student_id: int,
        topic_id: str,
        subtopic_id: str,
    ) -> SubtopicProgress:
        result = await self.db.execute(
            select(Subtopic).where(
                Subtopic.topic_id == topic_id,
                Subtopic.subtopic_id == subtopic_id,
                Subtopic.is_active.is_(True),
            )
        )
        sub = result.scalar_one_or_none()
        if not sub:
            raise NotFoundException("Subtopic not found")

        result = await self.db.execute(
            select(SubtopicProgress).where(
                SubtopicProgress.student_id == student_id,
                SubtopicProgress.subtopic_id == subtopic_id,
            )
        )
        row = result.scalar_one_or_none()
        now = datetime.now(timezone.utc)

        if not row:
            row = SubtopicProgress(
                student_id=student_id,
                topic_id=topic_id,
                subtopic_id=subtopic_id,
                status="completed",
                completed_at=now,
            )
        else:
            row.status = "completed"
            row.completed_at = now

        self.db.add(row)

        learning = LearningService(self.db)
        progress = await learning.get_or_create_progress(student_id, topic_id)
        if progress.status == "not_started":
            progress.status = "in_progress"
            self.db.add(progress)

        await self.db.commit()
        await self.db.refresh(row)
        return row