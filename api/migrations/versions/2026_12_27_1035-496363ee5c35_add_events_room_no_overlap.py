"""add events_room_no_overlap

Revision ID: 496363ee5c35
Revises: b36878fb558f
Create Date: 2026-12-27 10:35:53.680069

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '496363ee5c35'
down_revision: Union[str, Sequence[str], None] = 'b36878fb558f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")
    op.execute(
        """
        ALTER TABLE events
        ADD CONSTRAINT events_room_no_overlap
        EXCLUDE USING gist (
            room_id WITH =,
            tstzrange(starts_at, ends_at) WITH &&
        ) WHERE (status IN ('pending', 'published'))
        """
    )


def downgrade() -> None:
    op.execute("ALTER TABLE events DROP CONSTRAINT IF EXISTS events_room_no_overlap")
