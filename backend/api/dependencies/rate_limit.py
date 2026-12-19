"""FastAPI dependencies for request rate limiting."""

from fastapi import (
    HTTPException,
    Request,
    status,
)

from backend.security.rate_limit import (
    SlidingWindowRateLimiter,
)


def get_client_key(request: Request) -> str:
    """Identify a client using its connection address."""

    if request.client is None:
        return "unknown-client"

    return request.client.host


def require_login_rate_limit(
    request: Request,
) -> None:
    """Reject excessive login requests."""

    limiter: SlidingWindowRateLimiter = (
        request.app.state.login_rate_limiter
    )

    client_key = get_client_key(request)

    result = limiter.check(client_key)

    if not result.allowed:
        raise HTTPException(
            status_code=(
                status.HTTP_429_TOO_MANY_REQUESTS
            ),
            detail=(
                "Too many login attempts. "
                "Please try again later."
            ),
            headers={
                "Retry-After": str(
                    result.retry_after
                ),
                "Cache-Control": "no-store",
            },
        )