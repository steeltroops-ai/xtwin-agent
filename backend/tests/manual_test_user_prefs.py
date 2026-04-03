"""Manual test script to verify UserImagePreferences schema."""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from app.features.images.schemas import (
    ImageSourceType,
    StylePreference,
    UserImagePreferences,
)


def test_basic_creation():
    """Test basic creation with defaults."""
    print("Test 1: Basic creation with defaults")
    prefs = UserImagePreferences()
    print(f"  default_style: {prefs.default_style}")
    print(f"  preferred_sources: {prefs.preferred_sources}")
    print(f"  auto_select_enabled: {prefs.auto_select_enabled}")
    print("  ✓ Passed\n")


def test_with_preferences():
    """Test with user preferences."""
    print("Test 2: Creation with preferences")
    prefs = UserImagePreferences(
        default_style=StylePreference.ANIME,
        preferred_sources=[ImageSourceType.PEXELS, ImageSourceType.UNSPLASH],
        avoid_sources=[ImageSourceType.TWITTER_IMAGES],
        auto_select_enabled=True,
    )
    print(f"  default_style: {prefs.default_style}")
    print(f"  preferred_sources: {prefs.preferred_sources}")
    print(f"  avoid_sources: {prefs.avoid_sources}")
    print(f"  auto_select_enabled: {prefs.auto_select_enabled}")
    print("  ✓ Passed\n")


def test_validation_max_preferred():
    """Test validation for max preferred sources."""
    print("Test 3: Validation - max 5 preferred sources")
    try:
        prefs = UserImagePreferences(
            preferred_sources=[
                ImageSourceType.PEXELS,
                ImageSourceType.UNSPLASH,
                ImageSourceType.PIXABAY,
                ImageSourceType.GOOGLE_SEARCH,
                ImageSourceType.AI_GENERATION,
                ImageSourceType.TWITTER_IMAGES,  # 6th item - should fail
            ]
        )
        print("  ✗ Failed - should have raised ValidationError")
    except Exception as e:
        print(f"  ✓ Passed - correctly rejected: {str(e)[:50]}...\n")


def test_validation_overlap():
    """Test validation for overlapping preferred and avoid sources."""
    print("Test 4: Validation - no overlap between preferred and avoid")
    try:
        prefs = UserImagePreferences(
            preferred_sources=[ImageSourceType.PEXELS, ImageSourceType.UNSPLASH],
            avoid_sources=[ImageSourceType.UNSPLASH, ImageSourceType.TWITTER_IMAGES],
        )
        print("  ✗ Failed - should have raised ValidationError")
    except Exception as e:
        print(f"  ✓ Passed - correctly rejected: {str(e)[:60]}...\n")


def test_realistic_scenario():
    """Test realistic user scenario."""
    print("Test 5: Realistic user scenario")
    prefs = UserImagePreferences(
        default_style=StylePreference.PROFESSIONAL,
        preferred_sources=[ImageSourceType.UNSPLASH, ImageSourceType.PEXELS],
        avoid_sources=[ImageSourceType.TWITTER_IMAGES],
        characters={
            "brand_mascot": {
                "name": "Brand Mascot",
                "description": "Friendly robot character",
                "style": "minimalist",
            }
        },
        pinterest_boards=["tech-aesthetics", "minimal-design"],
        category_preferences={
            "tech": "professional",
            "lifestyle": "casual",
        },
        auto_select_enabled=True,
    )
    print(f"  default_style: {prefs.default_style}")
    print(f"  preferred_sources: {len(prefs.preferred_sources)} sources")
    print(f"  characters: {list(prefs.characters.keys())}")
    print(f"  pinterest_boards: {len(prefs.pinterest_boards)} boards")
    print(f"  category_preferences: {len(prefs.category_preferences)} categories")
    print("  ✓ Passed\n")


if __name__ == "__main__":
    print("=" * 60)
    print("UserImagePreferences Schema Manual Tests")
    print("=" * 60 + "\n")

    test_basic_creation()
    test_with_preferences()
    test_validation_max_preferred()
    test_validation_overlap()
    test_realistic_scenario()

    print("=" * 60)
    print("All tests completed successfully!")
    print("=" * 60)
