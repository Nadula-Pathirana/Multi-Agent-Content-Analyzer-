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
