from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from health_agent.config import get_settings
from health_agent.db.base import Base

# Modelle hier importieren, damit Autogenerate ihre Tabellen kennt, z. B.:
# from health_agent.db import models

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Die URL kommt aus den Settings und steht damit nur an einer Stelle.
# Tests können sie vorher per config.set_main_option("sqlalchemy.url", ...)
# überschreiben, dann wird die echte .env-Datenbank nicht angefasst.
if not config.get_main_option("sqlalchemy.url"):
    config.set_main_option("sqlalchemy.url", get_settings().database_url)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Migrationen als SQL ausgeben, ohne Verbindung zur Datenbank."""
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        render_as_batch=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Migrationen direkt gegen die Datenbank ausführen."""
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            # SQLite kann ALTER TABLE kaum; Batch-Modus baut die Tabelle neu.
            render_as_batch=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
