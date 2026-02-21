from __future__ import annotations

import json
import logging
import time
from datetime import datetime, timezone

from agents import run_agents_parallel
from agents.forseti import Forseti
from agents.freya import Freya
from agents.loki import Loki
from agents.mimir import Mimir
from agents.thor import Thor
from agents.tyr import Tyr
from database import get_max_version, get_version, insert_tool_event, insert_version
from models import (
    CanonicalVersion,
    CompetitorEntry,
    CompetitorsBlock,
    LegalBlock,
    LegalItem,
    MarketBlock,
    MVPBlock,
    PitchBlock,
    SafetyBlock,
    ScoreBreakdown,
    TamSom,
    WeekPlan,
    YCAnswers,
)
from scoring import assess_market_quality, compute_score

logger = logging.getLogger(__name__)


class Odin:
    async def forge(
        self, project_id: str, idea: str, context: dict, mode: str
    ) -> dict:
        forge_start = time.time()
        agents = [Thor(), Freya(), Tyr(), Loki(), Mimir(), Forseti()]
        results = await run_agents_parallel(agents, idea, context)

        for agent_name, output in results.items():
            event_type = "error" if "error" in output else "success"
            await insert_tool_event(project_id, None, agent_name, event_type, payload=output)

        thor_out = results.get("thor", {})
        freya_out = results.get("freya", {})
        tyr_out = results.get("tyr", {})
        loki_out = results.get("loki", {})
        mimir_out = results.get("mimir", {})
        forseti_out = results.get("forseti", {})

        market_quality = assess_market_quality(freya_out)
        total_score, breakdown = compute_score(
            thor_scores=thor_out.get("scores", {}),
            market_quality=market_quality,
        )

        current_max = await get_max_version(project_id)
        new_version = current_max + 1

        version = self._merge(
            project_id=project_id,
            version_num=new_version,
            thor=thor_out,
            freya=freya_out,
            tyr=tyr_out,
            loki=loki_out,
            mimir=mimir_out,
            forseti=forseti_out,
            score=total_score,
            breakdown=breakdown,
        )

        version_dict = version.model_dump()
        await insert_version(project_id, version_dict)

        # Log forge run to Braintrust
        forge_duration = int((time.time() - forge_start) * 1000)
        try:
            from integrations.braintrust_logger import log_forge_run
            log_forge_run(
                project_id=project_id,
                idea=idea,
                agent_results=results,
                merged_score=total_score,
                duration_ms=forge_duration,
            )
        except Exception:
            pass  # non-fatal

        return version_dict

    async def improve(
        self, project_id: str, base_version: int, focus: list[str]
    ) -> dict:
        row = await get_version(project_id, base_version)
        if not row:
            raise ValueError(f"Version {base_version} not found for project {project_id}")

        base_data = json.loads(row["data"])

        loki = Loki()
        freya = Freya()

        loki_out = await loki.run_improve(
            idea=base_data.get("one_liner", ""),
            current_version=base_data,
            focus=focus,
        )
        freya_out = await freya.run(
            idea=base_data.get("one_liner", ""),
            context={"previous": base_data},
        )

        await insert_tool_event(project_id, base_version, "loki_improve", "success", payload=loki_out)
        await insert_tool_event(project_id, base_version, "freya_improve", "success", payload=freya_out)

        improved = self._merge_improvements(base_data, loki_out, freya_out)

        market_quality = assess_market_quality(freya_out)
        thor_scores = base_data.get("score_breakdown", {})
        total_score, breakdown = compute_score(
            thor_scores=thor_scores,
            market_quality=market_quality,
        )

        current_max = await get_max_version(project_id)
        new_version = current_max + 1

        improved["version"] = new_version
        improved["yc_ready_score"] = total_score
        improved["score_breakdown"] = breakdown
        improved["created_at"] = datetime.now(timezone.utc).isoformat()

        await insert_version(project_id, improved)
        return improved

    def _merge(
        self,
        project_id: str,
        version_num: int,
        thor: dict,
        freya: dict,
        tyr: dict,
        loki: dict,
        mimir: dict,
        forseti: dict,
        score: int,
        breakdown: dict,
    ) -> CanonicalVersion:
        loki_improvements = loki.get("improvements", {})
        loki_pitch = loki_improvements.get("pitch", {})
        loki_yc = loki_improvements.get("yc_answers", {})

        tamsom_data = freya.get("tamsom", {})
        week_plan_data = tyr.get("week_plan", {})

        # Build competitors block from Mimir output
        competitor_entries = []
        for c in mimir.get("competitors", []):
            competitor_entries.append(CompetitorEntry(
                name=c.get("name", ""),
                url=c.get("url", ""),
                description=c.get("description", ""),
                strengths=c.get("strengths", []),
                weaknesses=c.get("weaknesses", []),
                funding=c.get("funding", "unknown"),
                threat_level=c.get("threat_level", "medium"),
            ))

        # Build legal block from Forseti output
        legal_items = []
        for item in forseti.get("items", []):
            legal_items.append(LegalItem(
                category=item.get("category", ""),
                title=item.get("title", ""),
                description=item.get("description", ""),
                priority=item.get("priority", "important"),
                status=item.get("status", "action_needed"),
            ))

        return CanonicalVersion(
            project_id=project_id,
            version=version_num,
            created_at=datetime.now(timezone.utc).isoformat(),
            yc_ready_score=score,
            score_breakdown=ScoreBreakdown(**breakdown),
            one_liner=freya.get("one_liner", ""),
            pitch=PitchBlock(
                problem=loki_pitch.get("problem", ""),
                solution=loki_pitch.get("solution", ""),
                why_now=freya.get("why_now", ""),
                unfair_advantage=loki_pitch.get("unfair_advantage", ""),
            ),
            market=MarketBlock(
                icp=freya.get("icp", ""),
                alternatives=freya.get("alternatives", []),
                wedge=freya.get("wedge", ""),
                tamsom=TamSom(**tamsom_data) if isinstance(tamsom_data, dict) else TamSom(),
            ),
            mvp=MVPBlock(
                scope=tyr.get("mvp_scope", []),
                week_plan=WeekPlan(**week_plan_data) if isinstance(week_plan_data, dict) else WeekPlan(),
                stack=tyr.get("stack", []),
            ),
            yc_answers=YCAnswers(
                what_are_you_building=loki_yc.get("what_are_you_building", ""),
                who_is_customer=loki_yc.get("who_is_customer", ""),
                why_you="Founders with domain expertise and technical ability.",
                how_do_you_make_money="SaaS subscription model.",
                who_are_competitors=loki_yc.get("who_are_competitors", ""),
            ),
            risks=loki_improvements.get("risks", []) + thor.get("fatal_flaws", []),
            next_actions=loki_improvements.get("next_actions", []),
            agent_notes={
                "thor": thor.get("note", ""),
                "freya": freya.get("note", ""),
                "tyr": tyr.get("note", ""),
                "loki": loki.get("note", ""),
                "mimir": mimir.get("note", ""),
                "forseti": forseti.get("note", ""),
            },
            safety=SafetyBlock(status="pass", signals=[]),
            competitors=CompetitorsBlock(
                competitors=competitor_entries,
                market_gaps=mimir.get("market_gaps", []),
                positioning_advice=mimir.get("positioning_advice", ""),
            ),
            legal=LegalBlock(
                items=legal_items,
                overall_risk=forseti.get("overall_risk", "medium"),
                immediate_actions=forseti.get("immediate_actions", []),
            ),
        )

    def _merge_improvements(
        self, base: dict, loki_out: dict, freya_out: dict
    ) -> dict:
        improved = dict(base)

        loki_improvements = loki_out.get("improvements", {})
        loki_pitch = loki_improvements.get("pitch", {})
        loki_yc = loki_improvements.get("yc_answers", {})

        pitch = dict(improved.get("pitch", {}))
        if loki_pitch.get("problem"):
            pitch["problem"] = loki_pitch["problem"]
        if loki_pitch.get("solution"):
            pitch["solution"] = loki_pitch["solution"]
        if loki_pitch.get("unfair_advantage"):
            pitch["unfair_advantage"] = loki_pitch["unfair_advantage"]
        if freya_out.get("why_now"):
            pitch["why_now"] = freya_out["why_now"]
        improved["pitch"] = pitch

        market = dict(improved.get("market", {}))
        if freya_out.get("icp"):
            market["icp"] = freya_out["icp"]
        if freya_out.get("alternatives"):
            market["alternatives"] = freya_out["alternatives"]
        if freya_out.get("wedge"):
            market["wedge"] = freya_out["wedge"]
        if freya_out.get("tamsom"):
            market["tamsom"] = freya_out["tamsom"]
        improved["market"] = market

        if freya_out.get("one_liner"):
            improved["one_liner"] = freya_out["one_liner"]

        yc = dict(improved.get("yc_answers", {}))
        for key in ["what_are_you_building", "who_is_customer", "who_are_competitors"]:
            if loki_yc.get(key):
                yc[key] = loki_yc[key]
        improved["yc_answers"] = yc

        if loki_improvements.get("risks"):
            improved["risks"] = loki_improvements["risks"]
        if loki_improvements.get("next_actions"):
            improved["next_actions"] = loki_improvements["next_actions"]

        improved["agent_notes"] = {
            **improved.get("agent_notes", {}),
            "loki": loki_out.get("note", ""),
            "freya": freya_out.get("note", ""),
        }

        return improved
