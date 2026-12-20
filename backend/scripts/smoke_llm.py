"""Real model call. Run by hand: uv run python scripts/smoke_llm.py"""

import asyncio

from pydantic import BaseModel, Field

from analyzer.config import get_settings
from analyzer.constants import AgentName
from analyzer.llm import GroqLLMClient
from analyzer.models import Plan


class Capital(BaseModel):
    country: str
    capital: str
    population_millions: float = Field(ge=0)


async def main() -> None:
    settings = get_settings()
    client = GroqLLMClient(settings)
    print(f"model={settings.model_for(AgentName.SUPERVISOR)} mode={settings.structured_mode}")

    text = await client.generate_text(
        agent=AgentName.SUPERVISOR, system="You are concise.", user="Say hello in 5 words."
    )
    print("TEXT:", text)

    capital = await client.generate_structured(
        agent=AgentName.RESEARCH,
        system="You extract facts.",
        user="Give the country, capital and population (millions) for Japan.",
        schema=Capital,
    )
    print("SMALL SCHEMA:", capital)

    plan = await client.generate_structured(
        agent=AgentName.SUPERVISOR,
        system="You plan document analysis work.",
        user=(
            "Topic: AI in education. Make a plan with 3 tasks and retrieval queries "
            "for the categories benefits and risks."
        ),
        schema=Plan,
    )
    print("PROJECT SCHEMA (Plan):", plan.model_dump())

    for agent, usage in client.usage_by_agent().items():
        print(
            f"USAGE {agent}: calls={usage.calls} in={usage.input_tokens} "
            f"out={usage.output_tokens} seconds={usage.latency_seconds:.1f}"
        )


if __name__ == "__main__":
    asyncio.run(main())
