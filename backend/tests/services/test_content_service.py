"""
Unit tests for ContentService
"""

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from learnright_backend.services.content_service import ContentService
from learnright_backend.core.exceptions import NotFoundException


@pytest.mark.asyncio
async def test_create_and_get_topic(db_session: AsyncSession):
    service = ContentService(db_session)

    topic = await service.create_topic(
        topic_id="algebra-linear-equations",
        title="Linear Equations",
        description="Solve for x",
        difficulty="beginner"
    )

    assert topic.topic_id == "algebra-linear-equations"
    assert topic.title == "Linear Equations"

    fetched = await service.get_topic_by_id("algebra-linear-equations")
    assert fetched is not None
    assert fetched.id == topic.id


@pytest.mark.asyncio
async def test_get_topic_or_404_raises(db_session: AsyncSession):
    service = ContentService(db_session)

    with pytest.raises(NotFoundException):
        await service.get_topic_or_404("does-not-exist")


@pytest.mark.asyncio
async def test_get_all_topics(db_session: AsyncSession):
    service = ContentService(db_session)

    await service.create_topic(
        topic_id="topic-1",
        title="Topic One",
        difficulty="beginner"
    )
    await service.create_topic(
        topic_id="topic-2",
        title="Topic Two",
        difficulty="intermediate"
    )

    topics = await service.get_all_topics()
    assert len(topics) == 2