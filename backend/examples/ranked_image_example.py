"""Example usage of RankedImage schema.

This example demonstrates how to use the RankedImage schema for scoring
and ranking images from search results.
"""

import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))

from app.features.images.schemas import (
    ImageSearchResult,
    ImageSourceType,
    RankedImage,
)


def main():
    """Demonstrate RankedImage schema usage."""
    
    print("=" * 70)
    print("RankedImage Schema Example")
    print("=" * 70)
    print()
    
    # Example 1: Create an ImageSearchResult
    print("1. Creating an ImageSearchResult from Pexels:")
    print("-" * 70)
    
    search_result = ImageSearchResult(
        url="https://images.pexels.com/photos/123456/sunset.jpg",
        width=1920,
        height=1080,
        format="jpeg",
        source=ImageSourceType.PEXELS,
        source_id="123456",
        source_url="https://pexels.com/photo/123456",
        photographer="John Photographer",
        photographer_url="https://pexels.com/@johnphotographer",
        description="Beautiful sunset over the ocean",
        tags=["sunset", "ocean", "nature", "sky"],
        thumbnail_url="https://images.pexels.com/photos/123456/sunset-thumb.jpg",
    )
    
    print(f"  URL: {search_result.url}")
    print(f"  Dimensions: {search_result.width}x{search_result.height}")
    print(f"  Format: {search_result.format}")
    print(f"  Source: {search_result.source.value}")
    print(f"  Photographer: {search_result.photographer}")
    print(f"  Tags: {', '.join(search_result.tags)}")
    print()
    
    # Example 2: Create a RankedImage from the search result
    print("2. Creating a RankedImage with scores:")
    print("-" * 70)
    
    ranked_image = RankedImage.from_search_result(
        result=search_result,
        relevance_score=0.85,  # High relevance to tweet content
        quality_score=0.92,    # High quality (good resolution)
        source_score=0.75,     # Good source preference
    )
    
    print(f"  Relevance Score: {ranked_image.relevance_score:.2f} (weight: 0.6)")
    print(f"  Quality Score:   {ranked_image.quality_score:.2f} (weight: 0.3)")
    print(f"  Source Score:    {ranked_image.source_score:.2f} (weight: 0.1)")
    print(f"  Final Score:     {ranked_image.final_score:.2f}")
    print()
    
    # Example 3: Calculate final score with custom weights
    print("3. Calculating final score with custom weights:")
    print("-" * 70)
    
    custom_score = ranked_image.calculate_final_score(
        relevance_weight=0.5,
        quality_weight=0.4,
        source_weight=0.1,
    )
    
    print(f"  Custom weights: relevance=0.5, quality=0.4, source=0.1")
    print(f"  Custom Final Score: {custom_score:.2f}")
    print()
    
    # Example 4: Create multiple ranked images and sort by score
    print("4. Ranking multiple images:")
    print("-" * 70)
    
    images = [
        RankedImage(
            url="https://example.com/image1.jpg",
            width=1920,
            height=1080,
            format="JPEG",
            source=ImageSourceType.PEXELS,
            source_id="img1",
            source_url="https://pexels.com/photo/img1",
            relevance_score=0.85,
            quality_score=0.92,
            source_score=0.75,
            final_score=0.85,
        ),
        RankedImage(
            url="https://example.com/image2.jpg",
            width=1280,
            height=720,
            format="JPEG",
            source=ImageSourceType.UNSPLASH,
            source_id="img2",
            source_url="https://unsplash.com/photos/img2",
            relevance_score=0.78,
            quality_score=0.65,
            source_score=0.80,
            final_score=0.75,
        ),
        RankedImage(
            url="https://example.com/image3.jpg",
            width=2048,
            height=1536,
            format="JPEG",
            source=ImageSourceType.AI_GENERATION,
            source_id="img3",
            source_url="https://example.com/generated/img3",
            relevance_score=0.95,
            quality_score=0.88,
            source_score=0.90,
            final_score=0.92,
        ),
    ]
    
    # Sort by final score (descending)
    sorted_images = sorted(images, key=lambda x: x.final_score, reverse=True)
    
    print("  Ranked images (by final score):")
    for i, img in enumerate(sorted_images, 1):
        print(f"    {i}. Score: {img.final_score:.2f} | Source: {img.source.value:20s} | {img.url}")
    print()
    
    # Example 5: Filter images by score threshold
    print("5. Filtering images by score threshold:")
    print("-" * 70)
    
    threshold = 0.3
    filtered_images = [img for img in sorted_images if img.final_score >= threshold]
    
    print(f"  Threshold: {threshold}")
    print(f"  Images above threshold: {len(filtered_images)}/{len(sorted_images)}")
    print()
    
    # Example 6: Demonstrate score validation
    print("6. Score validation:")
    print("-" * 70)
    
    try:
        invalid_image = RankedImage(
            url="https://example.com/invalid.jpg",
            width=800,
            height=600,
            format="JPEG",
            source=ImageSourceType.PEXELS,
            source_id="invalid",
            source_url="https://pexels.com/photo/invalid",
            relevance_score=1.5,  # Invalid: > 1.0
            quality_score=0.8,
            source_score=0.7,
            final_score=0.9,
        )
        print("  ❌ Validation should have failed!")
    except Exception as e:
        print(f"  ✓ Validation correctly rejected invalid score:")
        print(f"    {str(e)[:100]}...")
    print()
    
    print("=" * 70)
    print("Example completed successfully!")
    print("=" * 70)


if __name__ == "__main__":
    main()
