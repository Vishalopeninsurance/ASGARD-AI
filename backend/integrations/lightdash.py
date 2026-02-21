from __future__ import annotations

import logging
import time

import jwt

from config import settings

logger = logging.getLogger(__name__)


def generate_embed_url() -> str | None:
    """Generate a JWT-signed embed URL (requires Enterprise embed secret)."""
    if not settings.has_lightdash_embed:
        return None

    payload = {
        "iss": "asgard_ai",
        "sub": "embed",
        "iat": int(time.time()),
        "exp": int(time.time()) + 3600,
        "content": {
            "type": "dashboard",
            "dashboardUuid": settings.lightdash_dashboard_uuid,
        },
    }

    token = jwt.encode(payload, settings.lightdash_embed_secret, algorithm="HS256")
    embed_url = f"{settings.lightdash_host}/embed/dashboards/{settings.lightdash_dashboard_uuid}#jwt={token}"

    logger.info("Generated Lightdash embed URL")
    return embed_url


def get_dashboard_url() -> str | None:
    """Return the direct Lightdash dashboard URL (always works if configured)."""
    if not settings.has_lightdash:
        return None
    return (
        f"{settings.lightdash_host}/projects/"
        f"{settings.lightdash_project_uuid}/dashboards/"
        f"{settings.lightdash_dashboard_uuid}"
    )


def get_analytics_url() -> dict:
    """Return the best available analytics URL with its type."""
    embed = generate_embed_url()
    if embed:
        return {"available": True, "url": embed, "mode": "embed"}

    direct = get_dashboard_url()
    if direct:
        return {"available": True, "url": direct, "mode": "direct"}

    return {"available": False, "url": None, "mode": None}
