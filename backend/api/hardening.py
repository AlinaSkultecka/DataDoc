"""HTTP security, error handling and request logging."""

import json
import logging

from time import perf_counter
from uuid import uuid4

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from starlette.exceptions import HTTPException

from backend.security.origins import get_cors_origins


logger = logging.getLogger("datadoc.api")
logger.setLevel(logging.INFO)


def cors_origins() -> list[str]:
    """Return validated CORS origins."""

    return get_cors_origins()


def install_handlers(app):
    """Install HTTP error handlers and middleware."""

    @app.exception_handler(HTTPException)
    async def http_error(request, exc):

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "detail": exc.detail,
            },
            headers=exc.headers,
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error(request, exc):

        # Never echo submitted values or exception context.
        return JSONResponse(
            status_code=422,
            content={
                "detail": [
                    {
                        "loc": list(error["loc"]),
                        "type": error["type"],
                        "msg": "Invalid request value",
                    }
                    for error in exc.errors()
                ],
            },
        )

    @app.middleware("http")
    async def request_logging(
        request: Request,
        call_next,
    ):

        request_id = uuid4().hex

        request.state.request_id = request_id

        started = perf_counter()

        try:
            response = await call_next(request)

        except Exception:

            logger.error(
                "Unhandled request failure request_id=%s",
                request_id,
            )

            response = JSONResponse(
                status_code=500,
                content={
                    "detail": "Internal server error.",
                },
            )

        response.headers["X-Request-ID"] = request_id

        # Prevent caching of API responses containing
        # authentication or protected application data.
        path = request.url.path

        if (
            path == "/api/v1"
            or path.startswith("/api/v1/")
        ):
            response.headers["Cache-Control"] = "no-store"

        # Prevent browsers from guessing response content types.
        response.headers["X-Content-Type-Options"] = "nosniff"

        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        if path.startswith("/health"):
            response.headers["Cache-Control"] = "no-store"

        route = request.scope.get("route")

        logger.info(
            json.dumps({
                "event": "http_request",
                "request_id": request_id,
                "method": request.method,
                "route": getattr(
                    route,
                    "path",
                    "unmatched",
                ),
                "status": response.status_code,
                "duration_ms": round(
                    (perf_counter() - started) * 1000,
                    2,
                ),
            })
        )

        return response
