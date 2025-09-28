"""Formatting helpers extracted from the FreshPrompt notebook."""
from __future__ import annotations

import datetime as _dt
import re
from typing import Any, Dict, Iterable

import pandas as pd
from dateutil import parser


def is_date(string: str, fuzzy: bool = False) -> bool:
    try:
        parser.parse(string, fuzzy=fuzzy)
        return True
    except ValueError:
        return False


def format_date(current_date: str, value: str | None) -> str | None:
    """Normalize date strings using the notebook's heuristics."""

    base_date = parser.parse(current_date, fuzzy=True).strftime("%b %d, %Y")
    if value is None:
        return None

    for unit in ["second", "minute", "hour"]:
        if f"{unit} ago" in value or f"{unit}s ago" in value:
            return base_date

    unit = "day"
    if f"{unit} ago" in value or f"{unit}s ago" in value:
        match = re.search(r"(\d+) days? ago", value)
        if match:
            n_days = int(match.group(1))
            return (
                _dt.datetime.strptime(base_date, "%b %d, %Y")
                - _dt.timedelta(days=n_days)
            ).strftime("%b %d, %Y")

    try:
        return parser.parse(value, fuzzy=True).strftime("%b %d, %Y")
    except ValueError:
        for token in value.split():
            if is_date(token):
                return parser.parse(token, fuzzy=True).strftime("%b %d, %Y")
    return None


def extract_source_webpage(link: str) -> str:
    return (
        link.strip()
        .replace("https://www.", "")
        .replace("http://www.", "")
        .replace("https://", "")
        .replace("http://", "")
        .split("/")[0]
    )


def simplify_displayed_link(displayed_link: str | None) -> str | None:
    if displayed_link is None:
        return None
    return extract_source_webpage(displayed_link.split(" › ")[0])


def format_search_results(
    search_data: Dict[str, Any],
    *,
    current_date: str,
    title_field: str | None = None,
    highlight_field: str | None = None,
) -> Dict[str, Any]:
    data = dict(search_data) if search_data else {}

    field = "snippet_highlighted_words"
    if field in data and isinstance(data[field], list):
        data[field] = " | ".join(data[field])

    field = "displayed_link"
    if field in data:
        data[field] = simplify_displayed_link(data[field])

    if data.get("type") == "local_time":
        source = data.get("displayed_link")
        date = format_date(current_date, data.get("date"))
        title = data.get("title")

        snippet = data.get("snippet")
        if snippet is None and "result" in data:
            if "extensions" in data and isinstance(data["extensions"], list):
                snippet = "\n\t".join([data["result"]] + data["extensions"])
            else:
                snippet = data["result"]

        highlight = data.get("snippet_highlighted_words")
        if highlight is None and "result" in data:
            highlight = data["result"]

    elif data.get("type") == "population_result":
        source = data.get("displayed_link")
        if source is None and "sources" in data:
            sources = data.get("sources")
            if isinstance(sources, list) and sources and "link" in sources[0]:
                source = extract_source_webpage(sources[0]["link"])

        date = format_date(current_date, data.get("date"))
        if date is None and "year" in data:
            date = format_date(current_date, data["year"])

        title = data.get("title")

        snippet = data.get("snippet")
        if snippet is None and "population" in data:
            if "place" in data:
                snippet = "\n\t".join(
                    [f"{data['place']} / Population", data["population"]]
                )
            else:
                snippet = data["population"]

        highlight = data.get("snippet_highlighted_words")
        if highlight is None and "population" in data:
            highlight = data["population"]

    else:
        source = data.get("displayed_link")
        date = format_date(current_date, data.get("date"))
        title = data.get("title") if title_field is None else data.get(title_field)
        highlight = (
            data.get("snippet_highlighted_words")
            if highlight_field is None
            else data.get(highlight_field)
        )
        snippet = data.get("snippet", "")

        if "rich_snippet" in data:
            for key in ["top", "bottom"]:
                if (
                    key in data["rich_snippet"]
                    and "extensions" in data["rich_snippet"][key]
                ):
                    snippet = "\n\t".join(
                        [snippet] + data["rich_snippet"][key]["extensions"]
                    )

        if "list" in data and isinstance(data["list"], list):
            snippet = "\n\t".join([snippet] + data["list"])

        if (
            "contents" in data
            and isinstance(data["contents"], dict)
            and "table" in data["contents"]
        ):
            table = data["contents"]["table"]
            if isinstance(table, list):
                snippet += "\n"
                for row in table:
                    snippet += f"\n{','.join(row)}"

        if snippet is not None and snippet.strip() == "":
            snippet = None

    return {
        "source": source,
        "date": date,
        "title": title,
        "snippet": snippet,
        "highlight": highlight,
    }


def format_knowledge_graph(search_data: Dict[str, Any]) -> Dict[str, Any]:
    source = None
    if "source" in search_data and "link" in search_data["source"]:
        source = extract_source_webpage(search_data["source"]["link"])

    date = None

    title = None
    if "title" in search_data:
        title = search_data["title"]
        if "type" in search_data:
            title += f"\n\t{search_data['type']}"

    snippet = ""
    for field, value in search_data.items():
        if (
            field not in {"title", "type", "kgmid"}
            and "_link" not in field
            and "_stick" not in field
            and isinstance(value, str)
            and not value.startswith("http")
        ):
            snippet += f"\n\t{field}: {value}"

    snippet = snippet.strip() or None
    highlight = None

    return {
        "source": source,
        "date": date,
        "title": title,
        "snippet": snippet,
        "highlight": highlight,
    }


def format_questions_and_answers(search_data: Dict[str, Any]) -> Dict[str, Any]:
    source = None
    if "link" in search_data:
        source = extract_source_webpage(search_data["link"])

    title = search_data.get("question")
    snippet = search_data.get("answer")

    return {
        "source": source,
        "date": None,
        "title": title,
        "snippet": snippet,
        "highlight": None,
    }


def freshprompt_format(
    question: str,
    search_data: Dict[str, Any],
    reasoning_and_answer: str,
    *,
    current_date: str,
    num_organic_results: int,
    num_related_questions: int,
    num_questions_and_answers: int,
    num_retrieved_evidences: int,
) -> str:
    df = pd.DataFrame(columns=["source", "date", "title", "snippet", "highlight"])

    organic_results = []
    for idx in range(num_organic_results):
        if (
            "organic_results" in search_data
            and len(search_data["organic_results"]) > idx
        ):
            organic_results.append(
                format_search_results(
                    search_data["organic_results"][idx],
                    current_date=current_date,
                )
            )
        else:
            organic_results.append(
                format_search_results({}, current_date=current_date)
            )
    for row in reversed(organic_results):
        df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)

    related_questions = []
    for idx in range(num_related_questions):
        if (
            "related_questions" in search_data
            and len(search_data["related_questions"]) > idx
        ):
            related_questions.append(
                format_search_results(
                    search_data["related_questions"][idx],
                    current_date=current_date,
                    title_field="question",
                )
            )
        else:
            related_questions.append(
                format_search_results({}, current_date=current_date)
            )
    for row in reversed(related_questions):
        df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)

    questions_and_answers = []
    for idx in range(num_questions_and_answers):
        if (
            "questions_and_answers" in search_data
            and len(search_data["questions_and_answers"]) > idx
        ):
            questions_and_answers.append(
                format_questions_and_answers(
                    search_data["questions_and_answers"][idx]
                )
            )
        else:
            questions_and_answers.append(format_questions_and_answers({}))
    for row in reversed(questions_and_answers):
        df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)

    if "knowledge_graph" in search_data:
        knowledge_graph = format_knowledge_graph(search_data["knowledge_graph"])
    else:
        knowledge_graph = format_knowledge_graph({})
    df = pd.concat([df, pd.DataFrame([knowledge_graph])], ignore_index=True)

    if "answer_box" in search_data:
        answer_box = format_search_results(
            search_data["answer_box"],
            current_date=current_date,
            highlight_field="answer",
        )
    else:
        answer_box = format_search_results({}, current_date=current_date)
    df = pd.concat([df, pd.DataFrame([answer_box])], ignore_index=True)

    df["date"] = df["date"].apply(lambda value: format_date(current_date, value))
    df["datetime"] = pd.to_datetime(df["date"], errors="coerce")
    df = df.sort_values(by="datetime", na_position="first")
    df.replace({pd.NaT: None}, inplace=True)
    df = df.dropna(how="all")

    evidences: list[str] = []
    for _, row in df.tail(num_retrieved_evidences).iterrows():
        evidences.append(
            (
                "\n\nsource: {source}\ndate: {date}\ntitle: {title}"
                "\nsnippet: {snippet}\nhighlight: {highlight}"
            ).format(**row)
        )

    prompt_parts = [f"\n\n\nquery: {question}"] + evidences
    prompt_body = "".join(prompt_parts)
    return (
        prompt_body
        + f"\n\nquestion: {question}{reasoning_and_answer}"
    )


__all__ = [
    "is_date",
    "format_date",
    "extract_source_webpage",
    "simplify_displayed_link",
    "format_search_results",
    "format_knowledge_graph",
    "format_questions_and_answers",
    "freshprompt_format",
]
