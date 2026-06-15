import uuid

from app.agent.graph import get_continue_graph, get_ready_graph, get_start_graph
from app.agent.state import StudyState


class SessionManager:
    """Manages in-memory study session state and graph execution."""

    def __init__(self) -> None:
        self._sessions: dict[str, StudyState] = {}

    def create_session(
        self,
        learner_id: str,
        learner_name: str,
        subject: str,
        difficulty: str,
    ) -> StudyState:
        session_id = str(uuid.uuid4())
        initial: StudyState = {
            "session_id": session_id,
            "learner_id": learner_id,
            "learner_name": learner_name,
            "subject": subject,
            "messages": [],
            "quiz_questions": [],
            "learner_answers": [],
            "score": None,
            "weak_topics": [],
            "teaching_style": "balanced",
            "reflection": {},
            "next_action": "",
            "teaching_content": "",
            "learning_plan": [],
            "mastery_plan": [],
            "study_sources": [],
            "step_brief": "",
            "knowledge_assessment": "",
            "status": "starting",
            "difficulty": difficulty,
            "topic_index": 0,
        }
        result = get_start_graph().invoke(initial)
        self._sessions[session_id] = dict(result)
        return self._sessions[session_id]

    def mark_ready_for_quiz(self, session_id: str) -> StudyState:
        state = dict(self._get_session(session_id))
        result = get_ready_graph().invoke(state)
        self._sessions[session_id] = dict(result)
        return self._sessions[session_id]

    def submit_answers(self, session_id: str, answers: list[int]) -> StudyState:
        state = dict(self._get_session(session_id))
        state["learner_answers"] = answers
        result = get_continue_graph().invoke(state)
        self._sessions[session_id] = dict(result)
        return self._sessions[session_id]

    def get_session(self, session_id: str) -> StudyState:
        return dict(self._get_session(session_id))

    def _get_session(self, session_id: str) -> StudyState:
        if session_id not in self._sessions:
            raise KeyError(f"Session not found: {session_id}")
        return self._sessions[session_id]


_session_manager: SessionManager | None = None


def get_session_manager() -> SessionManager:
    global _session_manager
    if _session_manager is None:
        _session_manager = SessionManager()
    return _session_manager
