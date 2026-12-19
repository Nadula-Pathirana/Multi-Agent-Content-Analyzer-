from enum import StrEnum


class AgentName(StrEnum):
    SUPERVISOR = "supervisor"
    RESEARCH = "research"
    BENEFITS_ANALYST = "benefits_analyst"
    RISKS_ANALYST = "risks_analyst"
    CRITIC = "critic"
    WRITER = "writer"
