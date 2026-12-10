from fastapi import FastAPI
from src.api.schemas.health import HealthResponse, ErrorResponse
from src.api.hardening import cors_origins, install_handlers
from src.api.routers.health import router as health_router
from fastapi.middleware.cors import CORSMiddleware

from src.api.routers.research import (
    router as research_router,
)

from src.api.routers.articles import (
    router as articles_router,
)


from src.api.routers.ingestion import router as ingestion_router
from src.api.routers.statistics import router as statistics_router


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

    install_handlers(app)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins(),
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
        expose_headers=["X-Request-ID"],
    )

    # Register API routers.
    app.include_router(research_router, responses={500: {"model": ErrorResponse, "description": "Research failed"}})
    app.include_router(articles_router, responses={500: {"model": ErrorResponse, "description": "Article lookup failed"}})
    app.include_router(ingestion_router, responses={code: {"model": ErrorResponse, "description": description} for code, description in {401: "Invalid API key", 409: "Ingestion busy", 500: "Ingestion failed", 502: "Provider unavailable", 503: "Ingestion disabled"}.items()})
    app.include_router(statistics_router, responses={500: {"model": ErrorResponse, "description": "Statistics failed"}})
    app.include_router(health_router)

    @app.get("/", tags=["Application"])
    def root() -> dict[str, str]:

        return {
            "name": "DataDoc API",
            "version": app.version,
            "documentation": "/docs",
        }

    @app.get("/health", tags=["Health"], response_model=HealthResponse)
    def health_check() -> dict[str, str]:

        return {
            "status": "healthy",
        }

    return app


app = create_app()
