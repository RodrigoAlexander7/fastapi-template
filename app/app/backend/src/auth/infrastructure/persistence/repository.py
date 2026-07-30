from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from auth.domain.entities.user import User
from auth.domain.value_objects.email import Email
from auth.domain.value_objects.external_identity import ExternalIdentity
from auth.infrastructure.persistence.models import ExternalIdentityModel, UserModel


class SQLAlchemyUserRepository:
    """SQLAlchemy 2.0 implementation of the application UserRepository port."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_id(self, user_id: UUID) -> User | None:
        model = await self._session.get(UserModel, user_id)
        return _to_domain(model) if model else None

    async def get_by_email(self, email: Email) -> User | None:
        model = await self._session.scalar(select(UserModel).where(UserModel.email == email.value))
        return _to_domain(model) if model else None

    async def get_by_external_identity(self, identity: ExternalIdentity) -> User | None:
        statement = (
            select(UserModel)
            .join(ExternalIdentityModel, ExternalIdentityModel.user_id == UserModel.id)
            .where(
                ExternalIdentityModel.provider == identity.provider,
                ExternalIdentityModel.subject == identity.subject,
            )
        )
        model = await self._session.scalar(statement)
        return _to_domain(model) if model else None

    async def save(self, user: User) -> None:
        model = await self._session.get(UserModel, user.user_id)
        if model is None:
            self._session.add(_to_model(user))
        else:
            model.email = user.email.value
            model.role = user.role
            model.name = user.name
            model.last_name = user.last_name
            model.updated_at = user.updated_at
        await self._session.flush()

    async def link_external_identity(self, *, user_id: UUID, identity: ExternalIdentity) -> None:
        self._session.add(
            ExternalIdentityModel(user_id=user_id, provider=identity.provider, subject=identity.subject)
        )
        await self._session.flush()

    async def list_all(self) -> list[User]:
        result = await self._session.scalars(select(UserModel).order_by(UserModel.created_at))
        models = result.all()
        return [_to_domain(model) for model in models]


def _to_domain(model: UserModel) -> User:
    return User(
        user_id=model.id,
        email=Email(model.email),
        role=model.role,
        name=model.name,
        last_name=model.last_name,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def _to_model(user: User) -> UserModel:
    return UserModel(
        id=user.user_id,
        email=user.email.value,
        role=user.role,
        name=user.name,
        last_name=user.last_name,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )
