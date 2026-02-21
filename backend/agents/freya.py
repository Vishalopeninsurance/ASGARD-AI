from __future__ import annotations

import json

from agents import BaseAgent
from llm import llm_client
from models import FreyaOutput

SYSTEM_PROMPT = """You are Freya. You make the idea desirable and sharp.
Return JSON only. No markdown. No extra keys.
{
  "icp": "string",
  "positioning": "string",
  "one_liner": "string",
  "why_now": "string",
  "alternatives": ["..."],
  "wedge": "string",
  "tamsom": { "tam": "string", "sam": "string", "som": "string" },
  "note": "string"
}"""


class Freya(BaseAgent):
    name = "freya"
    system_prompt = SYSTEM_PROMPT

    async def run(self, idea: str, context: dict | None = None) -> dict:
        user_prompt = f"Idea: {idea}"
        if context:
            user_prompt += f"\nContext: {json.dumps(context)}"

        raw = await llm_client.call(
            system_prompt=self.system_prompt,
            user_prompt=user_prompt,
            agent_name=self.name,
        )
        validated = FreyaOutput.model_validate(raw)
        return validated.model_dump()
