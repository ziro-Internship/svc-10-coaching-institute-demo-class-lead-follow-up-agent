"""Two example tools. Replace them with your agent's real tools.

- lookup_record: a safe, read-only tool (searches the synthetic data in data/sample.json).
- send_message: a risky tool (it would contact a person), so the graph asks a human first.
"""
import json
from pathlib import Path

from langchain_core.tools import tool

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "sample.json"



def _records() -> list[dict]:
    """Load sample records safely."""

    try:
        records = json.loads(
            DATA_FILE.read_text(encoding="utf-8")
        )
    except (FileNotFoundError, OSError, json.JSONDecodeError):
        return []

    if not isinstance(records, list):
        return []

    return [
        record for record in records
        if isinstance(record, dict)
    ]



@tool
def lookup_record(query: str) -> str:
    """Find records whose name or city contains the query."""

    if not isinstance(query, str):
        return "[]"

    q = query.strip().lower()

    if not q or len(q) > 200:
        return "[]"

    hits = []

    for record in _records():

        name = str(record.get("name", "")).lower()
        city = str(record.get("city", "")).lower()

        if q in name or q in city:
            hits.append(record)

        if len(hits) >= 5:
            break

    return json.dumps(hits, ensure_ascii=False)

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