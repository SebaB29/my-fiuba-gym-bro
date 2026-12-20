"""weight-based objectives: target weight in kg instead of calories

Revision ID: b7e2d4a91c03
Revises: a1f3c9e27b10
Create Date: 2026-12-20 18:00:00

Objectives now track body weight. The target is a weight in kg, the start
weight is taken from the last health measurement when the objective is
created, and progress comes from later measurements (no more calorie
hooks). Active objectives stored in calories or km cannot be converted, so
they are removed.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "b7e2d4a91c03"
down_revision: Union[str, None] = "a1f3c9e27b10"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Calorie/km objectives cannot be converted to a weight target.
    op.execute("DELETE FROM user_objective_data WHERE unit_of_measurement <> 'kg'")
    op.execute("DELETE FROM user_objective_data")
    op.add_column("user_objective_data", sa.Column("start_weight", sa.Float(), nullable=False))
    op.drop_column("user_objective_data", "current_progress")


def downgrade() -> None:
    op.add_column(
        "user_objective_data",
        sa.Column("current_progress", sa.Float(), nullable=False, server_default="0"),
    )
    op.drop_column("user_objective_data", "start_weight")
