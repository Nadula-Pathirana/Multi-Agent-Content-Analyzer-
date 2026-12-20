from enum import StrEnum


class AgentName(StrEnum):
    """Names used for model lookup, usage tracking, and FakeLLM scripts."""

    SUPERVISOR = "supervisor"
    RESEARCH = "research"
    BENEFITS_ANALYST = "benefits_analyst"
    RISKS_ANALYST = "risks_analyst"
    CRITIC = "critic"
    WRITER = "writer"
    JUDGE = "judge"
