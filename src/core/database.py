from functools import lru_cache

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, Engine
from sqlalchemy.orm import sessionmaker, Session

from src.settings import get_required_env


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Return a configured and cached database engine."""

    sql_server = get_required_env("SQL_SERVER")
    sql_database = get_required_env("SQL_DATABASE")
    sql_driver = get_required_env("SQL_DRIVER")

    # Build the ODBC connection string.
    connection_string = (
        f"DRIVER={{{sql_driver}}};"
        f"SERVER={sql_server};"
        f"DATABASE={sql_database};"
        "Trusted_Connection=yes;"
        "Encrypt=yes;"
        "TrustServerCertificate=yes;"
    )

    # Create the SQLAlchemy connection URL.
    connection_url = URL.create(
        "mssql+pyodbc",
        query={"odbc_connect": connection_string},
    )

    return create_engine(
        connection_url,
        pool_pre_ping=True,
    )


@lru_cache(maxsize=1)
def get_session_factory() -> sessionmaker:
    """Return a cached factory for database sessions."""

    return sessionmaker(
        bind=get_engine(),
        autoflush=False,
        expire_on_commit=False,
    )


def SessionLocal() -> Session:
    """Create a new database session."""

    return get_session_factory()()


def test_connection() -> str:
    """Test the database connection and return the database name."""

    with get_engine().connect() as connection:
        result = connection.execute(
            text("SELECT DB_NAME()")
        )

        return result.scalar_one()


def initialize_database() -> None:
    """Create all database tables defined in our models."""

    from src.core.models import Base

    Base.metadata.create_all(bind=get_engine())
