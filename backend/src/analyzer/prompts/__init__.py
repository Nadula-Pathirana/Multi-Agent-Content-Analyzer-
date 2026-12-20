from types import ModuleType

from analyzer.prompts import benefits_analyst, critic, research, risks_analyst, supervisor, writer
from analyzer.prompts.common import prompt_hash

_MODULES: dict[str, ModuleType] = {
    "supervisor": supervisor,
    "research": research,
    "benefits_analyst": benefits_analyst,
    "risks_analyst": risks_analyst,
    "critic": critic,
    "writer": writer,
}

# Stored in every run record so a result can be tied to the prompts that made it.
PROMPT_VERSIONS: dict[str, str] = {name: module.VERSION for name, module in _MODULES.items()}


def prompt_fingerprint() -> str:
    """One hash for all current prompts (names, versions, and text)."""
    return prompt_hash(
        *(f"{name}:{module.VERSION}:{module.SYSTEM_PROMPT}" for name, module in _MODULES.items())
    )


__all__ = ["PROMPT_VERSIONS", "prompt_fingerprint"]
