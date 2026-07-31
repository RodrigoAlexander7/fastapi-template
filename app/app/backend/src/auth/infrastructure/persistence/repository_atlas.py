from datetime import datetime, timezone
from uuid import UUID

from motor.motor_asyncio import AsyncIOMotorDatabase

from auth.domain.entities.user import User
from auth.domain.value_objects.email import Email
from auth.domain.value_objects.external_identity import ExternalIdentity
from auth.domain.value_objects.role import Role


class MongoAtlasUserRepository:
    """Async MongoDB Atlas implementation of the application UserRepository port."""

    def __init__(self, db: AsyncIOMotorDatabase):
        self._collection = db["users"]

    async def get_by_id(self, user_id: UUID) -> User | None:
        doc = await self._collection.find_one({"_id": str(user_id)})
        return _to_domain(doc) if doc else None

    async def get_by_email(self, email: Email) -> User | None:
        doc = await self._collection.find_one({"email": email.value})
        return _to_domain(doc) if doc else None

    async def get_by_external_identity(self, identity: ExternalIdentity) -> User | None:
        doc = await self._collection.find_one(
            {
                "external_identities": {
                    "$elemMatch": {
                        "provider": identity.provider,
                        "subject": identity.subject,
                    }
                }
            }
        )
        return _to_domain(doc) if doc else None

    async def save(self, user: User) -> None:
        doc = _to_document(user)
        await self._collection.update_one({"_id": str(user.user_id)}, {"$set": doc}, upsert=True)

    async def link_external_identity(self, *, user_id: UUID, identity: ExternalIdentity) -> None:
        identity_doc = {"provider": identity.provider, "subject": identity.subject}
        await self._collection.update_one(
            {"_id": str(user_id)},
            {"$addToSet": {"external_identities": identity_doc}},
        )

    async def list_all(self) -> list[User]:
        cursor = self._collection.find().sort("created_at", 1)
        docs = await cursor.to_list(length=None)
        return [_to_domain(doc) for doc in docs]


def _to_domain(doc: dict) -> User:
    created_at = doc["created_at"]
    if isinstance(created_at, str):
        created_at = datetime.fromisoformat(created_at)
    if created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)

    updated_at = doc.get("updated_at")
    if isinstance(updated_at, str):
        updated_at = datetime.fromisoformat(updated_at)
    if updated_at and updated_at.tzinfo is None:
        updated_at = updated_at.replace(tzinfo=timezone.utc)

    return User(
        user_id=UUID(doc["_id"]),
        email=Email(doc["email"]),
        role=Role(doc["role"]),
        name=doc.get("name"),
        last_name=doc.get("last_name"),
        created_at=created_at,
        updated_at=updated_at,
    )


def _to_document(user: User) -> dict:
    return {
        "_id": str(user.user_id),
        "email": user.email.value,
        "role": user.role.value,
        "name": user.name,
        "last_name": user.last_name,
        "created_at": user.created_at,
        "updated_at": user.updated_at,
    }
