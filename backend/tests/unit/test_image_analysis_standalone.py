"""Standalone test for ImageAnalysis schema validation.

This script tests the ImageAnalysis schema without requiring pytest or app initialization.
Run with: python backend/tests/unit/test_image_analysis_standalone.py
"""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_path))

from pydantic import ValidationError

from app.features.images.schemas import (
    ImageAnalysis,
    ImageType,
    SpecificityLevel,
    StylePreference,
)


def test_valid_image_analysis():
    """Test creating a valid ImageAnalysis object."""
    print("Testing valid ImageAnalysis creation...")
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
    assert analysis.confidence_score == 0.85
    assert len(analysis.keywords) == 3
    print("✓ Valid ImageAnalysis creation passed")


def test_confidence_score_bounds():
    """Test confidence_score must be between 0.0 and 1.0."""
    print("Testing confidence_score bounds...")
    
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
    
    # Invalid score > 1.0
    try:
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
        assert False, "Should have raised ValidationError for score > 1.0"
    except ValidationError:
        pass
    
    # Invalid score < 0.0
    try:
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
        assert False, "Should have raised ValidationError for score < 0.0"
    except ValidationError:
        pass
    
    print("✓ Confidence score bounds validation passed")


def test_keywords_count():
    """Test keywords list must have 1-10 items."""
    print("Testing keywords count validation...")
    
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
    try:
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
        assert False, "Should have raised ValidationError for empty keywords"
    except ValidationError:
        pass
    
    # Invalid: more than 10 keywords
    try:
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
        assert False, "Should have raised ValidationError for >10 keywords"
    except ValidationError:
        pass
    
    print("✓ Keywords count validation passed")


def test_keywords_non_empty():
    """Test keywords must be non-empty strings."""
    print("Testing keywords non-empty validation...")
    
    try:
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
        assert False, "Should have raised ValidationError for empty keyword"
    except ValidationError as e:
        assert "keywords must be non-empty strings" in str(e)
    
    print("✓ Keywords non-empty validation passed")


def test_mood_validation():
    """Test mood must be non-empty string."""
    print("Testing mood validation...")
    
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
    
    print("✓ Mood validation passed")


def test_enum_validation():
    """Test enum fields validate correctly."""
    print("Testing enum validation...")
    
    # Invalid image_type
    try:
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
        assert False, "Should have raised ValidationError for invalid image_type"
    except ValidationError:
        pass
    
    # Invalid specificity
    try:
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
        assert False, "Should have raised ValidationError for invalid specificity"
    except ValidationError:
        pass
    
    # Invalid style_preference
    try:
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
        assert False, "Should have raised ValidationError for invalid style_preference"
    except ValidationError:
        pass
    
    print("✓ Enum validation passed")


def test_all_enum_values():
    """Test all enum values are valid."""
    print("Testing all enum values...")
    
    # Test all ImageType values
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
    
    # Test all SpecificityLevel values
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
    
    # Test all StylePreference values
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
    
    print("✓ All enum values validation passed")


def main():
    """Run all tests."""
    print("\n" + "="*60)
    print("ImageAnalysis Schema Validation Tests")
    print("="*60 + "\n")
    
    tests = [
        test_valid_image_analysis,
        test_confidence_score_bounds,
        test_keywords_count,
        test_keywords_non_empty,
        test_mood_validation,
        test_enum_validation,
        test_all_enum_values,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
            print(f"✗ {test.__name__} failed: {e}")
            failed += 1
    
    print("\n" + "="*60)
    print(f"Results: {passed} passed, {failed} failed")
    print("="*60 + "\n")
    
    return failed == 0


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
