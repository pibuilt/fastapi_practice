"""Test after first one

Revision ID: 42306e48774c
Revises: ee9352eaa91d
Create Date: 2026-03-02 23:38:44.644525

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '42306e48774c'
down_revision: Union[str, Sequence[str], None] = 'ee9352eaa91d'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
