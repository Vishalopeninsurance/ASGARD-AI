from __future__ import annotations

import logging
import os

import aiohttp

from config import settings

logger = logging.getLogger(__name__)

VELMA2_URL = "https://modulate-prototype-apis.com/api/velma-2-stt-batch-english-vfast"

BLOCKED_KEYWORDS = [
    "kill", "harm", "destroy", "attack", "suicide", "murder",
    "bomb", "terrorist", "weapon", "violence",
]


async def transcribe_audio(file_path: str) -> dict:
    """Transcribe audio using Modulate Velma-2 STT batch API.

    Args:
        file_path: Path to an .opus audio file.

    Returns:
        {"text": str, "duration_ms": int} on success,
        {"text": "", "error": str} on failure.
    """
    if not settings.has_modulate:
        return {"text": "", "error": "Modulate API key not configured"}

    try:
        async with aiohttp.ClientSession() as session:
            with open(file_path, "rb") as f:
                form = aiohttp.FormData()
                form.add_field(
                    "upload_file",
                    f,
                    filename=os.path.basename(file_path),
                    content_type="application/octet-stream",
                )

                async with session.post(
                    VELMA2_URL,
                    headers={"X-API-Key": settings.modulate_api_key},
                    data=form,
                ) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        logger.info(
                            "Velma-2 STT: %d ms audio transcribed",
                            data.get("duration_ms", 0),
                        )
                        return {
                            "text": data.get("text", ""),
                            "duration_ms": data.get("duration_ms", 0),
                        }
                    else:
                        error_text = await resp.text()
                        logger.warning("Velma-2 STT failed (%d): %s", resp.status, error_text)
                        return {"text": "", "error": f"STT failed: {resp.status}"}
    except Exception as e:
        logger.error("Velma-2 STT error: %s", e)
        return {"text": "", "error": str(e)}


def check_safety(text: str) -> dict:
    """Simple keyword-based safety check for voice scripts."""
    text_lower = text.lower()
    found = [w for w in BLOCKED_KEYWORDS if w in text_lower]
    if found:
        return {"status": "warn", "signals": found}
    return {"status": "pass", "signals": []}
