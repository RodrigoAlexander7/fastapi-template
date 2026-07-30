from datetime import datetime, timezone

import jwt
import pytest
from auth.domain.entities.user import User
from auth.domain.value_objects.email import Email
from auth.domain.value_objects.external_identity import ExternalIdentity
from auth.domain.value_objects.role import Role
from auth.infrastructure.persistence.database import Base, create_engine_and_session_factory
from auth.infrastructure.persistence.repository import SQLAlchemyUserRepository
from auth.infrastructure.security.jwt_tokens import (
    InvalidAccessTokenError,
    PyJWTAccessTokenIssuer,
    PyJWTAccessTokenVerifier,
)


@pytest.mark.asyncio
async def test_sqlalchemy_repository_persists_users_and_external_identities() -> None:
    engine, session_factory = create_engine_and_session_factory("sqlite://")
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
    now = datetime(2026, 7, 12, tzinfo=timezone.utc)
    user = User.create(email=Email("person@example.com"), name="Ana", now=now)
    identity = ExternalIdentity("google", "google-subject")

    async with session_factory() as session:
        repository = SQLAlchemyUserRepository(session)
        await repository.save(user)
        await repository.link_external_identity(user_id=user.user_id, identity=identity)
        await session.commit()

    async with session_factory() as session:
        repository = SQLAlchemyUserRepository(session)
        found_by_email = await repository.get_by_email(Email("person@example.com"))
        found_by_identity = await repository.get_by_external_identity(identity)

        assert found_by_email is not None
        assert found_by_email.user_id == user.user_id
        assert found_by_email.email == user.email
        assert found_by_email.name == "Ana"
        assert found_by_identity is not None
        assert found_by_identity.user_id == user.user_id


def test_pyjwt_issuer_includes_user_identity_and_role() -> None:
    user = User.create(
        email=Email("admin@example.com"), role=Role.ADMIN, now=datetime.now(timezone.utc)
    )
    secret_key = "test-secret-that-is-at-least-thirty-two-bytes"
    token = PyJWTAccessTokenIssuer(secret_key=secret_key, expiration_minutes=60).issue(user)

    claims = jwt.decode(token, secret_key, algorithms=["HS256"])

    assert claims["sub"] == str(user.user_id)
    assert claims["role"] == "admin"


def test_pyjwt_verifier_returns_the_token_subject() -> None:
    user = User.create(email=Email("person@example.com"), now=datetime.now(timezone.utc))
    secret_key = "test-secret-that-is-at-least-thirty-two-bytes"
    token = PyJWTAccessTokenIssuer(secret_key=secret_key, expiration_minutes=60).issue(user)

    assert PyJWTAccessTokenVerifier(secret_key=secret_key).subject(token) == user.user_id

    with pytest.raises(InvalidAccessTokenError):
        PyJWTAccessTokenVerifier(secret_key="another-valid-test-secret-key-value").subject(token)
