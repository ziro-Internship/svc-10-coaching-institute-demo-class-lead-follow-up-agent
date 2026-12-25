
"""Project documentation retrieval tool."""

import re
from pathlib import Path

from langchain_core.tools import tool


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DOCUMENTS = [
    "README.md",
    "DATA_SCHEMA.md",
    "DATA_CARD.md",
    "DESIGN.md",
]


STOP_WORDS = {
    "the", "is", "are", "a", "an", "and", "or",
    "what", "how", "where", "when", "which",
    "can", "could", "would", "should", "tell",
    "me", "about", "please", "explain", "for",
    "from", "with", "does", "do", "this", "that",
}


def tokenize(text: str) -> set[str]:
    """Convert text into normalized searchable words."""

    words = re.findall(r"[a-zA-Z0-9]+", text.lower())

    normalized = set()

    for word in words:
        if word.endswith("ies") and len(word) > 4:
            word = word[:-3] + "y"
        elif word.endswith("s") and not word.endswith("ss") and len(word) > 3:
            word = word[:-1]

        if word not in STOP_WORDS:
            normalized.add(word)

    return normalized


def retrieve_documents(query: str, limit: int = 5) -> list[dict]:
    """Retrieve relevant document snippets using keyword scoring."""

    query_terms = tokenize(query)

    if not query_terms:
        return []

    results = []

    for filename in DOCUMENTS:

        path = PROJECT_ROOT / filename

        if not path.exists():
            continue

        try:
            lines = path.read_text(
                encoding="utf-8"
            ).splitlines()
        except OSError:
            continue

        for index, line in enumerate(lines):

            line_terms = tokenize(line)

            overlap = query_terms.intersection(line_terms)

            if not overlap:
                continue

            score = len(overlap)

            if query.lower() in line.lower():
                score += 2

            results.append({
                "document": filename,
                "line": index + 1,
                "score": score,
                "content": line.strip()
            })

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:limit]


@tool
def search_project_documents(query: str) -> str:
    """Search project documentation for relevant information."""

    if not query or not query.strip():
        return "Please provide a search query."

    results = retrieve_documents(query)

    if not results:
        return "No relevant documentation found."

    output = []

    for result in results:
        output.append(
            f"Document: {result['document']}\n"
            f"Line: {result['line']}\n"
            f"Information: {result['content']}"
        )

    return "\n\n".join(output)
