"""add is_active to screens and seats

Revision ID: d88382ee662f
Revises: 51db6c45c2d2
Create Date: 2026-12-30 11:58:15.258571

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'd88382ee662f'
down_revision: Union[str, Sequence[str], None] = '51db6c45c2d2'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade():
    op.add_column(
        "screens",
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true())
    )

    op.add_column(
        "seats",
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true())
    )


def downgrade():
    op.drop_column("seats", "is_active")
    op.drop_column("screens", "is_active")