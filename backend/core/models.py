from datetime import datetime

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    ForeignKey,
    Index,
    Integer,
    String,
    Unicode,
    func,
    text,
)

from sqlalchemy.dialects.mssql import DATETIME2, NVARCHAR

from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy database models."""

    pass


class Article(Base):
    """Scientific publication registry."""

    __tablename__ = "articles"

    __table_args__ = (
        CheckConstraint(
            "status IN ('discovered', 'downloaded', "
            "'processed', 'indexed', 'failed')",
            name="ck_articles_status",
        ),
        CheckConstraint(
            "chunk_count >= 0",
            name="ck_articles_chunk_count",
        ),
    )

    pmcid: Mapped[str] = mapped_column(
        String(30),
        primary_key=True,
    )

    title: Mapped[str | None] = mapped_column(
        NVARCHAR(length=None),
        nullable=True,
    )

    doi: Mapped[str | None] = mapped_column(
        Unicode(255),
        nullable=True,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default="discovered",
    )

    pdf_path: Mapped[str | None] = mapped_column(
        Unicode(500),
        nullable=True,
    )

    chunk_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        server_default="0",
    )

    indexed_namespace: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DATETIME2,
        nullable=False,
        server_default=func.sysutcdatetime(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DATETIME2,
        nullable=False,
        server_default=func.sysutcdatetime(),
        onupdate=func.sysutcdatetime(),
    )

    indexed_at: Mapped[datetime | None] = mapped_column(
        DATETIME2,
        nullable=True,
    )

    error_message: Mapped[str | None] = mapped_column(
        NVARCHAR(length=None),
        nullable=True,
    )


class User(Base):
    """Registered DataDoc user."""

    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            "role IN ('user', 'admin')",
            name="ck_users_role",
        ),
        Index(
            "ux_users_email",
            "email",
            unique=True,
        ),
    )

    # Automatically generated user identifier.
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    # Unique email address used for authentication.
    email: Mapped[str] = mapped_column(
        Unicode(320),
        nullable=False,
    )

    # Argon2id password hash, never a plaintext password.
    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
    )

    # Regular user or administrator.
    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default="user",
    )

    # Disabled accounts cannot authenticate.
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        server_default=text("1"),
    )

    created_at: Mapped[datetime] = mapped_column(
        DATETIME2,
        nullable=False,
        server_default=func.sysutcdatetime(),
    )

    updated_at: Mapped[datetime] = mapped_column(
        DATETIME2,
        nullable=False,
        server_default=func.sysutcdatetime(),
        onupdate=func.sysutcdatetime(),
    )

    last_login_at: Mapped[datetime | None] = mapped_column(
        DATETIME2,
        nullable=True,
    )

    # One user can have multiple authentication sessions.
    sessions: Mapped[list["UserSession"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class UserSession(Base):
    """Server-side authentication session."""

    __tablename__ = "user_sessions"

    __table_args__ = (
        Index(
            "ux_user_sessions_token_hash",
            "token_hash",
            unique=True,
        ),
        Index(
            "ix_user_sessions_user_id",
            "user_id",
        ),
        Index(
            "ix_user_sessions_expires_at",
            "expires_at",
        ),
        CheckConstraint(
            "expires_at > created_at",
            name="ck_user_sessions_expiration",
        ),
    )

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    # Reference to the session owner.
    user_id: Mapped[int] = mapped_column(
        ForeignKey(
            "users.id",
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    # SHA-256 hash of a random session token.
    token_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DATETIME2,
        nullable=False,
        server_default=func.sysutcdatetime(),
    )

    # Session becomes invalid after this timestamp.
    expires_at: Mapped[datetime] = mapped_column(
        DATETIME2,
        nullable=False,
    )

    # Populated when the session is revoked.
    revoked_at: Mapped[datetime | None] = mapped_column(
        DATETIME2,
        nullable=True,
    )

    # Most recent recorded session activity.
    last_seen_at: Mapped[datetime] = mapped_column(
        DATETIME2,
        nullable=False,
        server_default=func.sysutcdatetime(),
    )

    # Many sessions can belong to one user.
    user: Mapped["User"] = relationship(
        back_populates="sessions",
    )