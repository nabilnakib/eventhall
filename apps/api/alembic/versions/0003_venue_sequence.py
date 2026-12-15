"""Advance the venue id sequence past the explicitly inserted sample row."""
from alembic import op
revision = "0003_venue_sequence"
down_revision = "0002_booking_engine"
branch_labels = None
depends_on = None

def upgrade():
    op.execute("SELECT setval(pg_get_serial_sequence('venues','id'), (SELECT max(id) FROM venues))")

def downgrade():
    pass
