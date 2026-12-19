"""Authentication REST API endpoints."""

from datetime import timezone

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Request,
    Response,
    status,
)

from sqlalchemy.orm import Session

from backend.api.dependencies.auth import (
    get_db,
    get_current_user,
    require_trusted_origin,
)

from backend.api.dependencies.rate_limit import (
    require_login_rate_limit,
)

from backend.api.schemas.auth import (
    LoginRequest,
    LoginResponse,
    LogoutResponse,
    UserResponse,
)

from backend.core.models import User

from backend.security.cookies import (
    SESSION_COOKIE_NAME,
    set_session_cookie,
    clear_session_cookie,
)

from backend.security.sessions import revoke_session
from backend.security.users import login_user


router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"],
)


@router.post(
    "/login",
    response_model=LoginResponse,
    dependencies=[
        Depends(require_trusted_origin),
        Depends(require_login_rate_limit),
    ],
    responses={
        429: {
            "description": "Too many login attempts.",
            "headers": {
                "Retry-After": {
                    "description": (
                        "Seconds before retrying."
                    ),
                    "schema": {
                        "type": "integer",
                    },
                },
            },
        },
    },
)
def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> LoginResponse:
    """Authenticate credentials and create a session."""

    result = login_user(
        db,
        payload.email,
        payload.password,
    )

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password.",
        )

    # Revoke the previous browser session.
    previous_token = request.cookies.get(
        SESSION_COOKIE_NAME
    )

    if previous_token:
        revoke_session(
            db,
            previous_token,
        )

    # Prepare the response before committing.
    login_response = LoginResponse(
        user=UserResponse.model_validate(
            result.user
        ),
        expires_at=(
            result.created_session.session.expires_at
            .replace(tzinfo=timezone.utc)
        ),
    )

    # Persist the session before issuing the cookie.
    db.commit()

    set_session_cookie(
        response,
        result.created_session.token,
    )

    response.headers["Cache-Control"] = "no-store"

    return login_response


@router.post(
    "/logout",
    response_model=LogoutResponse,
    dependencies=[
        Depends(require_trusted_origin),
    ],
)
def logout(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
) -> LogoutResponse:
    """Revoke the current session and remove its cookie."""

    token = request.cookies.get(
        SESSION_COOKIE_NAME
    )

    if token:
        revoke_session(
            db,
            token,
        )

        db.commit()

    clear_session_cookie(response)

    response.headers["Cache-Control"] = "no-store"

    return LogoutResponse(
        message="Successfully logged out."
    )


@router.get(
    "/me",
    response_model=UserResponse,
)
def get_me(
    response: Response,
    user: User = Depends(get_current_user),
) -> UserResponse:
    """Return the currently authenticated user."""

    response.headers["Cache-Control"] = "no-store"

    return UserResponse.model_validate(user)