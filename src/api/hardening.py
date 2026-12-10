import json
import logging
import os
from time import perf_counter
from uuid import uuid4
from urllib.parse import urlsplit

from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

logger = logging.getLogger("datadoc.api")
logger.setLevel(logging.INFO)


def cors_origins():
    origins = os.getenv("API_CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    result = []
    for origin in origins.split(","):
        origin = origin.strip()
        if not origin:
            continue
        parsed = urlsplit(origin)
        if (parsed.scheme not in ("http", "https") or not parsed.hostname
                or parsed.path or parsed.query or parsed.fragment or parsed.username
                or parsed.password or "*" in origin):
            raise ValueError("Invalid CORS origin")
        result.append(origin)
    return result


def install_handlers(app):
    @app.exception_handler(HTTPException)
    async def http_error(request, exc):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail}, headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request, exc):
        # Do not echo submitted values or exception context.
        return JSONResponse(status_code=422, content={"detail": [
            {"loc": list(e["loc"]), "type": e["type"], "msg": "Invalid request value"}
            for e in exc.errors()
        ]})

    @app.middleware("http")
    async def request_logging(request: Request, call_next):
        request_id = uuid4().hex
        request.state.request_id = request_id
        started = perf_counter()
        try:
            response = await call_next(request)
        except Exception:
            logger.error("Unhandled request failure request_id=%s", request_id)
            response = JSONResponse(status_code=500, content={"detail": "Internal server error."})
        response.headers["X-Request-ID"] = request_id
        route = request.scope.get("route")
        logger.info(json.dumps({"event": "http_request", "request_id": request_id,
            "method": request.method, "route": getattr(route, "path", "unmatched"),
            "status": response.status_code, "duration_ms": round((perf_counter()-started)*1000, 2)}))
        return response
