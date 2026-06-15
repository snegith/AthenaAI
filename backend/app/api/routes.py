from typing import Any

from fastapi import APIRouter, HTTPException

from app.agent.utils import normalize_reflection
from app.agent.service import get_session_manager
from app.agent.state import StudyState
from app.memory.vector_store import get_vector_store
from app.models.schemas import (
    CreateSessionRequest,
    LearnerProfileResponse,
    MasteryPlanStepResponse,
    QuizQuestionResponse,
    ReflectionResponse,
    SessionResponse,
    StudySourceResponse,
    SubmitAnswerRequest,
)
from app.tools.profile import retrieve_learner_profile

router = APIRouter()


def _state_to_response(state: StudyState) -> SessionResponse:
    quiz = [
        QuizQuestionResponse(question=q["question"], options=q["options"])
        for q in state.get("quiz_questions", [])
    ]
    mastery_plan = [
        MasteryPlanStepResponse(
            title=step.get("title", ""),
            objective=step.get("objective", ""),
            milestones=step.get("milestones", []),
            estimated_time=step.get("estimated_time", ""),
        )
        for step in state.get("mastery_plan", [])
    ]
    study_sources = [
        StudySourceResponse(
            title=source.get("title", ""),
            url=source.get("url", ""),
            snippet=source.get("snippet", ""),
            source_type=source.get("source_type", "web"),
        )
        for source in state.get("study_sources", [])
    ]
    reflection_raw = normalize_reflection(state.get("reflection"))
    reflection = ReflectionResponse(**reflection_raw) if any(reflection_raw.values()) else None
    return SessionResponse(
        session_id=state.get("session_id", ""),
        learner_id=state.get("learner_id", ""),
        status=state.get("status", ""),
        current_topic=state.get("current_topic", ""),
        difficulty=state.get("difficulty", "medium"),
        teaching_content=state.get("teaching_content", ""),
        quiz_questions=quiz,
        score=state.get("score"),
        next_action=state.get("next_action", ""),
        weak_topics=state.get("weak_topics", []),
        reflection=reflection,
        knowledge_assessment=state.get("knowledge_assessment", ""),
        learning_plan=state.get("learning_plan", []),
        mastery_plan=mastery_plan,
        study_sources=study_sources,
        step_brief=state.get("step_brief", ""),
        session_summary=state.get("session_summary", ""),
    )


@router.post("/sessions", response_model=SessionResponse)
def create_session(request: CreateSessionRequest) -> SessionResponse:
    manager = get_session_manager()
    state = manager.create_session(
        learner_id=request.learner_id,
        learner_name=request.learner_name,
        subject=request.subject,
        difficulty=request.difficulty,
    )
    return _state_to_response(state)


@router.post("/sessions/{session_id}/ready", response_model=SessionResponse)
def ready_for_quiz(session_id: str) -> SessionResponse:
    manager = get_session_manager()
    try:
        state = manager.mark_ready_for_quiz(session_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Session not found: {session_id}")
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate quiz: {exc}",
        ) from exc
    return _state_to_response(state)


@router.post("/sessions/{session_id}/answer", response_model=SessionResponse)
def submit_answer(session_id: str, request: SubmitAnswerRequest) -> SessionResponse:
    manager = get_session_manager()
    try:
        state = manager.submit_answers(session_id, request.answers)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Session not found: {session_id}")
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process quiz answers: {exc}",
        ) from exc
    return _state_to_response(state)


@router.get("/sessions/{session_id}", response_model=SessionResponse)
def get_session(session_id: str) -> SessionResponse:
    manager = get_session_manager()
    try:
        state = manager.get_session(session_id)
    except KeyError:
        raise HTTPException(status_code=404, detail=f"Session not found: {session_id}")
    return _state_to_response(state)


@router.get("/learners/{learner_id}/profile", response_model=LearnerProfileResponse)
def get_learner_profile(learner_id: str) -> LearnerProfileResponse:
    profile = retrieve_learner_profile(learner_id)
    summaries = get_vector_store().get_recent_summaries(learner_id, limit=5)
    return LearnerProfileResponse(
        learner_id=profile["learner_id"],
        exists=profile["exists"],
        name=profile.get("name"),
        subject_goal=profile.get("subject_goal"),
        teaching_style=profile.get("teaching_style", "balanced"),
        weak_topics=profile.get("weak_topics", []),
        score_history=profile.get("score_history", []),
        recent_summaries=summaries,
    )
