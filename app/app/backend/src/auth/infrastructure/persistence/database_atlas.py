from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase


def create_atlas_client_and_db(mongo_url: str, db_name: str) -> tuple[AsyncIOMotorClient, AsyncIOMotorDatabase]:
    client = AsyncIOMotorClient(mongo_url)
    db = client[db_name]
    return client, db


async def init_atlas_indexes(db: AsyncIOMotorDatabase) -> None:
    """Ensure indexes exist for user queries and unique constraints."""
    users_collection = db["users"]
    await users_collection.create_index("email", unique=True)
    await users_collection.create_index(
        [("external_identities.provider", 1), ("external_identities.subject", 1)],
        unique=True,
        sparse=True,
    )
