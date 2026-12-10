from sqlalchemy import text

from src.core.database import get_engine


def migrate_article_namespace() -> None:
    """Add namespace tracking to the existing article table."""

    with get_engine().begin() as connection:

        # Add the column only if it does not exist.
        connection.execute(
            text("""
                IF COL_LENGTH(
                    'dbo.articles',
                    'indexed_namespace'
                ) IS NULL
                BEGIN
                    ALTER TABLE dbo.articles
                    ADD indexed_namespace VARCHAR(255) NULL;
                END
            """)
        )

        # Identify existing indexed articles as baseline articles.
        result = connection.execute(
            text("""
                UPDATE dbo.articles
                SET indexed_namespace = :namespace
                WHERE status = 'indexed'
                AND indexed_namespace IS NULL;
            """),
            {"namespace": "datadoc-v2"},
        )

        print("Updated articles:", result.rowcount)

    print("Database migration completed successfully.")


if __name__ == "__main__":
    migrate_article_namespace()