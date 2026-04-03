# Requirements Document: Intelligent Image Selection and Sourcing System

## Functional Requirements

### FR1: Content Analysis
**Priority**: High  
**Description**: The system shall analyze tweet content using Cerebras AI to determine image requirements.

**Acceptance Criteria**:
- FR1.1: System extracts key concepts and themes from tweet text (1-280 characters)
- FR1.2: System classifies image type (professional, creative, technical, character, meme, inspirational, product, nature)
- FR1.3: System determines specificity level (generic, specific, unique, trending)
- FR1.4: System identifies style preferences (realistic, illustrated, minimalist, vibrant, dark, anime, professional, casual)
- FR1.5: System detects if custom character or AI generation is needed
- FR1.6: System considers trending context when available
- FR1.7: Analysis returns confidence score between 0.0 and 1.0
- FR1.8: Analysis completes within 2 seconds

### FR2: Strategy Selection
**Priority**: High  
**Description**: The system shall automatically select the optimal image source strategy based on content analysis.

**Acceptance Criteria**:
- FR2.1: System selects AI generation as primary source when custom character is needed
- FR2.2: System selects Twitter images as primary source for trending topics
- FR2.3: System selects Google Search (Pinterest) for Pinterest-style content
- FR2.4: System selects stock photos (Pexels/Unsplash/Pixabay) for generic needs
- FR2.5: System selects Google Search for specific non-trending needs
- FR2.6: System defines at least one fallback source for each strategy
- FR2.7: System generates optimized search query or generation prompt
- FR2.8: System respects user preferences when selecting sources

### FR3: Multi-Source Search
**Priority**: High  
**Description**: The system shall search multiple image sources in parallel with intelligent fallback.

**Acceptance Criteria**:
- FR3.1: System executes primary source search first
- FR3.2: System executes secondary sources in parallel if primary insufficient
- FR3.3: System tries fallback sources if results below threshold (50% of max_results)
- FR3.4: System handles API rate limits gracefully without failing
- FR3.5: System logs failed sources but continues with available results
- FR3.6: System aggregates results from multiple sources
- FR3.7: Multi-source search completes within 5 seconds
- FR3.8: System returns up to max_results images (default 10, max 50)

### FR4: Image Ranking
**Priority**: High  
**Description**: The system shall rank images by relevance to tweet content using AI scoring.

**Acceptance Criteria**:
- FR4.1: System calculates relevance score using Cerebras AI (weight 0.6)
- FR4.2: System calculates quality score based on resolution and composition (weight 0.3)
- FR4.3: System calculates source preference score based on strategy (weight 0.1)
- FR4.4: System combines scores into final score (0.0 to 1.0)
- FR4.5: System sorts results by final score in descending order
- FR4.6: System filters out images with score below 0.3 threshold
- FR4.7: Ranking completes within 1 second
- FR4.8: All scores remain in valid range [0.0, 1.0]

### FR5: Image Suggestion API
**Priority**: High  
**Description**: The system shall provide API endpoint for suggesting images for tweets.

**Acceptance Criteria**:
- FR5.1: Endpoint accepts tweet content (1-280 chars) and user ID
- FR5.2: Endpoint accepts optional max_results parameter (1-50, default 5)
- FR5.3: Endpoint returns list of ranked images with scores
- FR5.4: Each result includes image URL, dimensions, source info, and scores
- FR5.5: Endpoint completes within 8 seconds
- FR5.6: Endpoint handles errors gracefully with appropriate status codes
- FR5.7: Endpoint validates input parameters
- FR5.8: Endpoint requires authentication

### FR6: Auto-Selection API
**Priority**: Medium  
**Description**: The system shall provide API endpoint for automatic image selection.

**Acceptance Criteria**:
- FR6.1: Endpoint accepts tweet content and user ID
- FR6.2: Endpoint selects single best image automatically
- FR6.3: Endpoint downloads and stores selected image
- FR6.4: Endpoint returns image with local path and metadata
- FR6.5: Endpoint creates database record for image
- FR6.6: Endpoint associates image with user
- FR6.7: Endpoint completes within 10 seconds
- FR6.8: Endpoint handles download failures with fallback to next best image

### FR7: User Preferences
**Priority**: Medium  
**Description**: The system shall support user preferences for image selection.

**Acceptance Criteria**:
- FR7.1: Users can set default style preference
- FR7.2: Users can specify preferred image sources (ordered list)
- FR7.3: Users can specify sources to avoid
- FR7.4: Users can enable/disable auto-selection
- FR7.5: System applies preferences during strategy selection
- FR7.6: System never uses avoided sources as primary
- FR7.7: System prioritizes preferred sources when applicable
- FR7.8: Preferences are stored in database per user

### FR8: Character Profiles
**Priority**: Medium  
**Description**: The system shall support character profiles for consistent AI image generation.

**Acceptance Criteria**:
- FR8.1: Users can create multiple character profiles
- FR8.2: Each profile includes name, description, style, and optional seed
- FR8.3: Each profile can include reference image URLs
- FR8.4: Each profile can include negative prompt
- FR8.5: System uses character profile when analysis detects character need
- FR8.6: System maintains consistency using seed value
- FR8.7: Character profiles are user-private
- FR8.8: System validates profile data on creation

### FR9: Image Download and Storage
**Priority**: High  
**Description**: The system shall download and store selected images locally.

**Acceptance Criteria**:
- FR9.1: System downloads images from source URLs
- FR9.2: System stores images in configured file storage path
- FR9.3: System creates database record with metadata
- FR9.4: System stores source attribution information
- FR9.5: System validates image format and size
- FR9.6: System handles download failures with retry logic
- FR9.7: System generates unique filenames to avoid collisions
- FR9.8: System records file size and dimensions

### FR10: Result Caching
**Priority**: Low  
**Description**: The system shall cache analysis and search results for performance.

**Acceptance Criteria**:
- FR10.1: System caches content analysis results by tweet content hash
- FR10.2: System caches search results by query and source
- FR10.3: Cache entries expire after configurable TTL (default 1 hour)
- FR10.4: System checks cache before making API calls
- FR10.5: System invalidates cache on user preference changes
- FR10.6: Cache is user-scoped for personalized results
- FR10.7: System handles cache misses gracefully
- FR10.8: Cache improves response time by at least 50% on hits

### FR11: Source Integration - Stock Photos
**Priority**: High  
**Description**: The system shall integrate with stock photo sources (Pexels, Unsplash, Pixabay).

**Acceptance Criteria**:
- FR11.1: System searches Pexels with query and filters
- FR11.2: System searches Unsplash with query and filters
- FR11.3: System searches Pixabay with query and filters
- FR11.4: System respects rate limits (Pexels: 200/hour, Unsplash: 50/hour)
- FR11.5: System handles API errors without failing entire search
- FR11.6: System extracts and stores attribution information
- FR11.7: System supports orientation filter (landscape, portrait, square)
- FR11.8: System normalizes results to common format

### FR12: Source Integration - Google Search
**Priority**: High  
**Description**: The system shall integrate with Google Custom Search API for web and Pinterest images.

**Acceptance Criteria**:
- FR12.1: System searches general web images via Google
- FR12.2: System searches Pinterest specifically via site restriction
- FR12.3: System respects free tier limit (100 searches/day)
- FR12.4: System tracks daily usage to avoid exceeding quota
- FR12.5: System handles quota exceeded errors gracefully
- FR12.6: System extracts image URLs and metadata
- FR12.7: System supports pagination
- FR12.8: System filters for large images

### FR13: Source Integration - Twitter Images
**Priority**: Medium  
**Description**: The system shall extract images from Twitter/X tweets for trending content.

**Acceptance Criteria**:
- FR13.1: System searches tweets by hashtag with image filter
- FR13.2: System searches tweets by keyword with image filter
- FR13.3: System extracts image URLs from tweet media
- FR13.4: System stores tweet context (ID, text, author)
- FR13.5: System respects Twitter API rate limits
- FR13.6: System handles tweets with multiple images
- FR13.7: System filters for photo media type only
- FR13.8: System marks images as trending in database

### FR14: Source Integration - AI Generation
**Priority**: Medium  
**Description**: The system shall generate images using Google Gemini AI when needed.

**Acceptance Criteria**:
- FR14.1: System builds intelligent prompts from tweet content
- FR14.2: System uses character profiles in generation prompts
- FR14.3: System supports style parameters (professional, anime, minimalist, etc.)
- FR14.4: System supports negative prompts
- FR14.5: System supports custom dimensions (512-2048px)
- FR14.6: System respects free tier limits (~20 images/day)
- FR14.7: System tracks generation usage
- FR14.8: System stores generation parameters with image

### FR15: Prompt Building
**Priority**: Medium  
**Description**: The system shall build intelligent prompts for AI image generation using Cerebras.

**Acceptance Criteria**:
- FR15.1: System analyzes tweet content to extract visual concepts
- FR15.2: System considers style preferences in prompt
- FR15.3: System incorporates character profile details
- FR15.4: System adds composition and framing guidance
- FR15.5: System suggests color palette matching mood
- FR15.6: System keeps prompts under 200 words
- FR15.7: System generates prompts within 2 seconds
- FR15.8: Prompts produce relevant images >80% of the time

## Non-Functional Requirements

### NFR1: Performance
**Priority**: High  
**Description**: The system shall meet performance targets for responsive user experience.

**Requirements**:
- NFR1.1: Content analysis completes in < 2 seconds
- NFR1.2: Multi-source search completes in < 5 seconds
- NFR1.3: Image ranking completes in < 1 second
- NFR1.4: Total suggestion time < 8 seconds (95th percentile)
- NFR1.5: Auto-selection completes in < 10 seconds
- NFR1.6: API endpoints respond within timeout limits
- NFR1.7: System handles 100 concurrent requests
- NFR1.8: Database queries complete in < 100ms

### NFR2: Reliability
**Priority**: High  
**Description**: The system shall be reliable with graceful degradation.

**Requirements**:
- NFR2.1: System availability > 99.5%
- NFR2.2: Failed sources don't prevent partial results
- NFR2.3: System retries failed API calls with exponential backoff
- NFR2.4: System falls back to alternative sources on failures
- NFR2.5: System logs all errors for monitoring
- NFR2.6: System handles network timeouts gracefully
- NFR2.7: System recovers from transient failures automatically
- NFR2.8: System provides meaningful error messages

### NFR3: Scalability
**Priority**: Medium  
**Description**: The system shall scale to handle growing user base.

**Requirements**:
- NFR3.1: Service is stateless for horizontal scaling
- NFR3.2: Database connection pooling supports concurrent requests
- NFR3.3: System handles 1000+ users
- NFR3.4: System handles 10,000+ images in database
- NFR3.5: File storage scales to 100GB+
- NFR3.6: Cache system scales with user growth
- NFR3.7: API rate limiting prevents abuse
- NFR3.8: System monitors resource usage

### NFR4: Security
**Priority**: High  
**Description**: The system shall protect user data and API credentials.

**Requirements**:
- NFR4.1: All API keys stored encrypted in database
- NFR4.2: Service API keys in environment variables only
- NFR4.3: API endpoints require authentication
- NFR4.4: User preferences are user-private
- NFR4.5: Character profiles are user-private
- NFR4.6: Image URLs validated before download
- NFR4.7: Downloaded images scanned for safety
- NFR4.8: Rate limiting per user prevents abuse

### NFR5: Maintainability
**Priority**: Medium  
**Description**: The system shall be maintainable and extensible.

**Requirements**:
- NFR5.1: Code follows project coding standards
- NFR5.2: All components have unit tests (>80% coverage)
- NFR5.3: Integration tests cover main workflows
- NFR5.4: Property-based tests verify invariants
- NFR5.5: Structured logging for debugging
- NFR5.6: Clear error messages and stack traces
- NFR5.7: Documentation for all public APIs
- NFR5.8: New image sources can be added easily

### NFR6: Cost Efficiency
**Priority**: High  
**Description**: The system shall optimize costs by prioritizing free sources.

**Requirements**:
- NFR6.1: System prioritizes free sources (Pexels, Unsplash, Pixabay)
- NFR6.2: System tracks API usage per source
- NFR6.3: System stays within free tier limits when possible
- NFR6.4: System provides 6000+ images/day at $0 cost
- NFR6.5: Google Search limited to 100/day (free tier)
- NFR6.6: AI generation limited to 20/day (free tier)
- NFR6.7: System warns when approaching paid tier
- NFR6.8: Usage metrics available for monitoring

### NFR7: Compliance
**Priority**: High  
**Description**: The system shall comply with image licensing and attribution requirements.

**Requirements**:
- NFR7.1: System stores source attribution for all images
- NFR7.2: System stores photographer/creator information
- NFR7.3: System provides attribution in API responses
- NFR7.4: System respects image licensing terms
- NFR7.5: System complies with API terms of service
- NFR7.6: System respects robots.txt and rate limits
- NFR7.7: System filters NSFW content
- NFR7.8: System complies with GDPR for user data

### NFR8: Usability
**Priority**: Medium  
**Description**: The system shall be easy to use and configure.

**Requirements**:
- NFR8.1: API endpoints have clear, consistent interface
- NFR8.2: Error messages are actionable
- NFR8.3: Default settings work well for most users
- NFR8.4: User preferences are intuitive
- NFR8.5: Character profiles are easy to create
- NFR8.6: Image results include preview thumbnails
- NFR8.7: API responses include helpful metadata
- NFR8.8: System provides usage statistics

## Technical Requirements

### TR1: Technology Stack
**Priority**: High  
**Description**: The system shall use specified technologies.

**Requirements**:
- TR1.1: Backend implemented in Python with FastAPI
- TR1.2: Database is PostgreSQL with SQLAlchemy ORM
- TR1.3: Cerebras Cloud API for text analysis
- TR1.4: Google Gemini API for image generation
- TR1.5: httpx for async HTTP requests
- TR1.6: Pydantic for data validation
- TR1.7: structlog for structured logging
- TR1.8: Pillow for image processing

### TR2: API Integration
**Priority**: High  
**Description**: The system shall integrate with required external APIs.

**Requirements**:
- TR2.1: Pexels API v1 integration
- TR2.2: Unsplash API integration
- TR2.3: Pixabay API integration
- TR2.4: Google Custom Search API v1 integration
- TR2.5: Twitter API v2 integration
- TR2.6: Google Gemini API integration
- TR2.7: Cerebras Cloud API integration
- TR2.8: All APIs use async/await pattern

### TR3: Data Models
**Priority**: High  
**Description**: The system shall use defined data models.

**Requirements**:
- TR3.1: Image model with source, metadata, and file info
- TR3.2: TweetImage association model
- TR3.3: UserConfig extended with image preferences
- TR3.4: ImageAnalysis schema for AI analysis results
- TR3.5: ImageStrategy schema for source selection
- TR3.6: CharacterProfile schema for AI generation
- TR3.7: RankedImage schema for scored results
- TR3.8: All models use Pydantic validation

### TR4: Database Schema
**Priority**: High  
**Description**: The system shall extend existing database schema.

**Requirements**:
- TR4.1: Add image_preferences JSON column to user_configs
- TR4.2: Add character_profiles JSON column to user_configs
- TR4.3: Extend images table with AI generation fields
- TR4.4: Add indexes for efficient queries
- TR4.5: Add constraints for data integrity
- TR4.6: Support for image tags array
- TR4.7: Support for trending flag
- TR4.8: Migration scripts for schema changes

### TR5: Configuration
**Priority**: Medium  
**Description**: The system shall support configuration via environment variables.

**Requirements**:
- TR5.1: API keys configurable via environment
- TR5.2: Rate limits configurable per source
- TR5.3: File storage path configurable
- TR5.4: Cache TTL configurable
- TR5.5: Score weights configurable
- TR5.6: Timeout values configurable
- TR5.7: Free tier limits configurable
- TR5.8: Default preferences configurable

## Constraints

### C1: API Rate Limits
- Pexels: 200 requests/hour
- Unsplash: 50 requests/hour
- Pixabay: Generous limits (no specific limit)
- Google Custom Search: 100 requests/day (free tier)
- Twitter API: Standard rate limits apply
- Gemini: ~20 images/day (free tier)
- Cerebras: Standard rate limits apply

### C2: Image Size Limits
- Minimum resolution: 512x512 pixels
- Maximum resolution: 4096x4096 pixels
- Maximum file size: 10MB
- Supported formats: JPEG, PNG, WebP

### C3: Tweet Content Limits
- Minimum length: 1 character
- Maximum length: 280 characters
- Must be valid UTF-8 text

### C4: User Limits
- Maximum character profiles per user: 10
- Maximum preferred sources: 5
- Maximum avoided sources: 3
- Maximum cached results per user: 100

### C5: System Limits
- Maximum concurrent API requests: 100
- Maximum database connections: 50
- Maximum file storage: 100GB
- Maximum cache size: 1GB

## Dependencies

### External Services
- Cerebras Cloud API (required)
- Google Gemini API (required)
- Pexels API (required)
- Unsplash API (required)
- Pixabay API (required)
- Google Custom Search API (required)
- Twitter API (required)

### Internal Services
- Authentication service (required)
- Database service (required)
- File storage service (required)
- LLM client service (required)
- Tweet service (optional, for integration)

### Python Packages
- fastapi >= 0.100.0
- httpx >= 0.24.0
- sqlalchemy >= 2.0.0
- pydantic >= 2.0.0
- structlog >= 23.0.0
- pillow >= 10.0.0
- aiofiles >= 23.0.0
- python-multipart >= 0.0.6

## Assumptions

1. Users have valid API keys for required services
2. Database is properly configured and accessible
3. File storage has sufficient space
4. Network connectivity is reliable
5. Cerebras API is primary LLM (not OpenAI/Claude)
6. OpenAI only used for embeddings if needed
7. Users understand image licensing requirements
8. System runs in async/await environment
9. PostgreSQL version >= 13
10. Python version >= 3.11
