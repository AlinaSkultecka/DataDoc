import os
from functools import lru_cache

from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL, Engine
from sqlalchemy.orm import sessionmaker, Session

from backend.settings import get_required_env


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Return a configured and cached database engine."""

    sql_server = get_required_env("SQL_SERVER")
    sql_database = get_required_env("SQL_DATABASE")
    sql_driver = get_required_env("SQL_DRIVER")

    # Default to Windows authentication for local development.
    sql_auth_mode = os.getenv("SQL_AUTH_MODE", "windows").lower()

    # Preserve the existing local Docker/LocalDB behavior. Azure explicitly
    # sets this to no so ODBC validates the server certificate.
    trust_server_certificate = os.getenv(
        "SQL_TRUST_SERVER_CERTIFICATE", "yes"
    ).strip().lower()
    if trust_server_certificate not in {"yes", "no"}:
        raise ValueError("SQL_TRUST_SERVER_CERTIFICATE must be yes or no")

    # Build the common ODBC connection string.
    connection_string = (
        f"DRIVER={{{sql_driver}}};"
        f"SERVER={sql_server};"
        f"DATABASE={sql_database};"
        "Encrypt=yes;"
        f"TrustServerCertificate={trust_server_certificate};"
    )

    # Windows authentication for LocalDB.
    if sql_auth_mode == "windows":
        connection_string += "Trusted_Connection=yes;"

    # SQL authentication for Docker.
    elif sql_auth_mode == "sql":
        sql_username = get_required_env("SQL_USERNAME")
        sql_password = get_required_env("SQL_PASSWORD")

        # Escape closing braces in ODBC credentials.
        sql_username = sql_username.replace("}", "}}")
        sql_password = sql_password.replace("}", "}}")

        connection_string += (
            f"UID={{{sql_username}}};"
            f"PWD={{{sql_password}}};"
        )

    else:
        raise ValueError("Unsupported SQL_AUTH_MODE")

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