from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

from src.config import SQL_SERVER, SQL_DATABASE, SQL_DRIVER


# Build the ODBC connection string
connection_string = (
    f"DRIVER={{{SQL_DRIVER}}};"
    f"SERVER={SQL_SERVER};"
    f"DATABASE={SQL_DATABASE};"
    "Trusted_Connection=yes;"
    "Encrypt=yes;"
    "TrustServerCertificate=yes;"
)


# Create the SQLAlchemy connection URL
connection_url = URL.create(
    "mssql+pyodbc",
    query={"odbc_connect": connection_string},
)


# Create the database engine
engine = create_engine(
    connection_url,
    pool_pre_ping=True,
)

# Factory for creating database sessions
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


def test_connection() -> str:
    """Test the database connection and return the database name."""

    with engine.connect() as connection:
        result = connection.execute(text("SELECT DB_NAME()"))
        return result.scalar_one()


def initialize_database() -> None:
    """Create all database tables defined in our models."""

    from src.core.models import Base

    Base.metadata.create_all(bind=engine)

