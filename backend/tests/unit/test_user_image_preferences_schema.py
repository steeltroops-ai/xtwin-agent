"""Unit tests for UserImagePreferences schema."""

import pytest
from pydantic import ValidationError


# Import schemas directly to avoid app initialization
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_path))

from app.features.images.schemas import (
    ImageSourceType,
    StylePreference,
    UserImagePreferences,
)


class TestUserImagePreferences:
    """Test UserImagePreferences schema."""

    def test_valid_preferences_with_defaults(self):
        """Test creating preferences with default values."""
        prefs = UserImagePreferences()

        assert prefs.default_style == StylePreference.PROFESSIONAL
        assert prefs.preferred_sources == []
        assert prefs.avoid_sources == []
        assert prefs.characters == {}
        assert prefs.pinterest_boards == []
        assert prefs.category_preferences == {}
        assert prefs.auto_select_enabled is False

    def test_valid_preferences_with_all_fields(self):
        """Test creating preferences with all fields populated."""
        prefs = UserImagePreferences(
            default_style=StylePreference.ANIME,
            preferred_sources=[ImageSourceType.PEXELS, ImageSourceType.UNSPLASH],
            avoid_sources=[ImageSourceType.TWITTER_IMAGES],
            characters={"hero": {"name": "Hero", "description": "Main character"}},
            pinterest_boards=["board1", "board2"],
            category_preferences={"tech": "professional", "art": "creative"},
            auto_select_enabled=True,
        )

        assert prefs.default_style == StylePreference.ANIME
        assert len(prefs.preferred_sources) == 2
        assert ImageSourceType.PEXELS in prefs.preferred_sources
        assert len(prefs.avoid_sources) == 1
        assert "hero" in prefs.characters
        assert len(prefs.pinterest_boards) == 2
        assert prefs.category_preferences["tech"] == "professional"
        assert prefs.auto_select_enabled is True

    def test_default_style_validation(self):
        """Test that default_style must be a valid StylePreference."""
        prefs = UserImagePreferences(default_style=StylePreference.MINIMALIST)
        assert prefs.default_style == StylePreference.MINIMALIST

    def test_preferred_sources_max_5_items(self):
        """Test that preferred_sources can have at most 5 items."""
        # Valid: exactly 5 items
        prefs = UserImagePreferences(
            preferred_sources=[
                ImageSourceType.PEXELS,
                ImageSourceType.UNSPLASH,
                ImageSourceType.PIXABAY,
                ImageSourceType.GOOGLE_SEARCH,
                ImageSourceType.AI_GENERATION,
            ]
        )
        assert len(prefs.preferred_sources) == 5

        # Invalid: more than 5 items
        with pytest.raises(ValidationError) as exc_info:
            UserImagePreferences(
                preferred_sources=[
                    ImageSourceType.PEXELS,
                    ImageSourceType.UNSPLASH,
                    ImageSourceType.PIXABAY,
                    ImageSourceType.GOOGLE_SEARCH,
                    ImageSourceType.AI_GENERATION,
                    ImageSourceType.TWITTER_IMAGES,
                ]
            )
        assert "at most 5 items" in str(exc_info.value)

    def test_avoid_sources_max_3_items(self):
        """Test that avoid_sources can have at most 3 items."""
        # Valid: exactly 3 items
        prefs = UserImagePreferences(
            avoid_sources=[
                ImageSourceType.TWITTER_IMAGES,
                ImageSourceType.AI_GENERATION,
                ImageSourceType.GOOGLE_SEARCH_PINTEREST,
            ]
        )
        assert len(prefs.avoid_sources) == 3

        # Invalid: more than 3 items
        with pytest.raises(ValidationError) as exc_info:
            UserImagePreferences(
                avoid_sources=[
                    ImageSourceType.TWITTER_IMAGES,
                    ImageSourceType.AI_GENERATION,
                    ImageSourceType.GOOGLE_SEARCH_PINTEREST,
                    ImageSourceType.GOOGLE_SEARCH,
                ]
            )
        assert "at most 3 items" in str(exc_info.value)

    def test_preferred_sources_no_duplicates(self):
        """Test that preferred_sources cannot contain duplicates."""
        with pytest.raises(ValidationError) as exc_info:
            UserImagePreferences(
                preferred_sources=[
                    ImageSourceType.PEXELS,
                    ImageSourceType.UNSPLASH,
                    ImageSourceType.PEXELS,  # Duplicate
                ]
            )
        assert "must not contain duplicate sources" in str(exc_info.value)

    def test_avoid_sources_no_duplicates(self):
        """Test that avoid_sources cannot contain duplicates."""
        with pytest.raises(ValidationError) as exc_info:
            UserImagePreferences(
                avoid_sources=[
                    ImageSourceType.TWITTER_IMAGES,
                    ImageSourceType.AI_GENERATION,
                    ImageSourceType.TWITTER_IMAGES,  # Duplicate
                ]
            )
        assert "must not contain duplicate sources" in str(exc_info.value)

    def test_no_overlap_between_preferred_and_avoid(self):
        """Test that sources cannot be both preferred and avoided."""
        with pytest.raises(ValidationError) as exc_info:
            UserImagePreferences(
                preferred_sources=[ImageSourceType.PEXELS, ImageSourceType.UNSPLASH],
                avoid_sources=[ImageSourceType.UNSPLASH, ImageSourceType.TWITTER_IMAGES],
            )
        assert "cannot be both preferred and avoided" in str(exc_info.value)
        assert "unsplash" in str(exc_info.value).lower()

    def test_empty_preferred_sources_allowed(self):
        """Test that empty preferred_sources list is allowed."""
        prefs = UserImagePreferences(preferred_sources=[])
        assert prefs.preferred_sources == []

    def test_empty_avoid_sources_allowed(self):
        """Test that empty avoid_sources list is allowed."""
        prefs = UserImagePreferences(avoid_sources=[])
        assert prefs.avoid_sources == []

    def test_characters_dict_structure(self):
        """Test that characters field accepts dictionary."""
        character_data = {
            "hero": {
                "name": "Hero",
                "description": "Main character",
                "style": "anime",
            },
            "villain": {
                "name": "Villain",
                "description": "Antagonist",
                "style": "dark",
            },
        }
        prefs = UserImagePreferences(characters=character_data)
        assert len(prefs.characters) == 2
        assert "hero" in prefs.characters
        assert prefs.characters["hero"]["name"] == "Hero"

    def test_pinterest_boards_list(self):
        """Test that pinterest_boards accepts list of strings."""
        boards = ["tech-inspiration", "design-ideas", "color-palettes"]
        prefs = UserImagePreferences(pinterest_boards=boards)
        assert len(prefs.pinterest_boards) == 3
        assert "tech-inspiration" in prefs.pinterest_boards

    def test_category_preferences_dict(self):
        """Test that category_preferences accepts dictionary."""
        categories = {
            "technology": "professional",
            "art": "creative",
            "nature": "realistic",
            "anime": "illustrated",
        }
        prefs = UserImagePreferences(category_preferences=categories)
        assert len(prefs.category_preferences) == 4
        assert prefs.category_preferences["technology"] == "professional"

    def test_auto_select_enabled_boolean(self):
        """Test that auto_select_enabled is boolean."""
        prefs_enabled = UserImagePreferences(auto_select_enabled=True)
        assert prefs_enabled.auto_select_enabled is True

        prefs_disabled = UserImagePreferences(auto_select_enabled=False)
        assert prefs_disabled.auto_select_enabled is False

    def test_all_style_preferences_valid(self):
        """Test that all StylePreference values are valid for default_style."""
        for style in StylePreference:
            prefs = UserImagePreferences(default_style=style)
            assert prefs.default_style == style

    def test_all_source_types_valid_for_preferred(self):
        """Test that all ImageSourceType values are valid for preferred_sources."""
        # Test with up to 5 sources
        sources = list(ImageSourceType)[:5]
        prefs = UserImagePreferences(preferred_sources=sources)
        assert len(prefs.preferred_sources) == 5

    def test_all_source_types_valid_for_avoid(self):
        """Test that all ImageSourceType values are valid for avoid_sources."""
        # Test with up to 3 sources
        sources = list(ImageSourceType)[:3]
        prefs = UserImagePreferences(avoid_sources=sources)
        assert len(prefs.avoid_sources) == 3

    def test_realistic_user_preferences_scenario(self):
        """Test a realistic user preferences scenario."""
        prefs = UserImagePreferences(
            default_style=StylePreference.PROFESSIONAL,
            preferred_sources=[
                ImageSourceType.UNSPLASH,
                ImageSourceType.PEXELS,
            ],
            avoid_sources=[ImageSourceType.TWITTER_IMAGES],
            characters={
                "brand_mascot": {
                    "name": "Brand Mascot",
                    "description": "Friendly robot character for tech brand",
                    "style": "minimalist",
                    "reference_images": ["https://example.com/mascot.png"],
                }
            },
            pinterest_boards=["tech-aesthetics", "minimal-design"],
            category_preferences={
                "tech": "professional",
                "lifestyle": "casual",
                "business": "professional",
            },
            auto_select_enabled=True,
        )

        assert prefs.default_style == StylePreference.PROFESSIONAL
        assert len(prefs.preferred_sources) == 2
        assert ImageSourceType.TWITTER_IMAGES in prefs.avoid_sources
        assert "brand_mascot" in prefs.characters
        assert prefs.auto_select_enabled is True

    def test_minimal_valid_preferences(self):
        """Test creating preferences with minimal valid data."""
        prefs = UserImagePreferences(
            default_style=StylePreference.CASUAL,
        )
        assert prefs.default_style == StylePreference.CASUAL
        assert prefs.preferred_sources == []
        assert prefs.avoid_sources == []
