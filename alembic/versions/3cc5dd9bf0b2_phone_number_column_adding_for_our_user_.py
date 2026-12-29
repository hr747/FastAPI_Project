"""phone number column adding for our user table

Revision ID: 3cc5dd9bf0b2
Revises: 
Create Date: 2026-12-27 22:37:45.073703

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '3cc5dd9bf0b2'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'users',
        sa.Column('phone_number', sa.String(20), nullable=True)
    )


def downgrade() -> None:
    op.drop_column('users', 'phone_number')
