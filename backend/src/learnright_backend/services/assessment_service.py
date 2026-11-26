"""
AI-generated topic assessments and daily quizzes.
"""

import json
import re
from datetime import datetime, date, timezone
from typing import Any, Dict, List

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
from loguru import logger

from learnright_backend.db.models.assessment import TopicAssessment, DailyQuiz
from learnright_backend.db.models.content import Topic
from learnright_backend.db.models.progress import Progress
from learnright_backend.db.models.subtopic import Subtopic, SubtopicProgress
from learnright_backend.services.llm_service import llm_service
from learnright_backend.services.learning_service import LearningService
from learnright_backend.core.exceptions import NotFoundException, LearnRightException


PASS_MARK = 70.0


class AssessmentService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.learning = LearningService(db)

    def _strip_correct(self, questions: List[dict]) -> List[dict]:
        return [
            {
                "id": q["id"],
                "question": q["question"],
                "options": q["options"],
            }
            for q in questions
        ]

    def _parse_questions_json(self, raw: str) -> List[dict]:
        """
        Parse MCQ JSON from the LLM. Tolerates markdown fences,
        leading/trailing text, and common trailing-comma issues.
        """
        text = (raw or "").strip()

        # Strip markdown code fences
        text = re.sub(r"^```(?:json)?\s*", "", text, flags=re.IGNORECASE)
        text = re.sub(r"\s*```$", "", text)

        # Keep only the outermost JSON array if model added commentary
        start = text.find("[")
        end = text.rfind("]")
        if start == -1 or end == -1 or end <= start:
            logger.error(f"LLM quiz response had no JSON array: {raw[:500]}")
            raise LearnRightException(
                message="AI returned invalid quiz format. Please try again.",
                status_code=502,
            )
        text = text[start : end + 1]

        # Common LLM issue: trailing commas before } or ]
        text = re.sub(r",\s*}", "}", text)
        text = re.sub(r",\s*]", "]", text)

        try:
            data = json.loads(text)
        except json.JSONDecodeError as e:
            logger.error(f"JSON parse failed: {e} | snippet={text[:800]}")
            raise LearnRightException(
                message="AI returned invalid quiz format. Please try again.",
                status_code=502,
            ) from e

        if not isinstance(data, list):
            raise LearnRightException(
                message="AI returned invalid quiz format. Please try again.",
                status_code=502,
            )

        cleaned: List[dict] = []
        for i, q in enumerate(data):
            if not isinstance(q, dict):
                continue
            options = q.get("options") or []
            if not isinstance(options, list) or len(options) < 2:
                continue
            options = [str(o) for o in options[:4]]
            try:
                correct = int(q.get("correct_index", 0))
            except (TypeError, ValueError):
                correct = 0
            if correct < 0 or correct >= len(options):
                correct = 0
            question = str(q.get("question", "")).strip()
            if not question:
                continue
            cleaned.append(
                {
                    "id": str(q.get("id") or f"q{i + 1}"),
                    "question": question,
                    "options": options,
                    "correct_index": correct,
                }
            )

        if len(cleaned) < 3:
            raise LearnRightException(
                message="Not enough valid questions generated. Please try again.",
                status_code=502,
            )

        return cleaned[:10]

    async def _generate_mcqs(
        self,
        topic_title: str,
        subject: str,
        count: int,
        level: str = "beginner",
        extra_context: str = "",
    ) -> List[dict]:
        system_prompt = (
            "You are an exam setter for Nigerian secondary school students. "
            "Return ONLY a valid JSON array. No markdown, no comments, no trailing commas. "
            "Each object must have exactly these keys: "
            "id (string), question (string), options (array of exactly 4 strings), "
            "correct_index (integer 0-3). "
            "Use double quotes for all strings. "
            "Do not use LaTeX. Write math in plain text (example: x^2 - 5x + 6 = 0). "
            "Questions must be clear, fair, and age-appropriate. "
            "The JSON array must be complete and closed."
        )

        user_prompt = (
            f"Subject: {subject}\n"
            f"Topic: {topic_title}\n"
            f"Student level: {level}\n"
            f"Generate exactly {count} multiple-choice questions.\n"
            f"{extra_context}\n"
            "Reply with the JSON array only."
        )

        last_error: Exception | None = None

        for attempt in range(3):
            try:
                raw = await llm_service.generate(
                    system_prompt=system_prompt,
                    user_prompt=user_prompt
                    + (
                        "\n\nIMPORTANT: Previous reply was invalid JSON. "
                        "Return a complete valid JSON array only, with all brackets closed."
                        if attempt > 0
                        else ""
                    ),
                    temperature=0.2 if attempt > 0 else 0.3,
                )
                return self._parse_questions_json(raw)
            except LearnRightException as e:
                last_error = e
                logger.warning(
                    f"Quiz JSON parse failed (attempt {attempt + 1}/3) for topic={topic_title}"
                )
            except Exception as e:
                last_error = e
                logger.warning(
                    f"Quiz generation failed (attempt {attempt + 1}/3): {e}"
                )

        if isinstance(last_error, LearnRightException):
            raise last_error

        raise LearnRightException(
            message="AI returned invalid quiz format. Please try again.",
            status_code=502,
        )

    def _score(self, questions: List[dict], answers: Dict[str, int]) -> tuple[float, int, int]:
        total = len(questions)
        correct = 0
        for q in questions:
            qid = q["id"]
            if qid in answers and int(answers[qid]) == int(q["correct_index"]):
                correct += 1
        percent = round((correct / total) * 100, 1) if total else 0.0
        return percent, correct, total

    # ---------- Topic assessment ----------

    async def start_topic_assessment(
        self,
        student_id: int,
        topic_id: str,
        level: str = "beginner",
    ) -> TopicAssessment:
        result = await self.db.execute(
            select(Topic).where(Topic.topic_id == topic_id, Topic.is_active.is_(True))
        )
        topic = result.scalar_one_or_none()
        if not topic:
            raise NotFoundException("Topic not found")

        subs_result = await self.db.execute(
            select(Subtopic).where(
                Subtopic.topic_id == topic_id,
                Subtopic.is_active.is_(True),
                Subtopic.is_required.is_(True),
            )
        )
        required_subs = list(subs_result.scalars().all())

        if required_subs:
            prog_result = await self.db.execute(
                select(SubtopicProgress).where(
                    SubtopicProgress.student_id == student_id,
                    SubtopicProgress.topic_id == topic_id,
                )
            )
            prog_map = {p.subtopic_id: p for p in prog_result.scalars().all()}

            incomplete = [
                s
                for s in required_subs
                if prog_map.get(s.subtopic_id) is None
                or prog_map[s.subtopic_id].status != "completed"
            ]

            if incomplete:
                raise LearnRightException(
                    message=(
                        "Finish all lessons in this topic before the assessment. "
                        "Open Learn and complete each subtopic first."
                    ),
                    status_code=400,
                )
        # ===== END GATE =====
        
        questions = await self._generate_mcqs(
            topic_title=topic.title,
            subject=topic.subject,
            count=5,
            level=level,
            extra_context="This is an end-of-topic assessment.",
        )

        assessment = TopicAssessment(
            student_id=student_id,
            topic_id=topic.topic_id,
            subject=topic.subject,
            questions=questions,
            is_submitted=False,
            passed=False,
        )
        self.db.add(assessment)
        await self.db.commit()
        await self.db.refresh(assessment)

        logger.info(
            f"Topic assessment started | student={student_id} topic={topic_id} id={assessment.id}"
        )

        # CRITICAL: must return the object
        return assessment


    async def submit_topic_assessment(
        self,
        student_id: int,
        assessment_id: int,
        answers: Dict[str, int],
    ) -> TopicAssessment:
        result = await self.db.execute(
            select(TopicAssessment).where(
                TopicAssessment.id == assessment_id,
                TopicAssessment.student_id == student_id,
            )
        )
        assessment = result.scalar_one_or_none()
        if not assessment:
            raise NotFoundException("Assessment not found")
        if assessment.is_submitted:
            raise LearnRightException(message="Assessment already submitted", status_code=400)

        percent, correct, total = self._score(assessment.questions, answers)
        passed = percent >= PASS_MARK

        assessment.answers = answers
        assessment.score_percent = percent
        assessment.passed = passed
        assessment.is_submitted = True
        assessment.submitted_at = datetime.now(timezone.utc)
        self.db.add(assessment)

        # Update learning progress
        progress = await self.learning.get_or_create_progress(
            student_id, assessment.topic_id
        )
        progress.questions_attempted = (progress.questions_attempted or 0) + total
        progress.questions_correct = (progress.questions_correct or 0) + correct
        if progress.questions_attempted > 0:
            progress.mastery_score = (
                progress.questions_correct / progress.questions_attempted
            ) * 100
        if passed:
            progress.status = "mastered"
        elif progress.status == "not_started":
            progress.status = "in_progress"
        progress.last_practiced_at = datetime.now(timezone.utc)
        self.db.add(progress)

        await self.db.commit()
        await self.db.refresh(assessment)
        return assessment

    # ---------- Daily quiz ----------

    async def start_daily_quiz(
        self,
        student_id: int,
        subject: str = "mathematics",
        level: str = "beginner",
    ) -> DailyQuiz:
        today = date.today()

        # Has this student started any topic?
        prog_result = await self.db.execute(
            select(Progress).where(Progress.student_id == student_id)
        )
        progress_rows = list(prog_result.scalars().all())

            # Only count real activity (not empty rows if any)
        started = [
            p for p in progress_rows
            if (p.status and p.status != "not_started")
            or (p.questions_attempted or 0) > 0
            or (p.mastery_score or 0) > 0
        ]

        if not started:
            raise LearnRightException(
                message=(
                    "You need to study at least one topic before taking the daily quiz. "
                    "Go to Topics or Learn, complete a lesson, then try again."
                ),
                status_code=400,
            )

        started_ids = [p.topic_id for p in started]    

        result = await self.db.execute(
            select(DailyQuiz).where(
                
                    DailyQuiz.student_id == student_id,
                    DailyQuiz.quiz_date == today,
                    DailyQuiz.subject == subject,
                )
            )
        
        quiz = result.scalars().first()
        if quiz and not quiz.is_submitted:
            return quiz  # resume same day quiz
        if quiz and quiz.is_submitted:
            raise LearnRightException(
                message="You already completed today's quiz. Come back tomorrow.",
                status_code=400,
            )

        # Prefer topics the student has started
        prog = await self.db.execute(
            select(Progress).where(Progress.student_id == student_id)
        )
        started_ids = [p.topic_id for p in prog.scalars().all()]

        topics_q = select(Topic).where(
            Topic.subject == subject,
            Topic.is_active.is_(True),
        )
        if started_ids:
            topics_q = topics_q.where(Topic.topic_id.in_(started_ids[:5]))
        topics_q = topics_q.limit(3)

        topics = list((await self.db.execute(topics_q)).scalars().all())
        if not topics:
            topics = list(
                (
                    await self.db.execute(
                        select(Topic)
                        .where(Topic.subject == subject, Topic.is_active.is_(True))
                        .limit(3)
                    )
                ).scalars().all()
            )

        if not topics:
            raise NotFoundException("No topics available for daily quiz")

        titles = ", ".join(t.title for t in topics)
        questions = await self._generate_mcqs(
            topic_title=titles,
            subject=subject,
            count=5,
            level=level,
            extra_context="This is a short daily revision quiz across these topics.",
        )

        quiz = DailyQuiz(
            student_id=student_id,
            quiz_date=today,
            subject=subject,
            questions=questions,
            is_submitted=False,
        )
        self.db.add(quiz)
        await self.db.commit()
        await self.db.refresh(quiz)
        return quiz

    async def submit_daily_quiz(
        self,
        student_id: int,
        quiz_id: int,
        answers: Dict[str, int],
    ) -> DailyQuiz:
        result = await self.db.execute(
            select(DailyQuiz).where(
                DailyQuiz.id == quiz_id,
                DailyQuiz.student_id == student_id,
            )
        )
        quiz = result.scalar_one_or_none()
        if not quiz:
            raise NotFoundException("Quiz not found")
        if quiz.is_submitted:
            raise LearnRightException(message="Quiz already submitted", status_code=400)

        percent, correct, total = self._score(quiz.questions, answers)
        quiz.answers = answers
        quiz.score_percent = percent
        quiz.is_submitted = True
        quiz.submitted_at = datetime.now(timezone.utc)
        self.db.add(quiz)
        await self.db.commit()
        await self.db.refresh(quiz)
        return quiz