"""store objective progress in kg again, recalculated from calorie logs

Revision ID: c4d8e1f2a7b9
Revises: b7e2d4a91c03
Create Date: 2026-12-20 18:30:00

Progress is the kg gained or lost according to the calorie balance. It is
stored so the list does not recompute it on every read, and it is recalculated
whenever a food or exercise changes.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "c4d8e1f2a7b9"
down_revision: Union[str, None] = "b7e2d4a91c03"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "user_objective_data",
        sa.Column("current_progress", sa.Float(), nullable=False, server_default="0"),
    )


def downgrade() -> None:
    op.drop_column("user_objective_data", "current_progress")
