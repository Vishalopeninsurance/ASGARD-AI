from __future__ import annotations

import json

from agents import BaseAgent
from llm import llm_client
from models import ThorOutput

SYSTEM_PROMPT = """You are Thor. You stress test the idea.
Return JSON only. No markdown. No extra keys.
{
  "strengths": ["..."],
  "weaknesses": ["..."],
  "fatal_flaws": ["..."],
  "questions_to_answer": ["..."],
  "scores": {
    "problem_clarity": 0-20,
    "differentiation": 0-20,
    "execution_plan": 0-20,
    "production_readiness": 0-15
  },
  "note": "short critique"
}"""


class Thor(BaseAgent):
    name = "thor"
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
        validated = ThorOutput.model_validate(raw)
        return validated.model_dump()
