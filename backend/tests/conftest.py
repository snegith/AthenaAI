import os
import tempfile
from pathlib import Path

import pytest


@pytest.fixture()
def temp_db(monkeypatch):
    tmp = tempfile.mkdtemp()
    db_path = str(Path(tmp) / "test.db")
    chroma_path = str(Path(tmp) / "chroma")
    monkeypatch.setenv("SQLITE_PATH", db_path)
    monkeypatch.setenv("CHROMA_PATH", chroma_path)
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("TAVILY_API_KEY", raising=False)

    from app.config import get_settings

    get_settings.cache_clear()

    yield db_path, chroma_path

    from app.memory.vector_store import reset_vector_store

    reset_vector_store()
    get_settings.cache_clear()

    import shutil

    try:
        shutil.rmtree(tmp, ignore_errors=True)
    except OSError:
        pass


@pytest.fixture()
def initialized_db(temp_db):
    from app.db.init_db import init_database

    init_database()
    return temp_db
