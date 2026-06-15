from typing import Any


def as_str(value: Any, default: str = "") -> str:
    """Coerce LLM output to a SQLite-safe string."""
    if value is None:
        return default
    if isinstance(value, str):
        return value.strip() or default
    if isinstance(value, (int, float, bool)):
        return str(value)
    if isinstance(value, list):
        parts = [as_str(item, "") for item in value]
        joined = "; ".join(part for part in parts if part)
        return joined or default
    if isinstance(value, dict):
        for key in ("style", "teaching_style", "value", "name", "label", "current_level"):
            if key in value:
                return as_str(value[key], default)
        return default
    return default


def normalize_reflection(raw: dict[str, Any] | None) -> dict[str, str]:
    data = raw or {}
    return {
        "what_worked": as_str(data.get("what_worked")),
        "what_to_improve": as_str(data.get("what_to_improve")),
        "teaching_style_adjustment": as_str(data.get("teaching_style_adjustment"), "balanced"),
        "learner_engagement": as_str(data.get("learner_engagement")),
    }
