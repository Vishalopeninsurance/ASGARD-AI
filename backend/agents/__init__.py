from __future__ import annotations

import asyncio
import logging
from typing import Any

logger = logging.getLogger(__name__)


class BaseAgent:
    name: str = "base"
    system_prompt: str = ""

    async def run(self, idea: str, context: dict | None = None) -> dict:
        raise NotImplementedError


async def run_agents_parallel(
    agents: list[BaseAgent], idea: str, context: dict | None = None
) -> dict[str, Any]:
    async def _run_one(agent: BaseAgent) -> tuple[str, Any]:
        try:
            result = await agent.run(idea, context)
            return agent.name, result
        except Exception as e:
            logger.error("Agent %s failed: %s", agent.name, e)
            return agent.name, {"error": str(e)}

    tasks = [_run_one(agent) for agent in agents]
    results_list = await asyncio.gather(*tasks)
    return dict(results_list)
