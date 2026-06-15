from unittest.mock import MagicMock, patch

from app.tools.search import search_explanation


def test_search_explanation_fallback_without_key(monkeypatch):
    monkeypatch.setenv("TAVILY_API_KEY", "")
    from app.config import get_settings

    get_settings.cache_clear()

    results = search_explanation("Python loops")
    assert len(results) >= 1
    assert "fallback" in results[0]["title"].lower() or "Local" in results[0]["title"]

    get_settings.cache_clear()


def test_search_explanation_with_mocked_tavily(monkeypatch):
    monkeypatch.setenv("TAVILY_API_KEY", "test-key")
    from app.config import get_settings

    get_settings.cache_clear()

    mock_client = MagicMock()
    mock_client.search.return_value = {
        "answer": "Loops repeat code blocks.",
        "results": [
            {"title": "Python for loops", "content": "A for loop iterates...", "url": "https://example.com"}
        ],
    }

    with patch("tavily.TavilyClient", return_value=mock_client):
        results = search_explanation("Python for loops")

    assert results[0]["content"] == "Loops repeat code blocks."
    assert any("for loop" in r.get("title", "").lower() for r in results)

    get_settings.cache_clear()
