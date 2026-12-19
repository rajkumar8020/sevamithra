import logging
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from app.api.admin import router as admin_router
from app.api.assistant import router as assistant_router
from app.api.chat import router as chat_router
from app.api.feedback import router as feedback_router
from app.api.health import router as health_router
from app.api.plans import router as plans_router
from app.api.profile import router as profile_router
from app.api.schemes import router as schemes_router
from app.api.sms import router as sms_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.db.session import init_db
from app.rag.ingest import ensure_ingested

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Handle application startup and shutdown lifecycle."""
    configure_logging()
    init_db()
    ensure_ingested()
    settings = get_settings()
    logger.info(
        "Starting %s v%s (env=%s, llm_provider=%s)",
        settings.app_name,
        settings.app_version,
        settings.app_env,
        settings.llm_provider,
    )
    yield
    logger.info("Shutting down %s", settings.app_name)


def create_app() -> FastAPI:
    """Create and configure the FastAPI application instance."""
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description="Advisory citizen service navigator for Telangana and central schemes.",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=False,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Content-Type", "Authorization"],
    )

    @app.middleware("http")
    async def add_security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    app.include_router(health_router)
    app.include_router(profile_router)
    app.include_router(schemes_router)
    app.include_router(chat_router)
    app.include_router(plans_router)
    app.include_router(feedback_router)
    app.include_router(sms_router)
    app.include_router(assistant_router)
    app.include_router(admin_router)
    return app


app = create_app()
