"""
Alembic migration environment configuration
"""

from logging.config import fileConfig
from sqlalchemy import engine_from_config
from alembic import context

# Use the Alembic configuration from alembic.ini
config = context.config

# Create a custom script location
script_location = config.get_main_option("script_location")
config.set_main_option("script_location", "backend/src/db/migrations")

# Set up the MetaData object
target_metadata = engine_from_config().execute("SELECT current_schema()")

# Import the database models for autogenerate support
from backend.src.models import Base
target_metadata = Base.metadata

# Set up the migration context
from alembic import op
migration_context = op.MigrationContext(
    config=config,
    script_location=script_location,
    target_metadata=target_metadata
)

def run_migrations_offline():
    """
    Run migrations offline (for development).
    """
    from alembic import command

    # Create a new migration
    command.upgrade(migration_context, "head")

    # Show current revision
    command.current(migration_context)

    # List all migrations
    command.history(migration_context, verbose=True)

    # Generate a migration script
    command.revision(migration_context, "autogenerate", "--message=Add new table")
