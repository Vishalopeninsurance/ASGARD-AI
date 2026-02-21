from __future__ import annotations

import json
import logging
import os
import time
import uuid

from fastapi import APIRouter, Depends, HTTPException, Header, UploadFile, File

from agents.bragi import Bragi
from agents.loki import Loki
from agents.odin import Odin
from config import settings
from database import (
    get_version,
    get_versions_by_project,
    insert_message,
    insert_project,
    insert_shared_link,
    get_shared_link,
)
from integrations import elevenlabs, lightdash, modulate
from integrations import braintrust_logger as bt
from integrations import telegram as tg
from integrations import whatsapp as wa
from llm import llm_client
from models import (
    DemoRecordingRequest,
    ForgeRequest,
    ImproveRequest,
    PitchPracticeRequest,
    ProjectCreateRequest,
    ShareLinkRequest,
    VoiceChatRequest,
    VoiceNoteRequest,
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api")


def verify_api_key(x_app_key: str = Header(default=None)) -> None:
    if settings.app_env == "dev" and not x_app_key:
        return
    if x_app_key != settings.app_key:
        raise HTTPException(status_code=401, detail="Invalid API key")


@router.get("/health")
async def health():
    return {"ok": True}


@router.post("/project/create")
async def create_project(req: ProjectCreateRequest, _=Depends(verify_api_key)):
    project_id = uuid.uuid4().hex[:8]
    await insert_project(
        project_id=project_id,
        idea=req.idea,
        target_customer=req.target_customer,
        stage=req.stage,
        links=req.links,
    )
    from datetime import datetime, timezone
    return {"project_id": project_id, "created_at": datetime.now(timezone.utc).isoformat()}


@router.post("/forge")
async def forge(req: ForgeRequest, _=Depends(verify_api_key)):
    odin = Odin()
    context = req.context.model_dump() if req.context else {}
    version = await odin.forge(req.project_id, req.idea, context, req.mode)
    return version


@router.post("/improve")
async def improve(req: ImproveRequest, _=Depends(verify_api_key)):
    odin = Odin()
    version = await odin.improve(req.project_id, req.base_version, req.focus)
    return version


@router.get("/history")
async def history(project_id: str, _=Depends(verify_api_key)):
    versions = await get_versions_by_project(project_id)
    return {
        "project_id": project_id,
        "versions": [
            {
                "version": v["version"],
                "yc_ready_score": v["yc_ready_score"],
                "created_at": v["created_at"],
                "one_liner": json.loads(v["data"]).get("one_liner", ""),
                "safety_status": json.loads(v["data"]).get("safety", {}).get("status", "pass"),
            }
            for v in versions
        ],
    }


@router.get("/version")
async def get_version_endpoint(project_id: str, version: int, _=Depends(verify_api_key)):
    row = await get_version(project_id, version)
    if not row:
        raise HTTPException(404, "Version not found")
    return json.loads(row["data"])


@router.get("/diff")
async def diff(project_id: str, a: int, b: int, _=Depends(verify_api_key)):
    row_a = await get_version(project_id, a)
    row_b = await get_version(project_id, b)
    if not row_a or not row_b:
        raise HTTPException(404, "Version not found")

    va = json.loads(row_a["data"])
    vb = json.loads(row_b["data"])

    return {
        "project_id": project_id,
        "a": a,
        "b": b,
        "diff": _compute_diff(va, vb),
    }


@router.post("/voice_note")
async def voice_note(req: VoiceNoteRequest, _=Depends(verify_api_key)):
    # ── 1. Fetch version data ──
    try:
        row = await get_version(req.project_id, req.version)
    except Exception as e:
        logger.error("DB error fetching version: %s", e)
        return {"status": "failed", "reason": f"Database error: {e}"}

    if not row:
        raise HTTPException(404, "Version not found")

    version_data = json.loads(row["data"])

    # ── 2. Generate voice script via Bragi ──
    try:
        bragi = Bragi()
        script_out = await bragi.run(
            idea=version_data.get("one_liner", ""),
            context={"version_data": version_data, "style": req.style},
        )
    except Exception as e:
        logger.error("Bragi script generation failed: %s", e)
        return {"status": "failed", "reason": f"Script generation failed: {e}"}

    safety = modulate.check_safety(script_out["script"])
    if safety["status"] in ("block", "warn") and safety.get("signals"):
        await insert_message(req.project_id, req.version, req.channel, "blocked", reason="Safety gate blocked")
        return {"status": "blocked", "reason": "Safety gate blocked sending"}

    # ── 3. Generate speech audio ──
    try:
        mp3_path = await elevenlabs.generate_speech(
            text=script_out["script"],
            project_id=req.project_id,
            version=req.version,
        )
        audio_path = elevenlabs.convert_to_ogg_opus(mp3_path)
    except Exception as e:
        logger.error("TTS generation failed: %s", e)
        await insert_message(req.project_id, req.version, req.channel, "failed", reason=str(e))
        return {"status": "failed", "reason": str(e)}

    # Use actual file extension (.ogg if ffmpeg available, .mp3 otherwise)
    ext = os.path.splitext(audio_path)[1]  # ".ogg" or ".mp3"
    content_type = "audio/ogg" if ext == ".ogg" else "audio/mpeg"
    dest_name = f"{req.project_id}_v{req.version}{ext}"
    audio_url = f"/audio/{dest_name}"
    message_id = None

    # ── 4. Upload to Supabase Storage for public URL ──
    public_audio_url = None
    try:
        from database import upload_audio_to_storage
        public_audio_url = await upload_audio_to_storage(
            audio_path, dest_name, content_type=content_type
        )
    except Exception as e:
        logger.warning("Supabase Storage upload failed, falling back to local: %s", e)

    # ── 5. Deliver via channel ──
    try:
        if req.channel == "telegram":
            chat_id = req.destination.telegram_chat_id or settings.telegram_default_chat_id
            if not chat_id:
                raise RuntimeError("No Telegram chat ID provided")
            result = await tg.send_voice(chat_id, ogg_path, caption=script_out.get("title", ""))
            message_id = str(result.get("result", {}).get("message_id", ""))

        elif req.channel == "whatsapp":
            to = req.destination.whatsapp_to
            if not to:
                raise RuntimeError("No WhatsApp number provided")
            media = public_audio_url or f"http://localhost:8000{audio_url}"
            if not public_audio_url:
                logger.warning("No public audio URL — Twilio may not be able to fetch from localhost")
            result = await wa.send_voice(to, media, caption=script_out.get("title", ""))
            message_id = result.get("sid", "")

    except Exception as e:
        logger.error("Voice delivery failed: %s", e)
        await insert_message(req.project_id, req.version, req.channel, "failed", reason=str(e))
        return {"status": "failed", "reason": str(e)}

    await insert_message(req.project_id, req.version, req.channel, "sent", message_id=message_id, audio_url=audio_url)

    return {
        "status": "sent",
        "message_id": message_id,
        "audio_url": audio_url,
        "safety": safety,
    }


@router.post("/transcribe")
async def transcribe(file: UploadFile = File(...), _=Depends(verify_api_key)):
    """Transcribe an audio file using Modulate Velma-2 STT."""
    if not settings.has_modulate:
        raise HTTPException(503, "Modulate Velma-2 STT not configured")

    os.makedirs("audio", exist_ok=True)
    tmp_path = f"audio/upload_{uuid.uuid4().hex[:8]}.opus"

    try:
        content = await file.read()
        with open(tmp_path, "wb") as f:
            f.write(content)

        result = await modulate.transcribe_audio(tmp_path)
        return {"transcript": result.get("text", ""), "duration_ms": result.get("duration_ms", 0)}
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


@router.get("/embed/analytics")
async def embed_analytics(_=Depends(verify_api_key)):
    return lightdash.get_analytics_url()


@router.post("/pitch-practice")
async def pitch_practice(req: PitchPracticeRequest, _=Depends(verify_api_key)):
    """Evaluate a spoken pitch transcript using Loki."""
    start = time.time()
    loki = Loki()
    critique = await loki.run_pitch_critique(req.transcript, req.idea)
    duration = int((time.time() - start) * 1000)
    bt.log_pitch_critique(req.idea, req.transcript, critique, duration)
    return critique


@router.post("/voice-chat")
async def voice_chat(req: VoiceChatRequest, _=Depends(verify_api_key)):
    """Multi-turn voice conversation with Odin as AI co-founder."""
    start = time.time()
    system = (
        "You are Odin, the All-Father and AI co-founder. You help founders refine their startup ideas "
        "through conversation. Be direct, strategic, and insightful. Keep responses concise (2-4 sentences) "
        "since they will be spoken aloud via TTS. The startup idea is: " + req.idea
    )

    messages = [{"role": m.role, "content": m.content} for m in req.messages if m.content.strip()]
    if not messages:
        raise HTTPException(400, "No non-empty messages provided. Please speak clearly and try again.")
    reply_text = await llm_client.call_conversation(system, messages)
    duration = int((time.time() - start) * 1000)
    bt.log_voice_chat(req.idea, len(messages), reply_text, duration)

    audio_url = None
    if settings.has_elevenlabs:
        try:
            mp3_path = await elevenlabs.generate_speech(
                text=reply_text,
                project_id=req.project_id,
                version=0,
            )
            audio_url = f"/audio/{req.project_id}_v0.mp3"
        except Exception as e:
            logger.warning("TTS for voice chat failed: %s", e)

    return {"reply": reply_text, "audio_url": audio_url}


@router.post("/demo-recording")
async def demo_recording(req: DemoRecordingRequest, _=Depends(verify_api_key)):
    """Generate a narration script from a demo recording transcript."""
    system = (
        "You are Bragi, the Norse god of poetry. Generate a professional narration script for a product demo video. "
        "The user recorded their screen demonstrating their product. Based on the transcript of what they said, "
        "write a polished narration script and identify the key moments.\n"
        "Return JSON only. No markdown.\n"
        '{"narration_script": "...", "key_moments": ["moment 1", "moment 2"]}'
    )

    raw = await llm_client.call(
        system_prompt=system,
        user_prompt=f"Startup idea: {req.idea}\n\nDemo transcript:\n{req.transcript}",
        agent_name="bragi_demo",
    )
    return raw


@router.post("/export/share")
async def create_share_link(req: ShareLinkRequest, _=Depends(verify_api_key)):
    """Create a public share link for a version."""
    row = await get_version(req.project_id, req.version)
    if not row:
        raise HTTPException(404, "Version not found")

    share_id = uuid.uuid4().hex[:12]
    await insert_shared_link(share_id, req.project_id, req.version)

    return {"share_id": share_id, "url": f"/shared/{share_id}"}


@router.get("/shared/{share_id}")
async def get_shared_version(share_id: str):
    """Public endpoint — no auth required. Returns version data for a shared link."""
    link = await get_shared_link(share_id)
    if not link:
        raise HTTPException(404, "Share link not found")

    row = await get_version(link["project_id"], link["version"])
    if not row:
        raise HTTPException(404, "Version not found")

    return json.loads(row["data"])


@router.get("/export/markdown")
async def export_markdown(project_id: str, version: int, _=Depends(verify_api_key)):
    """Export a version as Markdown text."""
    row = await get_version(project_id, version)
    if not row:
        raise HTTPException(404, "Version not found")

    data = json.loads(row["data"])
    md = _version_to_markdown(data)

    from fastapi.responses import PlainTextResponse
    return PlainTextResponse(content=md, media_type="text/markdown", headers={
        "Content-Disposition": f"attachment; filename=asgard_{project_id}_v{version}.md"
    })


@router.get("/evals/status")
async def evals_status(_=Depends(verify_api_key)):
    """Return Braintrust integration status and project link."""
    return {
        "enabled": settings.has_braintrust,
        "project": settings.braintrust_project if settings.has_braintrust else None,
        "dashboard_url": (
            f"https://www.braintrust.dev/app/projects/{settings.braintrust_project}"
            if settings.has_braintrust
            else None
        ),
        "features": {
            "auto_tracing": settings.has_braintrust,
            "forge_logging": settings.has_braintrust,
            "pitch_critique_logging": settings.has_braintrust,
            "voice_chat_logging": settings.has_braintrust,
        },
    }


def _version_to_markdown(data: dict) -> str:
    """Convert a CanonicalVersion dict to Markdown."""
    lines = [
        f"# {data.get('one_liner', 'Untitled')}",
        f"\n**YC Ready Score:** {data.get('yc_ready_score', 0)}/100",
        f"**Version:** {data.get('version', 1)} | **Created:** {data.get('created_at', '')}",
        "\n---\n",
        "## Pitch",
    ]

    pitch = data.get("pitch", {})
    for key in ["problem", "solution", "why_now", "unfair_advantage"]:
        val = pitch.get(key, "")
        if val:
            lines.append(f"**{key.replace('_', ' ').title()}:** {val}")

    lines.append("\n## Market")
    market = data.get("market", {})
    if market.get("icp"):
        lines.append(f"**ICP:** {market['icp']}")
    if market.get("wedge"):
        lines.append(f"**Wedge:** {market['wedge']}")
    if market.get("alternatives"):
        lines.append("**Alternatives:** " + ", ".join(market["alternatives"]))

    lines.append("\n## MVP")
    mvp = data.get("mvp", {})
    if mvp.get("scope"):
        lines.append("**Scope:**")
        for item in mvp["scope"]:
            lines.append(f"- {item}")
    if mvp.get("stack"):
        lines.append("**Stack:** " + ", ".join(mvp["stack"]))

    lines.append("\n## YC Answers")
    yc = data.get("yc_answers", {})
    for key, val in yc.items():
        if val:
            lines.append(f"**{key.replace('_', ' ').title()}:** {val}")

    risks = data.get("risks", [])
    if risks:
        lines.append("\n## Risks")
        for r in risks:
            lines.append(f"- {r}")

    actions = data.get("next_actions", [])
    if actions:
        lines.append("\n## Next Actions")
        for a in actions:
            lines.append(f"- {a}")

    competitors = data.get("competitors", {})
    if competitors.get("competitors"):
        lines.append("\n## Competitors")
        for c in competitors["competitors"]:
            lines.append(f"### {c.get('name', 'Unknown')} ({c.get('threat_level', 'medium')} threat)")
            lines.append(f"{c.get('description', '')}")
            if c.get("strengths"):
                lines.append("**Strengths:** " + ", ".join(c["strengths"]))
            if c.get("weaknesses"):
                lines.append("**Weaknesses:** " + ", ".join(c["weaknesses"]))

    legal = data.get("legal", {})
    if legal.get("items"):
        lines.append(f"\n## Legal (Overall Risk: {legal.get('overall_risk', 'medium')})")
        for item in legal["items"]:
            status_icon = {"ok": "✅", "warning": "⚠️", "action_needed": "🔴"}.get(item.get("status"), "❓")
            lines.append(f"- {status_icon} **{item.get('title', '')}** [{item.get('category', '')}] — {item.get('description', '')}")

    return "\n".join(lines)


def _compute_diff(va: dict, vb: dict) -> dict:
    result = {}
    for section in ["pitch", "mvp", "yc_answers"]:
        a_section = va.get(section, {})
        b_section = vb.get(section, {})
        section_diff = {}
        all_keys = set(list(a_section.keys()) + list(b_section.keys()))
        for key in all_keys:
            a_val = a_section.get(key)
            b_val = b_section.get(key)
            if a_val != b_val:
                section_diff[key] = {"from": a_val, "to": b_val}
        if section_diff:
            result[section] = section_diff
    return result
