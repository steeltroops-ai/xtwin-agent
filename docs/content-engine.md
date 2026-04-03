# Content Engine

## Overview

The Content Engine is the core system responsible for generating authentic, engaging tweets that match the user's voice and personality. It combines machine learning, natural language processing, and retrieval-augmented generation to create content that is indistinguishable from human-written tweets.

## Style Learning System

### Tweet Data Collection

**Data Sources**:
1. Twitter Archive Export (recommended)
2. Twitter API historical fetch
3. Manual upload of sample tweets
4. Real-time learning from new posts

**Collection Process**:
```python
async def collect_user_tweets(user_id: str, twitter_username: str):
    """Collect historical tweets for style training"""
    tweets = []
    
    # Method 1: Twitter API (limited to 3200 most recent)
    api_tweets = await twitter_api.get_user_timeline(
        username=twitter_username,
        count=3200,
        exclude_replies=False,
        exclude_retweets=True
    )
    
    # Method 2: Parse Twitter archive
    if archive_file_exists(user_id):
        archive_tweets = parse_twitter_archive(user_id)
        tweets.extend(archive_tweets)
    
    tweets.extend(api_tweets)
    
    # Deduplicate
    unique_tweets = deduplicate_by_id(tweets)
    
    return unique_tweets
```

### Tweet Processing Pipeline

**Step 1: Data Cleaning**
```python
def clean_tweet(tweet: str) -> str:
    """Clean tweet text for analysis"""
    # Remove URLs
    tweet = re.sub(r'http\S+', '', tweet)
    
    # Remove mentions (but keep for context analysis)
    mentions = re.findall(r'@\w+', tweet)
    tweet_clean = re.sub(r'@\w+', '', tweet)
    
    # Normalize whitespace
    tweet_clean = ' '.join(tweet_clean.split())
    
    return tweet_clean.strip(), mentions
```

**Step 2: Feature Extraction**
```python
class TweetAnalyzer:
    def analyze_tweet(self, tweet: str, metadata: dict) -> dict:
        """Extract features from a tweet"""
        return {
            # Basic metrics
            "length": len(tweet),
            "word_count": len(tweet.split()),
            "sentence_count": len(sent_tokenize(tweet)),
            
            # Linguistic features
            "avg_word_length": self.avg_word_length(tweet),
            "punctuation_density": self.punctuation_density(tweet),
            "capitalization_pattern": self.capitalization_pattern(tweet),
            
            # Content features
            "has_question": "?" in tweet,
            "has_emoji": bool(re.search(r'[\U0001F600-\U0001F64F]', tweet)),
            "emoji_list": self.extract_emojis(tweet),
            "hashtag_count": tweet.count("#"),
            "hashtags": re.findall(r'#\w+', tweet),
            
            # Tone classification
            "tone": self.classify_tone(tweet),
            "sentiment": self.analyze_sentiment(tweet),
            
            # Topic classification
            "topics": self.extract_topics(tweet),
            "primary_topic": self.classify_primary_topic(tweet),
            
            # Engagement data
            "likes": metadata.get("likes", 0),
            "retweets": metadata.get("retweets", 0),
            "replies": metadata.get("replies", 0),
            "engagement_rate": self.calculate_engagement_rate(metadata)
        }
```

**Step 3: Tone Classification**
```python
class ToneClassifier:
    TONE_CATEGORIES = [
        "reflective",      # Thoughtful, introspective
        "opinion",         # Strong viewpoint
        "informative",     # Educational, factual
        "humorous",        # Funny, lighthearted
        "contrarian",      # Against mainstream
        "inspirational",   # Motivational
        "analytical",      # Data-driven, logical
        "personal",        # Life updates, experiences
        "promotional",     # Product/service mentions
        "conversational"   # Casual, friendly
    ]
    
    def classify_tone(self, tweet: str) -> str:
        """Classify tweet tone using LLM"""
        prompt = f"""
        Classify the tone of this tweet into ONE category:
        {', '.join(self.TONE_CATEGORIES)}
        
        Tweet: "{tweet}"
        
        Output: Just the category name.
        """
        
        response = llm.generate(prompt, max_tokens=10)
        return response.strip().lower()
```

**Step 4: Topic Extraction**
```python
def extract_topics(tweet: str) -> List[str]:
    """Extract topics using NLP"""
    # Use zero-shot classification
    topics = classifier(
        tweet,
        candidate_labels=[
            "artificial intelligence",
            "technology",
            "startups",
            "productivity",
            "philosophy",
            "programming",
            "business",
            "science",
            "personal development",
            "current events"
        ],
        multi_label=True
    )
    
    # Return topics with confidence > 0.5
    return [
        topic for topic, score in zip(topics["labels"], topics["scores"])
        if score > 0.5
    ]
```

### Embedding Generation

**Vector Embeddings for Style Matching**:
```python
async def generate_embeddings(tweets: List[dict], user_id: str):
    """Generate embeddings for all tweets"""
    from openai import OpenAI
    client = OpenAI()
    
    embeddings = []
    
    for tweet in tweets:
        # Generate embedding
        response = client.embeddings.create(
            model="text-embedding-3-small",
            input=tweet["text"]
        )
        
        embedding = response.data[0].embedding
        
        # Store in database
        await db.execute("""
            INSERT INTO style_samples 
            (user_id, text, tone, topics, engagement_rate, embedding)
            VALUES ($1, $2, $3, $4, $5, $6)
        """, user_id, tweet["text"], tweet["tone"], 
            tweet["topics"], tweet["engagement_rate"], embedding)
    
    return len(embeddings)
```

### Style Profile Creation

**Aggregate User Patterns**:
```python
class StyleProfileBuilder:
    def build_profile(self, tweets: List[dict]) -> dict:
        """Build comprehensive style profile"""
        return {
            "user_id": tweets[0]["user_id"],
            
            # Length patterns
            "length_stats": {
                "mean": np.mean([t["length"] for t in tweets]),
                "median": np.median([t["length"] for t in tweets]),
                "std": np.std([t["length"] for t in tweets]),
                "distribution": self.length_distribution(tweets)
            },
            
            # Tone distribution
            "tone_distribution": self.calculate_distribution(
                [t["tone"] for t in tweets]
            ),
            
            # Topic preferences
            "topic_preferences": self.calculate_topic_preferences(tweets),
            
            # Linguistic patterns
            "linguistic_patterns": {
                "avg_words_per_sentence": self.avg_words_per_sentence(tweets),
                "punctuation_style": self.analyze_punctuation(tweets),
                "capitalization_style": self.analyze_capitalization(tweets),
                "common_phrases": self.extract_common_phrases(tweets),
                "sentence_starters": self.extract_sentence_starters(tweets),
                "sentence_enders": self.extract_sentence_enders(tweets)
            },
            
            # Emoji usage
            "emoji_patterns": {
                "frequency": self.emoji_frequency(tweets),
                "common_emojis": self.most_common_emojis(tweets),
                "emoji_positions": self.emoji_position_analysis(tweets)
            },
            
            # Hashtag usage
            "hashtag_patterns": {
                "frequency": self.hashtag_frequency(tweets),
                "common_hashtags": self.most_common_hashtags(tweets)
            },
            
            # Engagement patterns
            "engagement_patterns": {
                "high_performing_tones": self.top_tones_by_engagement(tweets),
                "high_performing_topics": self.top_topics_by_engagement(tweets),
                "optimal_length": self.optimal_length_by_engagement(tweets)
            },
            
            # Temporal patterns
            "posting_patterns": {
                "preferred_hours": self.preferred_posting_hours(tweets),
                "preferred_days": self.preferred_posting_days(tweets),
                "posting_frequency": self.calculate_posting_frequency(tweets)
            }
        }
```

## Content Generation System

### Retrieval-Augmented Generation (RAG)

**Similarity Search for Style Context**:
```python
async def retrieve_style_context(topic: str, user_id: str, limit: int = 5):
    """Retrieve similar tweets for style reference"""
    # Generate query embedding
    query_embedding = await generate_embedding(topic)
    
    # Search for similar tweets
    results = await db.fetch("""
        SELECT 
            text,
            tone,
            topics,
            engagement_rate,
            embedding <-> $1 as distance
        FROM style_samples
        WHERE user_id = $2
        ORDER BY embedding <-> $1
        LIMIT $3
    """, query_embedding, user_id, limit)
    
    return results
```

**Context-Aware Generation**:
```python
async def generate_tweet_with_context(
    topic: str,
    user_id: str,
    style_profile: dict
) -> List[str]:
    """Generate tweet using RAG"""
    
    # Retrieve similar tweets
    similar_tweets = await retrieve_style_context(topic, user_id)
    
    # Build style examples
    style_examples = "\n".join([
        f"- {tweet['text']} (tone: {tweet['tone']}, engagement: {tweet['engagement_rate']:.2%})"
        for tweet in similar_tweets
    ])
    
    # Build generation prompt
    prompt = f"""
You are writing a tweet for a user with this style:

STYLE CHARACTERISTICS:
- Average length: {style_profile['length_stats']['mean']:.0f} characters
- Primary tones: {', '.join(style_profile['tone_distribution'][:3])}
- Common phrases: {', '.join(style_profile['linguistic_patterns']['common_phrases'][:5])}
- Punctuation style: {style_profile['linguistic_patterns']['punctuation_style']}
- Emoji usage: {style_profile['emoji_patterns']['frequency']}

EXAMPLE TWEETS FROM THIS USER:
{style_examples}

TOPIC: {topic}

Generate 3 tweet variations that:
1. Match the exact tone and style shown in examples
2. Are authentic to this user's voice
3. Are engaging and relevant to the topic
4. Vary in approach but maintain consistency

Output as JSON array:
[
  {{"content": "tweet text", "tone": "tone_category", "reasoning": "why this works"}},
  ...
]
"""
    
    response = await llm.generate(prompt, temperature=0.8)
    variations = json.loads(response)
    
    return variations
```

### Tone Modeling

**Dynamic Tone Selection**:
```python
def select_tone_for_topic(topic: str, style_profile: dict) -> str:
    """Select appropriate tone based on topic and user patterns"""
    
    # Get topic category
    topic_category = classify_topic_category(topic)
    
    # Get user's typical tone for this category
    if topic_category in style_profile["topic_tone_mapping"]:
        tone_distribution = style_profile["topic_tone_mapping"][topic_category]
    else:
        tone_distribution = style_profile["tone_distribution"]
    
    # Sample from distribution
    tones = list(tone_distribution.keys())
    weights = list(tone_distribution.values())
    
    selected_tone = random.choices(tones, weights=weights)[0]
    
    return selected_tone
```

### Length Control

**Adaptive Length Generation**:
```python
def determine_target_length(topic: str, tone: str, style_profile: dict) -> int:
    """Determine optimal tweet length"""
    
    # Base length from user profile
    base_length = style_profile["length_stats"]["mean"]
    
    # Adjust for tone
    tone_adjustments = {
        "reflective": 1.1,      # Slightly longer
        "opinion": 0.9,         # Slightly shorter
        "informative": 1.2,     # Longer for detail
        "humorous": 0.8,        # Shorter for punch
        "contrarian": 0.9       # Punchy
    }
    
    length_multiplier = tone_adjustments.get(tone, 1.0)
    
    # Adjust for topic complexity
    if is_complex_topic(topic):
        length_multiplier *= 1.1
    
    target_length = int(base_length * length_multiplier)
    
    # Ensure within Twitter limits
    return min(max(target_length, 50), 280)
```

## Quality Assurance

### Content Validation

**Multi-Layer Validation**:
```python
class ContentValidator:
    def validate_tweet(self, tweet: str, user_profile: dict) -> dict:
        """Comprehensive tweet validation"""
        
        checks = {
            "length": self.check_length(tweet),
            "authenticity": self.check_authenticity(tweet, user_profile),
            "grammar": self.check_grammar(tweet),
            "clarity": self.check_clarity(tweet),
            "engagement_potential": self.predict_engagement(tweet, user_profile),
            "brand_safety": self.check_brand_safety(tweet),
            "originality": self.check_originality(tweet, user_profile),
            "ai_detection": self.check_ai_patterns(tweet)
        }
        
        # Calculate overall score
        overall_score = sum(checks.values()) / len(checks)
        
        # Determine if tweet passes
        passes = overall_score >= 0.75 and all(
            checks[critical] >= 0.7 
            for critical in ["authenticity", "brand_safety", "ai_detection"]
        )
        
        return {
            "passes": passes,
            "score": overall_score,
            "checks": checks,
            "feedback": self.generate_feedback(checks)
        }
    
    def check_ai_patterns(self, tweet: str) -> float:
        """Detect common AI writing patterns"""
        ai_indicators = [
            r"delve into",
            r"it's important to note",
            r"in conclusion",
            r"as an AI",
            r"I don't have personal",
            r"it's worth noting",
            r"dive deep",
            r"unpack",
            r"let's explore"
        ]
        
        # Check for AI patterns
        pattern_count = sum(
            1 for pattern in ai_indicators 
            if re.search(pattern, tweet, re.IGNORECASE)
        )
        
        # Score inversely proportional to pattern count
        score = max(0, 1.0 - (pattern_count * 0.3))
        
        return score
```

### Engagement Prediction

**ML-Based Engagement Scoring**:
```python
class EngagementPredictor:
    def __init__(self):
        self.model = self.load_model()
    
    def predict_engagement(self, tweet: str, user_profile: dict) -> float:
        """Predict engagement rate for tweet"""
        
        # Extract features
        features = self.extract_features(tweet, user_profile)
        
        # Predict using trained model
        predicted_rate = self.model.predict([features])[0]
        
        return predicted_rate
    
    def extract_features(self, tweet: str, user_profile: dict) -> List[float]:
        """Extract features for prediction"""
        return [
            len(tweet),
            len(tweet.split()),
            tweet.count("?"),
            tweet.count("!"),
            len(re.findall(r'#\w+', tweet)),
            self.sentiment_score(tweet),
            self.topic_relevance(tweet, user_profile),
            self.style_consistency(tweet, user_profile),
            self.time_of_day_factor(),
            self.day_of_week_factor()
        ]
```

## Content Variation

### Variation Strategies

**Multiple Generation Approaches**:
```python
async def generate_variations(topic: str, user_id: str, count: int = 3):
    """Generate multiple tweet variations"""
    
    variations = []
    
    # Strategy 1: Different tones
    for tone in ["reflective", "opinion", "informative"]:
        tweet = await generate_with_tone(topic, tone, user_id)
        variations.append(tweet)
    
    # Strategy 2: Different lengths
    for length_target in ["short", "medium", "long"]:
        tweet = await generate_with_length(topic, length_target, user_id)
        variations.append(tweet)
    
    # Strategy 3: Different angles
    angles = ["personal_experience", "industry_insight", "contrarian_view"]
    for angle in angles:
        tweet = await generate_with_angle(topic, angle, user_id)
        variations.append(tweet)
    
    # Deduplicate and rank
    unique_variations = deduplicate_similar(variations)
    ranked_variations = rank_by_quality(unique_variations)
    
    return ranked_variations[:count]
```

## Continuous Improvement

### Performance Tracking

**Track Tweet Performance**:
```python
async def track_tweet_performance(tweet_id: str, user_id: str):
    """Track engagement metrics over time"""
    
    # Wait for engagement to accumulate
    await asyncio.sleep(3600)  # 1 hour
    
    # Fetch engagement data
    tweet_data = await twitter_api.get_tweet(tweet_id)
    
    # Calculate engagement rate
    engagement_rate = (
        tweet_data.likes + 
        tweet_data.retweets * 2 + 
        tweet_data.replies * 3
    ) / max(tweet_data.impressions, 1)
    
    # Store performance data
    await db.execute("""
        UPDATE tweets
        SET 
            likes = $1,
            retweets = $2,
            replies = $3,
            impressions = $4,
            engagement_rate = $5,
            updated_at = NOW()
        WHERE id = $6
    """, tweet_data.likes, tweet_data.retweets, tweet_data.replies,
        tweet_data.impressions, engagement_rate, tweet_id)
    
    # Update style profile if high-performing
    if engagement_rate > 0.05:  # Top 20%
        await add_to_style_samples(tweet_id, user_id)
```

### Adaptive Learning

**Update Style Profile Based on Performance**:
```python
async def update_style_from_performance(user_id: str):
    """Adapt style based on what works"""
    
    # Get recent high-performing tweets
    high_performers = await db.fetch("""
        SELECT *
        FROM tweets
        WHERE user_id = $1
        AND posted_at > NOW() - INTERVAL '30 days'
        AND engagement_rate > (
            SELECT PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY engagement_rate)
            FROM tweets
            WHERE user_id = $1
        )
    """, user_id)
    
    # Analyze patterns
    patterns = analyze_patterns(high_performers)
    
    # Update style profile
    await db.execute("""
        UPDATE user_style_profiles
        SET 
            preferred_tones = $1,
            preferred_topics = $2,
            optimal_length = $3,
            updated_at = NOW()
        WHERE user_id = $4
    """, patterns["tones"], patterns["topics"], 
        patterns["length"], user_id)
```

## Anti-Detection Measures

### Human-Like Patterns

**Avoid Bot Detection**:
```python
class HumanLikeGenerator:
    def add_human_touches(self, tweet: str) -> str:
        """Add subtle human imperfections"""
        
        # Occasionally use lowercase (5% chance)
        if random.random() < 0.05:
            tweet = tweet.lower()
        
        # Occasionally add typo and correction (2% chance)
        if random.random() < 0.02:
            tweet = self.add_typo_correction(tweet)
        
        # Vary punctuation slightly
        tweet = self.vary_punctuation(tweet)
        
        return tweet
    
    def vary_punctuation(self, tweet: str) -> str:
        """Add natural punctuation variation"""
        
        # Sometimes skip period at end (10% chance)
        if tweet.endswith(".") and random.random() < 0.1:
            tweet = tweet[:-1]
        
        # Sometimes use ellipsis instead of period (5% chance)
        if tweet.endswith(".") and random.random() < 0.05:
            tweet = tweet[:-1] + "..."
        
        return tweet
```

---

This content engine creates authentic, engaging tweets that maintain the user's unique voice while continuously learning and improving from performance data.
