"""Two example tools. Replace them with your agent's real tools.

- lookup_record: a safe, read-only tool (searches the synthetic data in data/sample.json).
- send_message: a risky tool (it would contact a person), so the graph asks a human first.
"""
import json
from pathlib import Path

from langchain_core.tools import tool

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "sample.json"


def _records() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


@tool
def lookup_record(query: str) -> str:
    """Find records whose name or city contains the query. Returns at most 5 matches as JSON."""
    q = query.strip().lower()
    if not q:
        return "[]"
    hits = [r for r in _records() if q in r.get("name", "").lower() or q in r.get("city", "").lower()]
    return json.dumps(hits[:5], ensure_ascii=False)


@tool
def send_message(to: str, text: str) -> str:
    """Send a simulated message after human approval."""

    recipient = to.strip()
    message = text.strip()

    if not recipient:
        return json.dumps({
            "success": False,
            "error": "Recipient name is required."
        })

    if not message:
        return json.dumps({
            "success": False,
            "error": "Message content is required."
        })

    if len(recipient) > 100:
        return json.dumps({
            "success": False,
            "error": "Recipient name is too long."
        })

    if len(message) > 2000:
        return json.dumps({
            "success": False,
            "error": "Message exceeds the 2000 character limit."
        })

    # Demo only. No actual message is sent.
    return f"(demo) message to {recipient}: {message}"