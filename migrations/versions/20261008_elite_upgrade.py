"""NEXORA elite schema upgrade.

Revision ID: 20261008_elite_upgrade
Revises:
"""
from alembic import op
import sqlalchemy as sa

revision = "20261008_elite_upgrade"
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    # Fresh-install support: the historical upgrade originally assumed that
    # application tables already existed. Create the current model schema when
    # this is a truly empty database; later migrations are written idempotently.
    if not inspector.has_table("email_messages"):
        from app import db
        from app import models  # noqa: F401 - register model metadata
        db.metadata.create_all(bind=bind)
        return

    cols = {c["name"] for c in inspector.get_columns("email_messages")}
    if "confidentiality" not in cols:
        op.add_column(
            "email_messages",
            sa.Column("confidentiality", sa.String(length=40), nullable=True, server_default="Internal"),
        )
        op.execute("UPDATE email_messages SET confidentiality = 'Internal' WHERE confidentiality IS NULL")

    # Remove accidental duplicates from older versions before enforcing idempotency.
    op.execute("""
        DELETE FROM email_messages a
        USING email_messages b
        WHERE a.id > b.id
          AND a.user_id = b.user_id
          AND a.message_id = b.message_id
    """)
    constraints = {c["name"] for c in inspector.get_unique_constraints("email_messages")}
    if "uq_email_user_message" not in constraints:
        op.create_unique_constraint(
            "uq_email_user_message", "email_messages", ["user_id", "message_id"]
        )

def downgrade():
    op.drop_constraint("uq_email_user_message", "email_messages", type_="unique")
    op.drop_column("email_messages", "confidentiality")
