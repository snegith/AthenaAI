from typing import Any

from app.config import get_settings


def search_explanation(query: str, max_results: int = 3) -> list[dict[str, Any]]:
    """Search for educational explanations via Tavily."""
    settings = get_settings()
    if not settings.tavily_api_key:
        return [
            {
                "title": "Local fallback",
                "content": f"No Tavily API key configured. Suggested search: {query}",
                "url": "",
            }
        ]

    from tavily import TavilyClient

    client = TavilyClient(api_key=settings.tavily_api_key)
    response = client.search(
        query=query,
        search_depth="basic",
        max_results=max_results,
        include_answer=True,
    )

    results: list[dict[str, Any]] = []
    if response.get("answer"):
        results.append(
            {
                "title": "Summary",
                "content": response["answer"],
                "url": "",
            }
        )
    for item in response.get("results", []):
        results.append(
            {
                "title": item.get("title", ""),
                "content": item.get("content", ""),
                "url": item.get("url", ""),
            }
        )
    return results
