from dataclasses import dataclass
from datetime import datetime
from uuid import UUID, uuid4

from auth.domain.exceptions.auth_errors import CannotDemoteSuperAdminError
from auth.domain.value_objects.email import Email
from auth.domain.value_objects.role import Role


@dataclass
class User:
    """A user account. Authentication-provider details stay outside this entity."""

    user_id: UUID
    email: Email
    role: Role
    name: str | None
    last_name: str | None
    created_at: datetime
    updated_at: datetime

    @classmethod
    def create(
        cls,
        *,
        email: Email,
        role: Role = Role.USER,
        name: str | None = None,
        last_name: str | None = None,
        now: datetime,
    ) -> "User":
        normalized_name, normalized_last_name = cls._normalize_names(name, last_name)
        return cls(
            user_id=uuid4(),
            email=email,
            role=role,
            name=normalized_name,
            last_name=normalized_last_name,
            created_at=now,
            updated_at=now,
        )

    def update_profile(
        self, *, name: str | None, last_name: str | None, now: datetime
    ) -> None:
        self.name, self.last_name = self._normalize_names(name, last_name)
        self.updated_at = now

    def update_email(self, *, email: Email, now: datetime) -> None:
        self.email = email
        self.updated_at = now

    def change_role(self, *, role: Role, now: datetime) -> None:
        if self.role is Role.SUPERADMIN and role is not Role.SUPERADMIN:
            raise CannotDemoteSuperAdminError("A superadmin cannot be demoted.")
        self.role = role
        self.updated_at = now

    @staticmethod
    def _normalize_names(name: str | None, last_name: str | None) -> tuple[str | None, str | None]:
        return (
            name.strip() or None if isinstance(name, str) else None,
            last_name.strip() or None if isinstance(last_name, str) else None,
        )
