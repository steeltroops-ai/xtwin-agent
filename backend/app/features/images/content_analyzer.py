"""Content analyzer for intelligent image selection.

This module analyzes tweet content using Cerebras AI to determine
optimal image requirements for the tweet.
"""

import json
import logging
from typing import Any

from app.core.llm import LLMClient
from app.features.images.cache import AnalysisCache, get_cache
from app.features.images.schemas import (
    ImageAnalysis,
    ImageType,
    SpecificityLevel,
    StylePreference,
)

logger = logging.getLogger(__name__)


class ContentAnalyzer:
    """Analyzes tweet content to determine image requirements.
    
    Uses Cerebras AI to analyze tweet text and extract:
    - Image type needed (professional, creative, technical, etc.)
    - Specificity level (generic, specific, unique, trending)
    - Style preferences (realistic, illustrated, minimalist, etc.)
    - Keywords for image search
    - Mood and emotional tone
    - Whether custom character or AI generation is needed
    """

    def __init__(
        self,
        llm_client: LLMClient,
        cache: AnalysisCache | None = None
    ):
        """Initialize ContentAnalyzer.
        
        Args:
            llm_client: LLM client for Cerebras API calls
            cache: Optional cache instance (uses global if not provided)
        """
        self.llm_client = llm_client
        self.cache = cache or get_cache()
        self._system_prompt = self._build_system_prompt()

    def _build_system_prompt(self) -> str:
        """Build system prompt for content analysis.
        
        Returns:
            System prompt string for Cerebras
        """
        return """You are an expert image consultant analyzing tweet content to determine optimal image requirements.

Your task is to analyze the tweet text and provide a structured JSON response with image recommendations.

Response format (JSON only, no other text):
{
    "image_type": "professional|creative|technical|character|meme|inspirational|product|nature",
    "specificity": "generic|specific|unique|trending",
    "style_preference": "realistic|illustrated|minimalist|vibrant|dark|anime|professional|casual",
    "keywords": ["keyword1", "keyword2", ...],
    "mood": "exciting|calm|professional|playful|serious|energetic|peaceful",
    "needs_custom_character": true|false,
    "is_trending_topic": true|false,
    "pinterest_style_match": true|false,
    "confidence_score": 0.0-1.0
}

Guidelines:
- keywords: 1-10 relevant search terms
- confidence_score: How confident you are in the analysis (0.0-1.0)
- needs_custom_character: true if tweet mentions specific character/mascot
- is_trending_topic: true if tweet references current events/trends
- pinterest_style_match: true if content suits Pinterest aesthetic
- Return ONLY valid JSON, no markdown or explanations"""

    def _build_user_prompt(
        self,
        tweet_content: str,
        trending_context: dict[str, Any] | None = None
    ) -> str:
        """Build user prompt for content analysis.
        
        Args:
            tweet_content: Tweet text to analyze
            trending_context: Optional trending topic context
            
        Returns:
            User prompt string
        """
        prompt = f"Analyze this tweet and recommend image requirements:\n\nTweet: {tweet_content}"
        
        if trending_context:
            prompt += f"\n\nTrending Context: {json.dumps(trending_context)}"
        
        return prompt

    async def analyze_content(
        self,
        tweet_content: str,
        user_id: int,
        trending_context: dict[str, Any] | None = None,
        max_retries: int = 3,
        use_cache: bool = True
    ) -> ImageAnalysis:
        """Analyze tweet content to determine image requirements.
        
        Args:
            tweet_content: Tweet text to analyze (1-280 characters)
            user_id: User ID for cache scoping
            trending_context: Optional trending topic context
            max_retries: Maximum number of retry attempts
            use_cache: Whether to use cache (default True)
            
        Returns:
            ImageAnalysis object with structured analysis results
            
        Raises:
            ValueError: If tweet_content is invalid
            RuntimeError: If analysis fails after retries
        """
        # Validate input
        if not tweet_content or not tweet_content.strip():
            raise ValueError("tweet_content must be a non-empty string")
        
        if len(tweet_content) > 280:
            raise ValueError("tweet_content must be at most 280 characters")
        
        # Check cache first
        if use_cache:
            cache_key = self.cache.generate_key(user_id, tweet_content, trending_context)
            cached_result = self.cache.get(cache_key)
            
            if cached_result is not None:
                logger.info("Returning cached analysis result")
                return cached_result
        
        # Build prompts
        user_prompt = self._build_user_prompt(tweet_content, trending_context)
        
        # Call LLM with retries
        last_error = None
        for attempt in range(max_retries):
            try:
                logger.info(f"Analyzing content (attempt {attempt + 1}/{max_retries})")
                
                response = await self.llm_client.generate(
                    prompt=user_prompt,
                    system_prompt=self._system_prompt,
                    max_tokens=500,
                    temperature=0.7
                )
                
                # Parse and validate response
                analysis = self._parse_response(response)
                
                # Cache the result
                if use_cache:
                    self.cache.set(cache_key, analysis)
                
                logger.info(f"Content analysis successful: {analysis.image_type.value}")
                return analysis
                
            except Exception as e:
                last_error = e
                logger.warning(f"Analysis attempt {attempt + 1} failed: {e}")
                
                if attempt < max_retries - 1:
                    continue
        
        # All retries failed
        raise RuntimeError(
            f"Content analysis failed after {max_retries} attempts: {last_error}"
        )

    def _parse_response(self, response: str) -> ImageAnalysis:
        """Parse LLM response into ImageAnalysis object.
        
        Args:
            response: Raw LLM response string
            
        Returns:
            Validated ImageAnalysis object
            
        Raises:
            ValueError: If response cannot be parsed or validated
        """
        try:
            # Extract JSON from response (handle markdown code blocks)
            json_str = response.strip()
            if json_str.startswith("```"):
                # Remove markdown code block markers
                lines = json_str.split("\n")
                json_str = "\n".join(lines[1:-1]) if len(lines) > 2 else json_str
            
            # Parse JSON
            data = json.loads(json_str)
            
            # Validate and create ImageAnalysis
            analysis = ImageAnalysis(**data)
            
            # Additional validation
            self._validate_analysis(analysis)
            
            return analysis
            
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse JSON response: {e}")
        except Exception as e:
            raise ValueError(f"Failed to create ImageAnalysis: {e}")

    def _validate_analysis(self, analysis: ImageAnalysis) -> None:
        """Validate analysis results.
        
        Args:
            analysis: ImageAnalysis object to validate
            
        Raises:
            ValueError: If validation fails
        """
        # Pydantic already validates most constraints
        # Add any additional business logic validation here
        
        if analysis.confidence_score < 0.3:
            logger.warning(
                f"Low confidence score: {analysis.confidence_score:.2f}"
            )
        
        if not analysis.keywords:
            raise ValueError("Analysis must include at least one keyword")
        
        if len(analysis.keywords) > 10:
            raise ValueError("Analysis must include at most 10 keywords")
