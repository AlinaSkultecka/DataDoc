from fastapi import FastAPI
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

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ],
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["*"],
    )

    # Register API routers.
    app.include_router(research_router)
    app.include_router(articles_router)
    app.include_router(ingestion_router)
    app.include_router(statistics_router)

    @app.get("/", tags=["Application"])
    def root() -> dict[str, str]:

        return {
            "name": "DataDoc API",
            "version": app.version,
            "documentation": "/docs",
        }

    @app.get("/health", tags=["Health"])
    def health_check() -> dict[str, str]:

        return {
            "status": "healthy",
        }

    return app


app = create_app()
