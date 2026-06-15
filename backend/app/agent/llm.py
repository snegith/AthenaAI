import json
import logging
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from app.config import get_settings

logger = logging.getLogger(__name__)


def get_llm() -> BaseChatModel:
    settings = get_settings()
    if settings.llm_provider == "openai":
        return ChatOpenAI(
            model=settings.openai_model,
            api_key=settings.openai_api_key or None,
            temperature=0.4,
        )

    from langchain_groq import ChatGroq

    return ChatGroq(
        model=settings.groq_model,
        api_key=settings.groq_api_key or None,
        temperature=0.4,
    )


def invoke_json_prompt(system: str, user: str, fallback: dict[str, Any]) -> dict[str, Any]:
    """Call LLM and parse JSON response with a safe fallback."""
    if not get_settings().llm_configured():
        return fallback

    try:
        llm = get_llm()
        response = llm.invoke(
            [SystemMessage(content=system), HumanMessage(content=user)]
        )
        text = response.content.strip()
        if text.startswith("```"):
            lines = text.split("\n")
            text = "\n".join(lines[1:-1] if lines[-1].startswith("```") else lines[1:])
        return json.loads(text)
    except json.JSONDecodeError:
        logger.warning("LLM returned invalid JSON; using fallback.")
        return fallback
    except Exception as exc:
        logger.warning("LLM request failed (%s); using fallback.", exc)
        return fallback


def invoke_text_prompt(system: str, user: str, fallback: str = "") -> str:
    if not get_settings().llm_configured():
        return fallback

    try:
        llm = get_llm()
        response = llm.invoke(
            [SystemMessage(content=system), HumanMessage(content=user)]
        )
        return response.content.strip()
    except Exception as exc:
        logger.warning("LLM request failed (%s); using fallback.", exc)
        return fallback
