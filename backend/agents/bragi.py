from __future__ import annotations

import json

from agents import BaseAgent
from llm import llm_client
from models import BragiOutput

SYSTEM_PROMPT = """You are Bragi. You write a voice note script that sounds human and confident.
Return JSON only. No markdown. No extra keys.
{
  "title": "string",
  "script": "string",
  "duration_seconds_target": 20
}

The script should be conversational, 2-4 sentences, suitable for a voice message.
Adapt tone based on the style requested: investor (professional), friendly (casual), intense (urgent and passionate)."""


class Bragi(BaseAgent):
    name = "bragi"
    system_prompt = SYSTEM_PROMPT

    async def run(self, idea: str, context: dict | None = None) -> dict:
        style = "investor"
        version_data = {}
        if context:
            style = context.get("style", "investor")
            version_data = context.get("version_data", {})

        user_prompt = (
            f"Create a voice note script for this startup.\n"
            f"Idea: {idea}\n"
            f"Style: {style}\n"
            f"Score: {version_data.get('yc_ready_score', 'N/A')}\n"
            f"One-liner: {version_data.get('one_liner', idea)}\n"
            f"Key pitch: {json.dumps(version_data.get('pitch', {}))}\n"
        )

        raw = await llm_client.call(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt,
            agent_name=self.name,
        )
        validated = BragiOutput.model_validate(raw)
        return validated.model_dump()
