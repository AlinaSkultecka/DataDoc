"""DataDoc REST API application."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.schemas.health import (
    HealthResponse,
    ErrorResponse,
)

from backend.api.hardening import (
    cors_origins,
    install_handlers,
)

from backend.api.routers.admin_users import router as admin_users_router
from backend.api.routers.auth import router as auth_router
from backend.api.routers.health import router as health_router
from backend.api.routers.research import router as research_router
from backend.api.routers.articles import router as articles_router
from backend.api.routers.ingestion import router as ingestion_router
from backend.api.routers.statistics import router as statistics_router

from backend.security.rate_limit import (
    SlidingWindowRateLimiter,
)


def create_app() -> FastAPI:
    """Create and configure the DataDoc REST API."""

    app = FastAPI(
        title="DataDoc API",
        description=(
            "An evidence-based scientific research assistant "
            "powered by retrieval-augmented generation, "
            "LangGraph and scientific literature."
        ),
        version="0.1.0",
    )

    # Application-level login rate limiter.
    app.state.login_rate_limiter = (
        SlidingWindowRateLimiter(
            max_attempts=10,
            window_seconds=60,
            max_keys=10_000,
        )
    )

    # HTTP error handlers and request logging.
    install_handlers(app)

    # Browser cross-origin access configuration.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins(),
        allow_credentials=True,
        allow_methods=[
            "GET",
            "POST",
            "PATCH",
            "OPTIONS",
        ],
        allow_headers=[
            "Accept",
            "Content-Type",
        ],
        expose_headers=[
            "X-Request-ID",
            "Retry-After",
        ],
    )

    # Authentication endpoints.
    app.include_router(auth_router)
    app.include_router(admin_users_router)

    # Scientific research endpoints.
    app.include_router(
        research_router,
        responses={
            500: {
                "model": ErrorResponse,
                "description": "Research failed",
            },
        },
    )

    # Article registry endpoints.
    app.include_router(
        articles_router,
        responses={
            500: {
                "model": ErrorResponse,
                "description": "Article lookup failed",
            },
        },
    )

    # Article ingestion endpoints.
    app.include_router(
        ingestion_router,
        responses={
            code: {
                "model": ErrorResponse,
                "description": description,
            }
            for code, description in {
                401: "Authentication required",
                409: "Ingestion busy",
                500: "Ingestion failed",
                502: "Provider unavailable",
                503: "Ingestion disabled",
            }.items()
        },
    )

    # System statistics endpoints.
    app.include_router(
        statistics_router,
        responses={
            500: {
                "model": ErrorResponse,
                "description": "Statistics failed",
            },
        },
    )

    # Health monitoring endpoints.
    app.include_router(health_router)

    @app.get("/", tags=["Application"])
    def root() -> dict[str, str]:

        return {
            "name": "DataDoc API",
            "version": app.version,
            "documentation": "/docs",
        }

    @app.get(
        "/health",
        tags=["Health"],
        response_model=HealthResponse,
    )
    def health_check() -> dict[str, str]:

        return {
            "status": "healthy",
        }

    return app


app = create_app()
