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
pytestmark = pytest.mark.asyncio


class InMemoryUserRepository:
    def __init__(self) -> None:
        self.users: dict[str, User] = {}
        self.identities: dict[ExternalIdentity, User] = {}

    async def get_by_email(self, email: Email) -> User | None:
        return self.users.get(email.value)

    async def get_by_id(self, user_id: object) -> User | None:
        return next((user for user in self.users.values() if user.user_id == user_id), None)

    async def get_by_external_identity(self, identity: ExternalIdentity) -> User | None:
        return self.identities.get(identity)

    async def save(self, user: User) -> None:
        self.users[user.email.value] = user

    async def link_external_identity(self, *, user_id: object, identity: ExternalIdentity) -> None:
        self.identities[identity] = next(user for user in self.users.values() if user.user_id == user_id)

    async def list_all(self) -> list[User]:
        return list(self.users.values())


class FakeAccessTokenIssuer:
    def issue(self, user: User) -> str:
        return f"token-for-{user.user_id}"


async def test_register_user_saves_and_returns_plain_output() -> None:
    repository = InMemoryUserRepository()
    result = await RegisterUserUseCase(repository, clock=lambda: NOW).execute(
        RegisterUserInput(email="PERSON@example.com", name="Ana", last_name="Lopez")
    )

    assert result.email == "person@example.com"
    assert result.name == "Ana"
    assert result.is_new is True
    assert await repository.get_by_email(Email("person@example.com")) is not None


async def test_register_user_rejects_duplicate_email() -> None:
    repository = InMemoryUserRepository()
    use_case = RegisterUserUseCase(repository, clock=lambda: NOW)
    await use_case.execute(RegisterUserInput(email="person@example.com"))

    with pytest.raises(UserAlreadyExistsError):
        await use_case.execute(RegisterUserInput(email="PERSON@example.com"))


async def test_oauth_sign_in_creates_and_links_a_user() -> None:
    repository = InMemoryUserRepository()
    identity = VerifiedOAuthIdentity("google", "google-subject", "person@example.com", True, "Ana", "Lopez")
    use_case = SignInWithOAuthUseCase(
        repository, FakeAccessTokenIssuer(), "owner@example.com", clock=lambda: NOW
    )

    result = await use_case.execute(SignInWithOAuthInput(identity))

    assert result.user.is_new is True
    assert result.access_token.startswith("token-for-")
    assert await repository.get_by_external_identity(ExternalIdentity("google", "google-subject")) is not None


async def test_oauth_sign_in_returns_existing_user() -> None:
    repository = InMemoryUserRepository()
    identity = VerifiedOAuthIdentity("google", "google-subject", "person@example.com", True)
    use_case = SignInWithOAuthUseCase(
        repository, FakeAccessTokenIssuer(), "owner@example.com", clock=lambda: NOW
    )
    await use_case.execute(SignInWithOAuthInput(identity))

    result = await use_case.execute(SignInWithOAuthInput(identity))

    assert result.user.is_new is False
    assert len(repository.users) == 1


async def test_oauth_sign_in_rejects_an_unverified_email() -> None:
    identity = VerifiedOAuthIdentity("google", "subject", "person@example.com", False)
    use_case = SignInWithOAuthUseCase(
        InMemoryUserRepository(), FakeAccessTokenIssuer(), "owner@example.com", clock=lambda: NOW
    )

    with pytest.raises(UnverifiedOAuthEmailError):
        await use_case.execute(SignInWithOAuthInput(identity))


async def test_oauth_sign_in_does_not_automatically_link_an_existing_email() -> None:
    repository = InMemoryUserRepository()
    await RegisterUserUseCase(repository, clock=lambda: NOW).execute(RegisterUserInput(email="person@example.com"))
    identity = VerifiedOAuthIdentity("google", "subject", "person@example.com", True)
    use_case = SignInWithOAuthUseCase(
        repository, FakeAccessTokenIssuer(), "owner@example.com", clock=lambda: NOW
    )

    with pytest.raises(EmailAlreadyLinkedError):
        await use_case.execute(SignInWithOAuthInput(identity))


async def test_configured_email_becomes_superadmin_on_first_google_login() -> None:
    repository = InMemoryUserRepository()
    identity = VerifiedOAuthIdentity("google", "owner-subject", "owner@example.com", True)

    result = await SignInWithOAuthUseCase(
        repository, FakeAccessTokenIssuer(), "OWNER@example.com", clock=lambda: NOW
    ).execute(
        SignInWithOAuthInput(identity)
    )

    assert result.user.role is Role.SUPERADMIN


async def test_superadmin_can_promote_a_user_to_admin() -> None:
    repository = InMemoryUserRepository()
    superadmin = User.create(email=Email("owner@example.com"), role=Role.SUPERADMIN, now=NOW)
    user = User.create(email=Email("user@example.com"), now=NOW)
    await repository.save(superadmin)
    await repository.save(user)

    result = await ChangeUserRoleUseCase(repository, clock=lambda: NOW).execute(
        ChangeUserRoleInput(superadmin.user_id, user.user_id, Role.ADMIN)
    )

    assert result.role is Role.ADMIN


async def test_admin_cannot_change_roles() -> None:
    repository = InMemoryUserRepository()
    admin = User.create(email=Email("admin@example.com"), role=Role.ADMIN, now=NOW)
    user = User.create(email=Email("user@example.com"), now=NOW)
    await repository.save(admin)
    await repository.save(user)

    with pytest.raises(UnauthorizedRoleChangeError):
        await ChangeUserRoleUseCase(repository, clock=lambda: NOW).execute(
            ChangeUserRoleInput(admin.user_id, user.user_id, Role.USER)
        )


async def test_superadmin_role_cannot_be_granted() -> None:
    repository = InMemoryUserRepository()
    superadmin = User.create(email=Email("owner@example.com"), role=Role.SUPERADMIN, now=NOW)
    user = User.create(email=Email("user@example.com"), now=NOW)
    await repository.save(superadmin)
    await repository.save(user)

    with pytest.raises(SuperAdminRoleAssignmentError):
        await ChangeUserRoleUseCase(repository, clock=lambda: NOW).execute(
            ChangeUserRoleInput(superadmin.user_id, user.user_id, Role.SUPERADMIN)
        )


async def test_admin_can_list_users() -> None:
    repository = InMemoryUserRepository()
    admin = User.create(email=Email("admin@example.com"), role=Role.ADMIN, now=NOW)
    user = User.create(email=Email("user@example.com"), now=NOW)
    await repository.save(admin)
    await repository.save(user)

    result = await ListUsersUseCase(repository).execute(admin.user_id)

    assert [item.email for item in result] == ["admin@example.com", "user@example.com"]


async def test_regular_user_cannot_list_users() -> None:
    repository = InMemoryUserRepository()
    user = User.create(email=Email("user@example.com"), now=NOW)
    await repository.save(user)

    with pytest.raises(UnauthorizedUserListError):
        await ListUsersUseCase(repository).execute(user.user_id)
