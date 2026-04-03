# Intelligent Image Selection Strategy

## Overview

An AI-powered system that automatically determines the best image source and selects the perfect image for each tweet based on content analysis, context, and user preferences.

## Research Findings

### Available Image Sources

1. **Stock Photos** (FREE)
   - Pexels: 200 req/hour
   - Unsplash: 50 req/hour  
   - Pixabay: Generous limits

2. **Google Custom Search API** (LIMITED FREE)
   - 100 searches/day FREE
   - Can search any website including Pinterest
   - $5 per 1000 queries after free tier

3. **Pinterest** (REQUIRES APPROVAL)
   - Trial Access: GET endpoints (read-only)
   - Standard Access: Requires approval for full features
   - Can search and retrieve pins
   - Note: Cannot directly download images, but can get URLs

4. **Twitter/X Images** (AVAILABLE)
   - Can extract images from tweets via API
   - Useful for trending content
   - Already have Twitter API access

5. **AI Generation** (FREE/PAID)
   - Hugging Face: Free tier with limits
   - Replicate: $0.003-0.01 per image
   - Google Gemini (Nano Banana): ~20 images/day free

## Intelligent Selection System

### Decision Flow

```
Tweet Content Analysis
         ↓
    [AI Analyzer]
         ↓
    Determines:
    - Image type needed
    - Style preference
    - Specificity level
    - Trending relevance
         ↓
    ┌────┴────┐
    │ Router  │
    └────┬────┘
         ↓
    ┌────┴────────────────────────────┐
    │                                  │
    ▼                                  ▼
[Specific/Custom]              [Generic/Stock]
    │                                  │
    ├─ Character/Anime                 ├─ Professional
    │  → AI Generation                 │  → Unsplash
    │                                  │
    ├─ Trending Topic                  ├─ Creative
    │  → Twitter Images                │  → Pexels
    │  → Google Search                 │
    │                                  ├─ Illustrations
    ├─ Pinterest Style                 │  → Pixabay
    │  → Google Search (Pinterest)     │
    │  → Pinterest API (if available)  └─ Fallback
    │                                     → Multiple sources
    └─ Unique Concept
       → AI Generation
```

### AI-Powered Content Analysis

The system uses Cerebras to analyze tweet content and determine:

1. **Image Type Classification**
   - Professional/Business
   - Creative/Artistic
   - Technical/Diagram
   - Character/Anime
   - Meme/Trending
   - Inspirational/Quote
   - Product/Object
   - Nature/Landscape

2. **Specificity Level**
   - Generic (stock photos work)
   - Specific (need targeted search)
   - Unique (need AI generation)
   - Trending (need current images)

3. **Style Preference**
   - Realistic
   - Illustrated
   - Minimalist
   - Vibrant
   - Dark/Moody
   - Anime/Cartoon
   - Professional
   - Casual

## Implementation Architecture

### Image Strategy Selector

```python
class ImageStrategySelector:
    """
    AI-powered image strategy selector.
    
    Analyzes tweet content and determines:
    1. Best image source
    2. Search query or generation prompt
    3. Fallback options
    """
    
    async def select_strategy(
        self,
        tweet_content: str,
        user_preferences: dict,
        trending_context: dict | None = None
    ) -> ImageStrategy:
        """
        Determine best image strategy for tweet.
        
        Returns:
            ImageStrategy with source, query, and fallbacks
        """
        
        # Analyze content with AI
        analysis = await self._analyze_content(tweet_content)
        
        # Determine primary strategy
        if analysis["needs_custom_character"]:
            return self._ai_generation_strategy(analysis)
        
        elif analysis["is_trending_topic"] and trending_context:
            return self._trending_image_strategy(analysis, trending_context)
        
        elif analysis["pinterest_style_match"]:
            return self._pinterest_strategy(analysis)
        
        elif analysis["specificity"] == "generic":
            return self._stock_photo_strategy(analysis)
        
        else:
            return self._hybrid_strategy(analysis)
```

### Multi-Source Search

```python
class MultiSourceImageSearch:
    """Search across multiple sources with intelligent fallback."""
    
    async def search(
        self,
        strategy: ImageStrategy,
        max_results: int = 10
    ) -> list[Image]:
        """
        Execute search across multiple sources.
        
        Priority order based on strategy:
        1. Primary source
        2. Secondary sources (parallel)
        3. Fallback sources
        """
        
        results = []
        
        # Try primary source
        try:
            primary_results = await self._search_source(
                strategy.primary_source,
                strategy.query
            )
            results.extend(primary_results)
        except Exception as e:
            logger.warning(f"Primary source failed: {e}")
        
        # Try secondary sources in parallel
        if len(results) < max_results:
            secondary_results = await asyncio.gather(*[
                self._search_source(source, strategy.query)
                for source in strategy.secondary_sources
            ], return_exceptions=True)
            
            for result in secondary_results:
                if not isinstance(result, Exception):
                    results.extend(result)
        
        # Rank and filter results
        ranked_results = self._rank_results(results, strategy)
        
        return ranked_results[:max_results]
```

## Source-Specific Implementations

### 1. Google Custom Search (Pinterest + General)

```python
class GoogleSearchSource(ImageSource):
    """
    Google Custom Search API for images.
    Can search Pinterest, general web, or specific sites.
    """
    
    BASE_URL = "https://www.googleapis.com/customsearch/v1"
    
    async def search(
        self,
        query: str,
        site_restrict: str | None = None,  # e.g., "pinterest.com"
        **kwargs
    ) -> dict:
        """
        Search using Google Custom Search.
        
        Args:
            query: Search query
            site_restrict: Limit to specific site (e.g., pinterest.com)
        """
        
        params = {
            "key": self.api_key,
            "cx": self.search_engine_id,  # Custom search engine ID
            "q": query,
            "searchType": "image",
            "num": min(kwargs.get("per_page", 10), 10),
        }
        
        if site_restrict:
            params["siteSearch"] = site_restrict
            params["siteSearchFilter"] = "i"  # Include only this site
        
        # Execute search...
```

### 2. Pinterest API (Trial Access)

```python
class PinterestSource(ImageSource):
    """
    Pinterest API for pin search.
    Note: Trial access = read-only
    """
    
    BASE_URL = "https://api.pinterest.com/v5"
    
    async def search(
        self,
        query: str,
        **kwargs
    ) -> dict:
        """
        Search Pinterest pins.
        
        Note: Can get pin URLs but not download directly.
        Need to respect Pinterest's terms of service.
        """
        
        headers = {
            "Authorization": f"Bearer {self.api_key}"
        }
        
        params = {
            "query": query,
            "limit": min(kwargs.get("per_page", 25), 25),
        }
        
        # Search pins endpoint
        response = await self.client.get(
            f"{self.BASE_URL}/search/pins",
            headers=headers,
            params=params
        )
        
        # Extract image URLs from pins
        # Note: These are Pinterest-hosted URLs
```

### 3. Twitter Image Extractor

```python
class TwitterImageSource(ImageSource):
    """
    Extract images from Twitter/X tweets.
    Useful for trending content.
    """
    
    async def search_trending_images(
        self,
        hashtag: str | None = None,
        keyword: str | None = None,
        **kwargs
    ) -> dict:
        """
        Search for tweets with images.
        
        Uses Twitter API with media filters.
        """
        
        # Build search query
        query_parts = []
        if hashtag:
            query_parts.append(f"#{hashtag}")
        if keyword:
            query_parts.append(keyword)
        
        query_parts.append("has:images")  # Filter for tweets with images
        query = " ".join(query_parts)
        
        # Search tweets
        tweets = await self.twitter_client.search_recent_tweets(
            query=query,
            max_results=kwargs.get("per_page", 10),
            expansions=["attachments.media_keys"],
            media_fields=["url", "preview_image_url", "type"]
        )
        
        # Extract image URLs from tweets
        images = []
        for tweet in tweets.data:
            if tweet.attachments:
                for media in tweet.attachments.media:
                    if media.type == "photo":
                        images.append({
                            "url": media.url,
                            "tweet_id": tweet.id,
                            "tweet_text": tweet.text,
                            # ... more metadata
                        })
        
        return images
```

### 4. AI Generation with Context

```python
class AIImageGenerator:
    """
    AI image generation with intelligent prompting.
    """
    
    async def generate_for_tweet(
        self,
        tweet_content: str,
        style_preference: str,
        user_character_profile: dict | None = None
    ) -> dict:
        """
        Generate image specifically for tweet content.
        
        Uses AI to create optimal prompt based on:
        - Tweet content
        - User's style preferences
        - Character consistency (if applicable)
        """
        
        # Build intelligent prompt
        prompt = await self._build_prompt(
            tweet_content,
            style_preference,
            user_character_profile
        )
        
        # Generate image
        if user_character_profile:
            # Use consistent character generation
            image = await self._generate_with_character(
                prompt,
                user_character_profile
            )
        else:
            # Standard generation
            image = await self._generate_standard(prompt)
        
        return image
    
    async def _build_prompt(
        self,
        tweet_content: str,
        style: str,
        character: dict | None
    ) -> str:
        """
        Use AI to build optimal image generation prompt.
        """
        
        system_prompt = """
        You are an expert at creating image generation prompts.
        Given a tweet, create a detailed prompt for generating
        a relevant, engaging image.
        
        Consider:
        - Visual metaphors for abstract concepts
        - Composition and framing
        - Color palette matching mood
        - Style consistency
        """
        
        user_prompt = f"""
        Tweet: "{tweet_content}"
        Style: {style}
        {f"Character: {character}" if character else ""}
        
        Create an image generation prompt (max 200 words).
        """
        
        prompt = await cerebras_client.generate(
            prompt=user_prompt,
            system_prompt=system_prompt
        )
        
        return prompt
```

## User Preference System

### Character/Style Profiles

```python
class UserImagePreferences:
    """
    Store user's image preferences and character profiles.
    """
    
    preferences = {
        "default_style": "professional",  # or anime, minimalist, etc.
        "preferred_sources": ["pexels", "ai_generated", "pinterest"],
        "avoid_sources": [],
        
        # Character profiles for consistent generation
        "characters": {
            "main_character": {
                "description": "anime girl, long blue hair, green eyes, casual outfit",
                "reference_images": ["url1", "url2"],
                "style": "anime",
                "seed": 12345,  # For consistency
            }
        },
        
        # Pinterest boards to reference
        "pinterest_boards": [
            "https://pinterest.com/user/board1",
            "https://pinterest.com/user/board2"
        ],
        
        # Image type preferences by tweet category
        "category_preferences": {
            "tech": "professional",
            "personal": "casual",
            "creative": "artistic",
        }
    }
```

## Cost Optimization

### Free Tier Strategy

```
Daily Budget: $0

Sources:
- Pexels: 200/hour = 4,800/day (FREE)
- Unsplash: 50/hour = 1,200/day (FREE)
- Pixabay: Unlimited (FREE)
- Google Search: 100/day (FREE)
- Twitter Images: Unlimited (FREE, already have API)
- AI Generation: 20/day via Gemini (FREE)

Total Capacity: 6,000+ images/day at $0 cost
```

### Low-Cost Tier ($10/month)

```
Daily Budget: ~$0.33

Sources:
- All free sources above
- Google Search: 1,000/month ($5)
- AI Generation: 1,500/month via Replicate ($5)

Total Capacity: 6,000+ stock + 50 AI/day
```

## Implementation Phases

### Phase 1: Intelligent Selector (Week 9 - Day 1-2)
- Create AI content analyzer
- Build strategy selector
- Implement multi-source router

### Phase 2: Additional Sources (Week 9 - Day 3-4)
- Add Google Custom Search
- Add Twitter image extraction
- Add Pinterest search (via Google)

### Phase 3: AI Generation (Week 9 - Day 5)
- Integrate Hugging Face
- Add intelligent prompt builder
- Implement character consistency

### Phase 4: User Preferences (Week 10 - Day 1)
- Create preference system
- Add character profiles
- Implement Pinterest board references

### Phase 5: Optimization (Week 10 - Day 2)
- Add result ranking
- Implement caching
- Optimize costs

## API Endpoints

```
POST /images/suggest
- Analyzes tweet and suggests best images
- Returns ranked list from multiple sources

POST /images/auto-select
- Automatically selects best image for tweet
- Attaches to tweet

GET /images/preferences
- Get user's image preferences

PATCH /images/preferences
- Update preferences

POST /images/characters
- Add character profile for consistent generation

GET /images/sources/available
- List available image sources and their status
```

## Example Workflow

```python
# User creates tweet
tweet = "Just launched my new AI startup! 🚀"

# System analyzes content
analysis = await image_selector.analyze(tweet)
# Result: {
#   "type": "professional",
#   "mood": "exciting",
#   "keywords": ["startup", "launch", "technology"],
#   "needs_custom": False,
#   "trending_relevant": True
# }

# System selects strategy
strategy = await image_selector.select_strategy(analysis)
# Result: {
#   "primary": "unsplash",
#   "query": "startup team celebrating launch",
#   "secondary": ["pexels", "google_search"],
#   "fallback": "ai_generation"
# }

# System searches and ranks
images = await multi_source_search.search(strategy)
# Returns top 5 ranked images

# User selects or system auto-selects
selected_image = images[0]  # or auto-select based on scoring

# Attach to tweet
await tweet_service.attach_image(tweet.id, selected_image.id)
```

## Advantages of This Approach

1. **Intelligent**: AI determines best source automatically
2. **Cost-Effective**: Prioritizes free sources
3. **Flexible**: Multiple fallback options
4. **Personalized**: Learns user preferences
5. **Trending-Aware**: Can use current viral images
6. **Character-Consistent**: Maintains visual identity
7. **Pinterest-Friendly**: Can search Pinterest via Google
8. **Twitter-Integrated**: Uses trending tweet images

## Legal & Compliance

### Image Usage Rights

1. **Stock Photos**: All have commercial licenses
2. **Pinterest**: Can link to pins, respect ToS
3. **Twitter Images**: Can reference with attribution
4. **AI Generated**: User owns generated images
5. **Google Search**: Must respect source licenses

### Attribution

- Automatic attribution for sources requiring it
- Store source information with each image
- Display credits when posting

## Conclusion

This intelligent system provides:
- **Automatic decision-making** on best image source
- **Multiple free options** (6,000+ images/day at $0)
- **Pinterest integration** via Google Search
- **Twitter trending images** for viral content
- **AI generation** for custom needs
- **Character consistency** for brand identity
- **User preference learning** for personalization

The system starts completely free and scales as needed.

---

**Created**: 2026-03-10
**Status**: Ready for Implementation
**Estimated Cost**: $0-10/month (start), $10-50/month (scale)
