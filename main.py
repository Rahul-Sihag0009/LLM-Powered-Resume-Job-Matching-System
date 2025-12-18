from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import routes_health, routes_resume, routes_job, routes_match
from app.utils.config import get_settings
from app.utils.logging import configure_logging
from app.db.session import get_engine
from app.db.base import Base


def create_app() -> FastAPI:
    """
    Application factory for the FastAPI app.

    Loads configuration, configures logging, and registers routes.
    """
    settings = get_settings()
    configure_logging()

    app = FastAPI(
        title=settings.app_name,
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS (open by default for demo; tighten in production)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Initialize database schema
    engine = get_engine()
    Base.metadata.create_all(bind=engine)

    # Routers. Use root-level paths to match the required API contract.
    app.include_router(routes_health.router, tags=["health"])
    app.include_router(routes_resume.router, tags=["resume"])
    app.include_router(routes_job.router, tags=["job"])
    app.include_router(routes_match.router, tags=["match"])

    return app


app = create_app()


