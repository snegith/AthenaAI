from typing import Any

from app.agent.utils import as_str
from app.tools.search import search_explanation


def curate_sources(topic: str, subject: str, difficulty: str, max_results: int = 5) -> list[dict[str, Any]]:
    """Return user-facing study resources for a topic."""
    query = f"{topic} {subject} {difficulty} tutorial study guide"
    raw_results = search_explanation(query, max_results=max_results)
    sources: list[dict[str, Any]] = []
    seen_urls: set[str] = set()

    for item in raw_results:
        url = as_str(item.get("url"))
        title = as_str(item.get("title"), "Study resource")
        key = url or title.lower()
        if key in seen_urls:
            continue
        seen_urls.add(key)
        sources.append(
            {
                "title": title,
                "url": url,
                "snippet": as_str(item.get("content"), "Use this resource to study the current topic in more depth."),
                "source_type": "web" if url else "suggested_search",
            }
        )

    if not sources:
        sources.append(
            {
                "title": f"Search suggestion for {topic}",
                "url": "",
                "snippet": query,
                "source_type": "suggested_search",
            }
        )
    return sources
