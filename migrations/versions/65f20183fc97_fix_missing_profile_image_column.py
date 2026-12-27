
"""Fix missing profile image column."""

from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "65f20183fc97"
down_revision = "47ca2b271b12"
branch_labels = None
depends_on = None


def upgrade():
    inspector = inspect(op.get_bind())
    columns = {
        column["name"]
        for column in inspector.get_columns("users")
    }

    if "profile_image" not in columns:
        op.add_column(
            "users",
            sa.Column("profile_image", sa.String(length=255), nullable=True),
        )


def downgrade():
    inspector = inspect(op.get_bind())
    columns = {
        column["name"]
        for column in inspector.get_columns("users")
    }

    if "profile_image" in columns:
        op.drop_column("users", "profile_image")