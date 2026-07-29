from datetime import datetime, timezone

import pytest

from auth.application.dtos import (
    ChangeUserRoleInput,
    RegisterUserInput,
    SignInWithOAuthInput,
    VerifiedOAuthIdentity,
)
from auth.application.exceptions import (
    EmailAlreadyLinkedError,
    SuperAdminRoleAssignmentError,
    UnauthorizedRoleChangeError,
    UnauthorizedUserListError,
    UnverifiedOAuthEmailError,
    UserAlreadyExistsError,
)
from auth.application.use_cases import (
    ChangeUserRoleUseCase,
    ListUsersUseCase,
    RegisterUserUseCase,
    SignInWithOAuthUseCase,
)
from auth.domain.entities.user import User
from auth.domain.value_objects.email import Email
from auth.domain.value_objects.external_identity import ExternalIdentity
from auth.domain.value_objects.role import Role


NOW = datetime(2026, 7, 12, tzinfo=timezone.utc)


class InMemoryUserRepository:
    def __init__(self) -> None:
        self.users: dict[str, User] = {}
        self.identities: dict[ExternalIdentity, User] = {}

    def get_by_email(self, email: Email) -> User | None:
        return self.users.get(email.value)

    def get_by_id(self, user_id: object) -> User | None:
        return next((user for user in self.users.values() if user.user_id == user_id), None)

    def get_by_external_identity(self, identity: ExternalIdentity) -> User | None:
        return self.identities.get(identity)

    def save(self, user: User) -> None:
        self.users[user.email.value] = user

    def link_external_identity(self, *, user_id: object, identity: ExternalIdentity) -> None:
        self.identities[identity] = next(user for user in self.users.values() if user.user_id == user_id)

    def list_all(self) -> list[User]:
        return list(self.users.values())


class FakeAccessTokenIssuer:
    def issue(self, user: User) -> str:
        return f"token-for-{user.user_id}"


def test_register_user_saves_and_returns_plain_output() -> None:
    repository = InMemoryUserRepository()
    result = RegisterUserUseCase(repository, clock=lambda: NOW).execute(
        RegisterUserInput(email="PERSON@example.com", name="Ana", last_name="Lopez")
    )

    assert result.email == "person@example.com"
    assert result.name == "Ana"
    assert result.is_new is True
    assert repository.get_by_email(Email("person@example.com")) is not None


def test_register_user_rejects_duplicate_email() -> None:
    repository = InMemoryUserRepository()
    use_case = RegisterUserUseCase(repository, clock=lambda: NOW)
    use_case.execute(RegisterUserInput(email="person@example.com"))

    with pytest.raises(UserAlreadyExistsError):
        use_case.execute(RegisterUserInput(email="PERSON@example.com"))


def test_oauth_sign_in_creates_and_links_a_user() -> None:
    repository = InMemoryUserRepository()
    identity = VerifiedOAuthIdentity("google", "google-subject", "person@example.com", True, "Ana", "Lopez")
    use_case = SignInWithOAuthUseCase(
        repository, FakeAccessTokenIssuer(), "owner@example.com", clock=lambda: NOW
    )

    result = use_case.execute(SignInWithOAuthInput(identity))

    assert result.user.is_new is True
    assert result.access_token.startswith("token-for-")
    assert repository.get_by_external_identity(ExternalIdentity("google", "google-subject")) is not None


def test_oauth_sign_in_returns_existing_user() -> None:
    repository = InMemoryUserRepository()
    identity = VerifiedOAuthIdentity("google", "google-subject", "person@example.com", True)
    use_case = SignInWithOAuthUseCase(
        repository, FakeAccessTokenIssuer(), "owner@example.com", clock=lambda: NOW
    )
    use_case.execute(SignInWithOAuthInput(identity))

    result = use_case.execute(SignInWithOAuthInput(identity))

    assert result.user.is_new is False
    assert len(repository.users) == 1


def test_oauth_sign_in_rejects_an_unverified_email() -> None:
    identity = VerifiedOAuthIdentity("google", "subject", "person@example.com", False)
    use_case = SignInWithOAuthUseCase(
        InMemoryUserRepository(), FakeAccessTokenIssuer(), "owner@example.com", clock=lambda: NOW
    )

    with pytest.raises(UnverifiedOAuthEmailError):
        use_case.execute(SignInWithOAuthInput(identity))


def test_oauth_sign_in_does_not_automatically_link_an_existing_email() -> None:
    repository = InMemoryUserRepository()
    RegisterUserUseCase(repository, clock=lambda: NOW).execute(RegisterUserInput(email="person@example.com"))
    identity = VerifiedOAuthIdentity("google", "subject", "person@example.com", True)
    use_case = SignInWithOAuthUseCase(
        repository, FakeAccessTokenIssuer(), "owner@example.com", clock=lambda: NOW
    )

    with pytest.raises(EmailAlreadyLinkedError):
        use_case.execute(SignInWithOAuthInput(identity))


def test_configured_email_becomes_superadmin_on_first_google_login() -> None:
    repository = InMemoryUserRepository()
    identity = VerifiedOAuthIdentity("google", "owner-subject", "owner@example.com", True)

    result = SignInWithOAuthUseCase(
        repository, FakeAccessTokenIssuer(), "OWNER@example.com", clock=lambda: NOW
    ).execute(
        SignInWithOAuthInput(identity)
    )

    assert result.user.role is Role.SUPERADMIN


def test_superadmin_can_promote_a_user_to_admin() -> None:
    repository = InMemoryUserRepository()
    superadmin = User.create(email=Email("owner@example.com"), role=Role.SUPERADMIN, now=NOW)
    user = User.create(email=Email("user@example.com"), now=NOW)
    repository.save(superadmin)
    repository.save(user)

    result = ChangeUserRoleUseCase(repository, clock=lambda: NOW).execute(
        ChangeUserRoleInput(superadmin.user_id, user.user_id, Role.ADMIN)
    )

    assert result.role is Role.ADMIN


def test_admin_cannot_change_roles() -> None:
    repository = InMemoryUserRepository()
    admin = User.create(email=Email("admin@example.com"), role=Role.ADMIN, now=NOW)
    user = User.create(email=Email("user@example.com"), now=NOW)
    repository.save(admin)
    repository.save(user)

    with pytest.raises(UnauthorizedRoleChangeError):
        ChangeUserRoleUseCase(repository, clock=lambda: NOW).execute(
            ChangeUserRoleInput(admin.user_id, user.user_id, Role.USER)
        )


def test_superadmin_role_cannot_be_granted() -> None:
    repository = InMemoryUserRepository()
    superadmin = User.create(email=Email("owner@example.com"), role=Role.SUPERADMIN, now=NOW)
    user = User.create(email=Email("user@example.com"), now=NOW)
    repository.save(superadmin)
    repository.save(user)

    with pytest.raises(SuperAdminRoleAssignmentError):
        ChangeUserRoleUseCase(repository, clock=lambda: NOW).execute(
            ChangeUserRoleInput(superadmin.user_id, user.user_id, Role.SUPERADMIN)
        )


def test_admin_can_list_users() -> None:
    repository = InMemoryUserRepository()
    admin = User.create(email=Email("admin@example.com"), role=Role.ADMIN, now=NOW)
    user = User.create(email=Email("user@example.com"), now=NOW)
    repository.save(admin)
    repository.save(user)

    result = ListUsersUseCase(repository).execute(admin.user_id)

    assert [item.email for item in result] == ["admin@example.com", "user@example.com"]


def test_regular_user_cannot_list_users() -> None:
    repository = InMemoryUserRepository()
    user = User.create(email=Email("user@example.com"), now=NOW)
    repository.save(user)

    with pytest.raises(UnauthorizedUserListError):
        ListUsersUseCase(repository).execute(user.user_id)
