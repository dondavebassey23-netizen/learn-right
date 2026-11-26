from datetime import datetime, date
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class AssessmentQuestionPublic(BaseModel):
    id: str
    question: str
    options: List[str]
    # correct_index intentionally omitted for students


class TopicAssessmentStartResponse(BaseModel):
    assessment_id: int
    topic_id: str
    questions: List[AssessmentQuestionPublic]


class TopicAssessmentSubmitRequest(BaseModel):
    answers: Dict[str, int] = Field(
        ...,
        description="Map of question id -> selected option index",
    )


class TopicAssessmentResult(BaseModel):
    assessment_id: int
    topic_id: str
    score_percent: float
    passed: bool
    total_questions: int
    correct_count: int


class DailyQuizStartResponse(BaseModel):
    quiz_id: int
    quiz_date: date
    questions: List[AssessmentQuestionPublic]


class DailyQuizSubmitRequest(BaseModel):
    answers: Dict[str, int]


class DailyQuizResult(BaseModel):
    quiz_id: int
    quiz_date: date
    score_percent: float
    total_questions: int
    correct_count: int