from analyzer.config.settings import Settings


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


def test_model_for_uses_override_then_default() -> None:
    settings = Settings(_env_file=None, model_default="base-model", model_critic="critic-model")

    assert settings.model_for("critic") == "critic-model"
    assert settings.model_for("research") == "base-model"


def test_both_analysts_share_the_analyst_model() -> None:
    settings = Settings(_env_file=None, model_default="base", model_analyst="analyst-model")

    assert settings.model_for("benefits_analyst") == "analyst-model"
    assert settings.model_for("risks_analyst") == "analyst-model"
