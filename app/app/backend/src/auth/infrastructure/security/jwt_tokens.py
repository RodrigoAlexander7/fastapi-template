from datetime import datetime, timedelta, timezone
from uuid import UUID

import jwt

from auth.domain.entities.user import User


class PyJWTAccessTokenIssuer:
    """Signs short-lived monolith access tokens with a fixed HS256 algorithm."""

    def __init__(self, *, secret_key: str, expiration_minutes: int):
        self._secret_key = secret_key
        self._expiration = timedelta(minutes=expiration_minutes)

    def issue(self, user: User) -> str:
        now = datetime.now(timezone.utc)
        return jwt.encode(
            {
                "sub": str(user.user_id),
                "email": user.email.value,
                "role": user.role.value,
                "iat": now,
                "exp": now + self._expiration,
            },
            self._secret_key,
            algorithm="HS256",
        )


class InvalidAccessTokenError(ValueError):
    """Raised when a session token is invalid or expired."""


class PyJWTAccessTokenVerifier:
    """Verifies tokens emitted by PyJWTAccessTokenIssuer."""

    def __init__(self, *, secret_key: str):
        self._secret_key = secret_key

    def subject(self, token: str) -> UUID:
        try:
            claims = jwt.decode(
                token,
                self._secret_key,
                algorithms=["HS256"],
                options={"require": ["sub", "iat", "exp"]},
            )
            return UUID(claims["sub"])
        except (jwt.PyJWTError, KeyError, ValueError) as error:
            raise InvalidAccessTokenError("Session token is invalid or expired.") from error
