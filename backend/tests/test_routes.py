from fastapi.testclient import TestClient

from app.main import create_app


def test_create_and_get_session(initialized_db, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    from app.agent import graph as graph_module
    from app.agent import service as service_module
    from app.config import get_settings

    graph_module._start_graph = None
    graph_module._ready_graph = None
    graph_module._continue_graph = None
    service_module._session_manager = None
    get_settings.cache_clear()

    app = create_app()
    client = TestClient(app)

    res = client.post(
        "/sessions",
        json={
            "learner_id": "api-learner",
            "learner_name": "Bob",
            "subject": "Biology",
            "difficulty": "beginner",
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["session_id"]
    assert data["status"] == "waiting_for_study"
    assert len(data["quiz_questions"]) == 0
    assert len(data["mastery_plan"]) >= 1
    assert len(data["study_sources"]) >= 1

    session_id = data["session_id"]
    get_res = client.get(f"/sessions/{session_id}")
    assert get_res.status_code == 200
    assert get_res.json()["session_id"] == session_id

    get_settings.cache_clear()


def test_submit_answers(initialized_db, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    from app.agent import graph as graph_module
    from app.agent import service as service_module
    from app.config import get_settings

    graph_module._start_graph = None
    graph_module._ready_graph = None
    graph_module._continue_graph = None
    service_module._session_manager = None
    get_settings.cache_clear()

    app = create_app()
    client = TestClient(app)

    create = client.post(
        "/sessions",
        json={
            "learner_id": "api-learner-2",
            "learner_name": "Carol",
            "subject": "History",
            "difficulty": "medium",
        },
    )
    session = create.json()
    ready = client.post(f"/sessions/{session['session_id']}/ready")
    assert ready.status_code == 200
    session = ready.json()
    assert session["status"] == "waiting_for_answers"
    answers = [0] * len(session["quiz_questions"])

    res = client.post(f"/sessions/{session['session_id']}/answer", json={"answers": answers})
    assert res.status_code == 200
    data = res.json()
    assert data["score"] is not None
    assert data["next_action"] in ("revise_topic", "next_topic", "harder_difficulty")
    assert data["status"] == "waiting_for_study"
    assert len(data["study_sources"]) >= 1

    get_settings.cache_clear()


def test_ready_session_not_found(initialized_db):
    from app.config import get_settings

    get_settings.cache_clear()
    app = create_app()
    client = TestClient(app)
    res = client.post("/sessions/nonexistent-id/ready")
    assert res.status_code == 404

    get_settings.cache_clear()


def test_learner_profile_endpoint(initialized_db, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    from app.config import get_settings
    from app.tools.profile import upsert_learner
    from app.tools.progress import save_progress

    get_settings.cache_clear()
    upsert_learner("profile-test", "Dana")
    save_progress("profile-test", "chemistry", 40.0)

    app = create_app()
    client = TestClient(app)
    res = client.get("/learners/profile-test/profile")
    assert res.status_code == 200
    data = res.json()
    assert data["exists"] is True
    assert len(data["weak_topics"]) >= 1

    get_settings.cache_clear()


def test_session_not_found(initialized_db):
    from app.config import get_settings

    get_settings.cache_clear()
    app = create_app()
    client = TestClient(app)
    res = client.get("/sessions/nonexistent-id")
    assert res.status_code == 404

    get_settings.cache_clear()
