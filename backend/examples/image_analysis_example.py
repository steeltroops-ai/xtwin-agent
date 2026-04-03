"""Example usage of ImageAnalysis schema.

This script demonstrates how to create and use ImageAnalysis objects
for the intelligent image selection system.
"""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from app.features.images.schemas import (
    ImageAnalysis,
    ImageType,
    SpecificityLevel,
    StylePreference,
)


def example_professional_tweet():
    """Example: Professional startup announcement."""
    print("\n--- Example 1: Professional Startup Tweet ---")
    
    analysis = ImageAnalysis(
        image_type=ImageType.PROFESSIONAL,
        specificity=SpecificityLevel.SPECIFIC,
        style_preference=StylePreference.PROFESSIONAL,
        keywords=["startup", "technology", "innovation", "AI"],
        mood="exciting",
        needs_custom_character=False,
        is_trending_topic=False,
        pinterest_style_match=False,
        confidence_score=0.85,
    )
    
    print(f"Image Type: {analysis.image_type.value}")
    print(f"Specificity: {analysis.specificity.value}")
    print(f"Style: {analysis.style_preference.value}")
    print(f"Keywords: {', '.join(analysis.keywords)}")
    print(f"Mood: {analysis.mood}")
    print(f"Confidence: {analysis.confidence_score}")


def example_anime_character():
    """Example: Anime-related tweet needing custom character."""
    print("\n--- Example 2: Anime Character Tweet ---")
    
    analysis = ImageAnalysis(
        image_type=ImageType.CHARACTER,
        specificity=SpecificityLevel.UNIQUE,
        style_preference=StylePreference.ANIME,
        keywords=["anime", "character", "season", "excitement"],
        mood="playful",
        needs_custom_character=True,
        is_trending_topic=False,
        pinterest_style_match=False,
        confidence_score=0.92,
    )
    
    print(f"Image Type: {analysis.image_type.value}")
    print(f"Needs Custom Character: {analysis.needs_custom_character}")
    print(f"Style: {analysis.style_preference.value}")
    print(f"Keywords: {', '.join(analysis.keywords)}")
    print(f"Mood: {analysis.mood}")


def example_trending_topic():
    """Example: Trending topic tweet."""
    print("\n--- Example 3: Trending Topic Tweet ---")
    
    analysis = ImageAnalysis(
        image_type=ImageType.MEME,
        specificity=SpecificityLevel.TRENDING,
        style_preference=StylePreference.CASUAL,
        keywords=["WorldCup", "soccer", "final", "sports"],
        mood="exciting",
        needs_custom_character=False,
        is_trending_topic=True,
        pinterest_style_match=False,
        confidence_score=0.95,
    )
    
    print(f"Image Type: {analysis.image_type.value}")
    print(f"Is Trending: {analysis.is_trending_topic}")
    print(f"Specificity: {analysis.specificity.value}")
    print(f"Keywords: {', '.join(analysis.keywords)}")


def example_pinterest_style():
    """Example: Pinterest-style inspirational content."""
    print("\n--- Example 4: Pinterest-Style Inspirational Tweet ---")
    
    analysis = ImageAnalysis(
        image_type=ImageType.INSPIRATIONAL,
        specificity=SpecificityLevel.GENERIC,
        style_preference=StylePreference.MINIMALIST,
        keywords=["motivation", "success", "goals", "mindset"],
        mood="uplifting",
        needs_custom_character=False,
        is_trending_topic=False,
        pinterest_style_match=True,
        confidence_score=0.88,
    )
    
    print(f"Image Type: {analysis.image_type.value}")
    print(f"Pinterest Match: {analysis.pinterest_style_match}")
    print(f"Style: {analysis.style_preference.value}")
    print(f"Keywords: {', '.join(analysis.keywords)}")
    print(f"Mood: {analysis.mood}")


def example_technical_content():
    """Example: Technical/educational content."""
    print("\n--- Example 5: Technical Content Tweet ---")
    
    analysis = ImageAnalysis(
        image_type=ImageType.TECHNICAL,
        specificity=SpecificityLevel.SPECIFIC,
        style_preference=StylePreference.PROFESSIONAL,
        keywords=["programming", "Python", "tutorial", "code"],
        mood="professional",
        needs_custom_character=False,
        is_trending_topic=False,
        pinterest_style_match=False,
        confidence_score=0.78,
    )
    
    print(f"Image Type: {analysis.image_type.value}")
    print(f"Specificity: {analysis.specificity.value}")
    print(f"Style: {analysis.style_preference.value}")
    print(f"Keywords: {', '.join(analysis.keywords)}")


def example_json_serialization():
    """Example: JSON serialization."""
    print("\n--- Example 6: JSON Serialization ---")
    
    analysis = ImageAnalysis(
        image_type=ImageType.CREATIVE,
        specificity=SpecificityLevel.GENERIC,
        style_preference=StylePreference.VIBRANT,
        keywords=["art", "design", "creativity"],
        mood="inspiring",
        needs_custom_character=False,
        is_trending_topic=False,
        pinterest_style_match=True,
        confidence_score=0.82,
    )
    
    # Convert to JSON
    json_data = analysis.model_dump_json(indent=2)
    print("JSON representation:")
    print(json_data)
    
    # Parse from JSON
    parsed = ImageAnalysis.model_validate_json(json_data)
    print(f"\nParsed back: {parsed.image_type.value}, confidence={parsed.confidence_score}")


def main():
    """Run all examples."""
    print("="*60)
    print("ImageAnalysis Schema Examples")
    print("="*60)
    
    example_professional_tweet()
    example_anime_character()
    example_trending_topic()
    example_pinterest_style()
    example_technical_content()
    example_json_serialization()
    
    print("\n" + "="*60)
    print("All examples completed successfully!")
    print("="*60 + "\n")


if __name__ == "__main__":
    main()
