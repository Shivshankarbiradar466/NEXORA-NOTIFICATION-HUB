"""Add attachment intelligence, Gmail labels and task reminder state."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "20261024_assistant_attachments"
down_revision = "20261024_email_intelligence"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = inspect(bind)
    tables = set(inspector.get_table_names())
    if "email_messages" in tables:
        cols = {c["name"] for c in inspector.get_columns("email_messages")}
        if "gmail_labels" not in cols:
            op.add_column("email_messages", sa.Column("gmail_labels", sa.Text(), nullable=True))
    if "email_tasks" in tables:
        cols = {c["name"] for c in inspector.get_columns("email_tasks")}
        if "reminder_sent_at" not in cols:
            op.add_column("email_tasks", sa.Column("reminder_sent_at", sa.DateTime(timezone=True), nullable=True))
    if "email_attachments" not in tables:
        op.create_table(
            "email_attachments",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("email_id", sa.Integer(), sa.ForeignKey("email_messages.id", ondelete="CASCADE"), nullable=False),
            sa.Column("gmail_message_id", sa.String(500), nullable=False),
            sa.Column("gmail_attachment_id", sa.String(500), nullable=True),
            sa.Column("filename", sa.String(500), nullable=False),
            sa.Column("mime_type", sa.String(255), nullable=True),
            sa.Column("size_bytes", sa.BigInteger(), nullable=True),
            sa.Column("extracted_text", sa.Text(), nullable=True),
            sa.Column("extraction_status", sa.String(60), nullable=False, server_default="pending"),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.UniqueConstraint("user_id", "gmail_message_id", "filename", name="uq_attachment_user_message_filename"),
        )
        op.create_index("ix_email_attachments_user_id", "email_attachments", ["user_id"])
        op.create_index("ix_email_attachments_email_id", "email_attachments", ["email_id"])


def downgrade():
    bind = op.get_bind()
    tables = set(inspect(bind).get_table_names())
    if "email_attachments" in tables:
        op.drop_table("email_attachments")
    for table, column in (("email_tasks", "reminder_sent_at"), ("email_messages", "gmail_labels")):
        if table in set(inspect(bind).get_table_names()):
            cols = {c["name"] for c in inspect(bind).get_columns(table)}
            if column in cols:
                op.drop_column(table, column)
