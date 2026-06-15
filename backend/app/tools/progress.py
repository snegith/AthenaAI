import json
from datetime import datetime, timezone
from typing import Any

from app.db.sqlite import execute, fetch_all, fetch_one


def save_progress(
    learner_id: str,
    topic: str,
    score: float,
    difficulty: str = "medium",
    session_id: str | None = None,
    answers: list[dict[str, Any]] | None = None,
    reflection: dict[str, Any] | None = None,
) -> None:
    """Persist quiz attempt and update topic mastery."""
    execute(
        """
        INSERT INTO quiz_attempts (learner_id, session_id, topic, score, answers_json, reflection_json)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            learner_id,
            session_id,
            topic,
            score,
            json.dumps(answers or []),
            json.dumps(reflection or {}),
        ),
    )

    existing = fetch_one(
        "SELECT id, attempts, mastery_score FROM topic_progress WHERE learner_id = ? AND topic = ?",
        (learner_id, topic),
    )
    now = datetime.now(timezone.utc).isoformat()
    if existing:
        attempts = existing["attempts"] + 1
        mastery = (existing["mastery_score"] * existing["attempts"] + score) / attempts
        execute(
            """
            UPDATE topic_progress
            SET mastery_score = ?, attempts = ?, difficulty = ?, last_attempted = ?
            WHERE learner_id = ? AND topic = ?
            """,
            (mastery, attempts, difficulty, now, learner_id, topic),
        )
    else:
        execute(
            """
            INSERT INTO topic_progress (learner_id, topic, difficulty, mastery_score, attempts, last_attempted)
            VALUES (?, ?, ?, ?, 1, ?)
            """,
            (learner_id, topic, difficulty, score, now),
        )


def get_weak_topics(learner_id: str, threshold: float = 70.0) -> list[dict[str, Any]]:
    """Return topics where mastery is below threshold."""
    return fetch_all(
        """
        SELECT topic, mastery_score, attempts, difficulty, last_attempted
        FROM topic_progress
        WHERE learner_id = ? AND mastery_score < ?
        ORDER BY mastery_score ASC
        """,
        (learner_id, threshold),
    )


def get_score_history(learner_id: str, topic: str | None = None) -> list[dict[str, Any]]:
    """Return quiz attempt score history, optionally filtered by topic."""
    if topic:
        return fetch_all(
            """
            SELECT topic, score, session_id, created_at
            FROM quiz_attempts
            WHERE learner_id = ? AND topic = ?
            ORDER BY created_at ASC
            """,
            (learner_id, topic),
        )
    return fetch_all(
        """
        SELECT topic, score, session_id, created_at
        FROM quiz_attempts
        WHERE learner_id = ?
        ORDER BY created_at ASC
        """,
        (learner_id,),
    )
