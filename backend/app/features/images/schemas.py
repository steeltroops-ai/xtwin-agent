"""Image feature schemas."""

from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field, HttpUrl, field_validator


class ImageType(str, Enum):
    """Enum for image type classification."""

    PROFESSIONAL = "professional"
    CREATIVE = "creative"
    TECHNICAL = "technical"
    CHARACTER = "character"
    MEME = "meme"
    INSPIRATIONAL = "inspirational"
    PRODUCT = "product"
    NATURE = "nature"


class SpecificityLevel(str, Enum):
    """Enum for image specificity level."""

    GENERIC = "generic"
    SPECIFIC = "specific"
    UNIQUE = "unique"
    TRENDING = "trending"


class StylePreference(str, Enum):
    """Enum for image style preference."""

    REALISTIC = "realistic"
    ILLUSTRATED = "illustrated"
    MINIMALIST = "minimalist"
    VIBRANT = "vibrant"
    DARK = "dark"
    ANIME = "anime"
    PROFESSIONAL = "professional"
    CASUAL = "casual"


class ImageSourceType(str, Enum):
    """Enum for image source types."""

    PEXELS = "pexels"
    UNSPLASH = "unsplash"
    PIXABAY = "pixabay"
    GOOGLE_SEARCH = "google_search"
    GOOGLE_SEARCH_PINTEREST = "google_search_pinterest"
    TWITTER_IMAGES = "twitter_images"
    AI_GENERATION = "ai_generation"


class ImageAnalysis(BaseModel):
    """AI analysis of tweet content for image selection.
    
    This schema represents the structured output from AI analysis of tweet content,
    determining what type of image would best complement the tweet.
    """

    image_type: ImageType = Field(
        ...,
        description="Type of image needed (professional, creative, technical, character, meme, etc.)"
    )
    specificity: SpecificityLevel = Field(
        ...,
        description="Level of specificity required (generic, specific, unique, trending)"
    )
    style_preference: StylePreference = Field(
        ...,
        description="Preferred visual style (realistic, illustrated, minimalist, anime, etc.)"
    )
    keywords: list[str] = Field(
        ...,
        description="Key concepts for image search (1-10 items)",
        min_length=1,
        max_length=10
    )
    mood: str = Field(
        ...,
        description="Emotional tone of the image (exciting, calm, professional, playful, etc.)",
        min_length=1,
        max_length=50
    )
    needs_custom_character: bool = Field(
        ...,
        description="Whether a custom character or AI generation is needed"
    )
    is_trending_topic: bool = Field(
        ...,
        description="Whether the tweet is about a trending topic"
    )
    pinterest_style_match: bool = Field(
        ...,
        description="Whether the content matches Pinterest-style imagery"
    )
    confidence_score: float = Field(
        ...,
        description="Confidence score of the analysis (0.0 to 1.0)",
        ge=0.0,
        le=1.0
    )

    @field_validator("keywords")
    @classmethod
    def validate_keywords_count(cls, v: list[str]) -> list[str]:
        """Validate that keywords list has 1-10 items."""
        if not v:
            raise ValueError("keywords list must contain at least 1 item")
        if len(v) > 10:
            raise ValueError("keywords list must contain at most 10 items")
        # Validate each keyword is non-empty
        for keyword in v:
            if not keyword or not keyword.strip():
                raise ValueError("keywords must be non-empty strings")
        return v

    @field_validator("mood")
    @classmethod
    def validate_mood(cls, v: str) -> str:
        """Validate that mood is non-empty."""
        if not v or not v.strip():
            raise ValueError("mood must be a non-empty string")
        return v.strip()


class ImageStrategy(BaseModel):
    """Strategy for image source selection.
    
    This schema represents the strategy for selecting image sources based on
    content analysis. It defines which sources to use, in what order, and
    what search queries or generation prompts to use.
    """

    primary_source: ImageSourceType = Field(
        ...,
        description="Primary image source to try first"
    )
    secondary_sources: list[ImageSourceType] = Field(
        default_factory=list,
        description="Secondary sources to try in parallel if primary is insufficient"
    )
    fallback_sources: list[ImageSourceType] = Field(
        default_factory=list,
        description="Fallback sources to try if primary and secondary fail"
    )
    search_query: str | None = Field(
        default=None,
        description="Search query for stock photo and search sources",
        max_length=200
    )
    generation_prompt: str | None = Field(
        default=None,
        description="Prompt for AI image generation",
        max_length=500
    )
    filters: dict[str, Any] = Field(
        default_factory=dict,
        description="Additional filters for image search (orientation, color, etc.)"
    )
    priority_order: list[str] = Field(
        default_factory=list,
        description="Priority order for source selection"
    )

    @field_validator("primary_source", "secondary_sources", "fallback_sources")
    @classmethod
    def validate_at_least_one_source(cls, v, info):
        """Validate that at least one source is specified."""
        # Check if we have the primary_source field
        if info.field_name == "primary_source":
            if v is None:
                raise ValueError("primary_source must be specified")
        return v

    @field_validator("search_query", "generation_prompt")
    @classmethod
    def validate_query_or_prompt(cls, v, info):
        """Validate that search_query or generation_prompt is provided based on source type."""
        # This validation will be enhanced when we have access to all fields
        # For now, we just ensure they're valid strings if provided
        if v is not None and not v.strip():
            raise ValueError(f"{info.field_name} must be a non-empty string if provided")
        return v.strip() if v else None

    def model_post_init(self, __context) -> None:
        """Post-initialization validation to ensure query or prompt is provided."""
        # Collect all sources
        all_sources = [self.primary_source] + self.secondary_sources + self.fallback_sources
        
        # Check if any source requires search_query
        search_sources = {
            ImageSourceType.PEXELS,
            ImageSourceType.UNSPLASH,
            ImageSourceType.PIXABAY,
            ImageSourceType.GOOGLE_SEARCH,
            ImageSourceType.GOOGLE_SEARCH_PINTEREST,
            ImageSourceType.TWITTER_IMAGES
        }
        
        # Check if any source requires generation_prompt
        generation_sources = {ImageSourceType.AI_GENERATION}
        
        has_search_source = any(source in search_sources for source in all_sources)
        has_generation_source = any(source in generation_sources for source in all_sources)
        
        # Validate that appropriate query/prompt is provided
        if has_search_source and not self.search_query:
            raise ValueError("search_query must be provided when using search-based sources")
        
        if has_generation_source and not self.generation_prompt:
            raise ValueError("generation_prompt must be provided when using AI_GENERATION source")


class ImageSearchRequest(BaseModel):
    """Schema for image search request."""

    query: str = Field(..., min_length=1, max_length=200)
    source: str | None = Field(default=None, pattern="^(pexels|unsplash|pixabay|all)$")
    per_page: int = Field(default=15, ge=1, le=50)
    page: int = Field(default=1, ge=1)
    orientation: str | None = Field(default=None, pattern="^(landscape|portrait|square)$")


class ImageSource(BaseModel):
    """Schema for image source information."""

    source: str
    source_id: str
    source_url: HttpUrl
    photographer: str | None = None
    photographer_url: HttpUrl | None = None


class ImageResponse(BaseModel):
    """Schema for image response."""

    id: str
    url: HttpUrl
    width: int
    height: int
    format: str
    source_info: ImageSource
    description: str | None = None
    tags: list[str] = []
    thumbnail_url: HttpUrl | None = None


class ImageSearchResponse(BaseModel):
    """Schema for image search response."""

    images: list[ImageResponse]
    total: int
    page: int
    per_page: int
    source: str


class ImageDownloadRequest(BaseModel):
    """Schema for image download request."""

    image_id: str
    source: str
    source_url: HttpUrl


class ImageDownloadResponse(BaseModel):
    """Schema for image download response."""

    id: int
    local_path: str
    url: str
    width: int
    height: int
    format: str
    size_bytes: int
    created_at: datetime

    class Config:
        from_attributes = True


class ImageLibraryResponse(BaseModel):
    """Schema for image library response."""

    images: list[ImageDownloadResponse]
    total: int
    page: int
    page_size: int


class AIImageGenerateRequest(BaseModel):
    """Schema for AI image generation request."""

    prompt: str = Field(..., min_length=1, max_length=500)
    style: str | None = Field(default=None, pattern="^(professional|anime|minimalist|cyberpunk|watercolor|3d_render)$")
    negative_prompt: str | None = Field(default=None, max_length=500)
    width: int = Field(default=1024, ge=512, le=2048)
    height: int = Field(default=1024, ge=512, le=2048)
    num_images: int = Field(default=1, ge=1, le=4)


class AIImageGenerateResponse(BaseModel):
    """Schema for AI image generation response."""

    job_id: str
    status: str
    images: list[ImageResponse] | None = None
    error: str | None = None


class UserImagePreferences(BaseModel):
    """User preferences for image selection.

    This schema represents user-specific preferences that influence image
    source selection and AI generation. Preferences are stored per user
    and applied during the strategy selection phase.
    """

    default_style: StylePreference = Field(
        default=StylePreference.PROFESSIONAL,
        description="Default style preference for image selection"
    )
    preferred_sources: list[ImageSourceType] = Field(
        default_factory=list,
        description="Ordered list of preferred image sources (max 5)",
        max_length=5
    )
    avoid_sources: list[ImageSourceType] = Field(
        default_factory=list,
        description="List of sources to avoid (max 3)",
        max_length=3
    )
    characters: dict[str, Any] = Field(
        default_factory=dict,
        description="Character profiles for consistent AI generation (references CharacterProfile)"
    )
    pinterest_boards: list[str] = Field(
        default_factory=list,
        description="Pinterest board URLs or names for style reference"
    )
    category_preferences: dict[str, str] = Field(
        default_factory=dict,
        description="Category-specific style preferences (e.g., {'tech': 'professional', 'art': 'creative'})"
    )
    auto_select_enabled: bool = Field(
        default=False,
        description="Whether to enable automatic image selection"
    )

    @field_validator("default_style")
    @classmethod
    def validate_default_style(cls, v: StylePreference) -> StylePreference:
        """Validate that default_style is a valid StylePreference value."""
        if not isinstance(v, StylePreference):
            raise ValueError(f"default_style must be a valid StylePreference, got {v}")
        return v

    @field_validator("preferred_sources")
    @classmethod
    def validate_preferred_sources(cls, v: list[ImageSourceType]) -> list[ImageSourceType]:
        """Validate that preferred_sources contains valid source types and max 5 items."""
        if len(v) > 5:
            raise ValueError("preferred_sources must contain at most 5 items")

        # Validate each source is a valid ImageSourceType
        for source in v:
            if not isinstance(source, ImageSourceType):
                raise ValueError(f"preferred_sources must contain valid ImageSourceType values, got {source}")

        # Check for duplicates
        if len(v) != len(set(v)):
            raise ValueError("preferred_sources must not contain duplicate sources")

        return v

    @field_validator("avoid_sources")
    @classmethod
    def validate_avoid_sources(cls, v: list[ImageSourceType]) -> list[ImageSourceType]:
        """Validate that avoid_sources contains valid source types and max 3 items."""
        if len(v) > 3:
            raise ValueError("avoid_sources must contain at most 3 items")

        # Validate each source is a valid ImageSourceType
        for source in v:
            if not isinstance(source, ImageSourceType):
                raise ValueError(f"avoid_sources must contain valid ImageSourceType values, got {source}")

        # Check for duplicates
        if len(v) != len(set(v)):
            raise ValueError("avoid_sources must not contain duplicate sources")

        return v

    def model_post_init(self, __context) -> None:
        """Post-initialization validation to ensure preferred and avoid sources don't overlap."""
        # Check for overlap between preferred and avoid sources
        preferred_set = set(self.preferred_sources)
        avoid_set = set(self.avoid_sources)

        overlap = preferred_set & avoid_set
        if overlap:
            raise ValueError(
                f"Sources cannot be both preferred and avoided: {', '.join(str(s.value) for s in overlap)}"
            )





class CharacterProfile(BaseModel):
    """Character profile for consistent AI image generation.
    
    This schema represents a character profile that users can create to maintain
    consistency in AI-generated images. Each profile includes character details,
    visual style preferences, and optional generation parameters like seed values
    for reproducibility.
    
    Character profiles are user-private and can be referenced during image
    generation to ensure consistent character appearance across multiple images.
    """

    name: str = Field(
        ...,
        description="Unique name for the character profile (per user)",
        min_length=1,
        max_length=100
    )
    description: str = Field(
        ...,
        description="Detailed description of the character (10-500 characters)",
        min_length=10,
        max_length=500
    )
    reference_images: list[HttpUrl] = Field(
        default_factory=list,
        description="List of reference image URLs for the character"
    )
    style: StylePreference = Field(
        ...,
        description="Visual style for character generation (realistic, anime, illustrated, etc.)"
    )
    seed: int | None = Field(
        default=None,
        description="Optional seed value for reproducible generation (must be positive)",
        gt=0
    )
    negative_prompt: str | None = Field(
        default=None,
        description="Optional negative prompt to avoid unwanted features",
        max_length=500
    )

    @field_validator("name")
    @classmethod
    def validate_name(cls, v: str) -> str:
        """Validate that name is non-empty and properly formatted."""
        if not v or not v.strip():
            raise ValueError("name must be a non-empty string")
        
        # Strip whitespace
        v = v.strip()
        
        # Ensure name is not too short after stripping
        if len(v) < 1:
            raise ValueError("name must contain at least 1 character")
        
        return v

    @field_validator("description")
    @classmethod
    def validate_description(cls, v: str) -> str:
        """Validate that description is within 10-500 characters."""
        if not v or not v.strip():
            raise ValueError("description must be a non-empty string")
        
        # Strip whitespace for validation
        v = v.strip()
        
        if len(v) < 10:
            raise ValueError("description must be at least 10 characters long")
        
        if len(v) > 500:
            raise ValueError("description must be at most 500 characters long")
        
        return v

    @field_validator("reference_images")
    @classmethod
    def validate_reference_images(cls, v: list[HttpUrl]) -> list[HttpUrl]:
        """Validate that reference_images contains valid URLs."""
        # Pydantic's HttpUrl already validates URL format
        # We just need to ensure the list is valid
        if v is None:
            return []
        
        # Check for duplicates
        url_strings = [str(url) for url in v]
        if len(url_strings) != len(set(url_strings)):
            raise ValueError("reference_images must not contain duplicate URLs")
        
        return v

    @field_validator("style")
    @classmethod
    def validate_style(cls, v: StylePreference) -> StylePreference:
        """Validate that style is a valid StylePreference value."""
        if not isinstance(v, StylePreference):
            raise ValueError(f"style must be a valid StylePreference, got {v}")
        return v

    @field_validator("negative_prompt")
    @classmethod
    def validate_negative_prompt(cls, v: str | None) -> str | None:
        """Validate that negative_prompt is properly formatted if provided."""
        if v is None:
            return None
        
        # Strip whitespace
        v = v.strip()
        
        # If empty after stripping, return None
        if not v:
            return None
        
        return v


class ImageSearchResult(BaseModel):
    """Schema for image search result from any source.

    This schema represents a raw image result from any image source
    (stock photos, Google search, Twitter, AI generation). It contains
    the basic image data and source attribution before ranking.
    """

    url: HttpUrl = Field(
        ...,
        description="URL of the image"
    )
    width: int = Field(
        ...,
        description="Image width in pixels",
        gt=0
    )
    height: int = Field(
        ...,
        description="Image height in pixels",
        gt=0
    )
    format: str = Field(
        ...,
        description="Image format (JPEG, PNG, WebP, etc.)",
        max_length=20
    )
    source: ImageSourceType = Field(
        ...,
        description="Source of the image"
    )
    source_id: str = Field(
        ...,
        description="Unique identifier from the source",
        min_length=1
    )
    source_url: HttpUrl = Field(
        ...,
        description="URL to the image on the source platform"
    )
    photographer: str | None = Field(
        default=None,
        description="Photographer or creator name"
    )
    photographer_url: HttpUrl | None = Field(
        default=None,
        description="URL to photographer's profile"
    )
    description: str | None = Field(
        default=None,
        description="Image description or alt text",
        max_length=500
    )
    tags: list[str] = Field(
        default_factory=list,
        description="Tags or keywords associated with the image"
    )
    thumbnail_url: HttpUrl | None = Field(
        default=None,
        description="URL of thumbnail version"
    )

    @field_validator("width", "height")
    @classmethod
    def validate_dimensions(cls, v: int) -> int:
        """Validate that dimensions are positive."""
        if v <= 0:
            raise ValueError("Image dimensions must be positive")
        return v

    @field_validator("format")
    @classmethod
    def validate_format(cls, v: str) -> str:
        """Validate and normalize image format."""
        if not v or not v.strip():
            raise ValueError("Image format must be a non-empty string")
        return v.strip().upper()


class RankedImage(BaseModel):
    """Schema for ranked image with scoring fields.

    This schema represents a scored image result from the ranking process.
    It includes the original image data along with multiple scoring dimensions
    that are combined into a final score for ranking purposes.

    Scoring dimensions:
    - relevance_score: AI-based relevance to tweet content (weight 0.6)
    - quality_score: Based on resolution and composition (weight 0.3)
    - source_score: Based on source preference (weight 0.1)
    - final_score: Weighted combination of all scores

    All scores must be in the range [0.0, 1.0] where:
    - 0.0 = lowest quality/relevance
    - 1.0 = highest quality/relevance
    """

    # Image data
    url: HttpUrl = Field(
        ...,
        description="URL of the image"
    )
    width: int = Field(
        ...,
        description="Image width in pixels",
        gt=0
    )
    height: int = Field(
        ...,
        description="Image height in pixels",
        gt=0
    )
    format: str = Field(
        ...,
        description="Image format (JPEG, PNG, WebP, etc.)",
        max_length=20
    )

    # Source information
    source: ImageSourceType = Field(
        ...,
        description="Source of the image"
    )
    source_id: str = Field(
        ...,
        description="Unique identifier from the source",
        min_length=1
    )
    source_url: HttpUrl = Field(
        ...,
        description="URL to the image on the source platform"
    )
    photographer: str | None = Field(
        default=None,
        description="Photographer or creator name"
    )
    photographer_url: HttpUrl | None = Field(
        default=None,
        description="URL to photographer's profile"
    )
    description: str | None = Field(
        default=None,
        description="Image description or alt text",
        max_length=500
    )
    tags: list[str] = Field(
        default_factory=list,
        description="Tags or keywords associated with the image"
    )
    thumbnail_url: HttpUrl | None = Field(
        default=None,
        description="URL of thumbnail version"
    )

    # Scoring fields
    relevance_score: float = Field(
        ...,
        description="AI-based relevance to tweet content (0.0 to 1.0, weight 0.6)",
        ge=0.0,
        le=1.0
    )
    quality_score: float = Field(
        ...,
        description="Quality score based on resolution and composition (0.0 to 1.0, weight 0.3)",
        ge=0.0,
        le=1.0
    )
    source_score: float = Field(
        ...,
        description="Source preference score (0.0 to 1.0, weight 0.1)",
        ge=0.0,
        le=1.0
    )
    final_score: float = Field(
        ...,
        description="Weighted combination of all scores (0.0 to 1.0)",
        ge=0.0,
        le=1.0
    )

    @field_validator("width", "height")
    @classmethod
    def validate_dimensions(cls, v: int) -> int:
        """Validate that dimensions are positive."""
        if v <= 0:
            raise ValueError("Image dimensions must be positive")
        return v

    @field_validator("format")
    @classmethod
    def validate_format(cls, v: str) -> str:
        """Validate and normalize image format."""
        if not v or not v.strip():
            raise ValueError("Image format must be a non-empty string")
        return v.strip().upper()

    @classmethod
    def from_search_result(
        cls,
        result: ImageSearchResult,
        relevance_score: float,
        quality_score: float,
        source_score: float
    ) -> "RankedImage":
        """Create a RankedImage from an ImageSearchResult with scores.

        Args:
            result: The image search result to rank
            relevance_score: AI-based relevance score (0.0 to 1.0)
            quality_score: Quality score based on resolution/composition (0.0 to 1.0)
            source_score: Source preference score (0.0 to 1.0)

        Returns:
            RankedImage with calculated final_score

        Raises:
            ValueError: If any score is outside [0.0, 1.0] range
        """
        # Validate scores
        if not (0.0 <= relevance_score <= 1.0):
            raise ValueError(f"relevance_score must be in [0.0, 1.0], got {relevance_score}")
        if not (0.0 <= quality_score <= 1.0):
            raise ValueError(f"quality_score must be in [0.0, 1.0], got {quality_score}")
        if not (0.0 <= source_score <= 1.0):
            raise ValueError(f"source_score must be in [0.0, 1.0], got {source_score}")

        # Calculate final score with weights
        final_score = (
            relevance_score * 0.6 +
            quality_score * 0.3 +
            source_score * 0.1
        )

        return cls(
            url=result.url,
            width=result.width,
            height=result.height,
            format=result.format,
            source=result.source,
            source_id=result.source_id,
            source_url=result.source_url,
            photographer=result.photographer,
            photographer_url=result.photographer_url,
            description=result.description,
            tags=result.tags,
            thumbnail_url=result.thumbnail_url,
            relevance_score=relevance_score,
            quality_score=quality_score,
            source_score=source_score,
            final_score=final_score
        )

    def calculate_final_score(
        self,
        relevance_weight: float = 0.6,
        quality_weight: float = 0.3,
        source_weight: float = 0.1
    ) -> float:
        """Calculate final score from component scores with custom weights.

        Args:
            relevance_weight: Weight for relevance score (default 0.6)
            quality_weight: Weight for quality score (default 0.3)
            source_weight: Weight for source score (default 0.1)

        Returns:
            Weighted final score (0.0 to 1.0)

        Raises:
            ValueError: If weights don't sum to 1.0
        """
        # Validate weights sum to 1.0 (with small tolerance for floating point)
        weight_sum = relevance_weight + quality_weight + source_weight
        if not (0.99 <= weight_sum <= 1.01):
            raise ValueError(f"Weights must sum to 1.0, got {weight_sum}")

        return (
            self.relevance_score * relevance_weight +
            self.quality_score * quality_weight +
            self.source_score * source_weight
        )


