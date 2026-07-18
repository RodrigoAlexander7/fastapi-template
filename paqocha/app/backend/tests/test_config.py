import pytest

from config import ConfigurationError, Settings


def valid_environment() -> dict[str, str]:
    return {
        "SUPERADMIN_EMAIL": "owner@example.com",
        "DATABASE_URL": "postgresql+psycopg://user:pass@localhost/database",
        "GOOGLE_CLIENT_ID": "client-id",
        "GOOGLE_CLIENT_SECRET": "client-secret",
        "GOOGLE_REDIRECT_URI": "http://localhost:8000/auth/google/callback",
        "JWT_SECRET_KEY": "a-long-random-secret-with-at-least-32-characters",
    }


def test_settings_reads_the_superadmin_email() -> None:
    environment = valid_environment()
    environment["SUPERADMIN_EMAIL"] = " owner@example.com "
    settings = Settings.from_environment(environment)

    assert settings.superadmin_email == "owner@example.com"
    assert settings.frontend_url == "http://localhost:3000"
    assert settings.cookie_secure is False


def test_settings_reads_cookie_settings() -> None:
    environment = valid_environment()
    environment.update({"COOKIE_SECURE": "true", "COOKIE_DOMAIN": ".example.com"})

    settings = Settings.from_environment(environment)

    assert settings.cookie_secure is True
    assert settings.cookie_domain == ".example.com"


def test_settings_requires_the_superadmin_email() -> None:
    with pytest.raises(ConfigurationError, match="SUPERADMIN_EMAIL"):
        Settings.from_environment({})
