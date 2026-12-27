"""Add NEXORA email intelligence, spam controls, and action items."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "20261024_email_intelligence"
down_revision = "20261016_security_controls"
branch_labels = None
depends_on = None


def upgrade():
    bind = op.get_bind()
    inspector = inspect(bind)
    user_columns = {c["name"] for c in inspector.get_columns("users")}
    if "gmail_initial_sync_complete" not in user_columns:
        op.add_column("users", sa.Column("gmail_initial_sync_complete", sa.Boolean(), nullable=False, server_default=sa.text("false")))
    columns = {c["name"] for c in inspector.get_columns("email_messages")}
    additions = [
        ("is_spam", sa.Boolean(), False, sa.text("false")),
        ("spam_score", sa.Float(), False, sa.text("0")),
        ("spam_reason", sa.Text(), True, None),
        ("phishing_score", sa.Float(), False, sa.text("0")),
        ("phishing_reason", sa.Text(), True, None),
        ("user_override", sa.String(20), True, None),
        ("is_read", sa.Boolean(), False, sa.text("false")),
        ("has_attachments", sa.Boolean(), False, sa.text("false")),
    ]
    for name, column_type, nullable, default in additions:
        if name not in columns:
            kwargs = {"nullable": nullable}
            if default is not None:
                kwargs["server_default"] = default
            op.add_column("email_messages", sa.Column(name, column_type, **kwargs))

    indexes = {idx["name"] for idx in inspect(bind).get_indexes("email_messages")}
    for index_name, column_name in (("ix_email_messages_is_spam", "is_spam"), ("ix_email_messages_is_read", "is_read")):
        if index_name not in indexes:
            op.create_index(index_name, "email_messages", [column_name])

    tables = set(inspect(bind).get_table_names())
    if "blocked_senders" not in tables:
        op.create_table(
            "blocked_senders",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("sender_key", sa.String(320), nullable=False),
            sa.Column("match_type", sa.String(20), nullable=False, server_default="email"),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.Column("reason", sa.String(255), nullable=True),
            sa.UniqueConstraint("user_id", "sender_key", "match_type", name="uq_blocked_sender_user_key_type"),
        )
        op.create_index("ix_blocked_senders_user_id", "blocked_senders", ["user_id"])
    if "trusted_senders" not in tables:
        op.create_table(
            "trusted_senders",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("sender_key", sa.String(320), nullable=False),
            sa.Column("match_type", sa.String(20), nullable=False, server_default="email"),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
            sa.UniqueConstraint("user_id", "sender_key", "match_type", name="uq_trusted_sender_user_key_type"),
        )
        op.create_index("ix_trusted_senders_user_id", "trusted_senders", ["user_id"])
    if "email_tasks" not in tables:
        op.create_table(
            "email_tasks",
            sa.Column("id", sa.Integer(), primary_key=True),
            sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
            sa.Column("email_id", sa.Integer(), sa.ForeignKey("email_messages.id", ondelete="SET NULL"), nullable=True),
            sa.Column("title", sa.String(500), nullable=False),
            sa.Column("due_at", sa.DateTime(timezone=True), nullable=True),
            sa.Column("status", sa.String(20), nullable=False, server_default="suggested"),
            sa.Column("source_text", sa.Text(), nullable=True),
            sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        )
        op.create_index("ix_email_tasks_user_id", "email_tasks", ["user_id"])
        op.create_index("ix_email_tasks_email_id", "email_tasks", ["email_id"])
        op.create_index("ix_email_tasks_due_at", "email_tasks", ["due_at"])
        op.create_index("ix_email_tasks_status", "email_tasks", ["status"])


def downgrade():
    bind = op.get_bind()
    tables = set(inspect(bind).get_table_names())
    for table in ("email_tasks", "trusted_senders", "blocked_senders"):
        if table in tables:
            op.drop_table(table)
    indexes = {idx["name"] for idx in inspect(bind).get_indexes("email_messages")}
    for index_name in ("ix_email_messages_is_spam", "ix_email_messages_is_read"):
        if index_name in indexes: op.drop_index(index_name, table_name="email_messages")
    user_columns = {c["name"] for c in inspect(bind).get_columns("users")}
    if "gmail_initial_sync_complete" in user_columns: op.drop_column("users", "gmail_initial_sync_complete")
    columns = {c["name"] for c in inspect(bind).get_columns("email_messages")}
    for name in ("has_attachments", "is_read", "user_override", "phishing_reason", "phishing_score", "spam_reason", "spam_score", "is_spam"):
        if name in columns:
            op.drop_column("email_messages", name)
