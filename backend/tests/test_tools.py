from app.db.sqlite import fetch_all
from app.tools.profile import retrieve_learner_profile, upsert_learner
from app.tools.progress import get_weak_topics, save_progress


def test_save_progress_and_weak_topics(initialized_db):
    upsert_learner("l1", "Test Learner", subject_goal="Learn Python")
    save_progress("l1", "loops", 45.0, difficulty="easy", session_id="s1")
    save_progress("l1", "loops", 55.0, difficulty="easy", session_id="s2")
    save_progress("l1", "functions", 85.0, difficulty="medium", session_id="s3")

    weak = get_weak_topics("l1", threshold=70.0)
    topics = {w["topic"] for w in weak}
    assert "loops" in topics
    assert "functions" not in topics

    rows = fetch_all("SELECT * FROM quiz_attempts WHERE learner_id = ?", ("l1",))
    assert len(rows) == 3


def test_retrieve_learner_profile(initialized_db):
    upsert_learner("l2", "Alice", subject_goal="Math")
    save_progress("l2", "algebra", 50.0)

    profile = retrieve_learner_profile("l2")
    assert profile["exists"] is True
    assert profile["name"] == "Alice"
    assert len(profile["weak_topics"]) >= 1
    assert len(profile["score_history"]) == 1


def test_retrieve_missing_learner(initialized_db):
    profile = retrieve_learner_profile("missing")
    assert profile["exists"] is False
    assert profile["weak_topics"] == []
