from collections.abc import Callable
from datetime import datetime, timezone
from uuid import UUID

from auth.application.dtos import (
    AuthenticatedUserOutput,
    ChangeUserRoleInput,
    RegisterUserInput,
    SignInWithOAuthInput,
    UserOutput,
)
from auth.application.exceptions import (
    EmailAlreadyLinkedError,
    SuperAdminRoleAssignmentError,
    UnauthorizedRoleChangeError,
    UnverifiedOAuthEmailError,
    UserNotFoundError,
    UserAlreadyExistsError,
    UnauthorizedUserListError,
)
from auth.application.ports import AccessTokenIssuer, UserRepository
from auth.domain.entities.user import User
from auth.domain.value_objects.email import Email
from auth.domain.value_objects.external_identity import ExternalIdentity
from auth.domain.value_objects.role import Role


class RegisterUserUseCase:
    def __init__(self, repository: UserRepository, clock: Callable[[], datetime] | None = None):
        self._repository = repository
        self._clock = clock or (lambda: datetime.now(timezone.utc))

    async def execute(self, data: RegisterUserInput) -> UserOutput:
        email = Email(data.email)
        if await self._repository.get_by_email(email) is not None:
            raise UserAlreadyExistsError("A user with this email already exists.")

        user = User.create(email=email, name=data.name, last_name=data.last_name, now=self._clock())
        await self._repository.save(user)
        return _to_output(user, is_new=True)


class SignInWithOAuthUseCase:
    def __init__(
        self,
        repository: UserRepository,
        token_issuer: AccessTokenIssuer,
        superadmin_email: str,
        clock: Callable[[], datetime] | None = None,
    ):
        self._repository = repository
        self._token_issuer = token_issuer
        self._superadmin_email = Email(superadmin_email)
        self._clock = clock or (lambda: datetime.now(timezone.utc))

    async def execute(self, data: SignInWithOAuthInput) -> AuthenticatedUserOutput:
        claims = data.identity
        if not claims.email_verified:
            raise UnverifiedOAuthEmailError("OAuth provider did not verify the email address.")

        identity = ExternalIdentity(provider=claims.provider, subject=claims.subject)
        existing_user = await self._repository.get_by_external_identity(identity)
        if existing_user is not None:
            return _to_authenticated_output(existing_user, is_new=False, token_issuer=self._token_issuer)

        email = Email(claims.email)
        if await self._repository.get_by_email(email) is not None:
            raise EmailAlreadyLinkedError("This email belongs to an existing account.")

        role = Role.SUPERADMIN if email == self._superadmin_email else Role.USER
        user = User.create(
            email=email,
            role=role,
            name=claims.name,
            last_name=claims.last_name,
            now=self._clock(),
        )
        await self._repository.save(user)
        await self._repository.link_external_identity(user_id=user.user_id, identity=identity)
        return _to_authenticated_output(user, is_new=True, token_issuer=self._token_issuer)


class ChangeUserRoleUseCase:
    """Allows the bootstrap superadmin to manage user and admin roles."""

    def __init__(self, repository: UserRepository, clock: Callable[[], datetime] | None = None):
        self._repository = repository
        self._clock = clock or (lambda: datetime.now(timezone.utc))

    async def execute(self, data: ChangeUserRoleInput) -> UserOutput:
        actor = await self._repository.get_by_id(data.actor_user_id)
        if actor is None:
            raise UserNotFoundError("The acting user does not exist.")
        if actor.role is not Role.SUPERADMIN:
            raise UnauthorizedRoleChangeError("Only a superadmin can manage roles.")
        if data.role is Role.SUPERADMIN:
            raise SuperAdminRoleAssignmentError("The superadmin role is reserved for bootstrap.")

        target = await self._repository.get_by_id(data.target_user_id)
        if target is None:
            raise UserNotFoundError("The target user does not exist.")
        target.change_role(role=data.role, now=self._clock())
        await self._repository.save(target)
        return _to_output(target, is_new=False)


class ListUsersUseCase:
    """Returns users only to staff accounts."""

    def __init__(self, repository: UserRepository):
        self._repository = repository

    async def execute(self, actor_user_id: UUID) -> list[UserOutput]:
        actor = await self._repository.get_by_id(actor_user_id)
        if actor is None:
            raise UserNotFoundError("The acting user does not exist.")
        if actor.role is Role.USER:
            raise UnauthorizedUserListError("Only staff can list users.")
        return [_to_output(user, is_new=False) for user in await self._repository.list_all()]


def _to_output(user: User, *, is_new: bool) -> UserOutput:
    return UserOutput(
        user_id=user.user_id,
        email=user.email.value,
        role=user.role,
        name=user.name,
        last_name=user.last_name,
        is_new=is_new,
    )


def _to_authenticated_output(
    user: User, *, is_new: bool, token_issuer: AccessTokenIssuer
) -> AuthenticatedUserOutput:
    return AuthenticatedUserOutput(
        user=_to_output(user, is_new=is_new),
        access_token=token_issuer.issue(user),
    )
