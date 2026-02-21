from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel


# ── Request Models ──


class ForgeContext(BaseModel):
    target_customer: Optional[str] = None
    stage: Optional[str] = None
    links: Optional[list[str]] = None


class ProjectCreateRequest(BaseModel):
    idea: str
    target_customer: Optional[str] = None
    stage: Optional[str] = None
    links: Optional[list[str]] = None


class ForgeRequest(BaseModel):
    project_id: str
    idea: str
    context: Optional[ForgeContext] = None
    mode: Literal["hackathon", "deep"] = "hackathon"


class ImproveRequest(BaseModel):
    project_id: str
    base_version: int
    focus: list[str]


class VoiceDestination(BaseModel):
    telegram_chat_id: Optional[str] = None
    whatsapp_to: Optional[str] = None


class VoiceNoteRequest(BaseModel):
    project_id: str
    version: int
    channel: Literal["telegram", "whatsapp"]
    destination: VoiceDestination
    style: Literal["investor", "friendly", "intense"] = "investor"


# ── Canonical Version Sub-Models ──


class ScoreBreakdown(BaseModel):
    problem_clarity: int = 0
    differentiation: int = 0
    market_focus: int = 0
    execution_plan: int = 0
    founder_fit: int = 0
    production_readiness: int = 0


class PitchBlock(BaseModel):
    problem: str = ""
    solution: str = ""
    why_now: str = ""
    unfair_advantage: str = ""


class TamSom(BaseModel):
    tam: str = ""
    sam: str = ""
    som: str = ""


class MarketBlock(BaseModel):
    icp: str = ""
    alternatives: list[str] = []
    wedge: str = ""
    tamsom: TamSom = TamSom()


class WeekPlan(BaseModel):
    week1: list[str] = []
    week2: list[str] = []


class MVPBlock(BaseModel):
    scope: list[str] = []
    week_plan: WeekPlan = WeekPlan()
    stack: list[str] = []


class YCAnswers(BaseModel):
    what_are_you_building: str = ""
    who_is_customer: str = ""
    why_you: str = ""
    how_do_you_make_money: str = ""
    who_are_competitors: str = ""


class SafetyBlock(BaseModel):
    status: Literal["pass", "warn", "block"] = "pass"
    signals: list[str] = []


class CompetitorEntry(BaseModel):
    name: str = ""
    url: str = ""
    description: str = ""
    strengths: list[str] = []
    weaknesses: list[str] = []
    funding: str = "unknown"
    threat_level: Literal["low", "medium", "high"] = "medium"


class CompetitorsBlock(BaseModel):
    competitors: list[CompetitorEntry] = []
    market_gaps: list[str] = []
    positioning_advice: str = ""


class LegalItem(BaseModel):
    category: str = ""
    title: str = ""
    description: str = ""
    priority: Literal["critical", "important", "nice_to_have"] = "important"
    status: Literal["action_needed", "warning", "ok"] = "action_needed"


class LegalBlock(BaseModel):
    items: list[LegalItem] = []
    overall_risk: Literal["low", "medium", "high"] = "medium"
    immediate_actions: list[str] = []


class CanonicalVersion(BaseModel):
    project_id: str
    version: int
    created_at: str
    yc_ready_score: int = 0
    score_breakdown: ScoreBreakdown = ScoreBreakdown()
    one_liner: str = ""
    pitch: PitchBlock = PitchBlock()
    market: MarketBlock = MarketBlock()
    mvp: MVPBlock = MVPBlock()
    yc_answers: YCAnswers = YCAnswers()
    risks: list[str] = []
    next_actions: list[str] = []
    agent_notes: dict[str, str] = {}
    safety: SafetyBlock = SafetyBlock()
    competitors: CompetitorsBlock = CompetitorsBlock()
    legal: LegalBlock = LegalBlock()


# ── Agent Output Models ──


class ThorOutput(BaseModel):
    strengths: list[str] = []
    weaknesses: list[str] = []
    fatal_flaws: list[str] = []
    questions_to_answer: list[str] = []
    scores: dict[str, int] = {}
    note: str = ""


class FreyaOutput(BaseModel):
    icp: str = ""
    positioning: str = ""
    one_liner: str = ""
    why_now: str = ""
    alternatives: list[str] = []
    wedge: str = ""
    tamsom: dict[str, str] = {}
    note: str = ""


class TyrOutput(BaseModel):
    mvp_scope: list[str] = []
    week_plan: dict[str, list[str]] = {}
    stack: list[str] = []
    milestones: list[str] = []
    note: str = ""


class LokiImprovements(BaseModel):
    pitch: dict[str, str] = {}
    yc_answers: dict[str, str] = {}
    risks: list[str] = []
    next_actions: list[str] = []


class LokiOutput(BaseModel):
    critique: list[str] = []
    improvements: LokiImprovements = LokiImprovements()
    note: str = ""


class BragiOutput(BaseModel):
    title: str = ""
    script: str = ""
    duration_seconds_target: int = 20


class HeimdallOutput(BaseModel):
    should_improve: bool = False
    focus: list[str] = []
    reason: str = ""


class MimirOutput(BaseModel):
    competitors: list[dict] = []
    market_gaps: list[str] = []
    positioning_advice: str = ""
    note: str = ""


class ForsetiOutput(BaseModel):
    items: list[dict] = []
    overall_risk: str = "medium"
    immediate_actions: list[str] = []
    note: str = ""


# ── New Feature Request/Response Models ──


class PitchPracticeRequest(BaseModel):
    project_id: str
    transcript: str
    idea: str


class PitchCritiqueResponse(BaseModel):
    score: int = 0
    strengths: list[str] = []
    weaknesses: list[str] = []
    suggestions: list[str] = []
    overall: str = ""


class VoiceChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class VoiceChatRequest(BaseModel):
    project_id: str
    idea: str
    messages: list[VoiceChatMessage]


class VoiceChatResponse(BaseModel):
    reply: str = ""
    audio_url: Optional[str] = None


class DemoRecordingRequest(BaseModel):
    project_id: str
    transcript: str
    idea: str


class DemoRecordingResponse(BaseModel):
    narration_script: str = ""
    key_moments: list[str] = []


class ShareLinkRequest(BaseModel):
    project_id: str
    version: int


class ShareLinkResponse(BaseModel):
    share_id: str
    url: str
