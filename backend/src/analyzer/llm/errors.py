class LLMError(Exception):
    """Base class for all LLM layer errors."""


class LLMConfigError(LLMError):
    """Something is missing in the configuration (API key, model name)."""


class StructuredOutputError(LLMError):
    """The model never produced valid output, even after repair attempts."""

    def __init__(self, agent: str, schema_name: str, attempts: int, last_error: str) -> None:
        self.agent = agent
        self.schema_name = schema_name
        self.attempts = attempts
        self.last_error = last_error
        super().__init__(
            f"Agent '{agent}' failed to produce valid {schema_name} "
            f"after {attempts} attempt(s). Last error: {last_error}"
        )
