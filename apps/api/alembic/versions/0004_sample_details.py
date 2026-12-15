"""Give the sample spaces readable sample details."""
from alembic import op
revision = "0004_sample_details"
down_revision = "0003_venue_sequence"
branch_labels = None
depends_on = None

def upgrade():
    for old, new, text, seated, standing in (
        ("Sample Grand Hall", "Grand Hall", "A spacious hall for weddings, receptions and large gatherings.", 250, 400),
        ("Sample Studio", "The Studio", "A compact room for meetings, birthdays and private events.", 40, 60),
    ):
        op.execute(f"UPDATE spaces SET name='{new}', description='{text}', seated_capacity={seated}, standing_capacity={standing} WHERE name='{old}' AND venue_id=1")

def downgrade():
    pass
