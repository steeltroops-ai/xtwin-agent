"""Add image_preferences and character_profiles to user_configs

Revision ID: 003
Revises: 002
Create Date: 2026-03-10 15:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB


# revision identifiers, used by Alembic.
revision: str = '003'
down_revision: Union[str, None] = '002'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Add image_preferences and character_profiles columns to user_configs table."""
    # Add image_preferences column (stores UserImagePreferences data)
    op.add_column(
        'user_configs',
        sa.Column(
            'image_preferences',
            JSONB,
            nullable=True,
            server_default=sa.text("'{}'::jsonb")
        )
    )
    
    # Add character_profiles column (stores CharacterProfile data as dict)
    op.add_column(
        'user_configs',
        sa.Column(
            'character_profiles',
            JSONB,
            nullable=True,
            server_default=sa.text("'{}'::jsonb")
        )
    )


def downgrade() -> None:
    """Remove image_preferences and character_profiles columns from user_configs table."""
    op.drop_column('user_configs', 'character_profiles')
    op.drop_column('user_configs', 'image_preferences')
