"""Initial schema with users, credentials, and config

Revision ID: 001
Revises: 
Create Date: 2026-03-10 01:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '001'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create users table
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(length=255), nullable=False),
        sa.Column('username', sa.String(length=50), nullable=False),
        sa.Column('full_name', sa.String(length=255), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('is_superuser', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_users_id'), 'users', ['id'], unique=False)
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_index(op.f('ix_users_username'), 'users', ['username'], unique=True)

    # Create user_credentials table
    op.create_table(
        'user_credentials',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('password_hash', sa.Text(), nullable=False),
        sa.Column('twitter_api_key_encrypted', sa.Text(), nullable=True),
        sa.Column('twitter_api_secret_encrypted', sa.Text(), nullable=True),
        sa.Column('twitter_access_token_encrypted', sa.Text(), nullable=True),
        sa.Column('twitter_access_secret_encrypted', sa.Text(), nullable=True),
        sa.Column('twitter_bearer_token_encrypted', sa.Text(), nullable=True),
        sa.Column('twitter_connected_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    op.create_index(op.f('ix_user_credentials_id'), 'user_credentials', ['id'], unique=False)
    op.create_index(op.f('ix_user_credentials_user_id'), 'user_credentials', ['user_id'], unique=True)

    # Create user_configs table
    op.create_table(
        'user_configs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('posts_per_day', sa.Integer(), nullable=False),
        sa.Column('posting_hours_start', sa.Integer(), nullable=False),
        sa.Column('posting_hours_end', sa.Integer(), nullable=False),
        sa.Column('timezone', sa.String(length=50), nullable=False),
        sa.Column('topics', sa.Text(), nullable=False),
        sa.Column('tone', sa.String(length=50), nullable=False),
        sa.Column('include_hashtags', sa.Boolean(), nullable=False),
        sa.Column('include_emojis', sa.Boolean(), nullable=False),
        sa.Column('max_hashtags', sa.Integer(), nullable=False),
        sa.Column('auto_reply_enabled', sa.Boolean(), nullable=False),
        sa.Column('reply_to_mutuals_only', sa.Boolean(), nullable=False),
        sa.Column('min_follower_count_for_reply', sa.Integer(), nullable=False),
        sa.Column('content_review_required', sa.Boolean(), nullable=False),
        sa.Column('avoid_controversial_topics', sa.Boolean(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    op.create_index(op.f('ix_user_configs_id'), 'user_configs', ['id'], unique=False)
    op.create_index(op.f('ix_user_configs_user_id'), 'user_configs', ['user_id'], unique=True)


def downgrade() -> None:
    op.drop_index(op.f('ix_user_configs_user_id'), table_name='user_configs')
    op.drop_index(op.f('ix_user_configs_id'), table_name='user_configs')
    op.drop_table('user_configs')
    
    op.drop_index(op.f('ix_user_credentials_user_id'), table_name='user_credentials')
    op.drop_index(op.f('ix_user_credentials_id'), table_name='user_credentials')
    op.drop_table('user_credentials')
    
    op.drop_index(op.f('ix_users_username'), table_name='users')
    op.drop_index(op.f('ix_users_email'), table_name='users')
    op.drop_index(op.f('ix_users_id'), table_name='users')
    op.drop_table('users')
