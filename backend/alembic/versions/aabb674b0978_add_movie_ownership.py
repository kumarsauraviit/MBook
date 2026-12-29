"""add movie ownership

Revision ID: aabb674b0978
Revises: 09ef9b2ff73b
Create Date: 2026-12-29 18:15:21.238473

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'aabb674b0978'
down_revision: Union[str, Sequence[str], None] = '09ef9b2ff73b'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "movies",
        sa.Column("created_by_id", sa.Integer(), nullable=True)
    )

    op.create_foreign_key(
        "fk_movies_created_by_id_users",
        "movies",
        "users",
        ["created_by_id"],
        ["id"]
    )
def downgrade() -> None:
    op.drop_constraint(
        "fk_movies_created_by_id_users",
        "movies",
        type_="foreignkey"
    )

    op.drop_column("movies", "created_by_id")