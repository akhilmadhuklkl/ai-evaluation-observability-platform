from app.config import Settings


def test_settings_have_local_free_defaults() -> None:
    settings = Settings()

    assert settings.environment == "development"
    assert settings.database_url.startswith("sqlite:")
    assert settings.phoenix_enabled is False
    assert settings.ollama_base_url == "http://localhost:11434"


def test_settings_accept_environment_overrides(monkeypatch) -> None:
    monkeypatch.setenv("PHOENIX_ENABLED", "true")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")

    settings = Settings()

    assert settings.phoenix_enabled is True
    assert settings.log_level == "DEBUG"
