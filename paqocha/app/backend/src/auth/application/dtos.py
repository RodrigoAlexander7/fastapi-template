from dataclasses import dataclass
from uuid import UUID

from auth.domain.value_objects.role import Role

@dataclass(frozen=True)
class RegisterUserInput:
    email: str
    name: str | None = None
    last_name: str | None = None


@dataclass(frozen=True)
class SignInWithOAuthInput:
    identity: "VerifiedOAuthIdentity"


@dataclass(frozen=True)
class ChangeUserRoleInput:
    actor_user_id: UUID
    target_user_id: UUID
    role: Role


@dataclass(frozen=True)
class VerifiedOAuthIdentity:
    provider: str
    subject: str
    email: str
    email_verified: bool
    name: str | None = None
    last_name: str | None = None


@dataclass(frozen=True)
class UserOutput:
    user_id: UUID
    email: str
    role: Role
    name: str | None
    last_name: str | None
    is_new: bool


@dataclass(frozen=True)
class AuthenticatedUserOutput:
    user: UserOutput
    access_token: str
    token_type: str = "bearer"
