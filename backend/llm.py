from __future__ import annotations

import json
import logging
import re
import time

import httpx

from config import settings

logger = logging.getLogger(__name__)


def _strip_markdown_fences(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*\n?", "", text)
        text = re.sub(r"\n?```\s*$", "", text)
    return text.strip()


def _parse_json(raw: str) -> dict:
    cleaned = _strip_markdown_fences(raw)
    return json.loads(cleaned)


class LLMClient:
    def __init__(self) -> None:
        self._anthropic = None

        if settings.anthropic_api_key:
            import anthropic
            self._anthropic = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)

            # Wrap with Braintrust auto-tracing (no-op if not configured)
            from integrations.braintrust_logger import wrap_anthropic_client
            wrap_anthropic_client(self._anthropic)

    async def call(
        self,
        system_prompt: str,
        user_prompt: str,
        agent_name: str,
        max_tokens: int = 4096,
        retries: int = 1,
    ) -> dict:
        last_error: Exception | None = None

        for attempt in range(retries + 1):
            try:
                prompt = user_prompt
                if attempt > 0:
                    prompt += "\n\nIMPORTANT: Your previous response was not valid JSON. Return ONLY a JSON object with no markdown, no extra text, no explanation."

                if settings.airia_api_key and settings.llm_provider == "airia":
                    try:
                        return await self._call_airia(system_prompt, prompt, max_tokens)
                    except Exception as e:
                        logger.warning("Airia call failed, falling through: %s", e)

                if self._anthropic:
                    try:
                        return await self._call_anthropic(system_prompt, prompt, max_tokens)
                    except Exception as e:
                        if attempt == retries:
                            last_error = e
                        logger.warning("Anthropic call failed (attempt %d): %s", attempt, e)
                        continue

                raise RuntimeError("No LLM provider configured. Set ANTHROPIC_API_KEY in .env")

            except json.JSONDecodeError:
                last_error = ValueError(f"JSON parse failed for agent {agent_name}")
                logger.warning("JSON parse failed for %s, attempt %d", agent_name, attempt)
                continue

        raise last_error or RuntimeError(f"LLM call failed for agent {agent_name}")

    async def call_conversation(
        self,
        system_prompt: str,
        messages: list[dict],
        max_tokens: int = 2048,
    ) -> str:
        """Multi-turn conversation call. Returns plain text (not JSON)."""
        if not self._anthropic:
            raise RuntimeError("No LLM provider configured for conversation mode.")

        start = time.time()
        response = await self._anthropic.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=max_tokens,
            system=system_prompt,
            messages=messages,
        )
        duration = int((time.time() - start) * 1000)
        text = response.content[0].text
        logger.info("Conversation call completed in %dms", duration)
        return text

    async def _call_anthropic(self, system: str, user: str, max_tokens: int) -> dict:
        start = time.time()
        response = await self._anthropic.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=max_tokens,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        duration = int((time.time() - start) * 1000)
        raw = response.content[0].text
        logger.info("Anthropic call completed in %dms", duration)
        return _parse_json(raw)

    async def _call_airia(self, system: str, user: str, max_tokens: int) -> dict:
        start = time.time()
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://api.airia.com/v1/pipeline/run",
                headers={"Authorization": f"Bearer {settings.airia_api_key}"},
                json={"system": system, "prompt": user, "max_tokens": max_tokens},
                timeout=30.0,
            )
            resp.raise_for_status()
            duration = int((time.time() - start) * 1000)
            logger.info("Airia call completed in %dms", duration)
            data = resp.json()
            if isinstance(data, dict) and "output" in data:
                return _parse_json(data["output"])
            return data


llm_client = LLMClient()
