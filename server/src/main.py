from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.v1.router import api_router
from src.core.exceptions import (
    ApplyMateError,
    AuthenticationError,
    DocumentParseError,
    ExternalServiceError,
    NotFoundError,
)
from src.core.logging import get_logger, setup_logging
from src.core.settings import get_settings
from src.db.mongo import close_mongo_client, ensure_indexes

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Initialize logging, storage, and DB indexes on startup; close connections on shutdown."""
    settings = get_settings()
    setup_logging(settings.LOG_LEVEL)
    settings.ensure_storage_dirs()

    try:
        ensure_indexes()
    except Exception as exc:
        logger.warning("Could not ensure MongoDB indexes on startup (continuing): %s", exc)

    logger.info("%s started in '%s' mode", settings.APP_NAME, settings.ENVIRONMENT)
    yield
    close_mongo_client()
    logger.info("%s shut down cleanly", settings.APP_NAME)


def create_app() -> FastAPI:
    """FastAPI application factory."""
    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        version="0.1.0",
        debug=settings.DEBUG,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(AuthenticationError)
    async def auth_error_handler(_req: Request, exc: AuthenticationError) -> JSONResponse:
        return JSONResponse(status_code=401, content={"error": exc.message})

    @app.exception_handler(NotFoundError)
    async def not_found_handler(_req: Request, exc: NotFoundError) -> JSONResponse:
        return JSONResponse(status_code=404, content={"error": exc.message})

    @app.exception_handler(DocumentParseError)
    async def parse_error_handler(_req: Request, exc: DocumentParseError) -> JSONResponse:
        return JSONResponse(status_code=422, content={"error": exc.message})

    @app.exception_handler(ExternalServiceError)
    async def external_error_handler(_req: Request, exc: ExternalServiceError) -> JSONResponse:
        return JSONResponse(status_code=502, content={"error": exc.message})

    @app.exception_handler(ApplyMateError)
    async def domain_error_handler(_req: Request, exc: ApplyMateError) -> JSONResponse:
        return JSONResponse(status_code=400, content={"error": exc.message})

    app.include_router(api_router, prefix=settings.API_V1_PREFIX)
    return app


app = create_app()
