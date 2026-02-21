from __future__ import annotations

import logging

import httpx

from config import settings

logger = logging.getLogger(__name__)


async def send_voice(chat_id: str, audio_path: str, caption: str = "") -> dict:
    if not settings.has_telegram:
        raise RuntimeError("Telegram not configured. Set TELEGRAM_BOT_TOKEN in .env")

    url = f"https://api.telegram.org/bot{settings.telegram_bot_token}/sendVoice"

    is_ogg = audio_path.endswith(".ogg")
    mime = "audio/ogg" if is_ogg else "audio/mpeg"
    filename = "voice.ogg" if is_ogg else "voice.mp3"

    with open(audio_path, "rb") as audio_file:
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                url,
                data={"chat_id": chat_id, "caption": caption},
                files={"voice": (filename, audio_file, mime)},
                timeout=30.0,
            )
            resp.raise_for_status()
            data = resp.json()

    if data.get("ok"):
        msg_id = data.get("result", {}).get("message_id", "")
        logger.info("Telegram voice sent: chat_id=%s message_id=%s", chat_id, msg_id)
        return data
    else:
        logger.error("Telegram API error: %s", data)
        raise RuntimeError(f"Telegram API error: {data.get('description', 'Unknown error')}")
