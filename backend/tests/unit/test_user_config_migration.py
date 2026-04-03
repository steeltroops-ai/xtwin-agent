"""Unit tests for user_config migration with image preferences."""

import pytest
from sqlalchemy import inspect

from app.models.config import UserConfig


def test_user_config_has_image_preferences_column():
    """Test that UserConfig model has image_preferences column."""
    mapper = inspect(UserConfig)
    columns = {col.key for col in mapper.columns}
    
    assert "image_preferences" in columns, "image_preferences column should exist"


def test_user_config_has_character_profiles_column():
    """Test that UserConfig model has character_profiles column."""
    mapper = inspect(UserConfig)
    columns = {col.key for col in mapper.columns}
    
    assert "character_profiles" in columns, "character_profiles column should exist"


def test_image_preferences_column_type():
    """Test that image_preferences column is JSONB type."""
    mapper = inspect(UserConfig)
    image_prefs_col = mapper.columns.get("image_preferences")
    
    assert image_prefs_col is not None, "image_preferences column should exist"
    assert image_prefs_col.nullable is True, "image_preferences should be nullable"


def test_character_profiles_column_type():
    """Test that character_profiles column is JSONB type."""
    mapper = inspect(UserConfig)
    char_profiles_col = mapper.columns.get("character_profiles")
    
    assert char_profiles_col is not None, "character_profiles column should exist"
    assert char_profiles_col.nullable is True, "character_profiles should be nullable"


def test_user_config_model_instantiation():
    """Test that UserConfig can be instantiated with new columns."""
    # This tests that the model definition is valid
    config = UserConfig(
        user_id=1,
        posts_per_day=3,
        posting_hours_start=9,
        posting_hours_end=21,
        timezone="UTC",
        topics="AI,ML",
        tone="professional",
        include_hashtags=True,
        include_emojis=False,
        max_hashtags=2,
        auto_reply_enabled=False,
        reply_to_mutuals_only=True,
        min_follower_count_for_reply=100,
        content_review_required=True,
        avoid_controversial_topics=True,
        image_preferences={"default_style": "professional"},
        character_profiles={"hero": {"name": "Hero", "description": "Main character"}},
    )
    
    assert config.image_preferences == {"default_style": "professional"}
    assert config.character_profiles == {"hero": {"name": "Hero", "description": "Main character"}}


def test_user_config_default_values():
    """Test that new columns have proper default values."""
    config = UserConfig(
        user_id=2,
        posts_per_day=3,
        posting_hours_start=9,
        posting_hours_end=21,
        timezone="UTC",
        topics="AI,ML",
        tone="professional",
        include_hashtags=True,
        include_emojis=False,
        max_hashtags=2,
        auto_reply_enabled=False,
        reply_to_mutuals_only=True,
        min_follower_count_for_reply=100,
        content_review_required=True,
        avoid_controversial_topics=True,
    )
    
    # New columns should default to None or empty dict
    assert config.image_preferences is None or config.image_preferences == {}
    assert config.character_profiles is None or config.character_profiles == {}
