from typing import Literal

from langgraph.graph import END, StateGraph

from app.agent.nodes import (
    assess_knowledge,
    create_mastery_plan,
    curate_study_sources,
    decide_next_step,
    evaluate_answers,
    generate_quiz,
    harder_difficulty,
    next_topic,
    reflect_on_teaching,
    revise_topic,
    update_learner_profile,
)
from app.agent.state import StudyState


def route_after_decide(state: StudyState) -> Literal["revise_topic", "next_topic", "harder_difficulty"]:
    action = state.get("next_action", "revise_topic")
    if action == "next_topic":
        return "next_topic"
    if action == "harder_difficulty":
        return "harder_difficulty"
    return "revise_topic"


def build_start_graph():
    """Run from session start through study plan/resource curation."""
    workflow = StateGraph(StudyState)
    workflow.add_node("assess_knowledge", assess_knowledge)
    workflow.add_node("create_mastery_plan", create_mastery_plan)
    workflow.add_node("curate_study_sources", curate_study_sources)

    workflow.set_entry_point("assess_knowledge")
    workflow.add_edge("assess_knowledge", "create_mastery_plan")
    workflow.add_edge("create_mastery_plan", "curate_study_sources")
    workflow.add_edge("curate_study_sources", END)
    return workflow.compile()


def build_ready_graph():
    """Run when the learner finishes studying and requests a quiz."""
    workflow = StateGraph(StudyState)
    workflow.add_node("generate_quiz", generate_quiz)

    workflow.set_entry_point("generate_quiz")
    workflow.add_edge("generate_quiz", END)
    return workflow.compile()


def build_continue_graph():
    """Run after answers submitted: evaluate and prepare the next study step."""
    workflow = StateGraph(StudyState)
    workflow.add_node("evaluate_answers", evaluate_answers)
    workflow.add_node("reflect_on_teaching", reflect_on_teaching)
    workflow.add_node("update_learner_profile", update_learner_profile)
    workflow.add_node("decide_next_step", decide_next_step)
    workflow.add_node("revise_topic", revise_topic)
    workflow.add_node("next_topic", next_topic)
    workflow.add_node("harder_difficulty", harder_difficulty)
    workflow.add_node("create_mastery_plan", create_mastery_plan)
    workflow.add_node("curate_study_sources", curate_study_sources)

    workflow.set_entry_point("evaluate_answers")
    workflow.add_edge("evaluate_answers", "reflect_on_teaching")
    workflow.add_edge("reflect_on_teaching", "update_learner_profile")
    workflow.add_edge("update_learner_profile", "decide_next_step")
    workflow.add_conditional_edges(
        "decide_next_step",
        route_after_decide,
        {
            "revise_topic": "revise_topic",
            "next_topic": "next_topic",
            "harder_difficulty": "harder_difficulty",
        },
    )
    workflow.add_edge("revise_topic", "create_mastery_plan")
    workflow.add_edge("next_topic", "create_mastery_plan")
    workflow.add_edge("harder_difficulty", "create_mastery_plan")
    workflow.add_edge("create_mastery_plan", "curate_study_sources")
    workflow.add_edge("curate_study_sources", END)
    return workflow.compile()


_start_graph = None
_ready_graph = None
_continue_graph = None


def get_start_graph():
    global _start_graph
    if _start_graph is None:
        _start_graph = build_start_graph()
    return _start_graph


def get_ready_graph():
    global _ready_graph
    if _ready_graph is None:
        _ready_graph = build_ready_graph()
    return _ready_graph


def get_continue_graph():
    global _continue_graph
    if _continue_graph is None:
        _continue_graph = build_continue_graph()
    return _continue_graph


def route_after_decide_for_test(state: StudyState) -> str:
    """Exposed for unit tests."""
    return route_after_decide(state)
