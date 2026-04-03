"""Unit tests for ImageStrategy schema."""

import pytest
from pydantic import ValidationError


# Import schemas directly to avoid app initialization
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_path))

from app.features.images.schemas import ImageSourceType, ImageStrategy


class TestImageSourceType:
    """Test ImageSourceType enum."""

    def test_all_source_types_defined(self):
        """Test that all required source types are defined."""
        expected_sources = {
            "pexels",
            "unsplash",
            "pixabay",
            "google_search",
            "google_search_pinterest",
            "twitter_images",
            "ai_generation",
        }
        actual_sources = {source.value for source in ImageSourceType}
        assert actual_sources == expected_sources

    def test_source_type_values(self):
        """Test that source type values are correct."""
        assert ImageSourceType.PEXELS.value == "pexels"
        assert ImageSourceType.UNSPLASH.value == "unsplash"
        assert ImageSourceType.PIXABAY.value == "pixabay"
        assert ImageSourceType.GOOGLE_SEARCH.value == "google_search"
        assert ImageSourceType.GOOGLE_SEARCH_PINTEREST.value == "google_search_pinterest"
        assert ImageSourceType.TWITTER_IMAGES.value == "twitter_images"
        assert ImageSourceType.AI_GENERATION.value == "ai_generation"


class TestImageStrategy:
    """Test ImageStrategy schema."""

    def test_valid_strategy_with_search_query(self):
        """Test creating a valid strategy with search query."""
        strategy = ImageStrategy(
            primary_source=ImageSourceType.PEXELS,
            secondary_sources=[ImageSourceType.UNSPLASH, ImageSourceType.PIXABAY],
            fallback_sources=[ImageSourceType.GOOGLE_SEARCH],
            search_query="sunset beach",
            filters={"orientation": "landscape"},
            priority_order=["pexels", "unsplash", "pixabay"],
        )

        assert strategy.primary_source == ImageSourceType.PEXELS
        assert len(strategy.secondary_sources) == 2
        assert len(strategy.fallback_sources) == 1
        assert strategy.search_query == "sunset beach"
        assert strategy.generation_prompt is None
        assert strategy.filters["orientation"] == "landscape"

    def test_valid_strategy_with_generation_prompt(self):
        """Test creating a valid strategy with generation prompt."""
        strategy = ImageStrategy(
            primary_source=ImageSourceType.AI_GENERATION,
            secondary_sources=[],
            fallback_sources=[ImageSourceType.PEXELS],
            generation_prompt="A futuristic cityscape at night",
            search_query="cityscape night",
            filters={},
            priority_order=["ai_generation", "pexels"],
        )

        assert strategy.primary_source == ImageSourceType.AI_GENERATION
        assert strategy.generation_prompt == "A futuristic cityscape at night"
        assert len(strategy.fallback_sources) == 1

    def test_missing_search_query_for_search_source(self):
        """Test that validation fails when search_query is missing for search sources."""
        with pytest.raises(ValidationError) as exc_info:
            ImageStrategy(
                primary_source=ImageSourceType.PEXELS,
                secondary_sources=[],
                fallback_sources=[],
                filters={},
                priority_order=[],
            )

        assert "search_query must be provided" in str(exc_info.value)

    def test_missing_generation_prompt_for_ai_source(self):
        """Test that validation fails when generation_prompt is missing for AI source."""
        with pytest.raises(ValidationError) as exc_info:
            ImageStrategy(
                primary_source=ImageSourceType.AI_GENERATION,
                secondary_sources=[],
                fallback_sources=[],
                filters={},
                priority_order=[],
            )

        assert "generation_prompt must be provided" in str(exc_info.value)

    def test_empty_search_query_rejected(self):
        """Test that empty search query is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            ImageStrategy(
                primary_source=ImageSourceType.PEXELS,
                secondary_sources=[],
                fallback_sources=[],
                search_query="   ",
                filters={},
                priority_order=[],
            )

        assert "must be a non-empty string" in str(exc_info.value)

    def test_empty_generation_prompt_rejected(self):
        """Test that empty generation prompt is rejected."""
        with pytest.raises(ValidationError) as exc_info:
            ImageStrategy(
                primary_source=ImageSourceType.AI_GENERATION,
                secondary_sources=[],
                fallback_sources=[],
                generation_prompt="   ",
                filters={},
                priority_order=[],
            )

        assert "must be a non-empty string" in str(exc_info.value)

    def test_default_values(self):
        """Test that default values are set correctly."""
        strategy = ImageStrategy(
            primary_source=ImageSourceType.PEXELS,
            search_query="test query",
        )

        assert strategy.secondary_sources == []
        assert strategy.fallback_sources == []
        assert strategy.generation_prompt is None
        assert strategy.filters == {}
        assert strategy.priority_order == []

    def test_multiple_sources_with_search_query(self):
        """Test strategy with multiple search sources."""
        strategy = ImageStrategy(
            primary_source=ImageSourceType.GOOGLE_SEARCH,
            secondary_sources=[
                ImageSourceType.PEXELS,
                ImageSourceType.UNSPLASH,
                ImageSourceType.PIXABAY,
            ],
            fallback_sources=[ImageSourceType.TWITTER_IMAGES],
            search_query="technology innovation",
            filters={"color": "blue"},
            priority_order=["google_search", "pexels", "unsplash"],
        )

        assert len(strategy.secondary_sources) == 3
        assert ImageSourceType.PEXELS in strategy.secondary_sources
        assert strategy.search_query == "technology innovation"

    def test_hybrid_strategy_with_both_query_and_prompt(self):
        """Test strategy with both search query and generation prompt."""
        strategy = ImageStrategy(
            primary_source=ImageSourceType.AI_GENERATION,
            secondary_sources=[ImageSourceType.PEXELS],
            fallback_sources=[ImageSourceType.GOOGLE_SEARCH],
            search_query="anime character",
            generation_prompt="Anime character with blue hair in cyberpunk setting",
            filters={"style": "anime"},
            priority_order=["ai_generation", "pexels", "google_search"],
        )

        assert strategy.search_query == "anime character"
        assert strategy.generation_prompt == "Anime character with blue hair in cyberpunk setting"
        assert strategy.primary_source == ImageSourceType.AI_GENERATION

    def test_search_query_max_length(self):
        """Test that search query respects max length."""
        long_query = "a" * 201
        with pytest.raises(ValidationError) as exc_info:
            ImageStrategy(
                primary_source=ImageSourceType.PEXELS,
                search_query=long_query,
            )

        assert "String should have at most 200 characters" in str(exc_info.value)

    def test_generation_prompt_max_length(self):
        """Test that generation prompt respects max length."""
        long_prompt = "a" * 501
        with pytest.raises(ValidationError) as exc_info:
            ImageStrategy(
                primary_source=ImageSourceType.AI_GENERATION,
                generation_prompt=long_prompt,
            )

        assert "String should have at most 500 characters" in str(exc_info.value)
