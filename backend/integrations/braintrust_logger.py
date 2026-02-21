"""Braintrust integration — LLM observability and eval logging.

Wraps the Anthropic AsyncAnthropic client so every LLM call is
automatically traced. Also provides manual span helpers for
non-LLM operations (forge orchestration, agent merging, etc.).
"""
from __future__ import annotations

import logging
import time
from typing import Any, Optional

from config import settings

logger = logging.getLogger(__name__)

_bt_logger = None
_initialized = False


def init_braintrust() -> None:
    """Initialize Braintrust logging.  Call once at startup."""
    global _bt_logger, _initialized

    if _initialized:
        return

    if not settings.has_braintrust:
        logger.info("Braintrust not configured (no API key), skipping init")
        _initialized = True
        return

    try:
        import braintrust  # noqa: F811

        _bt_logger = braintrust.init_logger(
            project=settings.braintrust_project,
            api_key=settings.braintrust_api_key,
        )
        logger.info("Braintrust logger initialized for project '%s'", settings.braintrust_project)
    except Exception as e:
        logger.warning("Braintrust init failed (non-fatal): %s", e)

    _initialized = True


def wrap_anthropic_client(client: Any) -> Any:
    """Wrap an AsyncAnthropic client with Braintrust auto-tracing.

    Returns the same client (mutated in-place) so existing code
    doesn't need to change references.  If Braintrust isn't
    configured, this is a no-op.
    """
    if not settings.has_braintrust:
        return client

    try:
        import braintrust
        braintrust.wrap_anthropic(client)
        logger.info("Anthropic client wrapped with Braintrust tracing")
    except Exception as e:
        logger.warning("Failed to wrap Anthropic client (non-fatal): %s", e)

    return client


def log_agent_run(
    agent_name: str,
    input_data: dict,
    output_data: dict,
    duration_ms: int,
    metadata: Optional[dict] = None,
    scores: Optional[dict] = None,
) -> None:
    """Log a single agent run to Braintrust.

    This provides structured logging beyond what auto-tracing captures,
    including agent-specific metadata and custom scores.
    """
    if not _bt_logger:
        return

    try:
        event: dict[str, Any] = {
            "input": input_data,
            "output": output_data,
            "metadata": {
                "agent": agent_name,
                "duration_ms": duration_ms,
                **(metadata or {}),
            },
        }
        if scores:
            event["scores"] = scores

        _bt_logger.log(**event)
    except Exception as e:
        logger.debug("Braintrust log failed (non-fatal): %s", e)


def log_forge_run(
    project_id: str,
    idea: str,
    agent_results: dict[str, dict],
    merged_score: int,
    duration_ms: int,
) -> None:
    """Log a complete forge orchestration run."""
    if not _bt_logger:
        return

    try:
        _bt_logger.log(
            input={"project_id": project_id, "idea": idea},
            output={
                "agents_completed": list(agent_results.keys()),
                "yc_ready_score": merged_score,
            },
            scores={
                "yc_score": merged_score / 100.0,
                "agents_succeeded": len(agent_results) / 6.0,
            },
            metadata={
                "operation": "forge",
                "project_id": project_id,
                "duration_ms": duration_ms,
                "agent_count": len(agent_results),
            },
        )
    except Exception as e:
        logger.debug("Braintrust forge log failed (non-fatal): %s", e)


def log_pitch_critique(
    idea: str,
    transcript: str,
    critique: dict,
    duration_ms: int,
) -> None:
    """Log a pitch practice evaluation."""
    if not _bt_logger:
        return

    try:
        score = critique.get("score", 0)
        _bt_logger.log(
            input={"idea": idea, "transcript": transcript},
            output=critique,
            scores={
                "pitch_score": score / 100.0,
                "strengths_count": len(critique.get("strengths", [])) / 5.0,
            },
            metadata={
                "operation": "pitch_critique",
                "duration_ms": duration_ms,
            },
        )
    except Exception as e:
        logger.debug("Braintrust pitch critique log failed (non-fatal): %s", e)


def log_voice_chat(
    idea: str,
    message_count: int,
    reply: str,
    duration_ms: int,
) -> None:
    """Log a voice chat turn."""
    if not _bt_logger:
        return

    try:
        _bt_logger.log(
            input={"idea": idea, "message_count": message_count},
            output={"reply": reply},
            metadata={
                "operation": "voice_chat",
                "duration_ms": duration_ms,
                "reply_length": len(reply),
            },
        )
    except Exception as e:
        logger.debug("Braintrust voice chat log failed (non-fatal): %s", e)
