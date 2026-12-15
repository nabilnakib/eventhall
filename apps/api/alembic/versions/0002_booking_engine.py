"""Add reservation records and database-enforced resource allocation conflicts."""
from alembic import op
import sqlalchemy as sa
revision = "0002_booking_engine"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        "reservations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("reference", sa.String(32), nullable=False, unique=True),
        sa.Column("space_id", sa.Integer(), sa.ForeignKey("spaces.id"), nullable=False),
        sa.Column("event_type", sa.String(80), nullable=False),
        sa.Column("start_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("end_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("guest_count", sa.Integer(), nullable=False),
        sa.Column("contact_name", sa.String(160), nullable=False),
        sa.Column("contact_email", sa.String(254), nullable=False),
        sa.Column("status", sa.String(24), nullable=False, server_default="held"),
        sa.Column("hold_expires_at", sa.DateTime(timezone=True)),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.CheckConstraint("end_at > start_at"), sa.CheckConstraint("guest_count > 0"),
    )
    op.create_index("ix_reservations_reference", "reservations", ["reference"], unique=True)
    op.create_index("ix_reservations_space_id", "reservations", ["space_id"])
    op.create_index("ix_reservations_status", "reservations", ["status"])
    # Replace the initial range-only allocation table with portable timestamps plus a
    # PostgreSQL exclusion constraint over a half-open [start,end) range.
    op.drop_table("allocations")
    op.create_table(
        "allocations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("resource_id", sa.Integer(), sa.ForeignKey("resources.id", ondelete="CASCADE"), nullable=False),
        sa.Column("reservation_id", sa.Integer(), sa.ForeignKey("reservations.id", ondelete="CASCADE")),
        sa.Column("start_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("end_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("kind", sa.String(24), nullable=False, server_default="hold"),
        sa.CheckConstraint("end_at > start_at"),
    )
    op.create_index("ix_allocation_resource_active", "allocations", ["resource_id", "active"])
    op.execute("ALTER TABLE allocations ADD CONSTRAINT allocations_no_active_overlap EXCLUDE USING gist (resource_id WITH =, tstzrange(start_at, end_at, '[)') WITH &&) WHERE (active = true)")
    # Sample resources make the clearly labelled sample venue testable immediately.
    op.execute("INSERT INTO resources (space_id, name, is_active) SELECT id, name || ' primary resource', true FROM spaces WHERE venue_id = 1")

def downgrade():
    op.drop_table("allocations")
    op.drop_index("ix_reservations_status", table_name="reservations")
    op.drop_index("ix_reservations_space_id", table_name="reservations")
    op.drop_index("ix_reservations_reference", table_name="reservations")
    op.drop_table("reservations")
    # Restore the initial allocation structure expected by 0001.
    from sqlalchemy.dialects import postgresql
    op.create_table("allocations", sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("resource_id", sa.Integer(), sa.ForeignKey("resources.id"), nullable=False),
        sa.Column("reservation_ref", sa.String(40)), sa.Column("blocked_period", postgresql.TSTZRANGE(), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("kind", sa.String(24), nullable=False, server_default="hold"))
    op.execute("ALTER TABLE allocations ADD CONSTRAINT allocations_no_active_overlap EXCLUDE USING gist (resource_id WITH =, blocked_period WITH &&) WHERE (active = true)")
