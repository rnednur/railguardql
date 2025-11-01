"""Merge migration heads

Revision ID: 6501174c3c83
Revises: 0f012784e8ed, a1b2c3d4e5f6
Create Date: 2025-11-01 10:51:46.535502

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '6501174c3c83'
down_revision: Union[str, None] = ('0f012784e8ed', 'a1b2c3d4e5f6')
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
