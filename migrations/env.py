from logging.config import fileConfig

from alembic import context

from backend.core.database import get_engine
from backend.core.models import Base


# Alembic configuration object.
config = context.config


# Configure logging using alembic.ini.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)


# SQLAlchemy metadata containing our database models.
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """
    Generate SQL migration statements without connecting
    to the database.
    """

    context.configure(
        dialect_name="mssql",
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """
    Execute migrations using the existing DataDoc
    database connection.
    """

    engine = get_engine()

    with engine.connect() as connection:

        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()