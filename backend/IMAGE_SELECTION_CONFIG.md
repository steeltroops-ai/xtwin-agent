# Image Selection Configuration Guide

This document describes all configuration options for the Intelligent Image Selection and Sourcing System.

## Overview

The image selection system uses multiple configuration categories:
- **API Keys**: Credentials for external image sources
- **Rate Limits**: Request limits per source to stay within quotas
- **File Storage**: Local storage paths for downloaded images
- **Cache Settings**: Performance optimization through caching
- **Score Weights**: Relevance scoring algorithm weights

## Environment Variables

All configuration is managed through environment variables in the `.env` file.

### Required API Keys

#### Cerebras Cloud API (Required)
Primary LLM provider for content analysis and image scoring.

```bash
CEREBRAS_API_KEY=your_cerebras_api_key_here
CEREBRAS_MODEL=llama3.1-8b
CEREBRAS_MAX_TOKENS=4096
CEREBRAS_TEMPERATURE=0.7
```

**How to obtain**: Sign up at [Cerebras Cloud](https://cloud.cerebras.ai/)

#### OpenAI API (Required for embeddings)
Used only for text embeddings, not for LLM completions.

```bash
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
```

**How to obtain**: Sign up at [OpenAI Platform](https://platform.openai.com/)

### Image Source API Keys (Optional)

At least one image source should be configured for the system to function. More sources provide better fallback options.

#### Pexels (Recommended)
Free stock photos with generous rate limits.

```bash
PEXELS_API_KEY=your_pexels_api_key_here
PEXELS_RATE_LIMIT=200  # requests per hour
```

**Rate Limit**: 200 requests/hour (free tier)  
**How to obtain**: Sign up at [Pexels API](https://www.pexels.com/api/)  
**Best for**: Generic stock photos, professional imagery

#### Unsplash (Recommended)
High-quality stock photos from photographers.

```bash
UNSPLASH_API_KEY=your_unsplash_api_key_here
UNSPLASH_RATE_LIMIT=50  # requests per hour
```

**Rate Limit**: 50 requests/hour (free tier)  
**How to obtain**: Sign up at [Unsplash API](https://unsplash.com/developers)  
**Best for**: Artistic photos, nature, lifestyle

#### Pixabay (Recommended)
Large collection of free stock photos and illustrations.

```bash
PIXABAY_API_KEY=your_pixabay_api_key_here
PIXABAY_RATE_LIMIT=5000  # requests per hour
```

**Rate Limit**: 5000 requests/hour (generous)  
**How to obtain**: Sign up at [Pixabay API](https://pixabay.com/api/docs/)  
**Best for**: Illustrations, vectors, diverse content

#### Google Custom Search (Optional)
Enables Pinterest-style image search and general web images.

```bash
GOOGLE_SEARCH_API_KEY=your_google_api_key_here
GOOGLE_SEARCH_ENGINE_ID=your_search_engine_id_here
GOOGLE_SEARCH_DAILY_LIMIT=100  # requests per day
```

**Rate Limit**: 100 requests/day (free tier)  
**How to obtain**: 
1. Create project at [Google Cloud Console](https://console.cloud.google.com/)
2. Enable Custom Search API
3. Create Custom Search Engine at [Programmable Search Engine](https://programmablesearchengine.google.com/)

**Best for**: Pinterest-style searches, specific visual content

#### Twitter API (Optional)
Extract images from trending tweets.

```bash
TWITTER_BEARER_TOKEN=your_twitter_bearer_token_here
TWITTER_IMAGE_RATE_LIMIT=180  # requests per 15 minutes
```

**Rate Limit**: 180 requests per 15 minutes  
**How to obtain**: Apply for developer account at [Twitter Developer Portal](https://developer.twitter.com/)  
**Best for**: Trending topics, viral content

#### Google Gemini (Optional)
AI image generation for custom characters and unique visuals.

```bash
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_DAILY_LIMIT=20  # images per day
```

**Rate Limit**: ~20 images/day (free tier)  
**How to obtain**: Sign up at [Google AI Studio](https://makersuite.google.com/app/apikey)  
**Best for**: Custom characters, AI-generated art, unique visuals

### File Storage Configuration

Configure where downloaded images are stored and served.

```bash
# Local storage path (relative to backend directory)
IMAGE_STORAGE_PATH=storage/images

# Base URL for serving images
IMAGE_BASE_URL=http://localhost:8000/images
```

**Production considerations**:
- Use absolute paths for storage
- Configure CDN or cloud storage (S3, GCS) for production
- Ensure sufficient disk space (recommend 100GB+)
- Set up backup strategy for stored images

### Cache Configuration

Optimize performance by caching analysis and search results.

```bash
# Cache TTL in seconds (default: 1 hour)
CACHE_TTL=3600

# Maximum cached entries per user
CACHE_MAX_SIZE=1000
```

**Tuning recommendations**:
- Increase `CACHE_TTL` for stable content (e.g., 7200 for 2 hours)
- Decrease for rapidly changing trends (e.g., 1800 for 30 minutes)
- Adjust `CACHE_MAX_SIZE` based on available memory

### Score Weights Configuration

Control how images are ranked by adjusting scoring weights.

```bash
# Relevance to tweet content (AI-scored)
RELEVANCE_SCORE_WEIGHT=0.6

# Image quality (resolution, composition)
QUALITY_SCORE_WEIGHT=0.3

# Source preference (based on strategy)
SOURCE_SCORE_WEIGHT=0.1
```

**Requirements**:
- All weights must be between 0.0 and 1.0
- Weights should sum to 1.0 for proper normalization
- Default weights (0.6, 0.3, 0.1) work well for most use cases

**Tuning recommendations**:
- Increase `RELEVANCE_SCORE_WEIGHT` to prioritize content match
- Increase `QUALITY_SCORE_WEIGHT` to prioritize high-resolution images
- Increase `SOURCE_SCORE_WEIGHT` to respect user source preferences

### Image Selection Limits

Control result counts and quality thresholds.

```bash
# Maximum results returned per request
MAX_IMAGE_RESULTS=50

# Default results if not specified
DEFAULT_IMAGE_RESULTS=5

# Minimum score threshold (0.0-1.0)
MIN_IMAGE_SCORE_THRESHOLD=0.3
```

**Tuning recommendations**:
- Lower `MIN_IMAGE_SCORE_THRESHOLD` to get more results (may reduce quality)
- Raise threshold to ensure only high-quality matches (may reduce quantity)

## Configuration Validation

The system validates configuration on startup:

### Automatic Validation
- Score weights are between 0.0 and 1.0
- Score weights sum to approximately 1.0
- Required API keys (Cerebras, OpenAI) are present
- At least one image source is configured

### Manual Validation
You can check configuration status programmatically:

```python
from app.core.config import settings

# Check which image sources are available
available_sources = settings.get_available_image_sources()
print(f"Available sources: {available_sources}")

# Validate score weights
if settings.validate_score_weights_sum():
    print("Score weights are properly configured")
else:
    print("Warning: Score weights do not sum to 1.0")

# Check individual source availability
api_status = settings.validate_image_api_keys()
for source, available in api_status.items():
    status = "✓" if available else "✗"
    print(f"{status} {source}")
```

## Recommended Configurations

### Development Setup (Minimal)
For local development and testing:

```bash
# Required
CEREBRAS_API_KEY=your_key
OPENAI_API_KEY=your_key

# At least one image source
PEXELS_API_KEY=your_key

# Defaults work fine
IMAGE_STORAGE_PATH=storage/images
CACHE_TTL=3600
```

### Production Setup (Recommended)
For production deployment with full features:

```bash
# Required
CEREBRAS_API_KEY=your_key
OPENAI_API_KEY=your_key

# Primary sources (free tier)
PEXELS_API_KEY=your_key
UNSPLASH_API_KEY=your_key
PIXABAY_API_KEY=your_key

# Optional sources
GOOGLE_SEARCH_API_KEY=your_key
GOOGLE_SEARCH_ENGINE_ID=your_id
GEMINI_API_KEY=your_key

# Production storage
IMAGE_STORAGE_PATH=/var/app/storage/images
IMAGE_BASE_URL=https://cdn.yourdomain.com/images

# Optimized cache
CACHE_TTL=7200
CACHE_MAX_SIZE=5000
```

### Cost-Optimized Setup
Maximize free tier usage:

```bash
# Required
CEREBRAS_API_KEY=your_key
OPENAI_API_KEY=your_key

# All free sources
PEXELS_API_KEY=your_key
UNSPLASH_API_KEY=your_key
PIXABAY_API_KEY=your_key

# Limit paid sources
GOOGLE_SEARCH_DAILY_LIMIT=100  # Stay in free tier
GEMINI_DAILY_LIMIT=20  # Stay in free tier

# Aggressive caching to reduce API calls
CACHE_TTL=14400  # 4 hours
CACHE_MAX_SIZE=10000
```

## Rate Limit Management

The system automatically tracks and respects rate limits:

### Per-Source Limits
- **Pexels**: 200 requests/hour
- **Unsplash**: 50 requests/hour
- **Pixabay**: 5000 requests/hour
- **Google Search**: 100 requests/day
- **Twitter**: 180 requests/15 minutes
- **Gemini**: 20 images/day

### Automatic Handling
- System tracks usage per source
- Automatically skips sources that hit limits
- Falls back to alternative sources
- Logs rate limit events for monitoring

### Monitoring
Check rate limit status via API:

```bash
GET /api/v1/images/sources/status
```

Returns current usage and remaining quota for each source.

## Troubleshooting

### No Images Returned
**Cause**: No image sources configured or all sources failed  
**Solution**: 
1. Check that at least one image API key is configured
2. Verify API keys are valid
3. Check rate limit status
4. Review logs for specific errors

### Low-Quality Results
**Cause**: Score weights not optimized for your use case  
**Solution**:
1. Increase `RELEVANCE_SCORE_WEIGHT` to prioritize content match
2. Increase `MIN_IMAGE_SCORE_THRESHOLD` to filter low-quality results
3. Configure more image sources for better selection

### Slow Response Times
**Cause**: Cache not configured or too many API calls  
**Solution**:
1. Increase `CACHE_TTL` to cache results longer
2. Increase `CACHE_MAX_SIZE` to cache more results
3. Reduce `MAX_IMAGE_RESULTS` to fetch fewer images
4. Configure more sources to enable parallel searching

### Rate Limit Errors
**Cause**: Exceeding API quotas  
**Solution**:
1. Configure more sources to distribute load
2. Increase `CACHE_TTL` to reduce API calls
3. Monitor usage via `/images/sources/status` endpoint
4. Consider upgrading to paid tiers for high-volume usage

## Security Best Practices

### API Key Management
- Never commit `.env` file to version control
- Use environment-specific `.env` files (`.env.development`, `.env.production`)
- Rotate API keys periodically
- Use secrets management in production (AWS Secrets Manager, HashiCorp Vault)

### File Storage Security
- Set appropriate file permissions on storage directory
- Validate image content before storage
- Implement virus scanning for uploaded images
- Use CDN with access controls in production

### Rate Limiting
- Implement per-user rate limits to prevent abuse
- Monitor for unusual usage patterns
- Set up alerts for rate limit violations
- Use API gateways for additional protection

## Support

For issues or questions:
- Check logs in `logs/` directory
- Review error messages in API responses
- Consult main project documentation
- Open issue on project repository

## Version History

- **v1.0.0** (2024-01): Initial configuration system
  - Basic API key management
  - Score weight configuration
  - File storage setup
  - Cache configuration
