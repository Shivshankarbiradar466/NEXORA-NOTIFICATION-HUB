"""Add authentication hardening, verification, and MFA fields."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy import inspect

revision = "20261016_security_controls"
down_revision = "65f20183fc97"
branch_labels = None
depends_on = None

def upgrade():
    inspector = inspect(op.get_bind())
    columns = {c["name"] for c in inspector.get_columns("users")}
    additions = [
        ("session_version", sa.Integer(), False, sa.text("0")),
        ("last_login_ip", sa.String(length=64), True, None),
        ("last_login_user_agent", sa.String(length=300), True, None),
        ("is_verified", sa.Boolean(), False, sa.text("true")),
        ("failed_login_attempts", sa.Integer(), False, sa.text("0")),
        ("failed_login_window", sa.DateTime(timezone=True), True, None),
        ("locked_until", sa.DateTime(timezone=True), True, None),
        ("mfa_secret", sa.String(length=64), True, None),
        ("mfa_enabled", sa.Boolean(), False, sa.text("false")),
        ("mfa_backup_codes", sa.Text(), True, None),
        ("verification_token_hash", sa.String(length=64), True, None),
        ("verification_expires_at", sa.DateTime(timezone=True), True, None),
    ]
    for name, typ, nullable, default in additions:
        if name not in columns:
            kwargs = {"nullable": nullable}
            if default is not None:
                kwargs["server_default"] = default
            op.add_column("users", sa.Column(name, typ, **kwargs))
    inspector = inspect(op.get_bind())
    indexes = {idx["name"] for idx in inspector.get_indexes("users")}
    if "ix_users_verification_token_hash" not in indexes:
        op.create_index("ix_users_verification_token_hash", "users", ["verification_token_hash"], unique=False)

def downgrade():
    inspector = inspect(op.get_bind())
    indexes = {idx["name"] for idx in inspector.get_indexes("users")}
    if "ix_users_verification_token_hash" in indexes:
        op.drop_index("ix_users_verification_token_hash", table_name="users")
    columns = {c["name"] for c in inspect(op.get_bind()).get_columns("users")}
    for name in ["last_login_user_agent", "last_login_ip", "session_version", "verification_expires_at", "verification_token_hash", "mfa_backup_codes", "mfa_enabled", "mfa_secret", "locked_until", "failed_login_window", "failed_login_attempts", "is_verified"]:
        if name in columns:
            op.drop_column("users", name)
