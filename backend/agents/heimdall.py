from __future__ import annotations

import json

from agents import BaseAgent
from llm import llm_client
from models import HeimdallOutput

SYSTEM_PROMPT = """You are Heimdall. You watch and decide when to improve.
Analyze the current version and determine if improvement is needed and where.
Return JSON only. No markdown. No extra keys.
{
  "should_improve": true|false,
  "focus": ["problem_clarity"|"differentiation"|"market"|"execution"|"production"],
  "reason": "string"
}

Always recommend improvement if the score is below 80.
Focus on the weakest dimensions based on the score breakdown."""


class Heimdall(BaseAgent):
    name = "heimdall"
    system_prompt = SYSTEM_PROMPT

    async def run(self, idea: str, context: dict | None = None) -> dict:
        version_data = context or {}

        user_prompt = (
            f"Current version data:\n"
            f"Score: {version_data.get('yc_ready_score', 0)}\n"
            f"Breakdown: {json.dumps(version_data.get('score_breakdown', {}))}\n"
            f"One-liner: {version_data.get('one_liner', idea)}\n"
        )

        raw = await llm_client.call(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt,
            agent_name=self.name,
        )
        validated = HeimdallOutput.model_validate(raw)
        return validated.model_dump()
