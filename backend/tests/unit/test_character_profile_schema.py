"""Unit tests for CharacterProfile schema."""

import pytest
from pydantic import ValidationError


# Import schemas directly to avoid app initialization
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_path))

from app.features.images.schemas import (
    CharacterProfile,
    StylePreference,
)


class TestCharacterProfile:
    """Test CharacterProfile schema."""

    def test_valid_profile_with_all_fields(self):
        """Test creating a valid character profile with all fields."""
        profile = CharacterProfile(
            name="Hero Character",
            description="A brave hero with blue armor and a sword, standing tall and confident",
            reference_images=[
                "https://example.com/hero1.jpg",
                "https://example.com/hero2.jpg",
            ],
            style=StylePreference.ANIME,
            seed=12345,
            negative_prompt="blurry, low quality, distorted",
        )

        assert profile.name == "Hero Character"
        assert len(profile.description) >= 10
        assert len(profile.reference_images) == 2
        assert profile.style == StylePreference.ANIME
        assert profile.seed == 12345
        assert profile.negative_prompt == "blurry, low quality, distorted"

    def test_valid_profile_with_minimal_fields(self):
        """Test creating a valid character profile with only required fields."""
        profile = CharacterProfile(
            name="Simple Character",
            description="A simple character design with minimal details for testing",
            style=StylePreference.MINIMALIST,
        )

        assert profile.name == "Simple Character"
        assert profile.description == "A simple character design with minimal details for testing"
        assert profile.reference_images == []
        assert profile.style == StylePreference.MINIMALIST
        assert profile.seed is None
        assert profile.negative_prompt is None

    def test_name_required(self):
        """Test that name is required."""
        with pytest.raises(ValidationError) as exc_info:
            CharacterProfile(
                description="A character without a name",
                style=StylePreference.REALISTIC,
            )
        assert "name" in str(exc_info.value).lower()

    def test_name_non_empty(self):
        """Test that name must be non-empty."""
        with pytest.raises(ValidationError) as exc_info:
            CharacterProfile(
                name="",
                description="A character with empty name",
                style=StylePreference.REALISTIC,
            )
        assert "non-empty" in str(exc_info.value).lower()

    def test_name_whitespace_only(self):
        """Test that name with only whitespace is invalid."""
        with pytest.raises(ValidationError) as exc_info:
            CharacterProfile(
                name="   ",
                description="A character with whitespace name",
                style=StylePreference.REALISTIC,
            )
        assert "non-empty" in str(exc_info.value).lower()

    def test_name_strips_whitespace(self):
        """Test that name strips leading/trailing whitespace."""
        profile = CharacterProfile(
            name="  Hero  ",
            description="A character with whitespace in name",
            style=StylePreference.REALISTIC,
        )
        assert profile.name == "Hero"

    def test_name_max_length(self):
        """Test that name respects max length of 100 characters."""
        # Valid: exactly 100 characters
        long_name = "A" * 100
        profile = CharacterProfile(
            name=long_name,
            description="A character with a very long name for testing purposes",
            style=StylePreference.REALISTIC,
        )
        assert len(profile.name) == 100

        # Invalid: more than 100 characters
        with pytest.raises(ValidationError) as exc_info:
            CharacterProfile(
                name="A" * 101,
                description="A character with too long name",
                style=StylePreference.REALISTIC,
            )
        assert "100" in str(exc_info.value)

    def test_description_required(self):
        """Test that description is required."""
        with pytest.raises(ValidationError) as exc_info:
            CharacterProfile(
                name="Hero",
                style=StylePreference.REALISTIC,
            )
        assert "description" in str(exc_info.value).lower()

    def test_description_min_length(self):
        """Test that description must be at least 10 characters."""
        # Invalid: less than 10 characters
        with pytest.raises(ValidationError) as exc_info:
            CharacterProfile(
                name="Hero",
                description="Short",
                style=StylePreference.REALISTIC,
            )
        assert "10 characters" in str(exc_info.value).lower()

        # Valid: exactly 10 characters
        profile = CharacterProfile(
            name="Hero",
            description="Ten chars!",
            style=StylePreference.REALISTIC,
        )
        assert len(profile.description) == 10

    def test_description_max_length(self):
        """Test that description must be at most 500 characters."""
        # Valid: exactly 500 characters
        long_desc = "A" * 500
        profile = CharacterProfile(
            name="Hero",
            description=long_desc,
            style=StylePreference.REALISTIC,
        )
        assert len(profile.description) == 500

        # Invalid: more than 500 characters
        with pytest.raises(ValidationError) as exc_info:
            CharacterProfile(
                name="Hero",
                description="A" * 501,
                style=StylePreference.REALISTIC,
            )
        assert "500 characters" in str(exc_info.value).lower()

    def test_description_strips_whitespace(self):
        """Test that description strips leading/trailing whitespace."""
        profile = CharacterProfile(
            name="Hero",
            description="  A brave hero with blue armor  ",
            style=StylePreference.REALISTIC,
        )
        assert profile.description == "A brave hero with blue armor"

    def test_description_empty_after_strip(self):
        """Test that description with only whitespace is invalid."""
        with pytest.raises(ValidationError) as exc_info:
            CharacterProfile(
                name="Hero",
                description="          ",
                style=StylePreference.REALISTIC,
            )
        assert "non-empty" in str(exc_info.value).lower()

    def test_reference_images_valid_urls(self):
        """Test that reference_images accepts valid URLs."""
        profile = CharacterProfile(
            name="Hero",
            description="A brave hero with reference images",
            reference_images=[
                "https://example.com/image1.jpg",
                "https://example.com/image2.png",
                "https://cdn.example.com/images/hero.webp",
            ],
            style=StylePreference.REALISTIC,
        )
        assert len(profile.reference_images) == 3

    def test_reference_images_invalid_urls(self):
        """Test that reference_images rejects invalid URLs."""
        with pytest.raises(ValidationError) as exc_info:
            CharacterProfile(
                name="Hero",
                description="A brave hero with invalid reference",
                reference_images=["not-a-valid-url"],
                style=StylePreference.REALISTIC,
            )
        assert "url" in str(exc_info.value).lower()

    def test_reference_images_no_duplicates(self):
        """Test that reference_images cannot contain duplicate URLs."""
        with pytest.raises(ValidationError) as exc_info:
            CharacterProfile(
                name="Hero",
                description="A brave hero with duplicate references",
                reference_images=[
                    "https://example.com/image1.jpg",
                    "https://example.com/image2.jpg",
                    "https://example.com/image1.jpg",  # Duplicate
                ],
                style=StylePreference.REALISTIC,
            )
        assert "duplicate" in str(exc_info.value).lower()

    def test_reference_images_empty_list(self):
        """Test that reference_images can be an empty list."""
        profile = CharacterProfile(
            name="Hero",
            description="A brave hero without references",
            reference_images=[],
            style=StylePreference.REALISTIC,
        )
        assert profile.reference_images == []

    def test_reference_images_default_empty(self):
        """Test that reference_images defaults to empty list."""
        profile = CharacterProfile(
            name="Hero",
            description="A brave hero with default references",
            style=StylePreference.REALISTIC,
        )
        assert profile.reference_images == []

    def test_style_required(self):
        """Test that style is required."""
        with pytest.raises(ValidationError) as exc_info:
            CharacterProfile(
                name="Hero",
                description="A brave hero without style",
            )
        assert "style" in str(exc_info.value).lower()

    def test_style_valid_preferences(self):
        """Test that all StylePreference values are valid for style."""
        for style_pref in StylePreference:
            profile = CharacterProfile(
                name="Hero",
                description="A brave hero with various styles",
                style=style_pref,
            )
            assert profile.style == style_pref

    def test_seed_positive_integer(self):
        """Test that seed must be a positive integer."""
        # Valid: positive integers
        for seed_value in [1, 100, 999999]:
            profile = CharacterProfile(
                name="Hero",
                description="A brave hero with seed value",
                style=StylePreference.REALISTIC,
                seed=seed_value,
            )
            assert profile.seed == seed_value

        # Invalid: zero
        with pytest.raises(ValidationError) as exc_info:
            CharacterProfile(
                name="Hero",
                description="A brave hero with zero seed",
                style=StylePreference.REALISTIC,
                seed=0,
            )
        assert "greater than 0" in str(exc_info.value).lower()

        # Invalid: negative
        with pytest.raises(ValidationError) as exc_info:
            CharacterProfile(
                name="Hero",
                description="A brave hero with negative seed",
                style=StylePreference.REALISTIC,
                seed=-1,
            )
        assert "greater than 0" in str(exc_info.value).lower()

    def test_seed_optional(self):
        """Test that seed is optional."""
        profile = CharacterProfile(
            name="Hero",
            description="A brave hero without seed",
            style=StylePreference.REALISTIC,
        )
        assert profile.seed is None

    def test_negative_prompt_optional(self):
        """Test that negative_prompt is optional."""
        profile = CharacterProfile(
            name="Hero",
            description="A brave hero without negative prompt",
            style=StylePreference.REALISTIC,
        )
        assert profile.negative_prompt is None

    def test_negative_prompt_max_length(self):
        """Test that negative_prompt respects max length of 500 characters."""
        # Valid: exactly 500 characters
        long_prompt = "A" * 500
        profile = CharacterProfile(
            name="Hero",
            description="A brave hero with long negative prompt",
            style=StylePreference.REALISTIC,
            negative_prompt=long_prompt,
        )
        assert len(profile.negative_prompt) == 500

        # Invalid: more than 500 characters
        with pytest.raises(ValidationError) as exc_info:
            CharacterProfile(
                name="Hero",
                description="A brave hero with too long negative prompt",
                style=StylePreference.REALISTIC,
                negative_prompt="A" * 501,
            )
        assert "500" in str(exc_info.value)

    def test_negative_prompt_strips_whitespace(self):
        """Test that negative_prompt strips leading/trailing whitespace."""
        profile = CharacterProfile(
            name="Hero",
            description="A brave hero with whitespace in negative prompt",
            style=StylePreference.REALISTIC,
            negative_prompt="  blurry, low quality  ",
        )
        assert profile.negative_prompt == "blurry, low quality"

    def test_negative_prompt_empty_becomes_none(self):
        """Test that empty negative_prompt becomes None."""
        profile = CharacterProfile(
            name="Hero",
            description="A brave hero with empty negative prompt",
            style=StylePreference.REALISTIC,
            negative_prompt="   ",
        )
        assert profile.negative_prompt is None

    def test_realistic_anime_character_scenario(self):
        """Test a realistic anime character profile scenario."""
        profile = CharacterProfile(
            name="Sakura Warrior",
            description="A fierce anime warrior with pink hair, wearing traditional Japanese armor with cherry blossom motifs. She wields a katana and has a determined expression.",
            reference_images=[
                "https://example.com/sakura_ref1.jpg",
                "https://example.com/sakura_ref2.jpg",
            ],
            style=StylePreference.ANIME,
            seed=42,
            negative_prompt="western style, realistic, 3d render, blurry",
        )

        assert profile.name == "Sakura Warrior"
        assert "pink hair" in profile.description
        assert len(profile.reference_images) == 2
        assert profile.style == StylePreference.ANIME
        assert profile.seed == 42
        assert "realistic" in profile.negative_prompt

    def test_realistic_professional_character_scenario(self):
        """Test a realistic professional character profile scenario."""
        profile = CharacterProfile(
            name="Corporate Executive",
            description="A professional business executive in a modern office setting, wearing a tailored suit, confident posture, neutral background",
            style=StylePreference.PROFESSIONAL,
            seed=12345,
        )

        assert profile.name == "Corporate Executive"
        assert "business executive" in profile.description
        assert profile.style == StylePreference.PROFESSIONAL
        assert profile.seed == 12345
        assert profile.reference_images == []
        assert profile.negative_prompt is None

    def test_minimalist_character_scenario(self):
        """Test a minimalist character profile scenario."""
        profile = CharacterProfile(
            name="Simple Icon",
            description="A minimalist character design with clean lines, simple shapes, and limited color palette. Geometric and modern.",
            reference_images=["https://example.com/minimalist_ref.svg"],
            style=StylePreference.MINIMALIST,
            negative_prompt="detailed, complex, realistic, photographic",
        )

        assert profile.name == "Simple Icon"
        assert "minimalist" in profile.description
        assert len(profile.reference_images) == 1
        assert profile.style == StylePreference.MINIMALIST
        assert profile.seed is None
        assert "detailed" in profile.negative_prompt

    def test_character_profile_serialization(self):
        """Test that CharacterProfile can be serialized to dict."""
        profile = CharacterProfile(
            name="Test Character",
            description="A test character for serialization testing purposes",
            reference_images=["https://example.com/test.jpg"],
            style=StylePreference.ILLUSTRATED,
            seed=999,
            negative_prompt="test negative prompt",
        )

        profile_dict = profile.model_dump()

        assert profile_dict["name"] == "Test Character"
        assert profile_dict["description"] == "A test character for serialization testing purposes"
        assert len(profile_dict["reference_images"]) == 1
        assert profile_dict["style"] == "illustrated"
        assert profile_dict["seed"] == 999
        assert profile_dict["negative_prompt"] == "test negative prompt"

    def test_character_profile_from_dict(self):
        """Test that CharacterProfile can be created from dict."""
        data = {
            "name": "Dict Character",
            "description": "A character created from dictionary data for testing",
            "reference_images": ["https://example.com/dict.jpg"],
            "style": "vibrant",
            "seed": 777,
            "negative_prompt": "dull, monochrome",
        }

        profile = CharacterProfile(**data)

        assert profile.name == "Dict Character"
        assert profile.style == StylePreference.VIBRANT
        assert profile.seed == 777
