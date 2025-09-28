"""High-level FreshPrompt execution helpers."""
from __future__ import annotations

from typing import Optional, Sequence

from .data import DEMO_QUESTIONS, build_demo_reasonings
from .formatting import freshprompt_format
from .llm import call_llm_api
from .search import call_search_engine
from .settings import FreshPromptSettings

_DEF_GPT4_PARAMS = {
    "num_organic_results": 15,
    "num_related_questions": 3,
    "num_questions_and_answers": 3,
    "num_retrieved_evidences": 15,
}

_DEF_GPT3_PARAMS = {
    "num_organic_results": 15,
    "num_related_questions": 2,
    "num_questions_and_answers": 2,
    "num_retrieved_evidences": 5,
}

def fetch_demo_search_data(settings: FreshPromptSettings) -> list[dict]:
    """Fetch the SerpApi search results for the demo questions."""

    return [call_search_engine(settings, question) for question in DEMO_QUESTIONS]

def _select_prompt_params(model: str) -> dict[str, int]:
    if model.startswith("gpt-4"):
        return dict(_DEF_GPT4_PARAMS)
    return dict(_DEF_GPT3_PARAMS)

def call_freshprompt(
    settings: FreshPromptSettings,
    model: str,
    question: str,
    *,
    check_premise: bool = False,
    verbose: bool = False,
    demo_search_data: Optional[Sequence[dict]] = None,
) -> str:
    """Build and send a FreshPrompt request using the extracted utilities."""

    params = _select_prompt_params(model)

    concise_demo_reasonings, verbose_demo_reasonings = build_demo_reasonings(
        settings.current_date
    )
    demo_reasonings_and_answers = (
        verbose_demo_reasonings if verbose else concise_demo_reasonings
    )

    if demo_search_data is None:
        demo_search_data = fetch_demo_search_data(settings)

    demo_prompts: list[str] = []
    for demo_question, search_data, reasoning in zip(
        DEMO_QUESTIONS, demo_search_data, concise_demo_reasonings
    ):
        # The original notebook always uses the concise demos when building
        # prompts. We keep the same behaviour to avoid subtle changes.
        demo_prompts.append(
            freshprompt_format(
                demo_question,
                search_data,
                reasoning,
                current_date=settings.current_date,
                **params,
            )
        )

    freshprompt_demo = "".join(demo_prompts).strip()

    if check_premise:
        suffix = (
            "\nPlease check if the question contains a valid premise before"
            " answering.\nanswer: "
        )
    else:
        suffix = "\nanswer: "

    freshprompt_question = freshprompt_format(
        question,
        call_search_engine(settings, question),
        suffix,
        current_date=settings.current_date,
        **params,
    )

    fresh_prompt = freshprompt_demo + freshprompt_question
    answer = call_llm_api(
        settings,
        fresh_prompt,
        model,
        temperature=0.0,
        max_tokens=256,
        chat_completions=True,
    )
    return answer

__all__ = ["call_freshprompt", "fetch_demo_search_data"]
