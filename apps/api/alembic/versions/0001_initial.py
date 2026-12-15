"""Initial EventHall schema with PostgreSQL allocation exclusion."""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    op.execute('CREATE EXTENSION IF NOT EXISTS btree_gist')
    op.create_table('venues', sa.Column('id',sa.Integer,primary_key=True), sa.Column('name',sa.String(160),nullable=False), sa.Column('slug',sa.String(180),nullable=False,unique=True), sa.Column('description',sa.Text,nullable=False,server_default=''), sa.Column('timezone',sa.String(80),nullable=False,server_default='Asia/Dhaka'), sa.Column('is_sample',sa.Boolean,nullable=False,server_default=sa.true()))
    op.create_table('spaces', sa.Column('id',sa.Integer,primary_key=True), sa.Column('venue_id',sa.Integer,sa.ForeignKey('venues.id',ondelete='CASCADE'),nullable=False), sa.Column('name',sa.String(160),nullable=False), sa.Column('description',sa.Text,nullable=False,server_default=''), sa.Column('seated_capacity',sa.Integer), sa.Column('standing_capacity',sa.Integer), sa.Column('is_published',sa.Boolean,nullable=False,server_default=sa.true()))
    op.create_table('inquiries', sa.Column('id',sa.Integer,primary_key=True), sa.Column('reference',sa.String(24),nullable=False,unique=True), sa.Column('event_type',sa.String(80),nullable=False), sa.Column('preferred_start',sa.DateTime(timezone=True),nullable=False), sa.Column('preferred_end',sa.DateTime(timezone=True),nullable=False), sa.Column('guest_count',sa.Integer,nullable=False), sa.Column('contact_name',sa.String(160),nullable=False), sa.Column('contact_email',sa.String(254),nullable=False), sa.Column('message',sa.Text,nullable=False,server_default=''), sa.Column('status',sa.String(24),nullable=False,server_default='new'), sa.Column('created_at',sa.DateTime(timezone=True),nullable=False,server_default=sa.func.now()), sa.CheckConstraint('guest_count > 0'), sa.CheckConstraint('preferred_end > preferred_start'))
    op.create_index('ix_inquiries_reference','inquiries',['reference'],unique=True)
    op.create_table('resources', sa.Column('id',sa.Integer,primary_key=True), sa.Column('space_id',sa.Integer,sa.ForeignKey('spaces.id',ondelete='CASCADE'),nullable=False), sa.Column('name',sa.String(160),nullable=False), sa.Column('is_active',sa.Boolean,nullable=False,server_default=sa.true()))
    op.create_table('allocations', sa.Column('id',sa.Integer,primary_key=True), sa.Column('resource_id',sa.Integer,sa.ForeignKey('resources.id'),nullable=False), sa.Column('reservation_ref',sa.String(40)), sa.Column('blocked_period',postgresql.TSTZRANGE(),nullable=False), sa.Column('active',sa.Boolean,nullable=False,server_default=sa.true()), sa.Column('kind',sa.String(24),nullable=False,server_default='hold'))
    op.execute("ALTER TABLE allocations ADD CONSTRAINT allocations_no_active_overlap EXCLUDE USING gist (resource_id WITH =, blocked_period WITH &&) WHERE (active = true)")
    op.execute("INSERT INTO venues (id, name, slug, description, timezone, is_sample) VALUES (1, 'Sample EventHall Venue', 'sample-eventhall', 'Replace this clearly labelled sample record with approved venue details.', 'Asia/Dhaka', true)")
    op.execute("INSERT INTO spaces (venue_id, name, description, seated_capacity, standing_capacity, is_published) VALUES (1, 'Sample Grand Hall', 'Replace with approved description and capacities.', NULL, NULL, true), (1, 'Sample Studio', 'Replace with approved description and capacities.', NULL, NULL, true)")

def downgrade():
    op.drop_table('allocations'); op.drop_table('resources'); op.drop_index('ix_inquiries_reference',table_name='inquiries'); op.drop_table('inquiries'); op.drop_table('spaces'); op.drop_table('venues')
