"""
Seed initial Mathematics topics for LearnRight.
"""

import asyncio
from loguru import logger

from learnright_backend.db.session import AsyncSessionLocal
from learnright_backend.services.content_service import ContentService


TOPICS = [
    {
        "topic_id": "algebra-linear-equations",
        "title": "Linear Equations",
        "description": "Learn how to solve equations with one variable (e.g. 2x + 5 = 15).",
        "difficulty": "beginner",
    },
    {
        "topic_id": "algebra-quadratic-equations",
        "title": "Quadratic Equations",
        "description": "Understand and solve quadratic equations using factorization and formula.",
        "difficulty": "intermediate",
    },
    {
        "topic_id": "geometry-angles",
        "title": "Angles and Triangles",
        "description": "Learn about different types of angles and properties of triangles.",
        "difficulty": "beginner",
    },
    {
        "topic_id": "geometry-circles",
        "title": "Circles",
        "description": "Understand radius, diameter, circumference, and area of a circle.",
        "difficulty": "intermediate",
    },
    {
        "topic_id": "statistics-mean-median-mode",
        "title": "Mean, Median and Mode",
        "description": "Learn how to calculate the three measures of central tendency.",
        "difficulty": "beginner",
    },
    {
        "topic_id": "trigonometry-introduction",
        "title": "Introduction to Trigonometry",
        "description": "Basic trigonometric ratios: sine, cosine, and tangent.",
        "difficulty": "intermediate",
    },
    {
        "topic_id": "number-fractions",
        "title": "Fractions",
        "description": "Addition, subtraction, multiplication and division of fractions.",
        "difficulty": "beginner",
    },
    {
        "topic_id": "number-percentages",
        "title": "Percentages",
        "description": "Calculate percentages, increase, decrease, and real-life applications.",
        "difficulty": "beginner",
    },
]


async def seed_topics():
    async with AsyncSessionLocal() as db:
        service = ContentService(db)

        logger.info("Starting content seeding...")

        for topic_data in TOPICS:
            topic = await service.create_topic(
                topic_id=topic_data["topic_id"],
                title=topic_data["title"],
                description=topic_data["description"],
                difficulty=topic_data["difficulty"],
                subject="mathematics",
            )
            print(f"✓ {topic.title}")

        logger.info("Content seeding completed successfully!")


if __name__ == "__main__":
    asyncio.run(seed_topics())