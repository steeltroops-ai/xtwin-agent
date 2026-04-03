"""Unit tests for all image schemas."""

import pytest
from pydantic import HttpUrl, ValidationError

# Import schemas directly to avoid app initialization
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_path))

from app.features.images.schemas import (
    CharacterProfile,
    ImageAnalysis,
    ImageSearchResult,
    ImageSourceType,
    ImageStrategy,
    ImageType,
    RankedImage,
    SpecificityLevel,
    StylePreference,
    UserImagePreferences,
)


class TestImageAnalysis:
    """Test ImageAnalysis schema."""

    def test_valid_image_analysis(self):
        """Test creating a valid ImageAnalysis."""
        analysis = ImageAnalysis(
            image_type=ImageType.PROFESSIONAL,
            specificity=SpecificityLevel.SPECIFIC,
            style_preference=StylePreference.REALISTIC,
            keywords=["business", "meeting", "office"],
            mood="professional",
            needs_custom_character=False,
            is_trending_topic=False,
            pinterest_style_match=False,
            confidence_score=0.85,
        )

        assert analysis.image_type == ImageType.PROFESSIONAL
        assert analysis.specificity == SpecificityLevel.SPECIFIC
        assert len(analysis.keywords) == 3
        assert analysis.confidence_score == 0.85

    def test_keywords_min_length(self):
        """Test that keywords must have at least 1 item."""
        with pytest.raises(ValidationError) as exc_info:
            ImageAnalysis(
                image_type=ImageType.CREATIVE,
                specificity=SpecificityLevel.GENERIC,
                style_preference=StylePreference.VIBRANT,
                keywords=[],
                mood="exciting",
                needs_custom_character=False,
                is_trending_topic=False,
                pinterest_style_match=False,
                confidence_score=0.7,
            )

        assert "at least 1 item" in str(exc_info.value)

    def test_keywords_max_length(self):
        """Test that keywords must have at most 10 items."""
        with pytest.raises(ValidationError) as exc_info:
            ImageAnalysis(
                image_type=ImageType.CREATIVE,
                specificity=SpecificityLevel.GENERIC,
                style_preference=StylePreference.VIBRANT,
                keywords=["a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k"],
                mood="exciting",
                needs_custom_character=False,
                is_trending_topic=False,
                pinterest_style_match=False,
                confidence_score=0.7,
            )

        assert "at most 10 items" in str(exc_info.value)

    def test_empty_keyword_rejected(self):
        """Test that empty keywords are rejected."""
        with pytest.raises(ValidationError) as exc_info:
            ImageAnalysis(
                image_type=ImageType.CREATIVE,
                specificity=SpecificityLevel.GENERIC,
                style_preference=StylePreference.VIBRANT,
                keywords=["valid", "   ", "another"],
                mood="exciting",
                needs_custom_character=False,
                is_trending_topic=False,
                pinterest_style_match=False,
                confidence_score=0.7,
            )

        assert "keywords must be non-empty strings" in str(exc_info.value)

    def test_confidence_score_bounds(self):
        """Test that confidence_score must be between 0.0 and 1.0."""
        with pytest.raises(ValidationError):
            ImageAnalysis(
                image_type=ImageType.CREATIVE,
                specificity=SpecificityLevel.GENERIC,
                style_preference=StylePreference.VIBRANT,
                keywords=["art"],
                mood="exciting",
                needs_custom_character=False,
                is_trending_topic=False,
                pinterest_style_match=False,
                confidence_score=1.5,
            )

        with pytest.raises(ValidationError):
            ImageAnalysis(
                image_type=ImageType.CREATIVE,
                specificity=SpecificityLevel.GENERIC,
                style_preference=StylePreference.VIBRANT,
                keywords=["art"],
                mood="exciting",
                needs_custom_character=False,
                is_trending_topic=False,
                pinterest_style_match=False,
                confidence_score=-0.1,
            )

    def test_empty_mood_rejected(self):
        """Test that empty mood is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            ImageAnalysis(
                image_type=ImageType.CREATIVE,
                specificity=SpecificityLevel.GENERIC,
                style_preference=StylePreference.VIBRANT,
                keywords=["art"],
                mood="   ",
                needs_custom_character=False,
                is_trending_topic=False,
                pinterest_style_match=False,
                confidence_score=0.7,
            )

        assert "mood must be a non-empty string" in str(exc_info.value)


class TestUserImagePreferences:
    """Test UserImagePreferences schema."""

    def test_valid_preferences(self):
        """Test creating valid user preferences."""
        prefs = UserImagePreferences(
            default_style=StylePreference.PROFESSIONAL,
            preferred_sources=[ImageSourceType.PEXELS, ImageSourceType.UNSPLASH],
            avoid_sources=[ImageSourceType.AI_GENERATION],
            auto_select_enabled=True,
        )

        assert prefs.default_style == StylePreference.PROFESSIONAL
        assert len(prefs.preferred_sources) == 2
        assert len(prefs.avoid_sources) == 1

    def test_preferred_sources_max_length(self):
        """Test that preferred_sources can have at most 5 items."""
        with pytest.raises(ValidationError) as exc_info:
            UserImagePreferences(
                preferred_sources=[
                    ImageSourceType.PEXELS,
                    ImageSourceType.UNSPLASH,
                    ImageSourceType.PIXABAY,
                    ImageSourceType.GOOGLE_SEARCH,
                    ImageSourceType.TWITTER_IMAGES,
                    ImageSourceType.AI_GENERATION,
                ]
            )

        assert "at most 5 items" in str(exc_info.value)

    def test_avoid_sources_max_length(self):
        """Test that avoid_sources can have at most 3 items."""
        with pytest.raises(ValidationError) as exc_info:
            UserImagePreferences(
                avoid_sources=[
                    ImageSourceType.PEXELS,
                    ImageSourceType.UNSPLASH,
                    ImageSourceType.PIXABAY,
                    ImageSourceType.GOOGLE_SEARCH,
                ]
            )

        assert "at most 3 items" in str(exc_info.value)

    def test_no_overlap_between_preferred_and_avoid(self):
        """Test that sources cannot be both preferred and avoided."""
        with pytest.raises(ValidationError) as exc_info:
            UserImagePreferences(
                preferred_sources=[ImageSourceType.PEXELS, ImageSourceType.UNSPLASH],
                avoid_sources=[ImageSourceType.PEXELS],
            )

        assert "Sources cannot be both preferred and avoided" in str(exc_info.value)

    def test_duplicate_preferred_sources_rejected(self):
        """Test that duplicate preferred sources are rejected."""
        with pytest.raises(ValidationError) as exc_info:
            UserImagePreferences(
                preferred_sources=[
                    ImageSourceType.PEXELS,
                    ImageSourceType.PEXELS,
                ]
            )

        assert "preferred_sources must not contain duplicate sources" in str(exc_info.value)

    def test_duplicate_avoid_sources_rejected(self):
        """Test that duplicate avoid sources are rejected."""
        with pytest.raises(ValidationError) as exc_info:
            UserImagePreferences(
                avoid_sources=[
                    ImageSourceType.PEXELS,
                    ImageSourceType.PEXELS,
                ]
            )

        assert "avoid_sources must not contain duplicate sources" in str(exc_info.value)

    def test_default_values(self):
        """Test that default values are set correctly."""
        prefs = UserImagePreferences()

        assert prefs.default_style == StylePreference.PROFESSIONAL
        assert prefs.preferred_sources == []
        assert prefs.avoid_sources == []
        assert prefs.characters == {}
        assert prefs.pinterest_boards == []
        assert prefs.category_preferences == {}
        assert prefs.auto_select_enabled is False


class TestCharacterProfile:
    """Test CharacterProfile schema."""

    def test_valid_character_profile(self):
        """Test creating a valid character profile."""
        profile = CharacterProfile(
            name="Hero Character",
            description="A brave hero with blue armor and a sword",
            reference_images=["https://example.com/image1.jpg"],
            style=StylePreference.ANIME,
            seed=12345,
            negative_prompt="blurry, low quality",
        )

        assert profile.name == "Hero Character"
        assert len(profile.description) >= 10
        assert profile.style == StylePreference.ANIME
        assert profile.seed == 12345

    def test_name_min_length(self):
        """Test that name must be at least 1 character."""
        with pytest.raises(ValidationError) as exc_info:
            CharacterProfile(
                name="   ",
                description="A character description that is long enough",
                style=StylePreference.ANIME,
            )

        assert "name must be a non-empty string" in str(exc_info.value)

    def test_description_min_length(self):
        """Test that description must be at least 10 characters."""
        with pytest.raises(ValidationError) as exc_info:
            CharacterProfile(
                name="Hero",
                description="Short",
                style=StylePreference.ANIME,
            )

        assert "at least 10 characters" in str(exc_info.value)

    def test_description_max_length(self):
        """Test that description must be at most 500 characters."""
        with pytest.raises(ValidationError) as exc_info:
            CharacterProfile(
                name="Hero",
                description="a" * 501,
                style=StylePreference.ANIME,
            )

        assert "at most 500 characters" in str(exc_info.value)

    def test_seed_must_be_positive(self):
        """Test that seed must be positive if provided."""
        with pytest.raises(ValidationError):
            CharacterProfile(
                name="Hero",
                description="A brave hero with blue armor",
                style=StylePreference.ANIME,
                seed=0,
            )

        with pytest.raises(ValidationError):
            CharacterProfile(
                name="Hero",
                description="A brave hero with blue armor",
                style=StylePreference.ANIME,
                seed=-1,
            )

    def test_duplicate_reference_images_rejected(self):
        """Test that duplicate reference images are rejected."""
        with pytest.raises(ValidationError) as exc_info:
            CharacterProfile(
                name="Hero",
                description="A brave hero with blue armor",
                style=StylePreference.ANIME,
                reference_images=[
                    "https://example.com/image1.jpg",
                    "https://example.com/image1.jpg",
                ],
            )

        assert "reference_images must not contain duplicate URLs" in str(exc_info.value)

    def test_empty_negative_prompt_becomes_none(self):
        """Test that empty negative prompt becomes None."""
        profile = CharacterProfile(
            name="Hero",
            description="A brave hero with blue armor",
            style=StylePreference.ANIME,
            negative_prompt="   ",
        )

        assert profile.negative_prompt is None

    def test_default_values(self):
        """Test that default values are set correctly."""
        profile = CharacterProfile(
            name="Hero",
            description="A brave hero with blue armor",
            style=StylePreference.ANIME,
        )

        assert profile.reference_images == []
        assert profile.seed is None
        assert profile.negative_prompt is None


class TestImageSearchResult:
    """Test ImageSearchResult schema."""

    def test_valid_search_result(self):
        """Test creating a valid search result."""
        result = ImageSearchResult(
            url="https://example.com/image.jpg",
            width=1920,
            height=1080,
            format="JPEG",
            source=ImageSourceType.PEXELS,
            source_id="12345",
            source_url="https://pexels.com/photo/12345",
            photographer="John Doe",
            photographer_url="https://pexels.com/@johndoe",
            description="A beautiful sunset",
            tags=["sunset", "nature", "sky"],
            thumbnail_url="https://example.com/thumb.jpg",
        )

        assert result.width == 1920
        assert result.height == 1080
        assert result.source == ImageSourceType.PEXELS
        assert len(result.tags) == 3

    def test_dimensions_must_be_positive(self):
        """Test that dimensions must be positive."""
        with pytest.raises(ValidationError):
            ImageSearchResult(
                url="https://example.com/image.jpg",
                width=0,
                height=1080,
                format="JPEG",
                source=ImageSourceType.PEXELS,
                source_id="12345",
                source_url="https://pexels.com/photo/12345",
            )

        with pytest.raises(ValidationError):
            ImageSearchResult(
                url="https://example.com/image.jpg",
                width=1920,
                height=-100,
                format="JPEG",
                source=ImageSourceType.PEXELS,
                source_id="12345",
                source_url="https://pexels.com/photo/12345",
            )

    def test_format_normalized_to_uppercase(self):
        """Test that format is normalized to uppercase."""
        result = ImageSearchResult(
            url="https://example.com/image.jpg",
            width=1920,
            height=1080,
            format="jpeg",
            source=ImageSourceType.PEXELS,
            source_id="12345",
            source_url="https://pexels.com/photo/12345",
        )

        assert result.format == "JPEG"

    def test_empty_format_rejected(self):
        """Test that empty format is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            ImageSearchResult(
                url="https://example.com/image.jpg",
                width=1920,
                height=1080,
                format="   ",
                source=ImageSourceType.PEXELS,
                source_id="12345",
                source_url="https://pexels.com/photo/12345",
            )

        assert "Image format must be a non-empty string" in str(exc_info.value)

    def test_default_values(self):
        """Test that default values are set correctly."""
        result = ImageSearchResult(
            url="https://example.com/image.jpg",
            width=1920,
            height=1080,
            format="JPEG",
            source=ImageSourceType.PEXELS,
            source_id="12345",
            source_url="https://pexels.com/photo/12345",
        )

        assert result.photographer is None
        assert result.photographer_url is None
        assert result.description is None
        assert result.tags == []
        assert result.thumbnail_url is None


class TestRankedImage:
    """Test RankedImage schema."""

    def test_valid_ranked_image(self):
        """Test creating a valid ranked image."""
        ranked = RankedImage(
            url="https://example.com/image.jpg",
            width=1920,
            height=1080,
            format="JPEG",
            source=ImageSourceType.PEXELS,
            source_id="12345",
            source_url="https://pexels.com/photo/12345",
            relevance_score=0.9,
            quality_score=0.8,
            source_score=0.7,
            final_score=0.85,
        )

        assert ranked.relevance_score == 0.9
        assert ranked.quality_score == 0.8
        assert ranked.source_score == 0.7
        assert ranked.final_score == 0.85

    def test_scores_must_be_in_range(self):
        """Test that all scores must be between 0.0 and 1.0."""
        with pytest.raises(ValidationError):
            RankedImage(
                url="https://example.com/image.jpg",
                width=1920,
                height=1080,
                format="JPEG",
                source=ImageSourceType.PEXELS,
                source_id="12345",
                source_url="https://pexels.com/photo/12345",
                relevance_score=1.5,
                quality_score=0.8,
                source_score=0.7,
                final_score=0.85,
            )

        with pytest.raises(ValidationError):
            RankedImage(
                url="https://example.com/image.jpg",
                width=1920,
                height=1080,
                format="JPEG",
                source=ImageSourceType.PEXELS,
                source_id="12345",
                source_url="https://pexels.com/photo/12345",
                relevance_score=0.9,
                quality_score=-0.1,
                source_score=0.7,
                final_score=0.85,
            )

    def test_from_search_result(self):
        """Test creating RankedImage from ImageSearchResult."""
        search_result = ImageSearchResult(
            url="https://example.com/image.jpg",
            width=1920,
            height=1080,
            format="JPEG",
            source=ImageSourceType.PEXELS,
            source_id="12345",
            source_url="https://pexels.com/photo/12345",
            photographer="John Doe",
            tags=["sunset", "nature"],
        )

        ranked = RankedImage.from_search_result(
            result=search_result,
            relevance_score=0.9,
            quality_score=0.8,
            source_score=0.7,
        )

        assert ranked.url == search_result.url
        assert ranked.width == search_result.width
        assert ranked.photographer == "John Doe"
        assert ranked.relevance_score == 0.9
        assert ranked.quality_score == 0.8
        assert ranked.source_score == 0.7
        # Check weighted final score: 0.9*0.6 + 0.8*0.3 + 0.7*0.1 = 0.54 + 0.24 + 0.07 = 0.85
        assert ranked.final_score == 0.85

    def test_from_search_result_validates_scores(self):
        """Test that from_search_result validates score ranges."""
        search_result = ImageSearchResult(
            url="https://example.com/image.jpg",
            width=1920,
            height=1080,
            format="JPEG",
            source=ImageSourceType.PEXELS,
            source_id="12345",
            source_url="https://pexels.com/photo/12345",
        )

        with pytest.raises(ValueError) as exc_info:
            RankedImage.from_search_result(
                result=search_result,
                relevance_score=1.5,
                quality_score=0.8,
                source_score=0.7,
            )

        assert "relevance_score must be in [0.0, 1.0]" in str(exc_info.value)

    def test_calculate_final_score(self):
        """Test calculating final score with custom weights."""
        ranked = RankedImage(
            url="https://example.com/image.jpg",
            width=1920,
            height=1080,
            format="JPEG",
            source=ImageSourceType.PEXELS,
            source_id="12345",
            source_url="https://pexels.com/photo/12345",
            relevance_score=0.9,
            quality_score=0.8,
            source_score=0.7,
            final_score=0.85,
        )

        # Test with default weights
        score = ranked.calculate_final_score()
        assert abs(score - 0.85) < 0.01

        # Test with custom weights
        score = ranked.calculate_final_score(
            relevance_weight=0.5,
            quality_weight=0.3,
            source_weight=0.2,
        )
        expected = 0.9 * 0.5 + 0.8 * 0.3 + 0.7 * 0.2
        assert abs(score - expected) < 0.01

    def test_calculate_final_score_validates_weights(self):
        """Test that calculate_final_score validates weights sum to 1.0."""
        ranked = RankedImage(
            url="https://example.com/image.jpg",
            width=1920,
            height=1080,
            format="JPEG",
            source=ImageSourceType.PEXELS,
            source_id="12345",
            source_url="https://pexels.com/photo/12345",
            relevance_score=0.9,
            quality_score=0.8,
            source_score=0.7,
            final_score=0.85,
        )

        with pytest.raises(ValueError) as exc_info:
            ranked.calculate_final_score(
                relevance_weight=0.5,
                quality_weight=0.3,
                source_weight=0.3,
            )

        assert "Weights must sum to 1.0" in str(exc_info.value)
