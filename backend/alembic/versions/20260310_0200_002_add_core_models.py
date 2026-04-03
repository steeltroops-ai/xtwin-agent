"""Add core models (tweets, trends, interactions)

Revision ID: 002
Revises: 001
Create Date: 2026-03-10 02:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector


# revision identifiers, used by Alembic.
revision: str = '002'
down_revision: Union[str, None] = '001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Create tweets table
    op.create_table(
        'tweets',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('tone', sa.String(length=50), nullable=False),
        sa.Column('topics', sa.Text(), nullable=False),
        sa.Column('generation_prompt', sa.Text(), nullable=True),
        sa.Column('model_used', sa.String(length=100), nullable=True),
        sa.Column('status', sa.String(length=20), nullable=False),
        sa.Column('twitter_id', sa.String(length=100), nullable=True),
        sa.Column('posted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('likes_count', sa.Integer(), nullable=False),
        sa.Column('retweets_count', sa.Integer(), nullable=False),
        sa.Column('replies_count', sa.Integer(), nullable=False),
        sa.Column('impressions_count', sa.Integer(), nullable=False),
        sa.Column('quality_score', sa.Float(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    op.create_index(op.f('ix_tweets_id'), 'tweets', ['id'], unique=False)
    op.create_index(op.f('ix_tweets_user_id'), 'tweets', ['user_id'], unique=False)
    op.create_index(op.f('ix_tweets_twitter_id'), 'tweets', ['twitter_id'], unique=True)

    # Create style_samples table
    op.create_table(
        'style_samples',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('source', sa.String(length=50), nullable=False),
        sa.Column('twitter_id', sa.String(length=100), nullable=True),
        sa.Column('original_posted_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('likes_count', sa.Integer(), nullable=True),
        sa.Column('retweets_count', sa.Integer(), nullable=True),
        sa.Column('replies_count', sa.Integer(), nullable=True),
        sa.Column('embedding', Vector(1536), nullable=False),
        sa.Column('detected_tone', sa.String(length=50), nullable=True),
        sa.Column('detected_topics', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    op.create_index(op.f('ix_style_samples_id'), 'style_samples', ['id'], unique=False)
    op.create_index(op.f('ix_style_samples_user_id'), 'style_samples', ['user_id'], unique=False)
    op.create_index(op.f('ix_style_samples_twitter_id'), 'style_samples', ['twitter_id'], unique=True)

    # Create trends table
    op.create_table(
        'trends',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('topic', sa.String(length=255), nullable=False),
        sa.Column('source', sa.String(length=50), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('url', sa.Text(), nullable=True),
        sa.Column('volume', sa.Integer(), nullable=False),
        sa.Column('velocity', sa.Float(), nullable=False),
        sa.Column('global_score', sa.Float(), nullable=False),
        sa.Column('category', sa.String(length=100), nullable=True),
        sa.Column('tags', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('first_seen_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('last_updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_trends_id'), 'trends', ['id'], unique=False)
    op.create_index(op.f('ix_trends_topic'), 'trends', ['topic'], unique=False)

    # Create user_trend_scores table
    op.create_table(
        'user_trend_scores',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('trend_id', sa.Integer(), nullable=False),
        sa.Column('relevance_score', sa.Float(), nullable=False),
        sa.Column('interest_match', sa.Float(), nullable=False),
        sa.Column('is_dismissed', sa.Boolean(), nullable=False),
        sa.Column('is_bookmarked', sa.Boolean(), nullable=False),
        sa.Column('content_generated', sa.Boolean(), nullable=False),
        sa.Column('scored_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['trend_id'], ['trends.id'], ondelete='CASCADE')
    )
    op.create_index(op.f('ix_user_trend_scores_id'), 'user_trend_scores', ['id'], unique=False)
    op.create_index(op.f('ix_user_trend_scores_user_id'), 'user_trend_scores', ['user_id'], unique=False)
    op.create_index(op.f('ix_user_trend_scores_trend_id'), 'user_trend_scores', ['trend_id'], unique=False)

    # Create interactions table
    op.create_table(
        'interactions',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('twitter_user_id', sa.String(length=100), nullable=False),
        sa.Column('twitter_username', sa.String(length=100), nullable=False),
        sa.Column('interaction_type', sa.String(length=50), nullable=False),
        sa.Column('tweet_id', sa.String(length=100), nullable=False),
        sa.Column('tweet_content', sa.Text(), nullable=True),
        sa.Column('response_status', sa.String(length=20), nullable=False),
        sa.Column('response_content', sa.Text(), nullable=True),
        sa.Column('response_tweet_id', sa.String(length=100), nullable=True),
        sa.Column('sentiment', sa.String(length=20), nullable=True),
        sa.Column('sentiment_score', sa.Float(), nullable=True),
        sa.Column('interaction_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('responded_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    op.create_index(op.f('ix_interactions_id'), 'interactions', ['id'], unique=False)
    op.create_index(op.f('ix_interactions_user_id'), 'interactions', ['user_id'], unique=False)
    op.create_index(op.f('ix_interactions_twitter_user_id'), 'interactions', ['twitter_user_id'], unique=False)
    op.create_index(op.f('ix_interactions_tweet_id'), 'interactions', ['tweet_id'], unique=False)

    # Create mutuals table
    op.create_table(
        'mutuals',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('twitter_user_id', sa.String(length=100), nullable=False),
        sa.Column('twitter_username', sa.String(length=100), nullable=False),
        sa.Column('twitter_display_name', sa.String(length=255), nullable=True),
        sa.Column('follower_count', sa.Integer(), nullable=True),
        sa.Column('following_count', sa.Integer(), nullable=True),
        sa.Column('interaction_count', sa.Integer(), nullable=False),
        sa.Column('last_interaction_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False),
        sa.Column('mutual_since', sa.DateTime(timezone=True), nullable=False),
        sa.Column('last_checked_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE')
    )
    op.create_index(op.f('ix_mutuals_id'), 'mutuals', ['id'], unique=False)
    op.create_index(op.f('ix_mutuals_user_id'), 'mutuals', ['user_id'], unique=False)
    op.create_index(op.f('ix_mutuals_twitter_user_id'), 'mutuals', ['twitter_user_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_mutuals_twitter_user_id'), table_name='mutuals')
    op.drop_index(op.f('ix_mutuals_user_id'), table_name='mutuals')
    op.drop_index(op.f('ix_mutuals_id'), table_name='mutuals')
    op.drop_table('mutuals')
    
    op.drop_index(op.f('ix_interactions_tweet_id'), table_name='interactions')
    op.drop_index(op.f('ix_interactions_twitter_user_id'), table_name='interactions')
    op.drop_index(op.f('ix_interactions_user_id'), table_name='interactions')
    op.drop_index(op.f('ix_interactions_id'), table_name='interactions')
    op.drop_table('interactions')
    
    op.drop_index(op.f('ix_user_trend_scores_trend_id'), table_name='user_trend_scores')
    op.drop_index(op.f('ix_user_trend_scores_user_id'), table_name='user_trend_scores')
    op.drop_index(op.f('ix_user_trend_scores_id'), table_name='user_trend_scores')
    op.drop_table('user_trend_scores')
    
    op.drop_index(op.f('ix_trends_topic'), table_name='trends')
    op.drop_index(op.f('ix_trends_id'), table_name='trends')
    op.drop_table('trends')
    
    op.drop_index(op.f('ix_style_samples_twitter_id'), table_name='style_samples')
    op.drop_index(op.f('ix_style_samples_user_id'), table_name='style_samples')
    op.drop_index(op.f('ix_style_samples_id'), table_name='style_samples')
    op.drop_table('style_samples')
    
    op.drop_index(op.f('ix_tweets_twitter_id'), table_name='tweets')
    op.drop_index(op.f('ix_tweets_user_id'), table_name='tweets')
    op.drop_index(op.f('ix_tweets_id'), table_name='tweets')
    op.drop_table('tweets')
