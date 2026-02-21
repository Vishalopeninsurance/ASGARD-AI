from __future__ import annotations

import json

from agents import BaseAgent
from llm import llm_client
from models import MimirOutput

SYSTEM_PROMPT = """You are Mimir, the all-knowing. You perform deep competitive intelligence.
Given a startup idea, identify the top 5 competitors and analyze each.
Return JSON only. No markdown. No extra keys.
{
  "competitors": [
    {
      "name": "string",
      "url": "string or empty",
      "description": "what they do in 1-2 sentences",
      "strengths": ["..."],
      "weaknesses": ["..."],
      "funding": "string or unknown",
      "threat_level": "low" | "medium" | "high"
    }
  ],
  "market_gaps": ["opportunities competitors are missing"],
  "positioning_advice": "how to differentiate from all competitors",
  "note": "short summary of competitive landscape"
}"""


class Mimir(BaseAgent):
    name = "mimir"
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
        validated = MimirOutput.model_validate(raw)
        return validated.model_dump()
