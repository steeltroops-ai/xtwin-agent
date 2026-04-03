"""Unit tests for ContentAnalyzer."""

import json
import pytest
from unittest.mock import AsyncMock, MagicMock

import sys
from pathlib import Path
backend_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_path))

from app.features.images.content_analyzer import ContentAnalyzer
from app.features.images.schemas import ImageAnalysis, ImageType, SpecificityLevel, StylePreference


@pytest.fixture
def mock_llm_client():
    """Create mock LLM client."""
    client = MagicMock()
    client.generate = AsyncMock()
    return client


@pytest.fixture
def content_analyzer(mock_llm_client):
    """Create ContentAnalyzer instance."""
    return ContentAnalyzer(mock_llm_client)


@pytest.fixture
def valid_analysis_response():
    """Valid analysis response JSON."""
    return json.dumps({
        "image_type": "professional",
        "specificity": "specific",
        "style_preference": "realistic",
        "keywords": ["business", "meeting", "office"],
        "mood": "professional",
        "needs_custom_character": False,
        "is_trending_topic": False,
        "pinterest_style_match": False,
        "confidence_score": 0.85
    })


class TestContentAnalyzer:
    """Test ContentAnalyzer class."""

    @pytest.mark.asyncio
    async def test_analyze_content_success(
        self, content_analyzer, mock_llm_client, valid_analysis_response
    ):
        """Test successful content analysis."""
        mock_llm_client.generate.return_value = valid_analysis_response
        
        result = await content_analyzer.analyze_content("Just closed a big deal! 🎉")
        
        assert isinstance(result, ImageAnalysis)
        assert result.image_type == ImageType.PROFESSIONAL
        assert result.specificity == SpecificityLevel.SPECIFIC
        assert len(result.keywords) == 3
        assert result.confidence_score == 0.85
        mock_llm_client.generate.assert_called_once()

    @pytest.mark.asyncio
    async def test_analyze_content_with_trending_context(
        self, content_analyzer, mock_llm_client, valid_analysis_response
    ):
        """Test analysis with trending context."""
        mock_llm_client.generate.return_value = valid_analysis_response
        
        trending_context = {"topic": "AI", "volume": 10000}
        result = await content_analyzer.analyze_content(
            "AI is changing everything!",
            trending_context=trending_context
        )
        
        assert isinstance(result, ImageAnalysis)
        mock_llm_client.generate.assert_called_once()

    @pytest.mark.asyncio
    async def test_analyze_content_empty_tweet(self, content_analyzer):
        """Test that empty tweet raises ValueError."""
        with pytest.raises(ValueError) as exc_info:
            await content_analyzer.analyze_content("")
        
        assert "non-empty string" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_analyze_content_too_long(self, content_analyzer):
        """Test that tweet over 280 chars raises ValueError."""
        long_tweet = "a" * 281
        
        with pytest.raises(ValueError) as exc_info:
            await content_analyzer.analyze_content(long_tweet)
        
        assert "280 characters" in str(exc_info.value)

    @pytest.mark.asyncio
    async def test_analyze_content_retry_on_failure(
        self, content_analyzer, mock_llm_client, valid_analysis_response
    ):
        """Test retry logic on failure."""
        # First call fails, second succeeds
        mock_llm_client.generate.side_effect = [
            Exception("API error"),
            valid_analysis_response
        ]
        
        result = await content_analyzer.analyze_content("Test tweet")
        
        assert isinstance(result, ImageAnalysis)
        assert mock_llm_client.generate.call_count == 2

    @pytest.mark.asyncio
    async def test_analyze_content_max_retries_exceeded(
        self, content_analyzer, mock_llm_client
    ):
        """Test that max retries raises RuntimeError."""
        mock_llm_client.generate.side_effect = Exception("API error")
        
        with pytest.raises(RuntimeError) as exc_info:
            await content_analyzer.analyze_content("Test tweet", max_retries=2)
        
        assert "failed after 2 attempts" in str(exc_info.value)
        assert mock_llm_client.generate.call_count == 2

    @pytest.mark.asyncio
    async def test_parse_response_with_markdown(
        self, content_analyzer, mock_llm_client
    ):
        """Test parsing response with markdown code blocks."""
        markdown_response = f"""```json
{json.dumps({
    "image_type": "creative",
    "specificity": "unique",
    "style_preference": "vibrant",
    "keywords": ["art", "design"],
    "mood": "exciting",
    "needs_custom_character": False,
    "is_trending_topic": False,
    "pinterest_style_match": True,
    "confidence_score": 0.9
})}
```"""
        
        mock_llm_client.generate.return_value = markdown_response
        
        result = await content_analyzer.analyze_content("Check out my art!")
        
        assert isinstance(result, ImageAnalysis)
        assert result.image_type == ImageType.CREATIVE

    @pytest.mark.asyncio
    async def test_parse_response_invalid_json(
        self, content_analyzer, mock_llm_client
    ):
        """Test that invalid JSON raises RuntimeError."""
        mock_llm_client.generate.return_value = "This is not JSON"
        
        with pytest.raises(RuntimeError):
            await content_analyzer.analyze_content("Test tweet")

    @pytest.mark.asyncio
    async def test_validate_analysis_low_confidence(
        self, content_analyzer, mock_llm_client
    ):
        """Test analysis with low confidence score."""
        low_confidence_response = json.dumps({
            "image_type": "professional",
            "specificity": "generic",
            "style_preference": "realistic",
            "keywords": ["business"],
            "mood": "professional",
            "needs_custom_character": False,
            "is_trending_topic": False,
            "pinterest_style_match": False,
            "confidence_score": 0.2
        })
        
        mock_llm_client.generate.return_value = low_confidence_response
        
        # Should still succeed but log warning
        result = await content_analyzer.analyze_content("Test tweet")
        assert result.confidence_score == 0.2

    @pytest.mark.asyncio
    async def test_all_image_types(self, content_analyzer, mock_llm_client):
        """Test that all image types can be parsed."""
        for image_type in ImageType:
            response = json.dumps({
                "image_type": image_type.value,
                "specificity": "generic",
                "style_preference": "realistic",
                "keywords": ["test"],
                "mood": "neutral",
                "needs_custom_character": False,
                "is_trending_topic": False,
                "pinterest_style_match": False,
                "confidence_score": 0.8
            })
            
            mock_llm_client.generate.return_value = response
            result = await content_analyzer.analyze_content("Test")
            assert result.image_type == image_type

    @pytest.mark.asyncio
    async def test_all_style_preferences(self, content_analyzer, mock_llm_client):
        """Test that all style preferences can be parsed."""
        for style in StylePreference:
            response = json.dumps({
                "image_type": "creative",
                "specificity": "generic",
                "style_preference": style.value,
                "keywords": ["test"],
                "mood": "neutral",
                "needs_custom_character": False,
                "is_trending_topic": False,
                "pinterest_style_match": False,
                "confidence_score": 0.8
            })
            
            mock_llm_client.generate.return_value = response
            result = await content_analyzer.analyze_content("Test")
            assert result.style_preference == style
