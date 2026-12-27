"""Add profile image

Revision ID: 47ca2b271b12
Revises: 20261008_elite_upgrade
Create Date: 2026-10-13 19:12:06.993963
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '47ca2b271b12'
down_revision: Union[str, Sequence[str], None] = '20261008_elite_upgrade'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
