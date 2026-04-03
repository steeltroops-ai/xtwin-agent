"""Unit tests for configuration management."""

import pytest
from pydantic import ValidationError

from app.core.config import Settings


class TestScoreWeights:
    """Test score weight configuration and validation."""
    
    def test_default_score_weights(self, test_settings):
        """Test default score weights are properly configured."""
        assert test_settings.relevance_score_weight == 0.6
        assert test_settings.quality_score_weight == 0.3
        assert test_settings.source_score_weight == 0.1
    
    def test_score_weights_sum_to_one(self, test_settings):
        """Test that score weights sum to 1.0."""
        total = (
            test_settings.relevance_score_weight
            + test_settings.quality_score_weight
            + test_settings.source_score_weight
        )
        assert abs(total - 1.0) < 0.01
    
    def test_validate_score_weights_sum_method(self, test_settings):
        """Test validate_score_weights_sum method."""
        assert test_settings.validate_score_weights_sum() is True
    
    def test_score_weight_bounds_validation(self, minimal_env):
        """Test score weights must be between 0.0 and 1.0."""
        # Test invalid relevance weight
        with pytest.raises(ValidationError) as exc_info:
            Settings(**{**minimal_env, "relevance_score_weight": 1.5})
        assert "Score weight must be between 0.0 and 1.0" in str(exc_info.value)
        
        # Test negative weight
        with pytest.raises(ValidationError) as exc_info:
            Settings(**{**minimal_env, "quality_score_weight": -0.1})
        assert "Score weight must be between 0.0 and 1.0" in str(exc_info.value)
    
    def test_custom_score_weights(self, minimal_env):
        """Test custom score weight configuration."""
        custom_settings = Settings(
            **{
                **minimal_env,
                "relevance_score_weight": 0.7,
                "quality_score_weight": 0.2,
                "source_score_weight": 0.1,
            }
        )
        assert custom_settings.relevance_score_weight == 0.7
        assert custom_settings.quality_score_weight == 0.2
        assert custom_settings.source_score_weight == 0.1
        assert custom_settings.validate_score_weights_sum() is True


class TestImageAPIKeyValidation:
    """Test image API key validation."""

    
    def test_validate_image_api_keys_all_configured(self, test_settings):
        """Test validation when all image API keys are configured."""
        # Assuming test_settings has all keys configured
        api_status = test_settings.validate_image_api_keys()
        
        assert isinstance(api_status, dict)
        assert "pexels" in api_status
        assert "unsplash" in api_status
        assert "pixabay" in api_status
        assert "google_search" in api_status
        assert "twitter" in api_status
        assert "gemini" in api_status
    
    def test_validate_image_api_keys_none_configured(self, minimal_env):
        """Test validation when no image API keys are configured."""
        settings = Settings(**minimal_env)
        api_status = settings.validate_image_api_keys()
        
        assert api_status["pexels"] is False
        assert api_status["unsplash"] is False
        assert api_status["pixabay"] is False
        assert api_status["google_search"] is False
        assert api_status["twitter"] is False
        assert api_status["gemini"] is False
    
    def test_validate_image_api_keys_partial_configured(self, minimal_env):
        """Test validation when some image API keys are configured."""
        settings = Settings(
            **{
                **minimal_env,
                "pexels_api_key": "test_pexels_key",
                "unsplash_api_key": "test_unsplash_key",
            }
        )
        api_status = settings.validate_image_api_keys()
        
        assert api_status["pexels"] is True
        assert api_status["unsplash"] is True
        assert api_status["pixabay"] is False
        assert api_status["google_search"] is False
    
    def test_google_search_requires_both_keys(self, minimal_env):
        """Test Google Search requires both API key and engine ID."""
        # Only API key
        settings1 = Settings(
            **{**minimal_env, "google_search_api_key": "test_key"}
        )
        assert settings1.validate_image_api_keys()["google_search"] is False
        
        # Only engine ID
        settings2 = Settings(
            **{**minimal_env, "google_search_engine_id": "test_id"}
        )
        assert settings2.validate_image_api_keys()["google_search"] is False
        
        # Both configured
        settings3 = Settings(
            **{
                **minimal_env,
                "google_search_api_key": "test_key",
                "google_search_engine_id": "test_id",
            }
        )
        assert settings3.validate_image_api_keys()["google_search"] is True


class TestAvailableImageSources:
    """Test available image sources detection."""
    
    def test_get_available_sources_all_configured(self, minimal_env):
        """Test getting available sources when all are configured."""
        settings = Settings(
            **{
                **minimal_env,
                "pexels_api_key": "key1",
                "unsplash_api_key": "key2",
                "pixabay_api_key": "key3",
                "google_search_api_key": "key4",
                "google_search_engine_id": "id4",
                "twitter_bearer_token": "key5",
                "gemini_api_key": "key6",
            }
        )
        available = settings.get_available_image_sources()
        
        assert len(available) == 6
        assert "pexels" in available
        assert "unsplash" in available
        assert "pixabay" in available
        assert "google_search" in available
        assert "twitter" in available
        assert "gemini" in available
    
    def test_get_available_sources_none_configured(self, minimal_env):
        """Test getting available sources when none are configured."""
        settings = Settings(**minimal_env)
        available = settings.get_available_image_sources()
        
        assert len(available) == 0
        assert isinstance(available, list)
    
    def test_get_available_sources_partial_configured(self, minimal_env):
        """Test getting available sources when some are configured."""
        settings = Settings(
            **{
                **minimal_env,
                "pexels_api_key": "key1",
                "gemini_api_key": "key2",
            }
        )
        available = settings.get_available_image_sources()
        
        assert len(available) == 2
        assert "pexels" in available
        assert "gemini" in available
        assert "unsplash" not in available


class TestRateLimitConfiguration:
    """Test rate limit configuration."""
    
    def test_default_rate_limits(self, test_settings):
        """Test default rate limits are properly configured."""
        assert test_settings.pexels_rate_limit == 200
        assert test_settings.unsplash_rate_limit == 50
        assert test_settings.pixabay_rate_limit == 5000
        assert test_settings.google_search_daily_limit == 100
        assert test_settings.twitter_image_rate_limit == 180
        assert test_settings.gemini_daily_limit == 20
    
    def test_custom_rate_limits(self, minimal_env):
        """Test custom rate limit configuration."""
        settings = Settings(
            **{
                **minimal_env,
                "pexels_rate_limit": 100,
                "unsplash_rate_limit": 25,
            }
        )
        assert settings.pexels_rate_limit == 100
        assert settings.unsplash_rate_limit == 25


class TestFileStorageConfiguration:
    """Test file storage configuration."""
    
    def test_default_storage_path(self, test_settings):
        """Test default image storage path."""
        assert test_settings.image_storage_path == "storage/images"
    
    def test_default_base_url(self, test_settings):
        """Test default image base URL."""
        assert test_settings.image_base_url == "http://localhost:8000/images"
    
    def test_custom_storage_configuration(self, minimal_env):
        """Test custom storage configuration."""
        settings = Settings(
            **{
                **minimal_env,
                "image_storage_path": "/var/app/images",
                "image_base_url": "https://cdn.example.com/images",
            }
        )
        assert settings.image_storage_path == "/var/app/images"
        assert settings.image_base_url == "https://cdn.example.com/images"


class TestCacheConfiguration:
    """Test cache configuration."""
    
    def test_default_cache_settings(self, test_settings):
        """Test default cache configuration."""
        assert test_settings.cache_ttl == 3600
        assert test_settings.cache_max_size == 1000
    
    def test_custom_cache_settings(self, minimal_env):
        """Test custom cache configuration."""
        settings = Settings(
            **{
                **minimal_env,
                "cache_ttl": 7200,
                "cache_max_size": 5000,
            }
        )
        assert settings.cache_ttl == 7200
        assert settings.cache_max_size == 5000


class TestImageSelectionLimits:
    """Test image selection limits configuration."""
    
    def test_default_limits(self, test_settings):
        """Test default image selection limits."""
        assert test_settings.max_image_results == 50
        assert test_settings.default_image_results == 5
        assert test_settings.min_image_score_threshold == 0.3
    
    def test_custom_limits(self, minimal_env):
        """Test custom image selection limits."""
        settings = Settings(
            **{
                **minimal_env,
                "max_image_results": 100,
                "default_image_results": 10,
                "min_image_score_threshold": 0.5,
            }
        )
        assert settings.max_image_results == 100
        assert settings.default_image_results == 10
        assert settings.min_image_score_threshold == 0.5


# Fixtures

@pytest.fixture
def minimal_env():
    """Minimal environment variables for Settings."""
    return {
        "secret_key": "test_secret_key_minimum_32_chars_long_12345",
        "database_encryption_key": "test_encryption_key_32_chars_long_1234",
        "database_url": "postgresql://user:pass@localhost/testdb",
        "redis_url": "redis://localhost:6379/0",
        "cerebras_api_key": "test_cerebras_key",
        "openai_api_key": "test_openai_key",
    }


@pytest.fixture
def test_settings(minimal_env):
    """Test settings with all image API keys configured."""
    return Settings(
        **{
            **minimal_env,
            "pexels_api_key": "test_pexels_key",
            "unsplash_api_key": "test_unsplash_key",
            "pixabay_api_key": "test_pixabay_key",
            "google_search_api_key": "test_google_key",
            "google_search_engine_id": "test_engine_id",
            "twitter_bearer_token": "test_twitter_token",
            "gemini_api_key": "test_gemini_key",
        }
    )
