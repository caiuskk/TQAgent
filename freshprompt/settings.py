"""Configuration helpers for FreshPrompt."""
from __future__ import annotations

import datetime as _dt
import os
from dataclasses import dataclass
from typing import Optional

import pytz
from openai import OpenAI

from env_loader import load_env


@dataclass
class FreshPromptSettings:
    """Container for runtime dependencies used by FreshPrompt."""

    openai_client: OpenAI
    serpapi_api_key: str
    current_date: str
    timezone: str = "America/Los_Angeles"


def _format_current_date(timezone: str) -> str:
    tz = pytz.timezone(timezone)
    return _dt.datetime.now(tz).strftime("%B %d, %Y")


def load_settings(env_path: Optional[str] = None, timezone: str = "America/Los_Angeles") -> FreshPromptSettings:
    """Load credentials and helpers required for running FreshPrompt locally."""

    load_env(env_path)

    try:
        openai_api_key = os.environ["OPENAI_API_KEY"]
    except KeyError as exc:  # pragma: no cover - defensive
        raise KeyError("OPENAI_API_KEY is missing. Add it to your .env file.") from exc

    try:
        serpapi_api_key = os.environ["SERPAPI_API_KEY"]
    except KeyError as exc:  # pragma: no cover - defensive
        raise KeyError("SERPAPI_API_KEY is missing. Add it to your .env file.") from exc

    if not openai_api_key:
        raise ValueError("OPENAI_API_KEY is empty. Fill it in your .env file.")
    if not serpapi_api_key:
        raise ValueError("SERPAPI_API_KEY is empty. Fill it in your .env file.")

    openai_client = OpenAI(api_key=openai_api_key)
    current_date = _format_current_date(timezone)

    return FreshPromptSettings(
        openai_client=openai_client,
        serpapi_api_key=serpapi_api_key,
        current_date=current_date,
        timezone=timezone,
    )


__all__ = ["FreshPromptSettings", "load_settings"]
