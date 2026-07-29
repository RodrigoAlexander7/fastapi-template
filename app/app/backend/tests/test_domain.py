from datetime import datetime, timezone

import pytest

from auth.domain.entities.user import User
from auth.domain.exceptions.auth_errors import (
    CannotDemoteSuperAdminError,
    InvalidEmailError,
    InvalidExternalIdentityError,
)
from auth.domain.value_objects.email import Email
from auth.domain.value_objects.external_identity import ExternalIdentity
from auth.domain.value_objects.role import Role


def test_email_is_normalized_and_immutable() -> None:
    email = Email("  PERSON@Example.COM ")

    assert email.value == "person@example.com"
    with pytest.raises(AttributeError):
        email.value = "other@example.com"  # type: ignore[misc]


@pytest.mark.parametrize("value", ["", "invalid", "person@", "person @example.com"])
def test_email_rejects_invalid_values(value: str) -> None:
    with pytest.raises(InvalidEmailError):
        Email(value)


def test_external_identity_normalizes_provider() -> None:
    assert ExternalIdentity(" Google ", " subject-123 ") == ExternalIdentity("google", "subject-123")


def test_external_identity_requires_provider_and_subject() -> None:
    with pytest.raises(InvalidExternalIdentityError):
        ExternalIdentity("google", " ")


def test_user_creation_and_profile_update_normalize_names() -> None:
    created_at = datetime(2026, 7, 12, tzinfo=timezone.utc)
    updated_at = datetime(2026, 7, 13, tzinfo=timezone.utc)
    user = User.create(email=Email("person@example.com"), name=" Ana ", last_name=" ", now=created_at)

    user.update_profile(name=" Maria ", last_name=" Lopez ", now=updated_at)

    assert (user.name, user.last_name, user.created_at, user.updated_at) == (
        "Maria",
        "Lopez",
        created_at,
        updated_at,
    )


def test_superadmin_cannot_be_demoted() -> None:
    user = User.create(email=Email("owner@example.com"), role=Role.SUPERADMIN, now=datetime.now(timezone.utc))

    with pytest.raises(CannotDemoteSuperAdminError):
        user.change_role(role=Role.ADMIN, now=datetime.now(timezone.utc))
