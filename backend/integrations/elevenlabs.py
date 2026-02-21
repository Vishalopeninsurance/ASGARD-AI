from __future__ import annotations

import logging
import os

import httpx

from config import settings

logger = logging.getLogger(__name__)

AUDIO_DIR = os.path.join(os.path.dirname(__file__), "..", "audio")


async def generate_speech(text: str, project_id: str, version: int) -> str:
    os.makedirs(AUDIO_DIR, exist_ok=True)

    if not settings.has_elevenlabs:
        raise RuntimeError("ElevenLabs not configured. Set ELEVENLABS_API_KEY and ELEVENLABS_VOICE_ID in .env")

    url = f"https://api.elevenlabs.io/v1/text-to-speech/{settings.elevenlabs_voice_id}"
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": settings.elevenlabs_api_key,
    }
    payload = {
        "text": text,
        "model_id": settings.elevenlabs_model_id,
        "voice_settings": {"stability": 0.5, "similarity_boost": 0.75},
    }

    async with httpx.AsyncClient() as client:
        resp = await client.post(url, json=payload, headers=headers, timeout=30.0)
        resp.raise_for_status()

    mp3_path = os.path.join(AUDIO_DIR, f"{project_id}_v{version}.mp3")
    with open(mp3_path, "wb") as f:
        f.write(resp.content)

    logger.info("Generated speech: %s (%d bytes)", mp3_path, len(resp.content))
    return mp3_path


def convert_to_ogg_opus(mp3_path: str) -> str:
    try:
        from pydub import AudioSegment
        audio = AudioSegment.from_mp3(mp3_path)
        ogg_path = mp3_path.replace(".mp3", ".ogg")
        audio.export(ogg_path, format="ogg", codec="libopus")
        logger.info("Converted to OGG Opus: %s", ogg_path)
        return ogg_path
    except Exception as e:
        logger.warning("OGG conversion failed (ffmpeg required): %s. Using MP3.", e)
        return mp3_path
