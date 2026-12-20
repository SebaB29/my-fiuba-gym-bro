import os

import sqlalchemy as sa
from alembic import command
from alembic.config import Config

from .env import DB_URL

# Revision that represents the schema as it was created by the original
# `Base.metadata.create_all` flow. Databases that already contain the tables but
# have no `alembic_version` table are stamped with it before upgrading.
BASELINE_REVISION = "d23dcc73ac68"

# This file lives in backend/src/config/, so the backend root is three levels up.
# Locally that is `backend/`; inside the Docker image it is `/` (where `src/` sits).
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _alembic_config() -> Config:
    cfg = Config(os.path.join(_ROOT, "alembic.ini"))
    cfg.set_main_option("script_location", os.path.join(_ROOT, "alembic"))
    cfg.set_main_option("sqlalchemy.url", DB_URL)
    return cfg


def run_migrations() -> None:
    """Bring the database schema up to the latest Alembic revision."""
    cfg = _alembic_config()

    engine = sa.create_engine(DB_URL)
    try:
        inspector = sa.inspect(engine)
        has_tables = inspector.has_table("users")
        is_versioned = inspector.has_table("alembic_version")
    finally:
        engine.dispose()

    if has_tables and not is_versioned:
        command.stamp(cfg, BASELINE_REVISION)

    command.upgrade(cfg, "head")
