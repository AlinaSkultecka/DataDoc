"""Reusable FastAPI authentication dependencies."""

from collections.abc import Generator

from fastapi import (
    Depends,
    HTTPException,
    Request,
    status,
)

from sqlalchemy.orm import Session

from backend.core.database import SessionLocal
from backend.core.models import User

from backend.security.cookies import SESSION_COOKIE_NAME

from backend.security.origins import get_trusted_origins

from backend.security.sessions import (
    get_authenticated_user,
)

from backend.security.users import ROLE_ADMIN


def get_db() -> Generator[Session, None, None]:
    """Provide a database session for an API request."""

    db = SessionLocal()

    try:
        yield db

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


def require_trusted_origin(
    request: Request,
) -> None:
    """Reject requests from untrusted browser origins."""

    allowed_origins = get_trusted_origins()

    # Reject missing or multiple Origin headers.
    origins = request.headers.getlist("Origin")

    if (
        len(origins) != 1
        or origins[0] not in allowed_origins
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Request origin is not allowed.",
        )


def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
) -> User:
    """Return the authenticated user."""

    token = request.cookies.get(
        SESSION_COOKIE_NAME
    )

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required.",
        )

    user = get_authenticated_user(
        db,
        token,
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired session.",
        )

    # Persist session activity updates.
    db.commit()

    return user


def require_admin(
    user: User = Depends(get_current_user),
) -> User:
    """Require an authenticated administrator."""

    if user.role != ROLE_ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required.",
        )

    return user