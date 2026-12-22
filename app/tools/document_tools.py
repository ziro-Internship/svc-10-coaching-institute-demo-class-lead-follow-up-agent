
"""Project documentation retrieval tool."""

from pathlib import Path

from langchain_core.tools import tool


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DOCUMENTS = [
    "README.md",
    "DATA_SCHEMA.md",
    "DATA_CARD.md",
    "DESIGN.md"
]


@tool
def search_project_documents(query: str) -> str:
    """Search project documentation for relevant information.

    Returns matching document names and relevant text snippets.
    """

    query = query.strip().lower()

    if not query:
        return "Please provide a search query."

    matches = []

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

        matching_lines = []

        for index, line in enumerate(lines):
            if query in line.lower():
                matching_lines.append({
                    "line": index + 1,
                    "content": line.strip()
                })

            if len(matching_lines) >= 5:
                break

        if matching_lines:
            matches.append({
                "document": filename,
                "matches": matching_lines
            })

    if not matches:
        return "No relevant documentation found."

    return str(matches)
