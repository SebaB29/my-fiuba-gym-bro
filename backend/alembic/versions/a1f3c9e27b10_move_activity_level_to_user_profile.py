"""move activity level from health measurements to the user profile

Revision ID: a1f3c9e27b10
Revises: 39552866b84d
Create Date: 2026-12-20 16:30:00

Activity level describes the user, not each measurement, so it moves to the
users table. Existing data is kept: each user gets their most recent
non-empty activity level.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "a1f3c9e27b10"
down_revision: Union[str, None] = "39552866b84d"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("users", sa.Column("activity_level", sa.String(255), nullable=True))
    op.execute(
        """
        UPDATE users AS u
        SET activity_level = latest.activity_level
        FROM (
            SELECT DISTINCT ON (user_id) user_id, activity_level
            FROM user_health_data
            WHERE activity_level IS NOT NULL
            ORDER BY user_id, date DESC, id DESC
        ) AS latest
        WHERE latest.user_id = u.id
        """
    )
    op.drop_column("user_health_data", "activity_level")


def downgrade() -> None:
    op.add_column("user_health_data", sa.Column("activity_level", sa.String(255), nullable=True))
    op.execute(
        """
        UPDATE user_health_data AS h
        SET activity_level = u.activity_level
        FROM users AS u
        WHERE u.id = h.user_id
        """
    )
    op.drop_column("users", "activity_level")
