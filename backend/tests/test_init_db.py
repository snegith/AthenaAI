from app.db.sqlite import fetch_all


def test_init_db_creates_tables(initialized_db):
    tables = fetch_all(
        "SELECT name FROM sqlite_master WHERE type='table' ORDER BY name"
    )
    names = {t["name"] for t in tables}
    assert "learners" in names
    assert "topic_progress" in names
    assert "quiz_attempts" in names


def test_init_db_is_idempotent(initialized_db):
    from app.db.init_db import init_database

    init_database()
    init_database()
    tables = fetch_all("SELECT name FROM sqlite_master WHERE type='table'")
    assert len(tables) >= 3
