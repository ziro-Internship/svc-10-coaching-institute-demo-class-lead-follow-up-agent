
"""Optional Langfuse tracing integration."""

import logging
import os

logger = logging.getLogger(__name__)


def get_langfuse_handler():
    """Create a handler only when Langfuse credentials exist."""

    public_key = os.getenv("LANGFUSE_PUBLIC_KEY")
    secret_key = os.getenv("LANGFUSE_SECRET_KEY")

    if not public_key or not secret_key:
        logger.info("Langfuse tracing is disabled.")
        return None

    try:
        from langfuse.langchain import CallbackHandler

        return CallbackHandler()

    except ImportError:
        logger.warning(
            "Langfuse is configured but the SDK is not installed."
        )
        return None


def flush_langfuse():
    """Flush pending traces in short-lived scripts."""

    if not (
        os.getenv("LANGFUSE_PUBLIC_KEY")
        and os.getenv("LANGFUSE_SECRET_KEY")
    ):
        return

    try:
        from langfuse import get_client

        get_client().flush()

    except Exception:
        logger.exception("Unable to flush Langfuse traces.")
