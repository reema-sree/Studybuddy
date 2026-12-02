from pymongo import AsyncMongoClient
from pymongo.errors import PyMongoError

from app.core.config import get_settings

_client: AsyncMongoClient | None = None


async def connect_to_mongo() -> None:
    global _client
    settings = get_settings()
    if not settings.mongodb_uri:
        # Local UI/API development can run without a configured database.
        return
    _client = AsyncMongoClient(settings.mongodb_uri, serverSelectionTimeoutMS=5000)
    try:
        await _client.admin.command("ping")
    except PyMongoError:
        await _client.close()
        _client = None
        raise


async def close_mongo_connection() -> None:
    global _client
    if _client is not None:
        await _client.close()
        _client = None


def get_database():
    if _client is None:
        return None
    return _client[get_settings().mongodb_database]
