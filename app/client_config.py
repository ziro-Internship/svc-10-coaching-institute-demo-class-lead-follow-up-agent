
"""Load and validate client-specific agent configuration."""

import os
from pathlib import Path

import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[1]

DEFAULT_CONFIG = PROJECT_ROOT / "config" / "client.yaml"


def load_client_config(config_path=None):
    """Load client settings from YAML."""

    configured_path = (
        config_path
        or os.getenv("CLIENT_CONFIG_PATH")
    )

    if configured_path:
        path = Path(configured_path)

        if not path.is_absolute():
            path = PROJECT_ROOT / path
    else:
        path = DEFAULT_CONFIG

    if not path.exists():
        raise FileNotFoundError(
            f"Client configuration not found: {path}"
        )

    with path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict):
        raise ValueError("Client configuration must be a YAML mapping.")

    required_fields = [
        "client_name",
        "business_type",
        "city",
        "language",
        "timezone",
        "contact_hours",
        "currency",
    ]

    for field in required_fields:
        value = config.get(field)

        if not isinstance(value, str) or not value.strip():
            raise ValueError(
                f"Missing or invalid client setting: {field}"
            )

    approvals = config.get("needs_approval", [])

    if (
        not isinstance(approvals, list)
        or not all(
            isinstance(item, str) and item.strip()
            for item in approvals
        )
    ):
        raise ValueError(
            "needs_approval must be a list of tool names."
        )

    config["needs_approval"] = approvals

    return config


def render_client_context(system_prompt, config):
    """Add client-specific information to the system prompt."""

    client_context = f"""

## Active Client Configuration

You are currently assisting:

Business name: {config["client_name"]}
Business type: {config["business_type"]}
Business city: {config["city"]}
Preferred language: {config["language"]}
Timezone: {config["timezone"]}
Contact hours: {config["contact_hours"]}
Currency: {config["currency"]}

Follow this client's operating context.

Do not invent business information.
Do not claim that the business is available outside its
configured contact hours.
Use the configured currency when presenting fees.
Escalate business decisions to a human counsellor when needed.

"""

    return system_prompt + client_context
