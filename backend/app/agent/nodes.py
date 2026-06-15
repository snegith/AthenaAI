from typing import Any

from app.agent.llm import invoke_json_prompt
from app.agent.state import StudyState
from app.agent.utils import as_str, normalize_reflection
from app.memory.vector_store import get_vector_store
from app.tools.profile import retrieve_learner_profile, update_teaching_style, upsert_learner
from app.tools.progress import save_progress
from app.tools.resources import curate_sources


def _normalize_mastery_plan(raw_plan: Any, subject: str, difficulty: str) -> list[dict[str, Any]]:
    fallback = [
        {
            "title": f"{subject} foundations",
            "objective": f"Build the core vocabulary and mental model for {subject}.",
            "milestones": [
                "Identify the most important concepts.",
                "Explain each concept in your own words.",
                "Connect the concepts with a simple example.",
            ],
            "estimated_time": "30-45 minutes",
        },
        {
            "title": "Guided practice",
            "objective": "Apply the topic through small exercises before taking the quiz.",
            "milestones": [
                "Work through two examples.",
                "Note confusing ideas for revision.",
                "Try one problem without looking at the answer.",
            ],
            "estimated_time": "45-60 minutes",
        },
        {
            "title": "Mastery check",
            "objective": "Verify understanding with a focused quiz and review weak spots.",
            "milestones": [
                "Take the quiz.",
                "Review incorrect answers.",
                "Repeat the topic if mastery is below 60%.",
            ],
            "estimated_time": "15-20 minutes",
        },
    ]
    items = raw_plan if isinstance(raw_plan, list) else fallback
    normalized: list[dict[str, Any]] = []
    for idx, item in enumerate(items):
        if isinstance(item, str):
            normalized.append(
                {
                    "title": item,
                    "objective": f"Study {item} at {difficulty} difficulty.",
                    "milestones": ["Read the sources.", "Write a short summary.", "Prepare for the quiz."],
                    "estimated_time": "30 minutes",
                }
            )
            continue
        if not isinstance(item, dict):
            continue
        milestones = item.get("milestones", [])
        if not isinstance(milestones, list):
            milestones = [as_str(milestones)]
        normalized.append(
            {
                "title": as_str(item.get("title"), f"Step {idx + 1}"),
                "objective": as_str(item.get("objective"), f"Master this part of {subject}."),
                "milestones": [as_str(m) for m in milestones if as_str(m)],
                "estimated_time": as_str(item.get("estimated_time"), "30 minutes"),
            }
        )
    return normalized or fallback


def assess_knowledge(state: StudyState) -> dict[str, Any]:
    profile = retrieve_learner_profile(state["learner_id"])
    weak = profile.get("weak_topics", [])
    past_summaries = get_vector_store().get_recent_summaries(state["learner_id"], limit=3)
    summary_text = "\n".join(s["summary"] for s in past_summaries) if past_summaries else "No prior sessions."

    fallback = {
        "assessment": f"Learner is starting {state['subject']} at {state.get('difficulty', 'beginner')} difficulty.",
        "starting_topic": state["subject"].split()[0] if state["subject"] else "Fundamentals",
        "teaching_style": profile.get("teaching_style", "balanced"),
    }
    result = invoke_json_prompt(
        "You are an educational assessor. Return JSON with keys: assessment, starting_topic, teaching_style.",
        f"Subject: {state['subject']}\nDifficulty: {state.get('difficulty')}\nWeak topics: {weak}\nPast sessions:\n{summary_text}",
        fallback,
    )

    upsert_learner(
        state["learner_id"],
        state.get("learner_name", "Learner"),
        subject_goal=f"{state.get('subject', '')} ({state.get('difficulty', 'beginner')})",
        teaching_style=as_str(result.get("teaching_style"), "balanced"),
    )

    return {
        "knowledge_assessment": as_str(result.get("assessment"), fallback["assessment"]),
        "current_topic": as_str(result.get("starting_topic"), fallback["starting_topic"]),
        "teaching_style": as_str(result.get("teaching_style"), "balanced"),
        "weak_topics": weak,
        "difficulty": state.get("difficulty", "medium"),
        "topic_index": 0,
        "status": "assessed",
    }


def create_mastery_plan(state: StudyState) -> dict[str, Any]:
    subject = state.get("subject", "the topic")
    difficulty = state.get("difficulty", "beginner")
    focus_topic = as_str(state.get("current_topic"), subject)
    fallback = {
        "plan": _normalize_mastery_plan(None, subject, difficulty)
    }
    result = invoke_json_prompt(
        (
            "Create a mastery roadmap. Return JSON with key 'plan' as a list of steps. "
            "Each step must have title, objective, milestones, and estimated_time. "
            "Do not write a full lecture."
        ),
        (
            f"Subject: {subject}\nDifficulty: {difficulty}\n"
            f"Focus topic: {focus_topic}\n"
            f"Assessment: {state.get('knowledge_assessment', '')}\n"
            f"Weak topics: {state.get('weak_topics', [])}"
        ),
        fallback,
    )
    mastery_plan = _normalize_mastery_plan(result.get("plan"), subject, difficulty)
    titles = [step["title"] for step in mastery_plan]
    return {
        "mastery_plan": mastery_plan,
        "learning_plan": titles,
        "current_topic": focus_topic,
        "topic_index": state.get("topic_index", 0),
        "step_brief": mastery_plan[0]["objective"] if mastery_plan else "",
        "status": "planned",
    }


def curate_study_sources(state: StudyState) -> dict[str, Any]:
    topic = state.get("current_topic", state.get("subject", "topic"))
    sources = curate_sources(
        topic=topic,
        subject=state.get("subject", ""),
        difficulty=state.get("difficulty", "beginner"),
        max_results=5,
    )
    source_lines = [
        f"- {source.get('title', '')}: {source.get('url') or source.get('snippet', '')}"
        for source in sources
    ]
    return {
        "study_sources": sources,
        "search_context": "\n".join(source_lines),
        "teaching_content": "",
        "quiz_questions": [],
        "learner_answers": [],
        "status": "waiting_for_study",
    }


def create_learning_plan(state: StudyState) -> dict[str, Any]:
    """Backward-compatible alias for older tests/imports."""
    return create_mastery_plan(state)


def teach_concept(state: StudyState) -> dict[str, Any]:
    """Backward-compatible alias; the app now curates sources instead of lecturing."""
    return curate_study_sources(state)


def generate_quiz(state: StudyState) -> dict[str, Any]:
    topic = state.get("current_topic", "topic")
    objective = state.get("step_brief", f"Understand {topic}.")
    fallback = {
        "questions": [
            {
                "question": f"Which statement best matches the objective for {topic}?",
                "options": [objective, f"Skip studying {topic}", "Memorize unrelated facts", "Ignore examples"],
                "correct_index": 0,
            },
            {
                "question": f"What is a good study action before mastering {topic}?",
                "options": ["Read sources and summarize key ideas", "Avoid practice", "Only guess quiz answers", "Change topics immediately"],
                "correct_index": 0,
            },
            {
                "question": f"How should you check understanding of {topic}?",
                "options": ["Write a short explanation and solve examples", "Only reread headings", "Skip reflection", "Ignore weak areas"],
                "correct_index": 0,
            },
        ]
    }
    result = invoke_json_prompt(
        (
            "Generate a fair quiz for a learner who studied a mastery plan and sources. "
            "Return JSON with key 'questions': list of {question, options[4], correct_index}. "
            "Questions must test the current plan objective, not obscure trivia."
        ),
        (
            f"Subject: {state.get('subject')}\nTopic: {topic}\nDifficulty: {state.get('difficulty')}\n"
            f"Objective: {objective}\nMastery plan: {state.get('mastery_plan', [])}\n"
            f"Study sources: {state.get('study_sources', [])}"
        ),
        fallback,
    )
    raw_questions = result.get("questions", fallback["questions"])
    questions = []
    for item in raw_questions if isinstance(raw_questions, list) else fallback["questions"]:
        if not isinstance(item, dict):
            continue
        options = item.get("options", [])
        if not isinstance(options, list) or len(options) < 2:
            continue
        options = [as_str(option, "Option") for option in options[:4]]
        while len(options) < 4:
            options.append(f"Option {len(options) + 1}")
        try:
            correct_index = int(item.get("correct_index", 0))
        except (TypeError, ValueError):
            correct_index = 0
        questions.append(
            {
                "question": as_str(item.get("question"), f"What should you understand about {topic}?"),
                "options": options,
                "correct_index": max(0, min(correct_index, len(options) - 1)),
            }
        )
    return {
        "quiz_questions": questions or fallback["questions"],
        "learner_answers": [],
        "status": "waiting_for_answers",
    }


def evaluate_answers(state: StudyState) -> dict[str, Any]:
    questions = state.get("quiz_questions", [])
    answers = state.get("learner_answers", [])
    if not questions:
        return {"score": 0.0, "status": "evaluated"}

    correct = 0
    for i, q in enumerate(questions):
        if i < len(answers) and answers[i] == q.get("correct_index", -1):
            correct += 1
    score = (correct / len(questions)) * 100 if questions else 0.0
    return {"score": score, "status": "evaluated"}


def reflect_on_teaching(state: StudyState) -> dict[str, Any]:
    fallback: dict[str, Any] = {
        "what_worked": "Structured explanation with examples.",
        "what_to_improve": "More practice if score is low.",
        "teaching_style_adjustment": state.get("teaching_style", "balanced"),
        "learner_engagement": "moderate",
    }
    if state.get("score", 0) < 60:
        fallback["teaching_style_adjustment"] = "step-by-step"
        fallback["what_to_improve"] = "Simplify explanations and add more scaffolding."
    elif state.get("score", 0) > 80:
        fallback["teaching_style_adjustment"] = "socratic"
        fallback["what_worked"] = "Learner demonstrated strong mastery; increase challenge."

    result = invoke_json_prompt(
        "Reflect on teaching. Return JSON: what_worked, what_to_improve, teaching_style_adjustment, learner_engagement.",
        f"Topic: {state.get('current_topic')}\nScore: {state.get('score')}\nStyle: {state.get('teaching_style')}\n"
        f"Plan objective:\n{state.get('step_brief', '')}\nSources:\n{state.get('study_sources', [])}",
        fallback,
    )
    return {"reflection": normalize_reflection(result), "status": "reflected"}


def update_learner_profile(state: StudyState) -> dict[str, Any]:
    reflection = state.get("reflection", {})
    new_style = as_str(
        reflection.get("teaching_style_adjustment"),
        as_str(state.get("teaching_style"), "balanced"),
    )
    update_teaching_style(state["learner_id"], new_style)

    save_progress(
        learner_id=state["learner_id"],
        topic=state.get("current_topic", "unknown"),
        score=state.get("score", 0.0),
        difficulty=state.get("difficulty", "medium"),
        session_id=state.get("session_id"),
        answers=[
            {"question": q["question"], "selected": state.get("learner_answers", [])[i] if i < len(state.get("learner_answers", [])) else -1}
            for i, q in enumerate(state.get("quiz_questions", []))
        ],
        reflection=reflection,
    )

    summary = (
        f"Session {state.get('session_id')}: studied {state.get('current_topic')} "
        f"at {state.get('difficulty')} difficulty, score {state.get('score', 0):.0f}. "
        f"Reflection: {reflection.get('what_to_improve', '')}"
    )
    get_vector_store().store_session_summary(
        session_id=state["session_id"],
        learner_id=state["learner_id"],
        summary=summary,
        metadata={
            "topic": as_str(state.get("current_topic")),
            "score": float(state.get("score", 0) or 0),
            "difficulty": as_str(state.get("difficulty"), "medium"),
        },
    )

    profile = retrieve_learner_profile(state["learner_id"])
    return {
        "teaching_style": new_style,
        "weak_topics": profile.get("weak_topics", []),
        "session_summary": summary,
        "status": "profile_updated",
    }


def decide_next_step(state: StudyState) -> dict[str, Any]:
    score = state.get("score", 0.0)
    if score < 60:
        action = "revise_topic"
    elif score <= 80:
        action = "next_topic"
    else:
        action = "harder_difficulty"
    return {"next_action": action, "status": "decided"}


def revise_topic(state: StudyState) -> dict[str, Any]:
    return {
        "difficulty": "easy",
        "status": "revising",
    }


def next_topic(state: StudyState) -> dict[str, Any]:
    plan = state.get("learning_plan", [])
    idx = state.get("topic_index", 0) + 1
    if idx < len(plan):
        topic = plan[idx]
    else:
        topic = f"Advanced {state.get('current_topic', 'topic')}"
    return {
        "current_topic": topic,
        "topic_index": idx,
        "difficulty": state.get("difficulty", "medium"),
        "status": "next_topic",
    }


def harder_difficulty(state: StudyState) -> dict[str, Any]:
    difficulty_map = {"easy": "medium", "medium": "hard", "hard": "expert"}
    current = state.get("difficulty", "medium")
    return {
        "difficulty": difficulty_map.get(current, "hard"),
        "status": "harder",
    }
