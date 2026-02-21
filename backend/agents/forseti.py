from __future__ import annotations

import json

from agents import BaseAgent
from llm import llm_client
from models import ForsetiOutput

SYSTEM_PROMPT = """You are Forseti, god of justice. You produce a legal and compliance checklist for startups.
Given a startup idea, identify all legal, regulatory, IP, and compliance considerations.
Return JSON only. No markdown. No extra keys.
{
  "items": [
    {
      "category": "IP" | "Regulatory" | "Corporate" | "Data Privacy" | "Employment" | "Tax" | "Insurance" | "Contracts",
      "title": "short title",
      "description": "what needs to be done",
      "priority": "critical" | "important" | "nice_to_have",
      "status": "action_needed" | "warning" | "ok"
    }
  ],
  "overall_risk": "low" | "medium" | "high",
  "immediate_actions": ["top 3 legal things to do this week"],
  "note": "short summary of legal landscape"
}"""


class Forseti(BaseAgent):
    name = "forseti"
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
        validated = ForsetiOutput.model_validate(raw)
        return validated.model_dump()
