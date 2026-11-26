"""
Seed subtopics for Mathematics topics.
Run: uv run python -m scripts.seed_subtopics
"""

import asyncio
from sqlalchemy import select

from learnright_backend.db.session import AsyncSessionLocal
from learnright_backend.db.models.subtopic import Subtopic

# topic_id -> list of (subtopic_id, title, description, order_index)
SUBTOPICS = {
    "algebra-linear-equations": [
        ("le-intro", "What is a linear equation?", "Recognise equations of the form ax + b = c.", 1),
        ("le-solve-one-step", "Solving one-step equations", "Solve by adding, subtracting, multiplying or dividing.", 2),
        ("le-solve-two-step", "Solving two-step equations", "Combine inverse operations step by step.", 3),
        ("le-brackets", "Equations with brackets", "Expand and solve simple bracket equations.", 4),
        ("le-word-problems", "Word problems", "Translate real-life situations into linear equations.", 5),
    ],
    "algebra-quadratic-equations": [
        ("qe-intro", "What is a quadratic equation?", "Identify ax^2 + bx + c = 0.", 1),
        ("qe-factoring", "Solving by factoring", "Factor and use the zero-product property.", 2),
        ("qe-formula", "Quadratic formula", "Use x = (-b ± sqrt(b^2-4ac)) / (2a).", 3),
        ("qe-discriminant", "The discriminant", "Know when there are 0, 1 or 2 real roots.", 4),
        ("qe-word-problems", "Quadratic word problems", "Apply quadratics to simple real contexts.", 5),
    ],
    "geometry-circles": [
        ("gc-parts", "Parts of a circle", "Radius, diameter, chord, circumference.", 1),
        ("gc-circumference", "Circumference", "C = πd and C = 2πr.", 2),
        ("gc-area", "Area of a circle", "A = πr^2.", 3),
        ("gc-arcs", "Arcs and sectors (intro)", "Simple arc length and sector ideas.", 4),
    ],
    # Add more topic_ids to match your seeded topics
}


async def seed():
    async with AsyncSessionLocal() as db:
        for topic_id, items in SUBTOPICS.items():
            for subtopic_id, title, description, order_index in items:
                result = await db.execute(
                    select(Subtopic).where(
                        Subtopic.topic_id == topic_id,
                        Subtopic.subtopic_id == subtopic_id,
                    )
                )
                if result.scalar_one_or_none():
                    print(f"skip {topic_id}/{subtopic_id}")
                    continue
                db.add(
                    Subtopic(
                        topic_id=topic_id,
                        subtopic_id=subtopic_id,
                        title=title,
                        description=description,
                        order_index=order_index,
                        is_required=True,
                        is_active=True,
                    )
                )
                print(f"add {topic_id}/{subtopic_id}")
        await db.commit()
        print("Subtopic seeding done.")


if __name__ == "__main__":
    asyncio.run(seed())