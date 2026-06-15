from pathlib import Path

from app.db.sqlite import get_connection

SCHEMA_PATH = Path(__file__).resolve().parent / "schema.sql"


def init_database() -> None:
    """Idempotent schema initialization from schema.sql."""
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    with get_connection() as conn:
        conn.executescript(schema_sql)
