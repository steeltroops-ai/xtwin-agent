"""Create images and tweet_images tables

Revision ID: 004
Revises: 003
Create Date: 2026-03-10 16:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import ARRAY


# revision identifiers, used by Alembic.
revision: str = '004'
down_revision: Union[str, None] = '003'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create images and tweet_images tables with AI generation fields."""
    # Create images table
    op.create_table(
        'images',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        
        # Source information
        sa.Column('source', sa.String(length=50), nullable=False),
        sa.Column('source_id', sa.String(length=255), nullable=True),
        sa.Column('source_url', sa.Text(), nullable=True),
        
        # Image data
        sa.Column('url', sa.Text(), nullable=False),
        sa.Column('local_path', sa.Text(), nullable=True),
        sa.Column('width', sa.Integer(), nullable=False),
        sa.Column('height', sa.Integer(), nullable=False),
        sa.Column('format', sa.String(length=10), nullable=False),
        sa.Column('size_bytes', sa.Integer(), nullable=True),
        
        # AI generation data (new fields for intelligent image selection)
        sa.Column('prompt', sa.Text(), nullable=True),
        sa.Column('style', sa.String(length=100), nullable=True),
        sa.Column('generation_prompt', sa.Text(), nullable=True),
        sa.Column('generation_params', sa.Text(), nullable=True),
        
        # Metadata
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('tags', ARRAY(sa.String()), nullable=True),
        sa.Column('photographer', sa.String(length=255), nullable=True),
        
        # Status (new field for intelligent image selection)
        sa.Column('is_trending', sa.Boolean(), nullable=False, server_default='false'),
        
        # Timestamps
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    op.create_index(op.f('ix_images_id'), 'images', ['id'], unique=False)
    op.create_index(op.f('ix_images_user_id'), 'images', ['user_id'], unique=False)
    
    # Create tweet_images association table
    op.create_table(
        'tweet_images',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('tweet_id', sa.Integer(), nullable=False),
        sa.Column('image_id', sa.Integer(), nullable=False),
        sa.Column('position', sa.Integer(), nullable=False, server_default='0'),
        
        # Timestamps
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['tweet_id'], ['tweets.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['image_id'], ['images.id'], ondelete='CASCADE')
    )
    op.create_index(op.f('ix_tweet_images_id'), 'tweet_images', ['id'], unique=False)
    op.create_index(op.f('ix_tweet_images_tweet_id'), 'tweet_images', ['tweet_id'], unique=False)
    op.create_index(op.f('ix_tweet_images_image_id'), 'tweet_images', ['image_id'], unique=False)


def downgrade() -> None:
    """Drop images and tweet_images tables."""
    op.drop_index(op.f('ix_tweet_images_image_id'), table_name='tweet_images')
    op.drop_index(op.f('ix_tweet_images_tweet_id'), table_name='tweet_images')
    op.drop_index(op.f('ix_tweet_images_id'), table_name='tweet_images')
    op.drop_table('tweet_images')
    
    op.drop_index(op.f('ix_images_user_id'), table_name='images')
    op.drop_index(op.f('ix_images_id'), table_name='images')
    op.drop_table('images')
