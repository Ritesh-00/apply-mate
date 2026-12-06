from fastapi import APIRouter

from src.core.settings import get_settings
from src.db.mongo import get_mongo_client

router = APIRouter(tags=["health"])


@router.get("/health")
def health_check() -> dict[str, str]:
    """Return service health and MongoDB connectivity status."""
    settings = get_settings()
    mongo_status = "ok"
    try:
        get_mongo_client().admin.command("ping")
    except Exception:
        mongo_status = "unreachable"

    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
        "mongodb": mongo_status,
    }
