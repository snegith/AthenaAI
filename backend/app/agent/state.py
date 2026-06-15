from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages


class QuizQuestion(TypedDict):
    question: str
    options: list[str]
    correct_index: int


class MasteryPlanStep(TypedDict, total=False):
    title: str
    objective: str
    milestones: list[str]
    estimated_time: str


class StudySource(TypedDict, total=False):
    title: str
    url: str
    snippet: str
    source_type: str


class ReflectionData(TypedDict, total=False):
    what_worked: str
    what_to_improve: str
    teaching_style_adjustment: str
    learner_engagement: str


class StudyState(TypedDict, total=False):
    session_id: str
    learner_id: str
    learner_name: str
    subject: str
    current_topic: str
    difficulty: str
    messages: Annotated[list, add_messages]
    quiz_questions: list[QuizQuestion]
    learner_answers: list[int]
    score: float
    weak_topics: list[dict[str, Any]]
    teaching_style: str
    reflection: ReflectionData
    next_action: str
    teaching_content: str
    learning_plan: list[str]
    mastery_plan: list[MasteryPlanStep]
    study_sources: list[StudySource]
    step_brief: str
    knowledge_assessment: str
    status: str
    topic_index: int
    search_context: str
    session_summary: str
