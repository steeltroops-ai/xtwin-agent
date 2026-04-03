# Design Document: Intelligent Image Selection and Sourcing System

## Overview

An AI-powered image selection system that automatically analyzes tweet content using Cerebras LLM, determines the optimal image source (stock photos, Google/Pinterest search, Twitter images, or AI generation), searches multiple sources in parallel, ranks results by relevance, and provides intelligent fallback mechanisms. The system integrates with existing image sources (Pexels, Unsplash, Pixabay, Google Search, Twitter, Gemini AI) and supports user preferences for consistent character generation and style preferences.

## Architecture

```mermaid
graph TB
    subgraph "API Layer"
        A[FastAPI Router]
    end
    
    subgraph "Service Layer"
        B[ImageSelectionService]
        C[ContentAnalyzer]
        D[StrategySelector]
        E[MultiSourceSearch]
        F[ImageRanker]
    end
    
    subgraph "AI Layer"
        G[Cerebras Client]
        H[Gemini Generator]
    end
    
    subgraph "Source Layer"
        I[PexelsSource]
        J[UnsplashSource]
        K[PixabaySource]
        L[GoogleSearchSource]
        M[TwitterImageSource]
    end
    
    subgraph "Data Layer"
        N[(PostgreSQL)]
        O[Image Model]
        P[UserConfig Model]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    B --> F
    C --> G
    D --> G
    E --> I
    E --> J
    E --> K
    E --> L
    E --> M
    E --> H
    F --> G
    B --> N
    N --> O
    N --> P
```

## Main Workflow

```mermaid
sequenceDiagram
    participant User
    participant API
    participant Service
    participant Analyzer
    participant Selector
    participant Search
    participant Sources
    participant Ranker
    participant DB

    User->>API: POST /images/suggest (tweet_content)
    API->>Service: suggest_images(tweet_content, user_id)
    Service->>Analyzer: analyze_content(tweet_content)
    Analyzer->>Cerebras: Generate analysis
    Cerebras-->>Analyzer: Content analysis
    Analyzer-->>Service: ImageAnalysis
    Service->>Selector: select_strategy(analysis, user_prefs)
    Selector-->>Service: ImageStrategy
    Service->>Search: search_multi_source(strategy)
    Search->>Sources: Parallel search across sources
    Sources-->>Search: Raw results
    Search->>Ranker: rank_results(results, analysis)
    Ranker->>Cerebras: Score relevance
    Cerebras-->>Ranker: Relevance scores
    Ranker-->>Search: Ranked results
    Search-->>Service: Top images
    Service->>DB: Cache results
    Service-->>API: Suggested images
    API-->>User: Image suggestions
```

## Components and Interfaces

### Component 1: ContentAnalyzer

**Purpose**: Analyzes tweet content using Cerebras AI to determine image requirements

**Interface**:
```python
class ContentAnalyzer:
    async def analyze_content(
        self,
        tweet_content: str,
        trending_context: dict | None = None
    ) -> ImageAnalysis
```

**Responsibilities**:
- Extract key concepts and themes from tweet text
- Classify image type needed (professional, creative, technical, character, meme, etc.)
- Determine specificity level (generic, specific, unique, trending)
- Identify style preferences (realistic, illustrated, minimalist, anime, etc.)
- Detect if custom character or AI generation is needed
- Consider trending context if available

### Component 2: StrategySelector

**Purpose**: Determines optimal image source strategy based on content analysis

**Interface**:
```python
class StrategySelector:
    async def select_strategy(
        self,
        analysis: ImageAnalysis,
        user_preferences: UserImagePreferences | None = None
    ) -> ImageStrategy
```

**Responsibilities**:
- Map content analysis to best image source
- Consider user preferences and character profiles
- Define primary, secondary, and fallback sources
- Generate optimized search queries or generation prompts
- Handle cost optimization (prioritize free sources)

### Component 3: MultiSourceSearch

**Purpose**: Executes parallel searches across multiple image sources

**Interface**:
```python
class MultiSourceSearch:
    async def search(
        self,
        strategy: ImageStrategy,
        max_results: int = 10
    ) -> list[ImageSearchResult]
```

**Responsibilities**:
- Execute primary source search
- Run secondary sources in parallel
- Handle API rate limits and errors gracefully
- Aggregate results from multiple sources
- Implement fallback logic on failures

### Component 4: ImageRanker

**Purpose**: Ranks and scores images based on relevance to tweet content

**Interface**:
```python
class ImageRanker:
    async def rank_results(
        self,
        images: list[ImageSearchResult],
        analysis: ImageAnalysis,
        strategy: ImageStrategy
    ) -> list[RankedImage]
```

**Responsibilities**:
- Score images based on relevance to tweet content
- Use AI to evaluate visual-semantic alignment
- Consider image quality metrics (resolution, composition)
- Apply user preference weights
- Filter out low-quality or inappropriate images

### Component 5: ImageSelectionService

**Purpose**: Main orchestration service for intelligent image selection

**Interface**:
```python
class ImageSelectionService:
    async def suggest_images(
        self,
        tweet_content: str,
        user_id: int,
        max_results: int = 5
    ) -> list[RankedImage]
    
    async def auto_select_image(
        self,
        tweet_content: str,
        user_id: int
    ) -> Image
```

**Responsibilities**:
- Orchestrate the complete selection workflow
- Manage user preferences and character profiles
- Handle image download and storage
- Cache results for performance
- Integrate with tweet creation workflow

## Data Models

### Model 1: ImageAnalysis

```python
class ImageAnalysis(BaseModel):
    """AI analysis of tweet content for image selection."""
    
    image_type: ImageType  # professional, creative, technical, character, meme, etc.
    specificity: SpecificityLevel  # generic, specific, unique, trending
    style_preference: StylePreference  # realistic, illustrated, minimalist, anime, etc.
    keywords: list[str]  # Key concepts for search
    mood: str  # exciting, calm, professional, playful, etc.
    needs_custom_character: bool
    is_trending_topic: bool
    pinterest_style_match: bool
    confidence_score: float
```

**Validation Rules**:
- image_type must be valid enum value
- specificity must be valid enum value
- keywords list must have 1-10 items
- confidence_score must be between 0.0 and 1.0

### Model 2: ImageStrategy

```python
class ImageStrategy(BaseModel):
    """Strategy for image source selection."""
    
    primary_source: ImageSourceType
    secondary_sources: list[ImageSourceType]
    fallback_sources: list[ImageSourceType]
    search_query: str | None
    generation_prompt: str | None
    filters: dict[str, Any]
    priority_order: list[str]
```

**Validation Rules**:
- primary_source must be valid source type
- At least one source must be specified
- search_query or generation_prompt must be provided based on source type

### Model 3: UserImagePreferences

```python
class UserImagePreferences(BaseModel):
    """User preferences for image selection."""
    
    default_style: str  # professional, anime, minimalist, etc.
    preferred_sources: list[str]
    avoid_sources: list[str]
    characters: dict[str, CharacterProfile]
    pinterest_boards: list[str]
    category_preferences: dict[str, str]
    auto_select_enabled: bool
```

**Validation Rules**:
- default_style must be valid style option
- preferred_sources must contain valid source names
- Character profiles must have required fields

### Model 4: CharacterProfile

```python
class CharacterProfile(BaseModel):
    """Character profile for consistent AI generation."""
    
    name: str
    description: str
    reference_images: list[str]
    style: str
    seed: int | None
    negative_prompt: str | None
```

**Validation Rules**:
- name must be unique per user
- description must be 10-500 characters
- reference_images must be valid URLs

## Key Functions with Formal Specifications

### Function 1: analyze_content()

```python
async def analyze_content(
    self,
    tweet_content: str,
    trending_context: dict | None = None
) -> ImageAnalysis
```

**Preconditions:**
- `tweet_content` is non-empty string (1-280 characters)
- `trending_context` is None or valid dictionary with trend data
- Cerebras client is initialized and available

**Postconditions:**
- Returns valid ImageAnalysis object
- All required fields are populated
- confidence_score is between 0.0 and 1.0
- keywords list contains 1-10 relevant terms
- No side effects on input parameters

**Loop Invariants:** N/A (no loops in main logic)

### Function 2: select_strategy()

```python
async def select_strategy(
    self,
    analysis: ImageAnalysis,
    user_preferences: UserImagePreferences | None = None
) -> ImageStrategy
```

**Preconditions:**
- `analysis` is valid ImageAnalysis object
- `user_preferences` is None or valid UserImagePreferences object
- All image sources are properly configured

**Postconditions:**
- Returns valid ImageStrategy object
- primary_source is always set
- At least one fallback source is defined
- search_query or generation_prompt is set based on source type
- Strategy respects user preferences if provided

**Loop Invariants:** N/A

### Function 3: search_multi_source()

```python
async def search(
    self,
    strategy: ImageStrategy,
    max_results: int = 10
) -> list[ImageSearchResult]
```

**Preconditions:**
- `strategy` is valid ImageStrategy object
- `max_results` is positive integer (1-50)
- At least one image source is available

**Postconditions:**
- Returns list of ImageSearchResult objects (may be empty)
- Results are from sources specified in strategy
- Number of results ≤ max_results
- Failed sources are logged but don't prevent success
- Results maintain source attribution

**Loop Invariants:**
- For parallel source searches: All completed searches have valid results or logged errors
- Accumulated results count ≤ max_results

### Function 4: rank_results()

```python
async def rank_results(
    self,
    images: list[ImageSearchResult],
    analysis: ImageAnalysis,
    strategy: ImageStrategy
) -> list[RankedImage]
```

**Preconditions:**
- `images` is non-empty list of ImageSearchResult objects
- `analysis` is valid ImageAnalysis object
- `strategy` is valid ImageStrategy object
- Cerebras client is available for scoring

**Postconditions:**
- Returns list of RankedImage objects sorted by score (descending)
- All input images are scored and ranked
- Scores are between 0.0 and 1.0
- Low-quality images (score < threshold) may be filtered
- Original image data is preserved

**Loop Invariants:**
- For scoring loop: All previously scored images have valid scores
- Ranking order is maintained (highest score first)

## Algorithmic Pseudocode

### Main Image Selection Algorithm

```pascal
ALGORITHM selectImagesForTweet(tweetContent, userId, maxResults)
INPUT: tweetContent (string), userId (integer), maxResults (integer)
OUTPUT: rankedImages (list of RankedImage)

BEGIN
  ASSERT tweetContent IS NOT EMPTY
  ASSERT maxResults > 0 AND maxResults <= 50
  
  // Step 1: Load user preferences
  userPrefs ← loadUserPreferences(userId)
  trendingContext ← getTrendingContext(tweetContent)
  
  // Step 2: Analyze tweet content with AI
  analysis ← analyzeContent(tweetContent, trendingContext)
  ASSERT analysis.confidence_score >= 0.0 AND analysis.confidence_score <= 1.0
  
  // Step 3: Select optimal strategy
  strategy ← selectStrategy(analysis, userPrefs)
  ASSERT strategy.primary_source IS NOT NULL
  
  // Step 4: Search multiple sources
  searchResults ← searchMultiSource(strategy, maxResults)
  
  // Step 5: Rank and filter results
  IF searchResults IS EMPTY THEN
    // Fallback to AI generation
    searchResults ← generateWithAI(analysis, userPrefs)
  END IF
  
  rankedImages ← rankResults(searchResults, analysis, strategy)
  
  // Step 6: Cache results
  cacheResults(userId, tweetContent, rankedImages)
  
  ASSERT ALL image IN rankedImages HAVE image.score >= 0.0
  
  RETURN rankedImages[0:maxResults]
END
```

**Preconditions:**
- tweetContent is non-empty string
- userId exists in database
- maxResults is positive integer
- All required services are initialized

**Postconditions:**
- Returns list of ranked images (may be empty only if all sources fail)
- Images are sorted by relevance score
- Results are cached for future use
- User preferences are respected

**Loop Invariants:** N/A (uses function calls, not explicit loops)

### Content Analysis Algorithm

```pascal
ALGORITHM analyzeContent(tweetContent, trendingContext)
INPUT: tweetContent (string), trendingContext (dictionary or null)
OUTPUT: analysis (ImageAnalysis)

BEGIN
  ASSERT tweetContent IS NOT EMPTY
  
  // Build AI prompt for analysis
  systemPrompt ← buildAnalysisSystemPrompt()
  userPrompt ← buildAnalysisUserPrompt(tweetContent, trendingContext)
  
  // Call Cerebras AI for analysis
  aiResponse ← cerebrasClient.generate(userPrompt, systemPrompt)
  
  // Parse AI response into structured format
  analysis ← parseAnalysisResponse(aiResponse)
  
  // Validate analysis
  ASSERT analysis.image_type IN VALID_IMAGE_TYPES
  ASSERT analysis.specificity IN VALID_SPECIFICITY_LEVELS
  ASSERT LENGTH(analysis.keywords) >= 1 AND LENGTH(analysis.keywords) <= 10
  ASSERT analysis.confidence_score >= 0.0 AND analysis.confidence_score <= 1.0
  
  RETURN analysis
END
```

**Preconditions:**
- tweetContent is non-empty string (1-280 chars)
- Cerebras client is initialized
- trendingContext is None or valid dictionary

**Postconditions:**
- Returns valid ImageAnalysis object
- All required fields are populated with valid values
- AI response is successfully parsed
- No mutations to input parameters

**Loop Invariants:** N/A

### Strategy Selection Algorithm

```pascal
ALGORITHM selectStrategy(analysis, userPreferences)
INPUT: analysis (ImageAnalysis), userPreferences (UserImagePreferences or null)
OUTPUT: strategy (ImageStrategy)

BEGIN
  ASSERT analysis IS VALID
  
  // Initialize strategy
  strategy ← NEW ImageStrategy()
  
  // Determine primary source based on analysis
  IF analysis.needs_custom_character THEN
    strategy.primary_source ← AI_GENERATION
    strategy.generation_prompt ← buildCharacterPrompt(analysis, userPreferences)
    strategy.secondary_sources ← []
    strategy.fallback_sources ← [PEXELS, UNSPLASH]
    
  ELSE IF analysis.is_trending_topic THEN
    strategy.primary_source ← TWITTER_IMAGES
    strategy.search_query ← buildTrendingQuery(analysis)
    strategy.secondary_sources ← [GOOGLE_SEARCH, PEXELS]
    strategy.fallback_sources ← [AI_GENERATION]
    
  ELSE IF analysis.pinterest_style_match THEN
    strategy.primary_source ← GOOGLE_SEARCH_PINTEREST
    strategy.search_query ← buildPinterestQuery(analysis)
    strategy.secondary_sources ← [PEXELS, UNSPLASH]
    strategy.fallback_sources ← [AI_GENERATION]
    
  ELSE IF analysis.specificity = GENERIC THEN
    strategy.primary_source ← selectStockPhotoSource(userPreferences)
    strategy.search_query ← buildStockQuery(analysis)
    strategy.secondary_sources ← [PEXELS, UNSPLASH, PIXABAY]
    strategy.fallback_sources ← [GOOGLE_SEARCH]
    
  ELSE
    // Hybrid approach for specific needs
    strategy.primary_source ← GOOGLE_SEARCH
    strategy.search_query ← buildSpecificQuery(analysis)
    strategy.secondary_sources ← [PEXELS, UNSPLASH]
    strategy.fallback_sources ← [AI_GENERATION]
  END IF
  
  // Apply user preferences
  IF userPreferences IS NOT NULL THEN
    strategy ← applyUserPreferences(strategy, userPreferences)
  END IF
  
  ASSERT strategy.primary_source IS NOT NULL
  ASSERT strategy.search_query IS NOT NULL OR strategy.generation_prompt IS NOT NULL
  
  RETURN strategy
END
```

**Preconditions:**
- analysis is valid ImageAnalysis object
- userPreferences is None or valid UserImagePreferences
- All image source types are properly configured

**Postconditions:**
- Returns valid ImageStrategy with primary source set
- search_query or generation_prompt is populated
- At least one fallback source is defined
- User preferences are applied if provided

**Loop Invariants:** N/A

### Multi-Source Search Algorithm

```pascal
ALGORITHM searchMultiSource(strategy, maxResults)
INPUT: strategy (ImageStrategy), maxResults (integer)
OUTPUT: results (list of ImageSearchResult)

BEGIN
  ASSERT strategy.primary_source IS NOT NULL
  ASSERT maxResults > 0
  
  results ← EMPTY LIST
  
  // Step 1: Try primary source
  TRY
    primaryResults ← searchSource(strategy.primary_source, strategy.search_query, maxResults)
    results ← results + primaryResults
    LOG("Primary source success", source=strategy.primary_source, count=LENGTH(primaryResults))
  CATCH error
    LOG("Primary source failed", source=strategy.primary_source, error=error)
  END TRY
  
  // Step 2: Search secondary sources in parallel if needed
  IF LENGTH(results) < maxResults THEN
    remainingNeeded ← maxResults - LENGTH(results)
    
    // Launch parallel searches
    secondaryTasks ← EMPTY LIST
    FOR EACH source IN strategy.secondary_sources DO
      task ← ASYNC searchSource(source, strategy.search_query, remainingNeeded)
      secondaryTasks ← secondaryTasks + [task]
    END FOR
    
    // Wait for all secondary searches
    secondaryResults ← AWAIT ALL secondaryTasks
    
    // Aggregate results from successful searches
    FOR EACH result IN secondaryResults DO
      IF result IS NOT ERROR THEN
        results ← results + result
      ELSE
        LOG("Secondary source failed", error=result)
      END IF
    END FOR
  END IF
  
  // Step 3: Try fallback sources if still insufficient
  IF LENGTH(results) < maxResults / 2 THEN
    FOR EACH source IN strategy.fallback_sources DO
      TRY
        fallbackResults ← searchSource(source, strategy.search_query, maxResults)
        results ← results + fallbackResults
        IF LENGTH(results) >= maxResults THEN
          BREAK
        END IF
      CATCH error
        LOG("Fallback source failed", source=source, error=error)
      END TRY
    END FOR
  END IF
  
  ASSERT ALL result IN results HAVE valid source attribution
  
  RETURN results[0:maxResults]
END
```

**Preconditions:**
- strategy is valid ImageStrategy
- maxResults is positive integer
- At least one image source is available

**Postconditions:**
- Returns list of ImageSearchResult (may be empty if all sources fail)
- Results count ≤ maxResults
- All results have valid source attribution
- Failed sources are logged but don't prevent partial success

**Loop Invariants:**
- For secondary source loop: All launched tasks are tracked
- For fallback loop: results count is monotonically increasing
- All accumulated results have valid data

### Image Ranking Algorithm

```pascal
ALGORITHM rankResults(images, analysis, strategy)
INPUT: images (list of ImageSearchResult), analysis (ImageAnalysis), strategy (ImageStrategy)
OUTPUT: rankedImages (list of RankedImage)

BEGIN
  ASSERT images IS NOT EMPTY
  ASSERT analysis IS VALID
  
  rankedImages ← EMPTY LIST
  
  // Score each image
  FOR EACH image IN images DO
    ASSERT image IS VALID
    
    // Calculate relevance score using AI
    relevanceScore ← scoreImageRelevance(image, analysis)
    
    // Calculate quality score
    qualityScore ← scoreImageQuality(image)
    
    // Calculate source preference score
    sourceScore ← scoreSourcePreference(image.source, strategy)
    
    // Weighted combination
    finalScore ← (relevanceScore * 0.6) + (qualityScore * 0.3) + (sourceScore * 0.1)
    
    ASSERT finalScore >= 0.0 AND finalScore <= 1.0
    
    // Create ranked image
    rankedImage ← NEW RankedImage(
      image=image,
      relevance_score=relevanceScore,
      quality_score=qualityScore,
      source_score=sourceScore,
      final_score=finalScore
    )
    
    rankedImages ← rankedImages + [rankedImage]
  END FOR
  
  // Sort by final score (descending)
  rankedImages ← SORT rankedImages BY final_score DESCENDING
  
  // Filter low-quality images
  threshold ← 0.3
  rankedImages ← FILTER rankedImages WHERE final_score >= threshold
  
  ASSERT ALL image IN rankedImages HAVE image.final_score >= threshold
  ASSERT rankedImages IS SORTED BY final_score DESCENDING
  
  RETURN rankedImages
END
```

**Preconditions:**
- images is non-empty list of valid ImageSearchResult objects
- analysis is valid ImageAnalysis object
- strategy is valid ImageStrategy object
- Cerebras client is available for AI scoring

**Postconditions:**
- Returns list of RankedImage sorted by score (descending)
- All images have scores between 0.0 and 1.0
- Low-quality images (score < 0.3) are filtered out
- Original image data is preserved in ranked results

**Loop Invariants:**
- For scoring loop: All previously processed images have valid scores
- All scores are in range [0.0, 1.0]
- rankedImages list grows by one per iteration

## Example Usage

```python
# Example 1: Suggest images for a tweet
tweet_content = "Just launched my new AI startup! 🚀"
user_id = 123

service = ImageSelectionService(db_session)
suggested_images = await service.suggest_images(
    tweet_content=tweet_content,
    user_id=user_id,
    max_results=5
)

# Returns top 5 ranked images from multiple sources
for image in suggested_images:
    print(f"Score: {image.final_score}, Source: {image.source}, URL: {image.url}")

# Example 2: Auto-select best image
selected_image = await service.auto_select_image(
    tweet_content=tweet_content,
    user_id=user_id
)

# Returns single best image, automatically downloaded and stored
print(f"Selected: {selected_image.local_path}")

# Example 3: Search with character profile
tweet_content = "Excited about the new anime season!"
user_id = 456

# User has character profile configured
suggested_images = await service.suggest_images(
    tweet_content=tweet_content,
    user_id=user_id,
    max_results=3
)

# System detects anime context and uses character profile for AI generation
# Returns images featuring user's consistent character

# Example 4: Trending topic with Twitter images
tweet_content = "The #WorldCup final was incredible! ⚽"
user_id = 789

suggested_images = await service.suggest_images(
    tweet_content=tweet_content,
    user_id=user_id,
    max_results=5
)

# System detects trending topic and prioritizes Twitter images
# Falls back to stock photos if needed
```

## Correctness Properties

### Property 1: Source Selection Correctness
```python
# For any valid tweet content and user preferences:
# The selected strategy must have a valid primary source
assert strategy.primary_source in VALID_SOURCE_TYPES
assert strategy.search_query is not None or strategy.generation_prompt is not None
```

### Property 2: Result Ranking Monotonicity
```python
# For any list of ranked images:
# Scores must be in descending order
for i in range(len(ranked_images) - 1):
    assert ranked_images[i].final_score >= ranked_images[i + 1].final_score
```

### Property 3: Score Bounds
```python
# For any ranked image:
# All scores must be in valid range [0.0, 1.0]
assert 0.0 <= ranked_image.relevance_score <= 1.0
assert 0.0 <= ranked_image.quality_score <= 1.0
assert 0.0 <= ranked_image.source_score <= 1.0
assert 0.0 <= ranked_image.final_score <= 1.0
```

### Property 4: Fallback Guarantee
```python
# For any valid strategy:
# If primary source fails, at least one fallback must be attempted
if primary_search_failed:
    assert len(strategy.fallback_sources) > 0
    assert at_least_one_fallback_attempted
```

### Property 5: User Preference Respect
```python
# For any user with preferences:
# Avoided sources must not be used as primary
if user_prefs and user_prefs.avoid_sources:
    assert strategy.primary_source not in user_prefs.avoid_sources
```

### Property 6: Character Consistency
```python
# For any tweet requiring custom character:
# If user has character profile, it must be used in generation
if analysis.needs_custom_character and user_prefs.characters:
    assert strategy.primary_source == ImageSourceType.AI_GENERATION
    assert character_profile_applied_to_prompt
```

### Property 7: Result Attribution
```python
# For any image result:
# Source attribution must be preserved
assert image.source_info.source in VALID_SOURCE_TYPES
assert image.source_info.source_id is not None
assert image.source_info.source_url is not None
```

## Error Handling

### Error Scenario 1: All Sources Fail

**Condition**: All configured image sources return errors or no results
**Response**: 
- Log all failures with details
- Return empty list with appropriate status message
- Suggest user to check API keys or try different search terms
**Recovery**: 
- Cache failure to avoid repeated attempts
- Suggest manual image upload as alternative

### Error Scenario 2: AI Analysis Fails

**Condition**: Cerebras API is unavailable or returns invalid response
**Response**:
- Fall back to keyword extraction from tweet text
- Use simple heuristics for source selection
- Log error for monitoring
**Recovery**:
- Retry with exponential backoff
- Use cached analysis if available for similar content

### Error Scenario 3: Rate Limit Exceeded

**Condition**: Image source API returns 429 Too Many Requests
**Response**:
- Skip to next source in priority order
- Log rate limit hit with timestamp
- Update rate limit tracking
**Recovery**:
- Implement exponential backoff
- Rotate to alternative sources
- Cache results to reduce API calls

### Error Scenario 4: Invalid User Preferences

**Condition**: User preferences contain invalid or conflicting settings
**Response**:
- Validate preferences on load
- Use default values for invalid fields
- Log validation errors
**Recovery**:
- Notify user of invalid settings
- Provide UI to correct preferences

### Error Scenario 5: Image Download Fails

**Condition**: Unable to download selected image from source URL
**Response**:
- Retry download with different timeout
- Try alternative image from ranked list
- Log download failure
**Recovery**:
- Fall back to next best image
- Mark problematic source for investigation

## Testing Strategy

### Unit Testing Approach

Test each component in isolation with mocked dependencies:

- **ContentAnalyzer**: Mock Cerebras client, test various tweet types
- **StrategySelector**: Test decision logic for all analysis combinations
- **MultiSourceSearch**: Mock image sources, test parallel execution and fallbacks
- **ImageRanker**: Test scoring algorithms with known inputs
- **ImageSelectionService**: Test orchestration with mocked components

Key test cases:
- Valid inputs produce expected outputs
- Invalid inputs raise appropriate exceptions
- Edge cases (empty results, all sources fail, etc.)
- User preferences are correctly applied
- Character profiles are used when appropriate

### Property-Based Testing Approach

Use property-based testing to verify invariants across random inputs:

**Property Test Library**: hypothesis (Python)

**Properties to test**:
1. Score monotonicity: Ranked results always in descending order
2. Score bounds: All scores in [0.0, 1.0] range
3. Source attribution: All results have valid source info
4. Fallback guarantee: Failures trigger fallback attempts
5. Preference respect: User preferences always honored
6. Result count: Never exceed max_results parameter

**Example property test**:
```python
@given(
    tweet_content=st.text(min_size=1, max_size=280),
    max_results=st.integers(min_value=1, max_value=50)
)
async def test_result_count_property(tweet_content, max_results):
    results = await service.suggest_images(tweet_content, user_id, max_results)
    assert len(results) <= max_results
```

### Integration Testing Approach

Test complete workflows with real dependencies:

- **End-to-end image selection**: Real tweet → analysis → search → ranking
- **Multi-source integration**: Verify parallel searches work correctly
- **Database integration**: Test caching and retrieval
- **API integration**: Test with real image source APIs (using test accounts)
- **AI integration**: Test with real Cerebras and Gemini APIs

Test scenarios:
- Complete workflow for various tweet types
- Fallback mechanisms when sources fail
- Rate limit handling
- User preference application
- Character profile usage

## Performance Considerations

### Response Time Targets
- Content analysis: < 2 seconds
- Multi-source search: < 5 seconds (parallel)
- Image ranking: < 1 second
- Total suggestion time: < 8 seconds

### Optimization Strategies
1. **Parallel Source Searches**: Execute secondary sources concurrently
2. **Result Caching**: Cache analysis and search results for similar tweets
3. **Early Termination**: Stop searching once max_results achieved
4. **Lazy Loading**: Only download images when selected
5. **Connection Pooling**: Reuse HTTP connections for API calls
6. **Batch Processing**: Score multiple images in single AI call when possible

### Scalability
- Horizontal scaling: Service is stateless, can run multiple instances
- Database connection pooling for concurrent requests
- Rate limit tracking per source to avoid throttling
- Queue system for batch image processing

## Security Considerations

### API Key Management
- Store all API keys encrypted in database
- Use environment variables for service keys
- Rotate keys periodically
- Never log or expose keys in responses

### Image Content Safety
- Validate image URLs before download
- Scan downloaded images for inappropriate content
- Respect image licensing and attribution requirements
- Filter NSFW content using AI analysis

### Rate Limiting
- Implement per-user rate limits for API endpoints
- Track API usage per source to avoid exceeding quotas
- Implement exponential backoff for failed requests
- Monitor for abuse patterns

### Data Privacy
- User preferences stored securely
- Character profiles are user-private
- Image search history not shared between users
- Comply with GDPR for user data

## Dependencies

### External Services
- **Cerebras Cloud API**: AI text analysis and scoring
- **Google Gemini API**: AI image generation
- **Pexels API**: Stock photo source
- **Unsplash API**: Stock photo source
- **Pixabay API**: Stock photo source
- **Google Custom Search API**: Web and Pinterest image search
- **Twitter API**: Trending image extraction

### Python Libraries
- **httpx**: Async HTTP client for API calls
- **Pydantic**: Data validation and schemas
- **SQLAlchemy**: Database ORM
- **structlog**: Structured logging
- **Pillow**: Image processing and validation
- **aiofiles**: Async file operations

### Internal Dependencies
- **app.core.llm**: Cerebras and OpenAI clients
- **app.core.database**: Database session management
- **app.core.exceptions**: Custom exception classes
- **app.models.image**: Image and TweetImage models
- **app.models.user**: User and UserConfig models
- **app.features.images.sources**: Existing image source implementations
- **app.features.images.generators**: AI image generation

### Configuration Requirements
- API keys for all image sources
- Cerebras API key and model configuration
- Google Custom Search Engine ID
- Database connection string
- File storage path for downloaded images
- Rate limit thresholds per source
