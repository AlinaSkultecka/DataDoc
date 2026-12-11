"""Initial article registry baseline.

Revision ID: 0001
Revises: None
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mssql


# Migration identifiers.
revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create the initial article registry."""

    op.create_table(
        "articles",

        sa.Column(
            "pmcid",
            sa.String(length=30),
            nullable=False,
        ),

        sa.Column(
            "title",
            mssql.NVARCHAR(length=None),
            nullable=True,
        ),

        sa.Column(
            "doi",
            sa.Unicode(length=255),
            nullable=True,
        ),

        sa.Column(
            "status",
            sa.String(length=20),
            server_default="discovered",
            nullable=False,
        ),

        sa.Column(
            "pdf_path",
            sa.Unicode(length=500),
            nullable=True,
        ),

        sa.Column(
            "chunk_count",
            sa.Integer(),
            server_default="0",
            nullable=False,
        ),

        sa.Column(
            "created_at",
            mssql.DATETIME2(),
            server_default=sa.text("sysutcdatetime()"),
            nullable=False,
        ),

        sa.Column(
            "updated_at",
            mssql.DATETIME2(),
            server_default=sa.text("sysutcdatetime()"),
            nullable=False,
        ),

        sa.Column(
            "indexed_at",
            mssql.DATETIME2(),
            nullable=True,
        ),

        sa.Column(
            "error_message",
            mssql.NVARCHAR(length=None),
            nullable=True,
        ),

        sa.Column(
            "indexed_namespace",
            sa.String(length=255),
            nullable=True,
        ),

        sa.PrimaryKeyConstraint("pmcid"),

        sa.CheckConstraint(
            "status IN ('discovered', 'downloaded', "
            "'processed', 'indexed', 'failed')",
            name="ck_articles_status",
        ),

        sa.CheckConstraint(
            "chunk_count >= 0",
            name="ck_articles_chunk_count",
        ),
    )


def downgrade() -> None:
    """Remove the article registry."""

    op.drop_table("articles")