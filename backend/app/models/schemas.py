from typing import Any, Literal

from pydantic import BaseModel, Field


class CreateSessionRequest(BaseModel):
    learner_id: str
    learner_name: str
    subject: str
    difficulty: Literal["beginner", "medium", "advanced"] = "beginner"


class SubmitAnswerRequest(BaseModel):
    answers: list[int] = Field(..., min_length=1)


class QuizQuestionResponse(BaseModel):
    question: str
    options: list[str]


class MasteryPlanStepResponse(BaseModel):
    title: str = ""
    objective: str = ""
    milestones: list[str] = []
    estimated_time: str = ""


class StudySourceResponse(BaseModel):
    title: str = ""
    url: str = ""
    snippet: str = ""
    source_type: str = "web"


class ReflectionResponse(BaseModel):
    what_worked: str = ""
    what_to_improve: str = ""
    teaching_style_adjustment: str = ""
    learner_engagement: str = ""


class SessionResponse(BaseModel):
    session_id: str
    learner_id: str
    status: str
    current_topic: str = ""
    difficulty: str = "medium"
    teaching_content: str = ""
    quiz_questions: list[QuizQuestionResponse] = []
    score: float | None = None
    next_action: str = ""
    weak_topics: list[dict[str, Any]] = []
    reflection: ReflectionResponse | None = None
    knowledge_assessment: str = ""
    learning_plan: list[str] = []
    mastery_plan: list[MasteryPlanStepResponse] = []
    study_sources: list[StudySourceResponse] = []
    step_brief: str = ""
    session_summary: str = ""


class LearnerProfileResponse(BaseModel):
    learner_id: str
    exists: bool
    name: str | None = None
    subject_goal: str | None = None
    teaching_style: str = "balanced"
    weak_topics: list[dict[str, Any]] = []
    score_history: list[dict[str, Any]] = []
    recent_summaries: list[dict[str, Any]] = []


class ErrorResponse(BaseModel):
    detail: str
