"""Unit tests for ImageAnalysis schema.

These tests verify the ImageAnalysis schema validation without requiring
database or application initialization.
"""

import sys
from pathlib import Path

import pytest

# Add backend to path for direct import
backend_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_path))

from pydantic import ValidationError

from app.features.images.schemas import (
    ImageAnalysis,
    ImageType,
    SpecificityLevel,
    StylePreference,
)


class TestImageAnalysisSchema:
    """Test suite for ImageAnalysis schema validation."""

    def test_valid_image_analysis(self):
        """Test creating a valid ImageAnalysis object."""
        analysis = ImageAnalysis(
            image_type=ImageType.PROFESSIONAL,
            specificity=SpecificityLevel.SPECIFIC,
            style_preference=StylePreference.REALISTIC,
            keywords=["startup", "technology", "innovation"],
            mood="exciting",
            needs_custom_character=False,
            is_trending_topic=False,
            pinterest_style_match=False,
            confidence_score=0.85,
        )

        assert analysis.image_type == ImageType.PROFESSIONAL
        assert analysis.specificity == SpecificityLevel.SPECIFIC
        assert analysis.style_preference == StylePreference.REALISTIC
        assert len(analysis.keywords) == 3
        assert analysis.mood == "exciting"
        assert analysis.confidence_score == 0.85

    def test_confidence_score_validation(self):
        """Test confidence_score must be between 0.0 and 1.0."""
        # Valid scores
        for score in [0.0, 0.5, 1.0]:
            analysis = ImageAnalysis(
                image_type=ImageType.CREATIVE,
                specificity=SpecificityLevel.GENERIC,
                style_preference=StylePreference.VIBRANT,
                keywords=["test"],
                mood="happy",
                needs_custom_character=False,
                is_trending_topic=False,
                pinterest_style_match=False,
                confidence_score=score,
            )
            assert analysis.confidence_score == score

        # Invalid scores
        with pytest.raises(ValidationError) as exc_info:
            ImageAnalysis(
                image_type=ImageType.CREATIVE,
                specificity=SpecificityLevel.GENERIC,
                style_preference=StylePreference.VIBRANT,
                keywords=["test"],
                mood="happy",
                needs_custom_character=False,
                is_trending_topic=False,
                pinterest_style_match=False,
                confidence_score=1.5,
            )
        assert "confidence_score" in str(exc_info.value)

        with pytest.raises(ValidationError) as exc_info:
            ImageAnalysis(
                image_type=ImageType.CREATIVE,
                specificity=SpecificityLevel.GENERIC,
                style_preference=StylePreference.VIBRANT,
                keywords=["test"],
                mood="happy",
                needs_custom_character=False,
                is_trending_topic=False,
                pinterest_style_match=False,
                confidence_score=-0.1,
            )
        assert "confidence_score" in str(exc_info.value)

    def test_keywords_validation(self):
        """Test keywords list must have 1-10 items."""
        # Valid: 1 keyword
        analysis = ImageAnalysis(
            image_type=ImageType.MEME,
            specificity=SpecificityLevel.TRENDING,
            style_preference=StylePreference.CASUAL,
            keywords=["funny"],
            mood="playful",
            needs_custom_character=False,
            is_trending_topic=True,
            pinterest_style_match=False,
            confidence_score=0.9,
        )
        assert len(analysis.keywords) == 1

        # Valid: 10 keywords
        analysis = ImageAnalysis(
            image_type=ImageType.TECHNICAL,
            specificity=SpecificityLevel.SPECIFIC,
            style_preference=StylePreference.PROFESSIONAL,
            keywords=["a", "b", "c", "d", "e", "f", "g", "h", "i", "j"],
            mood="professional",
            needs_custom_character=False,
            is_trending_topic=False,
            pinterest_style_match=False,
            confidence_score=0.7,
        )
        assert len(analysis.keywords) == 10

        # Invalid: empty list
        with pytest.raises(ValidationError) as exc_info:
            ImageAnalysis(
                image_type=ImageType.CREATIVE,
                specificity=SpecificityLevel.GENERIC,
                style_preference=StylePreference.VIBRANT,
                keywords=[],
                mood="happy",
                needs_custom_character=False,
                is_trending_topic=False,
                pinterest_style_match=False,
                confidence_score=0.5,
            )
        assert "keywords" in str(exc_info.value)

        # Invalid: more than 10 keywords
        with pytest.raises(ValidationError) as exc_info:
            ImageAnalysis(
                image_type=ImageType.CREATIVE,
                specificity=SpecificityLevel.GENERIC,
                style_preference=StylePreference.VIBRANT,
                keywords=["a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k"],
                mood="happy",
                needs_custom_character=False,
                is_trending_topic=False,
                pinterest_style_match=False,
                confidence_score=0.5,
            )
        assert "keywords" in str(exc_info.value)

    def test_keywords_non_empty_strings(self):
        """Test keywords must be non-empty strings."""
        with pytest.raises(ValidationError) as exc_info:
            ImageAnalysis(
                image_type=ImageType.CREATIVE,
                specificity=SpecificityLevel.GENERIC,
                style_preference=StylePreference.VIBRANT,
                keywords=["valid", "", "another"],
                mood="happy",
                needs_custom_character=False,
                is_trending_topic=False,
                pinterest_style_match=False,
                confidence_score=0.5,
            )
        assert "keywords must be non-empty strings" in str(exc_info.value)

    def test_mood_validation(self):
        """Test mood must be non-empty string."""
        # Valid mood
        analysis = ImageAnalysis(
            image_type=ImageType.INSPIRATIONAL,
            specificity=SpecificityLevel.GENERIC,
            style_preference=StylePreference.VIBRANT,
            keywords=["motivation"],
            mood="uplifting",
            needs_custom_character=False,
            is_trending_topic=False,
            pinterest_style_match=False,
            confidence_score=0.8,
        )
        assert analysis.mood == "uplifting"

        # Mood with whitespace should be stripped
        analysis = ImageAnalysis(
            image_type=ImageType.INSPIRATIONAL,
            specificity=SpecificityLevel.GENERIC,
            style_preference=StylePreference.VIBRANT,
            keywords=["motivation"],
            mood="  calm  ",
            needs_custom_character=False,
            is_trending_topic=False,
            pinterest_style_match=False,
            confidence_score=0.8,
        )
        assert analysis.mood == "calm"

    def test_enum_validation(self):
        """Test enum fields validate correctly."""
        # Invalid image_type
        with pytest.raises(ValidationError) as exc_info:
            ImageAnalysis(
                image_type="invalid_type",
                specificity=SpecificityLevel.GENERIC,
                style_preference=StylePreference.VIBRANT,
                keywords=["test"],
                mood="happy",
                needs_custom_character=False,
                is_trending_topic=False,
                pinterest_style_match=False,
                confidence_score=0.5,
            )
        assert "image_type" in str(exc_info.value)

        # Invalid specificity
        with pytest.raises(ValidationError) as exc_info:
            ImageAnalysis(
                image_type=ImageType.CREATIVE,
                specificity="invalid_level",
                style_preference=StylePreference.VIBRANT,
                keywords=["test"],
                mood="happy",
                needs_custom_character=False,
                is_trending_topic=False,
                pinterest_style_match=False,
                confidence_score=0.5,
            )
        assert "specificity" in str(exc_info.value)

        # Invalid style_preference
        with pytest.raises(ValidationError) as exc_info:
            ImageAnalysis(
                image_type=ImageType.CREATIVE,
                specificity=SpecificityLevel.GENERIC,
                style_preference="invalid_style",
                keywords=["test"],
                mood="happy",
                needs_custom_character=False,
                is_trending_topic=False,
                pinterest_style_match=False,
                confidence_score=0.5,
            )
        assert "style_preference" in str(exc_info.value)

    def test_all_image_types(self):
        """Test all ImageType enum values are valid."""
        for image_type in ImageType:
            analysis = ImageAnalysis(
                image_type=image_type,
                specificity=SpecificityLevel.GENERIC,
                style_preference=StylePreference.REALISTIC,
                keywords=["test"],
                mood="neutral",
                needs_custom_character=False,
                is_trending_topic=False,
                pinterest_style_match=False,
                confidence_score=0.5,
            )
            assert analysis.image_type == image_type

    def test_all_specificity_levels(self):
        """Test all SpecificityLevel enum values are valid."""
        for specificity in SpecificityLevel:
            analysis = ImageAnalysis(
                image_type=ImageType.CREATIVE,
                specificity=specificity,
                style_preference=StylePreference.REALISTIC,
                keywords=["test"],
                mood="neutral",
                needs_custom_character=False,
                is_trending_topic=False,
                pinterest_style_match=False,
                confidence_score=0.5,
            )
            assert analysis.specificity == specificity

    def test_all_style_preferences(self):
        """Test all StylePreference enum values are valid."""
        for style in StylePreference:
            analysis = ImageAnalysis(
                image_type=ImageType.CREATIVE,
                specificity=SpecificityLevel.GENERIC,
                style_preference=style,
                keywords=["test"],
                mood="neutral",
                needs_custom_character=False,
                is_trending_topic=False,
                pinterest_style_match=False,
                confidence_score=0.5,
            )
            assert analysis.style_preference == style
