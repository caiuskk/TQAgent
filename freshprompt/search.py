"""Search engine helper for FreshPrompt."""
from __future__ import annotations

from serpapi import GoogleSearch

from .settings import FreshPromptSettings


def call_search_engine(settings: FreshPromptSettings, query: str) -> dict:
    """Call SerpApi with the same parameters as the notebook."""

    params = {
        "q": query,
        "hl": "en",
        "gl": "us",
        "google_domain": "google.com",
        "api_key": settings.serpapi_api_key,
    }
    search = GoogleSearch(params)
    return search.get_dict()


__all__ = ["call_search_engine"]
