"""add theatre ownership

Revision ID: 51db6c45c2d2
Revises: aabb674b0978
Create Date: 2026-12-29 20:03:50.972982

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '51db6c45c2d2'
down_revision: Union[str, Sequence[str], None] = 'aabb674b0978'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

def upgrade() -> None:
    op.add_column(
        "theatres",
        sa.Column("created_by_id", sa.Integer(), nullable=True)
    )

    op.create_foreign_key(
        "fk_theatres_created_by_id_users",
        "theatres",
        "users",
        ["created_by_id"],
        ["id"]
    )



def downgrade() -> None:
    op.drop_constraint(
        "fk_theatres_created_by_id_users",
        "theatres",
        type_="foreignkey"
    )

    op.drop_column("theatres", "created_by_id")