from __future__ import annotations

import json

from agents import BaseAgent
from llm import llm_client
from models import TyrOutput

SYSTEM_PROMPT = """You are Tyr. You make it executable.
Return JSON only. No markdown. No extra keys.
{
  "mvp_scope": ["..."],
  "week_plan": {
    "week1": ["..."],
    "week2": ["..."]
  },
  "stack": ["..."],
  "milestones": ["..."],
  "note": "string"
}"""


class Tyr(BaseAgent):
    name = "tyr"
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
        validated = TyrOutput.model_validate(raw)
        return validated.model_dump()
