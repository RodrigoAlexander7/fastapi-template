"""Application configuration, loaded at the system boundary."""

import os
from dataclasses import dataclass
from typing import Mapping


class ConfigurationError(ValueError):
    """Raised when a required deployment setting is missing."""


@dataclass(frozen=True)
class Settings:
    """Values supplied by the deployment environment, not by the domain."""

    superadmin_email: str
    database_url: str
    google_client_id: str
    google_client_secret: str
    google_redirect_uri: str
    jwt_secret_key: str
    jwt_expiration_minutes: int
    frontend_url: str
    cookie_secure: bool
    cookie_domain: str | None
    persistence_type: str
    mongo_url: str
    mongo_db_name: str

    @classmethod
    def from_environment(cls, environment: Mapping[str, str] | None = None) -> "Settings":
        environment = environment or os.environ
        required_names = (
            "SUPERADMIN_EMAIL",
            "DATABASE_URL",
            "GOOGLE_CLIENT_ID",
            "GOOGLE_CLIENT_SECRET",
            "GOOGLE_REDIRECT_URI",
            "JWT_SECRET_KEY",
        )
        values = {name: environment.get(name, "").strip() for name in required_names}
        missing = [name for name, value in values.items() if not value]
        if missing:
            raise ConfigurationError(f"Missing required configuration: {', '.join(missing)}.")
        if len(values["JWT_SECRET_KEY"]) < 32:
            raise ConfigurationError("JWT_SECRET_KEY must contain at least 32 characters.")
        try:
            jwt_expiration_minutes = int(environment.get("JWT_EXPIRATION_MINUTES", "60"))
        except ValueError as error:
            raise ConfigurationError("JWT_EXPIRATION_MINUTES must be an integer.") from error
        if jwt_expiration_minutes <= 0:
            raise ConfigurationError("JWT_EXPIRATION_MINUTES must be positive.")
        cookie_secure = _read_bool(environment.get("COOKIE_SECURE", "false"), "COOKIE_SECURE")
        cookie_domain = environment.get("COOKIE_DOMAIN", "").strip() or None

        persistence_type = environment.get("PERSISTENCE_TYPE", "sql").strip().lower()
        if persistence_type not in {"sql", "atlas"}:
            raise ConfigurationError("PERSISTENCE_TYPE must be either 'sql' or 'atlas'.")

        mongo_url = environment.get("MONGO_URL", "").strip()
        mongo_db_name = environment.get("MONGO_DB_NAME", "paqocha").strip() or "paqocha"

        if persistence_type == "atlas" and not mongo_url:
            raise ConfigurationError("MONGO_URL is required when PERSISTENCE_TYPE is 'atlas'.")


        return cls(
            superadmin_email=values["SUPERADMIN_EMAIL"],
            database_url=values["DATABASE_URL"],
            google_client_id=values["GOOGLE_CLIENT_ID"],
            google_client_secret=values["GOOGLE_CLIENT_SECRET"],
            google_redirect_uri=values["GOOGLE_REDIRECT_URI"],
            jwt_secret_key=values["JWT_SECRET_KEY"],
            jwt_expiration_minutes=jwt_expiration_minutes,
            frontend_url=environment.get("FRONTEND_URL", "http://localhost:3000").rstrip("/"),
            cookie_secure=cookie_secure,
            cookie_domain=cookie_domain,
            persistence_type=persistence_type,
            mongo_url=mongo_url,
            mongo_db_name=mongo_db_name,
        )


def _read_bool(value: str, name: str) -> bool:
    normalized_value = value.strip().lower()
    if normalized_value in {"true", "1", "yes"}:
        return True
    if normalized_value in {"false", "0", "no"}:
        return False
    raise ConfigurationError(f"{name} must be a boolean.")
