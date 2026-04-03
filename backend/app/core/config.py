"""Application configuration management."""

from functools import lru_cache
from typing import Literal

from pydantic import Field, PostgresDsn, RedisDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "XTwin Agent"
    environment: Literal["development", "staging", "production"] = "development"
    debug: bool = Field(default=False)
    api_version: str = "v1"
    
    # Security
    secret_key: str = Field(..., min_length=32)
    database_encryption_key: str = Field(..., min_length=32)
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    # Database
    database_url: PostgresDsn = Field(
        ...,
        description="PostgreSQL connection URL with pgvector"
    )
    db_pool_size: int = 10
    db_max_overflow: int = 20
    
    # Redis
    redis_url: RedisDsn = Field(..., description="Redis connection URL")
    redis_max_connections: int = 50
    
    # Cerebras Cloud API (primary LLM provider)
    cerebras_api_key: str = Field(..., description="Cerebras Cloud API key")
    cerebras_model: str = "llama3.1-8b"
    cerebras_max_tokens: int = 4096
    cerebras_temperature: float = 0.7
    cerebras_max_retries: int = 3
    
    # OpenAI (for embeddings only)
    openai_api_key: str = Field(..., description="OpenAI API key for embeddings")
    openai_embedding_model: str = "text-embedding-3-small"
    openai_max_retries: int = 3
    
    # Anthropic (optional fallback)
    anthropic_api_key: str | None = None
    anthropic_model: str = "claude-3-5-sonnet-20240620"
    
    # Twitter API (optional - users provide their own)
    twitter_api_key: str | None = None
    twitter_api_secret: str | None = None
    twitter_bearer_token: str | None = None
    
    # Celery
    celery_broker_url: str | None = None
    celery_result_backend: str | None = None
    
    # CORS
    cors_origins: list[str] = Field(
        default=["http://localhost:3000"],
        description="Allowed CORS origins"
    )
    
    # Rate Limiting
    rate_limit_enabled: bool = True
    rate_limit_per_minute: int = 60
    
    # Logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    
    # Monitoring
    sentry_dsn: str | None = None
    
    # Image Selection Configuration
    # Image API Keys
    pexels_api_key: str | None = None
    unsplash_api_key: str | None = None
    pixabay_api_key: str | None = None
    google_search_api_key: str | None = None
    google_search_engine_id: str | None = None
    gemini_api_key: str | None = None
    
    # Rate Limits per Source (requests per hour unless specified)
    pexels_rate_limit: int = 200  # 200 requests/hour
    unsplash_rate_limit: int = 50  # 50 requests/hour
    pixabay_rate_limit: int = 5000  # Generous limits
    google_search_daily_limit: int = 100  # 100 requests/day (free tier)
    twitter_image_rate_limit: int = 180  # Standard Twitter rate limit
    gemini_daily_limit: int = 20  # ~20 images/day (free tier)
    
    # File Storage Configuration
    image_storage_path: str = Field(
        default="storage/images",
        description="Local path for storing downloaded images"
    )
    image_base_url: str = Field(
        default="http://localhost:8000/images",
        description="Base URL for serving images"
    )
    
    # Cache Configuration
    cache_ttl: int = Field(
        default=3600,
        description="Cache TTL in seconds (default 1 hour)"
    )
    cache_max_size: int = Field(
        default=1000,
        description="Maximum number of cached entries per user"
    )
    
    # Score Weights
    relevance_score_weight: float = 0.6
    quality_score_weight: float = 0.3
    source_score_weight: float = 0.1
    
    # Image Selection Limits
    max_image_results: int = 50
    default_image_results: int = 5
    min_image_score_threshold: float = 0.3
    
    @field_validator("celery_broker_url", mode="before")
    @classmethod
    def set_celery_broker(cls, v: str | None, info) -> str:
        """Set Celery broker URL from Redis URL if not provided."""
        if v is None:
            redis_url = info.data.get("redis_url")
            if redis_url:
                return str(redis_url)
        return v or ""
    
    @field_validator("celery_result_backend", mode="before")
    @classmethod
    def set_celery_backend(cls, v: str | None, info) -> str:
        """Set Celery result backend from Redis URL if not provided."""
        if v is None:
            redis_url = info.data.get("redis_url")
            if redis_url:
                return str(redis_url)
        return v or ""
    
    @field_validator("relevance_score_weight", "quality_score_weight", "source_score_weight")
    @classmethod
    def validate_score_weights(cls, v: float) -> float:
        """Validate score weights are between 0.0 and 1.0."""
        if not 0.0 <= v <= 1.0:
            raise ValueError(f"Score weight must be between 0.0 and 1.0, got {v}")
        return v
    
    def validate_image_api_keys(self) -> dict[str, bool]:
        """Validate which image API keys are configured.
        
        Returns:
            Dictionary mapping source names to availability status.
        """
        return {
            "pexels": bool(self.pexels_api_key),
            "unsplash": bool(self.unsplash_api_key),
            "pixabay": bool(self.pixabay_api_key),
            "google_search": bool(self.google_search_api_key and self.google_search_engine_id),
            "twitter": bool(self.twitter_bearer_token),
            "gemini": bool(self.gemini_api_key),
        }
    
    def get_available_image_sources(self) -> list[str]:
        """Get list of available image sources based on configured API keys.
        
        Returns:
            List of source names that have valid API keys configured.
        """
        availability = self.validate_image_api_keys()
        return [source for source, available in availability.items() if available]
    
    def validate_score_weights_sum(self) -> bool:
        """Validate that score weights sum to approximately 1.0.
        
        Returns:
            True if weights sum to 1.0 (within tolerance), False otherwise.
        """
        total = self.relevance_score_weight + self.quality_score_weight + self.source_score_weight
        return abs(total - 1.0) < 0.01  # Allow small floating point errors
    
    @property
    def is_production(self) -> bool:
        """Check if running in production."""
        return self.environment == "production"
    
    @property
    def is_development(self) -> bool:
        """Check if running in development."""
        return self.environment == "development"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


# Global settings instance
settings = get_settings()
