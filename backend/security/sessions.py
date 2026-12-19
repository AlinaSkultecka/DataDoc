"""Database-backed authentication session management."""

from dataclasses import dataclass, field
from datetime import timedelta

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session, joinedload

from backend.core.models import User, UserSession

from backend.security.tokens import (
    generate_session_token,
    hash_session_token,
    is_valid_session_token,
    calculate_session_expiration,
    is_session_expired,
    utc_now,
)


# Avoid updating the database on every authenticated request.
SESSION_ACTIVITY_INTERVAL_MINUTES = 5


@dataclass(frozen=True)
class CreatedSession:
    """Result of successful session creation."""

    token: str = field(repr=False)
    session: UserSession


def create_session(
    db: Session,
    user: User,
) -> CreatedSession:
    """Create a new authentication session."""

    if not user.is_active:
        raise ValueError(
            "Cannot create a session for a disabled user."
        )

    if user.id is None:
        raise ValueError(
            "User must be saved before creating a session."
        )

    now = utc_now()

    token = generate_session_token()

    session = UserSession(
        user_id=user.id,
        token_hash=hash_session_token(token),
        created_at=now,
        expires_at=calculate_session_expiration(now),
        last_seen_at=now,
    )

    db.add(session)

    # Send the INSERT to SQL Server without committing.
    db.flush()

    return CreatedSession(
        token=token,
        session=session,
    )


def get_session_by_token(
    db: Session,
    token: str,
) -> UserSession | None:
    """Find a database session using its token hash."""

    if not is_valid_session_token(token):
        return None

    token_hash = hash_session_token(token)

    statement = (
        select(UserSession)
        .options(joinedload(UserSession.user))
        .where(
            UserSession.token_hash == token_hash
        )
    )

    return db.execute(
        statement
    ).scalar_one_or_none()


def get_active_session(
    db: Session,
    token: str,
) -> UserSession | None:
    """Return a session only if it is still valid."""

    session = get_session_by_token(db, token)

    if session is None:
        return None

    if session.revoked_at is not None:
        return None

    now = utc_now()

    if is_session_expired(
        session.expires_at,
        now,
    ):
        return None

    if session.user is None:
        return None

    if not session.user.is_active:
        return None

    # Update activity only once every five minutes.
    activity_interval = timedelta(
        minutes=SESSION_ACTIVITY_INTERVAL_MINUTES
    )

    if now - session.last_seen_at >= activity_interval:
        session.last_seen_at = now

        db.flush()

    return session


def get_authenticated_user(
    db: Session,
    token: str,
) -> User | None:
    """Return the user associated with a valid session."""

    session = get_active_session(db, token)

    if session is None:
        return None

    return session.user


def revoke_session(
    db: Session,
    token: str,
) -> bool:
    """Revoke an individual authentication session."""

    session = get_session_by_token(db, token)

    if session is None:
        return False

    if session.revoked_at is not None:
        return False

    session.revoked_at = utc_now()

    db.flush()

    return True


def revoke_all_user_sessions(
    db: Session,
    user_id: int,
) -> int:
    """Revoke every unrevoked session belonging to a user."""

    statement = (
        update(UserSession)
        .where(
            UserSession.user_id == user_id,
            UserSession.revoked_at.is_(None),
        )
        .values(
            revoked_at=utc_now()
        )
    )

    result = db.execute(statement)

    return result.rowcount


def delete_expired_sessions(
    db: Session,
) -> int:
    """Remove expired authentication sessions."""

    statement = delete(UserSession).where(
        UserSession.expires_at <= utc_now()
    )

    result = db.execute(statement)

    return result.rowcount