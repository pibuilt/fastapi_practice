"""mod posts

Revision ID: ee9352eaa91d
Revises: 
Create Date: 2026-03-02 23:26:53.537367

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'ee9352eaa91d'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # Only add columns that don't already exist in posts_py
    # Uncomment only if these columns are missing from your table
    # op.add_column('posts_py', sa.Column('owner_id', sa.Integer(), nullable=False))
    # op.create_foreign_key('posts_py_owner_id_fkey', 'posts_py', 'users_py', ['owner_id'], ['id'], ondelete='CASCADE')
    # op.add_column('posts_py', sa.Column('published', sa.Boolean(), server_default='True', nullable=True))
    # op.add_column('posts_py', sa.Column('timestamp', sa.TIMESTAMP(timezone=True), server_default=sa.text('now()'), nullable=False))
    
    # Create new altest table
    op.create_table(
        'altest',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )


def downgrade() -> None:
    """Downgrade schema."""
    # Drop the new altest table
    op.drop_table('altest')
    
    # Remove only columns that were added in upgrade (uncomment as needed)
    # op.drop_constraint('posts_py_owner_id_fkey', 'posts_py', type_='foreignkey')
    # op.drop_column('posts_py', 'owner_id')
    # op.drop_column('posts_py', 'published')
    # op.drop_column('posts_py', 'timestamp')
