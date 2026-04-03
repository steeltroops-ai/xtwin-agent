"""Example demonstrating configuration validation features.

This example shows how to use the new configuration validation methods
added in tasks 2.5 and 2.6.
"""

from app.core.config import settings


def main():
    """Demonstrate configuration validation."""
    print("=" * 60)
    print("Image Selection Configuration Validation")
    print("=" * 60)
    
    # Task 2.5: Score Weights Configuration
    print("\n1. Score Weights Configuration:")
    print(f"   Relevance Weight: {settings.relevance_score_weight}")
    print(f"   Quality Weight:   {settings.quality_score_weight}")
    print(f"   Source Weight:    {settings.source_score_weight}")
    
    # Validate weights sum to 1.0
    if settings.validate_score_weights_sum():
        print("   ✓ Score weights sum to 1.0")
    else:
        total = (
            settings.relevance_score_weight
            + settings.quality_score_weight
            + settings.source_score_weight
        )
        print(f"   ✗ Warning: Score weights sum to {total:.2f}, not 1.0")
    
    # Task 2.6: API Key Validation
    print("\n2. Image API Key Validation:")
    api_status = settings.validate_image_api_keys()
    
    for source, available in api_status.items():
        status = "✓ Configured" if available else "✗ Not configured"
        print(f"   {source:15s}: {status}")
    
    # Get available sources
    print("\n3. Available Image Sources:")
    available_sources = settings.get_available_image_sources()
    
    if available_sources:
        print(f"   {len(available_sources)} source(s) available:")
        for source in available_sources:
            print(f"   - {source}")
    else:
        print("   ⚠ Warning: No image sources configured!")
        print("   Configure at least one source for image selection to work.")
    
    # Rate Limits
    print("\n4. Rate Limit Configuration:")
    print(f"   Pexels:        {settings.pexels_rate_limit} requests/hour")
    print(f"   Unsplash:      {settings.unsplash_rate_limit} requests/hour")
    print(f"   Pixabay:       {settings.pixabay_rate_limit} requests/hour")
    print(f"   Google Search: {settings.google_search_daily_limit} requests/day")
    print(f"   Twitter:       {settings.twitter_image_rate_limit} requests/15min")
    print(f"   Gemini:        {settings.gemini_daily_limit} images/day")
    
    # Storage Configuration
    print("\n5. File Storage Configuration:")
    print(f"   Storage Path: {settings.image_storage_path}")
    print(f"   Base URL:     {settings.image_base_url}")
    
    # Cache Configuration
    print("\n6. Cache Configuration:")
    print(f"   TTL:      {settings.cache_ttl} seconds ({settings.cache_ttl // 60} minutes)")
    print(f"   Max Size: {settings.cache_max_size} entries per user")
    
    # Image Selection Limits
    print("\n7. Image Selection Limits:")
    print(f"   Max Results:     {settings.max_image_results}")
    print(f"   Default Results: {settings.default_image_results}")
    print(f"   Min Score:       {settings.min_image_score_threshold}")
    
    print("\n" + "=" * 60)
    print("Configuration validation complete!")
    print("=" * 60)


if __name__ == "__main__":
    main()
