from functools import lru_cache

from pymongo import ASCENDING, MongoClient
from pymongo.database import Database

from src.core.logging import get_logger
from src.core.settings import get_settings

logger = get_logger(__name__)


@lru_cache(maxsize=1)
def get_mongo_client() -> MongoClient:
    """Return a cached PyMongo client with connection pooling and fast server-selection timeout."""
    settings = get_settings()
    logger.info("Initializing MongoDB client for db='%s'", settings.MONGO_DB_NAME)
    return MongoClient(
        settings.MONGO_URI.get_secret_value(),
        serverSelectionTimeoutMS=5000,
    )


def get_database() -> Database:
    """Return the configured MongoDB database handle."""
    settings = get_settings()
    return get_mongo_client()[settings.MONGO_DB_NAME]


def close_mongo_client() -> None:
    """Close the MongoDB client cleanly during application shutdown."""
    if get_mongo_client.cache_info().currsize > 0:
        get_mongo_client().close()
        get_mongo_client.cache_clear()
        logger.info("MongoDB client closed")


def ensure_indexes(db: Database | None = None) -> None:
    """Create required unique and query indexes idempotently at startup."""
    database = db if db is not None else get_database()

    database["users"].create_index([("email", ASCENDING)], unique=True, name="uniq_user_email")
    database["resumes"].create_index([("user_id", ASCENDING)], name="idx_resume_user_id")
    database["jobs"].create_index([("job_hash", ASCENDING)], unique=True, name="uniq_job_hash")
    database["user_jobs"].create_index(
        [("user_id", ASCENDING), ("job_id", ASCENDING)],
        unique=True,
        name="uniq_user_job",
    )
    logger.info("MongoDB indexes ensured")
