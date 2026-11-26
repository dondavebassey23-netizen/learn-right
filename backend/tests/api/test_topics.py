"""
Tests for Topics endpoints.
"""

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from learnright_backend.services.content_service import ContentService


@pytest.mark.asyncio
async def test_list_topics_empty(client: AsyncClient):
    response = await client.get("/api/v1/topics/")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_list_topics_with_data(client: AsyncClient, db_session: AsyncSession):
    # Seed one topic
    service = ContentService(db_session)
    await service.create_topic(
        topic_id="algebra-linear-equations",
        title="Linear Equations",
        description="Solve equations with one variable",
        difficulty="beginner",
        subject="mathematics"
    )

    response = await client.get("/api/v1/topics/")
    assert response.status_code == 200

    data = response.json()
    assert len(data) == 1
    assert data[0]["topic_id"] == "algebra-linear-equations"
    assert data[0]["title"] == "Linear Equations"


@pytest.mark.asyncio
async def test_get_single_topic(client: AsyncClient, db_session: AsyncSession):
    service = ContentService(db_session)
    await service.create_topic(
        topic_id="geometry-angles",
        title="Angles and Triangles",
        description="Learn about angles",
        difficulty="beginner"
    )

    response = await client.get("/api/v1/topics/geometry-angles")
    assert response.status_code == 200

    data = response.json()
    assert data["topic_id"] == "geometry-angles"
    assert data["title"] == "Angles and Triangles"


@pytest.mark.asyncio
async def test_get_topic_not_found(client: AsyncClient):
    response = await client.get("/api/v1/topics/does-not-exist")
    assert response.status_code == 404