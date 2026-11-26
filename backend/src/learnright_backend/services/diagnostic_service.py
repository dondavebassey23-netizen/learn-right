"""
Diagnostic Service

Handles the initial placement test that determines a student's level.
"""

from typing import Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from learnright_backend.db.models.student import Student
from learnright_backend.services.llm_service import llm_service
from learnright_backend.schemas.learning import DiagnosticResult


class DiagnosticService:
    """
    Service responsible for running diagnostic assessments.
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def run_diagnostic(
        self,
        student: Student,
        answers: Dict[str, Any]
    ) -> DiagnosticResult:
        """
        Evaluate a student's diagnostic answers and recommend a level.

        For MVP we use a simple scoring system + LLM refinement.
        Later this can be replaced with a more sophisticated adaptive engine.
        """

        # Simple scoring logic (can be improved later)
        total_questions = len(answers)
        correct_answers = sum(1 for ans in answers.values() if ans.get("is_correct") is True)

        if total_questions == 0:
            score = 0.0
        else:
            score = (correct_answers / total_questions) * 100

        # Determine recommended level
        if score >= 75:
            recommended_level = "advanced"
        elif score >= 45:
            recommended_level = "intermediate"
        else:
            recommended_level = "beginner"

        # Optional: Use LLM to generate a friendly message
        system_prompt = (
            "You are a friendly and encouraging mathematics tutor for Nigerian secondary school students. "
            "Speak simply and positively."
        )
        user_prompt = (
            f"A student scored {score:.1f}% on a diagnostic test. "
            f"Recommended level is {recommended_level}. "
            "Write a short, encouraging message (2-3 sentences) for the student."
        )

        try:
            message = await llm_service.generate(system_prompt, user_prompt)
        except Exception as e:
            logger.warning(f"LLM failed during diagnostic message generation: {e}")
            message = (
                f"Great effort! Based on your answers, we recommend starting at the "
                f"{recommended_level} level. Let's begin your learning journey."
            )

        # Update student level
        student.current_level = recommended_level
        self.db.add(student)
        await self.db.commit()
        await self.db.refresh(student)

        logger.info(
            f"Diagnostic completed | Student ID: {student.id} | "
            f"Score: {score:.1f}% | Level: {recommended_level}"
        )

        return DiagnosticResult(
            student_id=student.id,
            recommended_level=recommended_level,
            score=round(score, 1),
            message=message
        )