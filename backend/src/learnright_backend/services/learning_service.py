"""
Learning Service

Core service that handles explanations, practice questions, and progress updates.
"""

from typing import Optional, List
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from learnright_backend.db.models.student import Student
from learnright_backend.db.models.progress import Progress
from learnright_backend.db.models.content import Topic
from learnright_backend.db.models.subtopic import Subtopic, SubtopicProgress
from learnright_backend.db.models.ai_review import AIResponseReview, ReviewStatus
from learnright_backend.services.llm_service import llm_service


class LearningService:
    """
    Main service for learning interactions.
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_or_create_progress(
        self,
        student_id: int,
        topic_id: str,
    ) -> Progress:
        """
        Get existing progress or create a new one for a topic.
        """
        result = await self.db.execute(
            select(Progress).where(
                Progress.student_id == student_id,
                Progress.topic_id == topic_id,
            )
        )
        progress = result.scalar_one_or_none()

        if not progress:
            progress = Progress(
                student_id=student_id,
                topic_id=topic_id,
                status="not_started",
            )
            self.db.add(progress)
            await self.db.commit()
            await self.db.refresh(progress)

        return progress

    async def generate_explanation(
        self,
        student: Student,
        topic_id: str,
        topic_title: str,
        concept: Optional[str] = None,
        subtopic_id: Optional[str] = None,
        subtopic_title: Optional[str] = None,
    ) -> str:
        """
        Generate a personalized explanation for a student
        and log it for admin AI review.

        Subtopic completion is NOT marked here — student uses
        "Mark lesson complete" so progress is intentional.
        """
        level = student.current_level
        language = student.preferred_language

        if subtopic_title:
            # Deep single-lesson teaching (lesson is dominant)
            system_prompt = (
                "You are a patient secondary-school maths teacher in Nigeria. "
                "You are teaching ONE lesson only. "
                "CRITICAL RULES:\n"
                f"- The lesson title is: {subtopic_title}\n"
                "- Teach ONLY this lesson. Do NOT give a full overview of the whole topic.Explain lesson in depth so a struggling student can understand.\n"
                "- Do NOT start with a general essay about the parent topic.\n"
                "- If the lesson is about one-step equations, teach only one-step equations. Meaning that you should only treat what the sub-topic is about and nothing else. \n"
                "- If the lesson is about two-step equations, teach only two-step equations. Meaning that you should only treat what the sub-topic is about and nothing else. \n"
                "- Use simple English (short Pidgin only if the student language is pidgin).\n"
                "- Teach step-by-step like a real class, not a short summary.\n"
                "- Give at least 2 Nigerian/everyday examples (market, keke, airtime, football, food, school fees).\n"
                "- Show 2–3 fully worked examples with clear steps.\n"
                "- End with 2 short check questions WITH answers.\n"
                "- Do not rush; aim for a thorough lesson explanation.\n"
                "- Do NOT use markdown tables, vertical bars (|), or complex code blocks.\n"
                "- Use paragraphs, numbered lists, and simple bold for emphasis.\n"
                "- Keep math formulas clean in plain text (e.g. 2x + 5 = 11).\n"
                f"Student level: {level}. Respond in {language}."
            )
            user_prompt = (
                f"Parent topic (context only — do not teach the whole topic): {topic_title}\n"
                f"LESSON TO TEACH NOW: {subtopic_title}\n"
                "Write a full classroom lesson for THIS lesson only. "
                "Different lessons must have different content, examples, and practice items."
            )
            if concept:
                user_prompt += f"\nStudent focus: {concept}"
        else:
            # General topic-level explanation
            system_prompt = (
                "You are a patient and clear mathematics teacher for Nigerian secondary school students. "
                "Explain concepts step-by-step using simple language. "
                "Use practical everyday examples when possible. "
                "Provide clear, conversational explanations. "
                "Do NOT use markdown tables, vertical bars (|), or complex raw code blocks. "
                "Use standard paragraphs, numbered lists, and simple bold text for emphasis. "
                'Use only straight quotes (") and (\' ) . Do not use curly quotes. '
                "Keep math formulas clean and readable in plain text. "
                f"The student is at {level} level. "
                f"Respond in {language}."
            )
            user_prompt = f"Explain the topic: {topic_title}"
            if concept:
                user_prompt += f"\nFocus especially on this part: {concept}"

        explanation = await llm_service.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=0.4,
        )

        # Admin quality review queue
        review = AIResponseReview(
            student_id=student.id,
            topic_id=topic_id,
            student_question=concept or subtopic_title,
            ai_response=explanation,
            status=ReviewStatus.PENDING,
        )
        self.db.add(review)

        # Topic-level progress: mark as started only
        progress = await self.get_or_create_progress(student.id, topic_id)
        if progress.status == "not_started":
            progress.status = "in_progress"
            self.db.add(progress)

        # NOTE: do not auto-complete subtopic here.
        # Completion happens via ContentService.mark_subtopic_complete
        # when the student clicks "Mark lesson complete".

        await self.db.commit()
        return explanation


    async def record_practice_result(
        self,
        student_id: int,
        topic_id: str,
        is_correct: bool,
    ) -> Progress:
        """
        Update a student's progress after answering a practice question.
        """
        progress = await self.get_or_create_progress(student_id, topic_id)

        progress.questions_attempted += 1
        if is_correct:
            progress.questions_correct += 1

        if progress.questions_attempted > 0:
            progress.mastery_score = (
                progress.questions_correct / progress.questions_attempted
            ) * 100

        # Mark strong practice performance as mastered
        if progress.mastery_score >= 80 and progress.questions_attempted >= 5:
            progress.status = "mastered"
        else:
            progress.status = "in_progress"

        progress.last_practiced_at = datetime.now(timezone.utc)

        self.db.add(progress)
        await self.db.commit()
        await self.db.refresh(progress)

        logger.info(
            f"Practice recorded | Student: {student_id} | Topic: {topic_id} | "
            f"Correct: {is_correct} | Mastery: {progress.mastery_score:.1f}%"
        )

        return progress

    async def get_student_progress(self, student_id: int) -> List[Progress]:
        """
        Get all progress records for a student.
        """
        result = await self.db.execute(
            select(Progress)
            .where(Progress.student_id == student_id)
            .order_by(Progress.updated_at.desc())
        )
        return list(result.scalars().all())

    async def get_subject_progress(
        self,
        student_id: int,
        subject: str = "mathematics",
    ) -> dict:
        """
        Summary of topic completion for a subject (for progress bar).
        """
        topics_result = await self.db.execute(
            select(Topic)
            .where(
                Topic.subject == subject,
                Topic.is_active.is_(True),
            )
            .order_by(Topic.id)
        )
        topics = list(topics_result.scalars().all())

        progress_result = await self.db.execute(
            select(Progress).where(Progress.student_id == student_id)
        )
        progress_rows = {p.topic_id: p for p in progress_result.scalars().all()}

        items = []
        completed = 0
        in_progress = 0
        not_started = 0

        for topic in topics:
            p = progress_rows.get(topic.topic_id)

            if not p:
                status = "not_started"
                mastery = 0.0
                attempted = 0
                correct = 0
            else:
                mastery = float(p.mastery_score or 0)
                attempted = p.questions_attempted or 0
                correct = p.questions_correct or 0

                # Align with record_practice_result statuses
                if (
                    p.status in ("completed", "mastered")
                    or mastery >= 70
                ):
                    status = "completed"
                elif attempted > 0 or p.status == "in_progress":
                    status = "in_progress"
                else:
                    status = "not_started"

            if status == "completed":
                completed += 1
            elif status == "in_progress":
                in_progress += 1
            else:
                not_started += 1

            items.append(
                {
                    "topic_id": topic.topic_id,
                    "title": topic.title,
                    "status": status,
                    "mastery_score": mastery,
                    "questions_attempted": attempted,
                    "questions_correct": correct,
                }
            )

        total = len(topics)

        weighted = completed + (in_progress * 0.5)
        percent = round((weighted / total) * 100, 1) if total else 0.0

        return {
            "subject": subject,
            "total_topics": total,
            "completed_topics": completed,
            "in_progress_topics": in_progress,
            "not_started_topics": not_started,
            "percent_complete": percent,
            "topics": items,
        }