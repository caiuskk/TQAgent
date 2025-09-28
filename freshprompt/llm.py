"""LLM client helpers for FreshPrompt."""
from __future__ import annotations

from .settings import FreshPromptSettings


def call_llm_api(
    settings: FreshPromptSettings,
    prompt: str,
    model: str,
    *,
    temperature: float = 0.0,
    max_tokens: int = 256,
    chat_completions: bool = True,
) -> str:
    """Call the configured OpenAI client using the notebook's logic."""

    system_prompt = (
        "You are a helpful assistant. Answer as concisely as possible. "
        f"Knowledge cutoff: {settings.current_date}."
    )

    if chat_completions:
        response = settings.openai_client.chat.completions.create(
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": "What's today's date?",
                },
                {
                    "role": "assistant",
                    "content": (
                        f"Today is {settings.current_date} in Pacific Standard Time."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
        )
        return response.choices[0].message.content

    response = settings.openai_client.completions.create(
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        prompt=prompt,
    )
    return response.choices[0].text


__all__ = ["call_llm_api"]
