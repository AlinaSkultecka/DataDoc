from datetime import datetime

from sqlalchemy import (
    String,
    Unicode,
    UnicodeText,
    Integer,
    CheckConstraint,
    func,
)
from sqlalchemy.dialects.mssql import DATETIME2
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Base class for all database models."""

    pass


class Article(Base):
    """Represent a research article in the database."""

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
        UnicodeText,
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

    # Pinecone namespace containing the indexed article.
    indexed_namespace: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DATETIME2,
        server_default=func.sysutcdatetime(),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DATETIME2,
        server_default=func.sysutcdatetime(),
        onupdate=func.sysutcdatetime(),
        nullable=False,
    )

    indexed_at: Mapped[datetime | None] = mapped_column(
        DATETIME2,
        nullable=True,
    )

    error_message: Mapped[str | None] = mapped_column(
        UnicodeText,
        nullable=True,
    )