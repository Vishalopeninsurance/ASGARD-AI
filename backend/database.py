from __future__ import annotations

import json
import logging
from typing import Any, Optional

from config import settings

logger = logging.getLogger(__name__)

_supabase = None


async def init_db() -> None:
    """Initialize Supabase client. Tables must be created via Supabase dashboard SQL editor."""
    global _supabase
    if not settings.has_supabase:
        logger.warning("Supabase not configured — set SUPABASE_URL and SUPABASE_ANON_KEY in .env")
        return
    from supabase import create_client

    key = settings.supabase_service_role_key or settings.supabase_anon_key
    _supabase = create_client(settings.supabase_url, key)
    logger.info("Supabase client initialized: %s", settings.supabase_url)


def _client():
    if _supabase is None:
        raise RuntimeError("Supabase not initialized. Call init_db() first or check SUPABASE_URL in .env")
    return _supabase


async def insert_project(
    project_id: str,
    idea: str,
    target_customer: Optional[str] = None,
    stage: Optional[str] = None,
    links: Optional[list[str]] = None,
) -> None:
    _client().table("projects").insert({
        "id": project_id,
        "idea": idea,
        "target_customer": target_customer,
        "stage": stage,
        "links": json.dumps(links or []),
    }).execute()


async def get_project(project_id: str) -> Optional[dict[str, Any]]:
    resp = _client().table("projects").select("*").eq("id", project_id).execute()
    if resp.data:
        return resp.data[0]
    return None


async def insert_version(project_id: str, version_data: dict[str, Any]) -> None:
    _client().table("versions").insert({
        "project_id": project_id,
        "version": version_data["version"],
        "yc_ready_score": version_data["yc_ready_score"],
        "score_breakdown": json.dumps(version_data.get("score_breakdown", {})),
        "data": json.dumps(version_data),
    }).execute()


async def get_max_version(project_id: str) -> int:
    resp = (
        _client()
        .table("versions")
        .select("version")
        .eq("project_id", project_id)
        .order("version", desc=True)
        .limit(1)
        .execute()
    )
    if resp.data:
        return resp.data[0]["version"]
    return 0


async def get_version(project_id: str, version: int) -> Optional[dict[str, Any]]:
    resp = (
        _client()
        .table("versions")
        .select("*")
        .eq("project_id", project_id)
        .eq("version", version)
        .execute()
    )
    if resp.data:
        return resp.data[0]
    return None


async def get_versions_by_project(project_id: str) -> list[dict[str, Any]]:
    resp = (
        _client()
        .table("versions")
        .select("*")
        .eq("project_id", project_id)
        .order("version", desc=False)
        .execute()
    )
    return resp.data or []


async def insert_message(
    project_id: str,
    version: int,
    channel: str,
    status: str,
    message_id: Optional[str] = None,
    audio_url: Optional[str] = None,
    reason: Optional[str] = None,
) -> None:
    _client().table("messages").insert({
        "project_id": project_id,
        "version": version,
        "channel": channel,
        "status": status,
        "message_id": message_id,
        "audio_url": audio_url,
        "reason": reason,
    }).execute()


async def insert_tool_event(
    project_id: Optional[str],
    version: Optional[int],
    tool_name: str,
    event_type: str,
    duration_ms: Optional[int] = None,
    payload: Optional[dict] = None,
) -> None:
    _client().table("tool_events").insert({
        "project_id": project_id,
        "version": version,
        "tool_name": tool_name,
        "event_type": event_type,
        "duration_ms": duration_ms,
        "payload": json.dumps(payload) if payload else None,
    }).execute()


async def insert_shared_link(share_id: str, project_id: str, version: int) -> None:
    from datetime import datetime, timezone
    _client().table("shared_links").insert({
        "id": share_id,
        "project_id": project_id,
        "version": version,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }).execute()


async def get_shared_link(share_id: str) -> Optional[dict[str, Any]]:
    resp = _client().table("shared_links").select("*").eq("id", share_id).execute()
    if resp.data:
        return resp.data[0]
    return None


VOICE_BUCKET = "voice-notes"


async def upload_audio_to_storage(
    file_path: str, dest_name: str, content_type: str = "audio/mpeg"
) -> str:
    """Upload an audio file to Supabase Storage and return the public URL.

    Creates the 'voice-notes' bucket if it doesn't exist yet.
    """
    import asyncio

    client = _client()

    # Ensure bucket exists (idempotent)
    def _ensure_bucket():
        try:
            client.storage.get_bucket(VOICE_BUCKET)
        except Exception:
            client.storage.create_bucket(VOICE_BUCKET, options={"public": True})

    await asyncio.to_thread(_ensure_bucket)

    with open(file_path, "rb") as f:
        file_bytes = f.read()

    def _upload():
        # Remove existing file if re-generating same version
        try:
            client.storage.from_(VOICE_BUCKET).remove([dest_name])
        except Exception:
            pass
        client.storage.from_(VOICE_BUCKET).upload(
            dest_name,
            file_bytes,
            file_options={"content-type": content_type, "upsert": "true"},
        )

    await asyncio.to_thread(_upload)

    public_url = client.storage.from_(VOICE_BUCKET).get_public_url(dest_name)
    logger.info("Uploaded audio to Supabase Storage: %s", public_url)
    return public_url
