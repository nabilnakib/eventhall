"""Add two more sample spaces, each with its bookable resource."""
from alembic import op
revision = "0005_more_spaces"
down_revision = "0004_sample_details"
branch_labels = None
depends_on = None

def upgrade():
    for name, text, seated, standing in (
        ("Banquet Room", "An elegant room for dinners, engagements and receptions.", 120, 180),
        ("Party Lounge", "A relaxed space for birthdays and family celebrations.", 60, 90),
    ):
        op.execute(f"INSERT INTO spaces (venue_id, name, description, seated_capacity, standing_capacity, is_published) VALUES (1, '{name}', '{text}', {seated}, {standing}, true)")
        op.execute(f"INSERT INTO resources (space_id, name, is_active) SELECT id, name || ' primary resource', true FROM spaces WHERE venue_id = 1 AND name = '{name}'")

def downgrade():
    op.execute("DELETE FROM spaces WHERE venue_id = 1 AND name IN ('Banquet Room', 'Party Lounge')")
