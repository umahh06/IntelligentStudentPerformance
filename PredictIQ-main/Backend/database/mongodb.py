from typing import Optional

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorCollection, AsyncIOMotorDatabase
from pymongo import ASCENDING, DESCENDING

_client: Optional[AsyncIOMotorClient] = None
_database: Optional[AsyncIOMotorDatabase] = None


async def connect_to_mongo(uri: str, db_name: str) -> None:
    global _client, _database

    if not uri.strip():
        raise RuntimeError("MongoDB URI is empty. Check MONGODB_URI in .env.")
    if not db_name.strip():
        raise RuntimeError("MongoDB database name is empty. Check MONGODB_DB_NAME in .env.")

    client = AsyncIOMotorClient(uri, serverSelectionTimeoutMS=10_000)
    database = client[db_name]

    try:
        await database.command("ping")
    except Exception as exc:
        client.close()
        raise RuntimeError(f"Failed to connect to MongoDB at '{uri}': {exc}") from exc

    _client = client
    _database = database


async def close_mongo_connection() -> None:
    global _client, _database

    client = _client
    _client = None
    _database = None
    if client is not None:
        client.close()


def get_database() -> AsyncIOMotorDatabase:
    if _database is None:
        raise RuntimeError("MongoDB is not connected. Check startup configuration.")
    return _database


def get_users_collection() -> AsyncIOMotorCollection:
    return get_database()["users"]


def get_prediction_collection() -> AsyncIOMotorCollection:
    return get_database()["prediction_history"]


async def init_indexes() -> None:
    users_collection = get_users_collection()
    prediction_collection = get_prediction_collection()

    await users_collection.create_index(
        [("username", ASCENDING)],
        unique=True,
        name="users_username_unique",
    )
    await users_collection.create_index(
        [("email", ASCENDING)],
        unique=True,
        name="users_email_unique",
    )
    await prediction_collection.create_index(
        [("user_id", ASCENDING), ("created_at", DESCENDING)],
        name="prediction_user_created_at_idx",
    )
