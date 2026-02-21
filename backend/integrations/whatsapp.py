from __future__ import annotations

import asyncio
import logging

from config import settings

logger = logging.getLogger(__name__)


async def send_voice(to: str, media_url: str, caption: str = "") -> dict:
    if not settings.has_whatsapp:
        raise RuntimeError("WhatsApp not configured. Set TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN in .env")

    try:
        from twilio.rest import Client

        client = Client(settings.twilio_account_sid, settings.twilio_auth_token)

        # Twilio SDK is synchronous — run in a thread to avoid blocking the event loop
        message = await asyncio.to_thread(
            client.messages.create,
            body=caption or "Voice note from ASgard AI",
            from_=settings.twilio_whatsapp_from,
            to=f"whatsapp:{to}",
            media_url=[media_url],
        )

        logger.info("WhatsApp message sent: sid=%s", message.sid)
        return {"sid": message.sid, "status": message.status}

    except Exception as e:
        logger.error("WhatsApp send failed: %s", e)
        raise
