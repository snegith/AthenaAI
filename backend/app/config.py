from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_DIR = Path(__file__).resolve().parent.parent
_PROJECT_ROOT = _BACKEND_DIR.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=[
            _PROJECT_ROOT / ".env",
            _BACKEND_DIR / ".env",
        ],
        env_file_encoding="utf-8",
        extra="ignore",
    )

    llm_provider: str = "groq"  # "groq" or "openai"
    groq_api_key: str = ""
    groq_model: str = "llama-3.3-70b-versatile"
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"
    tavily_api_key: str = ""

    sqlite_path: str = str(
        Path(__file__).resolve().parent.parent / "data" / "study_agent.db"
    )
    chroma_path: str = str(
        Path(__file__).resolve().parent.parent / "data" / "chroma"
    )

    cors_origins: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001",
    ]

    def llm_configured(self) -> bool:
        if self.llm_provider == "openai":
            return bool(self.openai_api_key)
        return bool(self.groq_api_key)


@lru_cache
def get_settings() -> Settings:
    return Settings()
