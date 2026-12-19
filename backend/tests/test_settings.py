from analyzer.config.settings import Settings
from analyzer.models import AgentName


def test_settings_read_from_env(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "test-groq-key")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")

    settings = Settings(_env_file=None)

    assert settings.groq_api_key.get_secret_value() == "test-groq-key"
    assert settings.log_level == "DEBUG"


def test_secrets_are_hidden_when_printed(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "super-secret-value")

    settings = Settings(_env_file=None)

    assert "super-secret-value" not in repr(settings)
    assert "super-secret-value" not in str(settings)


def test_model_for_uses_default_then_override(monkeypatch) -> None:
    monkeypatch.delenv("MODEL_CRITIC", raising=False)
    settings = Settings(_env_file=None, model_default="model-a", model_critic="model-b")

    assert settings.model_for(AgentName.RESEARCH) == "model-a"
    assert settings.model_for(AgentName.CRITIC) == "model-b"


def test_both_analysts_share_the_analyst_model() -> None:
    settings = Settings(_env_file=None, model_default="model-a", model_analyst="model-c")

    assert settings.model_for(AgentName.BENEFITS_ANALYST) == "model-c"
    assert settings.model_for(AgentName.RISKS_ANALYST) == "model-c"


def test_reasoning_effort_defaults_to_none_with_overrides() -> None:
    settings = Settings(
        _env_file=None, reasoning_effort_default="none", reasoning_effort_writer="low"
    )

    assert settings.reasoning_effort_for(AgentName.RESEARCH) == "none"
    assert settings.reasoning_effort_for(AgentName.WRITER) == "low"
