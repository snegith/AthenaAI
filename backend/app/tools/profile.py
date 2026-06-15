import json
from typing import Any

from app.db.sqlite import execute, fetch_one
from app.tools.progress import get_score_history, get_weak_topics


def retrieve_learner_profile(learner_id: str) -> dict[str, Any]:
    """Load learner profile with weak topics and score history."""
    learner = fetch_one(
        "SELECT id, name, subject_goal, teaching_style, created_at, updated_at FROM learners WHERE id = ?",
        (learner_id,),
    )
    if not learner:
        return {
            "learner_id": learner_id,
            "exists": False,
            "name": None,
            "subject_goal": None,
            "teaching_style": "balanced",
            "weak_topics": [],
            "score_history": [],
        }

    return {
        "learner_id": learner_id,
        "exists": True,
        "name": learner["name"],
        "subject_goal": learner["subject_goal"],
        "teaching_style": learner["teaching_style"],
        "weak_topics": get_weak_topics(learner_id),
        "score_history": get_score_history(learner_id),
    }


def upsert_learner(
    learner_id: str,
    name: str,
    subject_goal: str | None = None,
    teaching_style: str = "balanced",
) -> None:
    """Create or update a learner profile."""
    existing = fetch_one("SELECT id FROM learners WHERE id = ?", (learner_id,))
    if existing:
        execute(
            """
            UPDATE learners
            SET name = ?, subject_goal = COALESCE(?, subject_goal),
                teaching_style = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (name, subject_goal, teaching_style, learner_id),
        )
    else:
        execute(
            """
            INSERT INTO learners (id, name, subject_goal, teaching_style)
            VALUES (?, ?, ?, ?)
            """,
            (learner_id, name, subject_goal, teaching_style),
        )


def update_teaching_style(learner_id: str, teaching_style: str) -> None:
    execute(
        "UPDATE learners SET teaching_style = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (teaching_style, learner_id),
    )
