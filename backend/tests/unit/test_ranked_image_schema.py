"""Unit tests for RankedImage and ImageSearchResult schemas."""

import pytest
from pydantic import ValidationError


# Import schemas directly to avoid app initialization
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_path))

from app.features.images.schemas import (
    ImageSearchResult,
    ImageSourceType,
    RankedImage,
)


class TestImageSearchResult:
    """Test ImageSearchResult schema."""

    def test_valid_search_result(self):
        """Test creating a valid image search result."""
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
            description="Beautiful sunset",
            tags=["sunset", "nature", "sky"],
            thumbnail_url="https://example.com/thumb.jpg",
        )

        assert str(result.url) == "https://example.com/image.jpg"
        assert result.width == 1920
        assert result.height == 1080
        assert result.format == "JPEG"
        assert result.source == ImageSourceType.PEXELS
        assert result.photographer == "John Doe"
        assert len(result.tags) == 3

    def test_minimal_search_result(self):
        """Test creating a search result with only required fields."""
        result = ImageSearchResult(
            url="https://example.com/image.jpg",
            width=800,
            height=600,
            format="png",
            source=ImageSourceType.UNSPLASH,
            source_id="abc123",
            source_url="https://unsplash.com/photos/abc123",
        )

        assert result.photographer is None
        assert result.photographer_url is None
        assert result.description is None
        assert result.tags == []
        assert result.thumbnail_url is None

    def test_format_normalization(self):
        """Test that image format is normalized to uppercase."""
        result = ImageSearchResult(
            url="https://example.com/image.jpg",
            width=800,
            height=600,
            format="jpeg",
            source=ImageSourceType.PIXABAY,
            source_id="xyz789",
            source_url="https://pixabay.com/photos/xyz789",
        )

        assert result.format == "JPEG"

    def test_invalid_dimensions(self):
        """Test that invalid dimensions are rejected."""
        with pytest.raises(ValidationError) as exc_info:
            ImageSearchResult(
                url="https://example.com/image.jpg",
                width=0,
                height=600,
                format="JPEG",
                source=ImageSourceType.PEXELS,
                source_id="12345",
                source_url="https://pexels.com/photo/12345",
            )

        assert "Image dimensions must be positive" in str(exc_info.value)

    def test_empty_format_rejected(self):
        """Test that empty format is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            ImageSearchResult(
                url="https://example.com/image.jpg",
                width=800,
                height=600,
                format="   ",
                source=ImageSourceType.PEXELS,
                source_id="12345",
                source_url="https://pexels.com/photo/12345",
            )

        assert "Image format must be a non-empty string" in str(exc_info.value)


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
            photographer="Jane Smith",
            photographer_url="https://pexels.com/@janesmith",
            description="Mountain landscape",
            tags=["mountain", "landscape", "nature"],
            thumbnail_url="https://example.com/thumb.jpg",
            relevance_score=0.85,
            quality_score=0.92,
            source_score=0.75,
            final_score=0.85,
        )

        assert ranked.relevance_score == 0.85
        assert ranked.quality_score == 0.92
        assert ranked.source_score == 0.75
        assert ranked.final_score == 0.85
        assert str(ranked.url) == "https://example.com/image.jpg"

    def test_score_bounds_validation(self):
        """Test that scores must be in [0.0, 1.0] range."""
        # Test relevance_score out of bounds
        with pytest.raises(ValidationError) as exc_info:
            RankedImage(
                url="https://example.com/image.jpg",
                width=800,
                height=600,
                format="JPEG",
                source=ImageSourceType.PEXELS,
                source_id="12345",
                source_url="https://pexels.com/photo/12345",
                relevance_score=1.5,
                quality_score=0.8,
                source_score=0.7,
                final_score=0.9,
            )

        assert "less than or equal to 1" in str(exc_info.value).lower()

    def test_negative_score_rejected(self):
        """Test that negative scores are rejected."""
        with pytest.raises(ValidationError) as exc_info:
            RankedImage(
                url="https://example.com/image.jpg",
                width=800,
                height=600,
                format="JPEG",
                source=ImageSourceType.PEXELS,
                source_id="12345",
                source_url="https://pexels.com/photo/12345",
                relevance_score=0.8,
                quality_score=-0.1,
                source_score=0.7,
                final_score=0.6,
            )

        assert "greater than or equal to 0" in str(exc_info.value).lower()

    def test_from_search_result_factory(self):
        """Test creating RankedImage from ImageSearchResult."""
        search_result = ImageSearchResult(
            url="https://example.com/image.jpg",
            width=1920,
            height=1080,
            format="JPEG",
            source=ImageSourceType.UNSPLASH,
            source_id="abc123",
            source_url="https://unsplash.com/photos/abc123",
            photographer="Bob Wilson",
            description="City skyline",
            tags=["city", "skyline", "urban"],
        )

        ranked = RankedImage.from_search_result(
            result=search_result,
            relevance_score=0.9,
            quality_score=0.85,
            source_score=0.8,
        )

        assert str(ranked.url) == str(search_result.url)
        assert ranked.width == search_result.width
        assert ranked.height == search_result.height
        assert ranked.source == search_result.source
        assert ranked.photographer == "Bob Wilson"
        assert ranked.relevance_score == 0.9
        assert ranked.quality_score == 0.85
        assert ranked.source_score == 0.8
        # Check final score calculation: 0.9*0.6 + 0.85*0.3 + 0.8*0.1
        expected_final = 0.9 * 0.6 + 0.85 * 0.3 + 0.8 * 0.1
        assert abs(ranked.final_score - expected_final) < 0.001

    def test_from_search_result_with_invalid_scores(self):
        """Test that from_search_result validates score ranges."""
        search_result = ImageSearchResult(
            url="https://example.com/image.jpg",
            width=800,
            height=600,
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

    def test_calculate_final_score_default_weights(self):
        """Test calculating final score with default weights."""
        ranked = RankedImage(
            url="https://example.com/image.jpg",
            width=800,
            height=600,
            format="JPEG",
            source=ImageSourceType.PEXELS,
            source_id="12345",
            source_url="https://pexels.com/photo/12345",
            relevance_score=0.8,
            quality_score=0.9,
            source_score=0.7,
            final_score=0.82,
        )

        calculated = ranked.calculate_final_score()
        expected = 0.8 * 0.6 + 0.9 * 0.3 + 0.7 * 0.1
        assert abs(calculated - expected) < 0.001

    def test_calculate_final_score_custom_weights(self):
        """Test calculating final score with custom weights."""
        ranked = RankedImage(
            url="https://example.com/image.jpg",
            width=800,
            height=600,
            format="JPEG",
            source=ImageSourceType.PEXELS,
            source_id="12345",
            source_url="https://pexels.com/photo/12345",
            relevance_score=0.8,
            quality_score=0.9,
            source_score=0.7,
            final_score=0.82,
        )

        # Custom weights: equal weighting
        calculated = ranked.calculate_final_score(
            relevance_weight=0.33,
            quality_weight=0.34,
            source_weight=0.33,
        )
        expected = 0.8 * 0.33 + 0.9 * 0.34 + 0.7 * 0.33
        assert abs(calculated - expected) < 0.001

    def test_calculate_final_score_invalid_weights(self):
        """Test that calculate_final_score validates weight sum."""
        ranked = RankedImage(
            url="https://example.com/image.jpg",
            width=800,
            height=600,
            format="JPEG",
            source=ImageSourceType.PEXELS,
            source_id="12345",
            source_url="https://pexels.com/photo/12345",
            relevance_score=0.8,
            quality_score=0.9,
            source_score=0.7,
            final_score=0.82,
        )

        with pytest.raises(ValueError) as exc_info:
            ranked.calculate_final_score(
                relevance_weight=0.5,
                quality_weight=0.3,
                source_weight=0.1,
            )

        assert "Weights must sum to 1.0" in str(exc_info.value)

    def test_boundary_scores(self):
        """Test that boundary scores (0.0 and 1.0) are valid."""
        ranked = RankedImage(
            url="https://example.com/image.jpg",
            width=800,
            height=600,
            format="JPEG",
            source=ImageSourceType.PEXELS,
            source_id="12345",
            source_url="https://pexels.com/photo/12345",
            relevance_score=0.0,
            quality_score=1.0,
            source_score=0.5,
            final_score=0.35,
        )

        assert ranked.relevance_score == 0.0
        assert ranked.quality_score == 1.0
        assert ranked.source_score == 0.5

    def test_all_scores_at_maximum(self):
        """Test ranked image with all scores at maximum."""
        ranked = RankedImage(
            url="https://example.com/image.jpg",
            width=800,
            height=600,
            format="JPEG",
            source=ImageSourceType.AI_GENERATION,
            source_id="gen123",
            source_url="https://example.com/generated/gen123",
            relevance_score=1.0,
            quality_score=1.0,
            source_score=1.0,
            final_score=1.0,
        )

        assert ranked.relevance_score == 1.0
        assert ranked.quality_score == 1.0
        assert ranked.source_score == 1.0
        assert ranked.final_score == 1.0

    def test_all_scores_at_minimum(self):
        """Test ranked image with all scores at minimum."""
        ranked = RankedImage(
            url="https://example.com/image.jpg",
            width=800,
            height=600,
            format="JPEG",
            source=ImageSourceType.PIXABAY,
            source_id="pix456",
            source_url="https://pixabay.com/photos/pix456",
            relevance_score=0.0,
            quality_score=0.0,
            source_score=0.0,
            final_score=0.0,
        )

        assert ranked.relevance_score == 0.0
        assert ranked.quality_score == 0.0
        assert ranked.source_score == 0.0
        assert ranked.final_score == 0.0
