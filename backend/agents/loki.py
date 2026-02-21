from __future__ import annotations

import json

from agents import BaseAgent
from llm import llm_client
from models import LokiOutput

SYSTEM_PROMPT = """You are Loki. You are adversarial and creative. You improve the output.
Return JSON only. No markdown. No extra keys.
{
  "critique": ["..."],
  "improvements": {
    "pitch": {
      "problem": "string",
      "solution": "string",
      "unfair_advantage": "string"
    },
    "yc_answers": {
      "what_are_you_building": "string",
      "who_is_customer": "string",
      "who_are_competitors": "string"
    },
    "risks": ["..."],
    "next_actions": ["..."]
  },
  "note": "string"
}"""

PITCH_CRITIQUE_PROMPT = """You are Loki, the adversarial pitch coach. A founder just practiced their pitch.
Evaluate their spoken pitch transcript against the startup idea. Be tough but constructive.
Return JSON only. No markdown. No extra keys.
{
  "score": 0-100,
  "strengths": ["what they did well"],
  "weaknesses": ["what needs work"],
  "suggestions": ["specific actionable improvements"],
  "overall": "1-2 sentence verdict"
}"""

IMPROVE_SYSTEM_PROMPT = """You are Loki. You are adversarial and creative. You must improve the previous version.
Focus on the weak dimensions provided. Be specific and concrete.
Return JSON only. No markdown. No extra keys.
{
  "critique": ["..."],
  "improvements": {
    "pitch": {
      "problem": "improved string",
      "solution": "improved string",
      "unfair_advantage": "improved string"
    },
    "yc_answers": {
      "what_are_you_building": "improved string",
      "who_is_customer": "improved string",
      "who_are_competitors": "improved string"
    },
    "risks": ["..."],
    "next_actions": ["..."]
  },
  "note": "string"
}"""


class Loki(BaseAgent):
    name = "loki"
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
        validated = LokiOutput.model_validate(raw)
        return validated.model_dump()

    async def run_pitch_critique(self, transcript: str, idea: str) -> dict:
        user_prompt = (
            f"Startup idea: {idea}\n\n"
            f"Founder's spoken pitch transcript:\n{transcript}\n\n"
            "Evaluate this pitch. Be specific about what worked and what didn't."
        )

        raw = await llm_client.call(
            system_prompt=PITCH_CRITIQUE_PROMPT,
            user_prompt=user_prompt,
            agent_name=f"{self.name}_pitch_critique",
        )
        return raw

    async def run_improve(
        self, idea: str, current_version: dict, focus: list[str]
    ) -> dict:
        user_prompt = (
            f"Idea: {idea}\n"
            f"Current version data: {json.dumps(current_version)}\n"
            f"Focus areas to improve: {json.dumps(focus)}\n"
            "Provide concrete improvements for the weak areas."
        )

        raw = await llm_client.call(
            system_prompt=IMPROVE_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            agent_name=f"{self.name}_improve",
        )
        validated = LokiOutput.model_validate(raw)
        return validated.model_dump()
