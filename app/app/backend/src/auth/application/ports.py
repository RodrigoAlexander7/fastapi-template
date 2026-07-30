from typing import Protocol
from uuid import UUID

from auth.domain.entities.user import User
from auth.domain.value_objects.email import Email
from auth.domain.value_objects.external_identity import ExternalIdentity

# Protocol is like an interface
class UserRepository(Protocol):
    async def get_by_id(self, user_id: UUID) -> User | None: ...

    async def get_by_email(self, email: Email) -> User | None: ...

    async def get_by_external_identity(self, identity: ExternalIdentity) -> User | None: ...

    async def save(self, user: User) -> None: ...

    async def link_external_identity(self, *, user_id: UUID, identity: ExternalIdentity) -> None: ...

    async def list_all(self) -> list[User]: ...


class AccessTokenIssuer(Protocol):
    """Issues an application session token for an authenticated user."""

    def issue(self, user: User) -> str: ...
