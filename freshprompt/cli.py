"""Command-line entry point for running FreshPrompt locally."""
from __future__ import annotations

import argparse

from . import call_freshprompt, load_settings

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run FreshPrompt locally.")
    parser.add_argument(
        "question",
        nargs="?",
        help="Question to ask; if omitted you will be prompted interactively.",
    )
    parser.add_argument(
        "--model",
        default="gpt-4-0125-preview",
        help="OpenAI model id (default: gpt-4-0125-preview)",
    )
    parser.add_argument(
        "--env-path",
        default=None,
        help="Optional path to a .env file with API keys.",
    )
    parser.add_argument(
        "--check-premise",
        action="store_true",
        help="Ask FreshPrompt to verify the question premise before answering.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Use the verbose demo rationales (matches notebook behaviour).",
    )
    return parser.parse_args()

def main() -> None:
    args = parse_args()
    question = args.question or input("Question: ")
    settings = load_settings(env_path=args.env_path)
    answer = call_freshprompt(
        settings,
        args.model,
        question,
        check_premise=args.check_premise,
        verbose=args.verbose,
    )
    print("\n" + answer)

if __name__ == "__main__":
    main()
