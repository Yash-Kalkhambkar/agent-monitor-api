# d4c30d098561_initial_schema.py — creates the users, agents, and status_logs tables.
# Run with: alembic upgrade head

"""initial_schema

Revision ID: d4c30d098561
Revises:
Create Date: 2024-01-01 00:00:00.000000
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import UUID

# Revision identifiers used by Alembic to track migration history
revision = "d4c30d098561"
down_revision = None
branch_labels = None
depends_on = None


# Create all three tables in the correct dependency order.
def upgrade() -> None:
    # users table — stores registered API users
    op.create_table(
        "users",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("username", sa.String(), nullable=False, unique=True),
        sa.Column("hashed_password", sa.String(), nullable=False),
    )
    op.create_index("ix_users_username", "users", ["username"])

    # agents table — stores monitored agent records
    op.create_table(
        "agents",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(), nullable=False, unique=True),
        sa.Column("type", sa.String(), nullable=False),
        sa.Column("status", sa.String(), nullable=False, server_default="stopped"),
        sa.Column(
            "created_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index("ix_agents_name", "agents", ["name"])

    # status_logs table — records every status change for an agent
    op.create_table(
        "status_logs",
        sa.Column("id", UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "agent_id",
            UUID(as_uuid=True),
            sa.ForeignKey("agents.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("status", sa.String(), nullable=False),
        sa.Column("note", sa.String(), nullable=True),
        sa.Column(
            "changed_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )


# Drop all tables in reverse dependency order.
def downgrade() -> None:
    op.drop_table("status_logs")
    op.drop_index("ix_agents_name", table_name="agents")
    op.drop_table("agents")
    op.drop_index("ix_users_username", table_name="users")
    op.drop_table("users")
