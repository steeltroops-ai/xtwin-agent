# AI Agent Design

## Multi-Agent Architecture

XTwin Agent employs a multi-agent system where specialized AI agents collaborate to produce authentic, engaging content. This approach mirrors how a human content team operates, with each agent having a specific role and expertise.

## Agent Orchestration Framework

### LangGraph Implementation

The system uses LangGraph to coordinate agent workflows as directed graphs:

```python
from langgraph.graph import StateGraph, END
from typing import TypedDict, List

class AgentState(TypedDict):
    topic: str
    trends: List[dict]
    draft_tweets: List[str]
    selected_tweet: str
    image_url: str
    decision: str
    user_id: str
```

**Benefits of LangGraph**:
- Explicit state management across agents
- Conditional routing based on agent outputs
- Built-in error handling and retries
- Persistence for long-running workflows
- Observability and debugging tools

## Core Agents

### 1. Research Agent

**Role**: Discover relevant topics and content opportunities

**Responsibilities**:
- Monitor trending topics across platforms
- Analyze user's historical interests
- Identify timely content opportunities
- Score topics by relevance and engagement potential
- Filter out inappropriate or off-brand topics

**Tools**:
- Twitter Trends API
- Reddit API (hot posts)
- Hacker News API
- News API
- Google Trends
- User preference database

**Decision Logic**:
```python
def score_topic(topic, user_profile):
    relevance_score = calculate_relevance(topic, user_profile.interests)
    timeliness_score = calculate_timeliness(topic)
    engagement_potential = predict_engagement(topic, user_profile.history)
    
    final_score = (
        relevance_score * 0.4 +
        timeliness_score * 0.3 +
        engagement_potential * 0.3
    )
    
    return final_score
```

**Output**:
```json
{
  "recommended_topics": [
    {
      "topic": "GPT-4 Vision API release",
      "relevance": 0.92,
      "timeliness": 0.88,
      "engagement_potential": 0.85,
      "source": "twitter_trends",
      "context": "New multimodal AI capabilities announced"
    }
  ]
}
```

**Prompt Template**:
```
You are a research agent for a Twitter account focused on {user_interests}.

Current trending topics:
{trending_topics}

User's recent tweets:
{recent_tweets}

User's engagement patterns:
{engagement_data}

Task: Identify 3-5 topics that would be relevant and engaging for this user to tweet about.

Consider:
1. Alignment with user's expertise and interests
2. Timeliness and relevance
3. Potential for meaningful engagement
4. Authenticity to user's voice

Output format: JSON list of topics with scores and reasoning.
```

### 2. Writing Agent

**Role**: Generate tweet drafts in the user's authentic voice

**Responsibilities**:
- Retrieve similar historical tweets for style reference
- Generate multiple tweet variations
- Maintain consistent tone and personality
- Adapt length and format to topic
- Incorporate user's linguistic patterns

**Tools**:
- LLM (GPT-4 or Claude)
- pgvector for style retrieval
- User's tweet history
- Style profile database

**RAG Implementation**:
```python
async def generate_tweet(topic: str, user_id: str):
    # Retrieve similar tweets for style reference
    similar_tweets = await vector_db.similarity_search(
        query=topic,
        user_id=user_id,
        limit=5
    )
    
    # Build context from similar tweets
    style_examples = "\n".join([
        f"- {tweet.content} (tone: {tweet.tone})"
        for tweet in similar_tweets
    ])
    
    # Generate tweet with style context
    prompt = f"""
    Write a tweet about: {topic}
    
    Style examples from this user:
    {style_examples}
    
    Match the tone, structure, and personality shown in the examples.
    """
    
    response = await llm.generate(prompt)
    return response
```

**Style Profile Structure**:
```python
{
    "user_id": "user_123",
    "writing_patterns": {
        "avg_length": 180,
        "sentence_structure": "short, punchy",
        "common_phrases": ["honestly", "the thing is", "hot take"],
        "punctuation_style": "minimal, occasional em-dash",
        "emoji_usage": "rare, only 🔥 and 💡",
        "hashtag_frequency": 0.1
    },
    "tone_distribution": {
        "reflective": 0.35,
        "opinion": 0.30,
        "informative": 0.20,
        "humorous": 0.10,
        "contrarian": 0.05
    },
    "topic_preferences": {
        "ai_ml": 0.40,
        "startups": 0.25,
        "productivity": 0.20,
        "philosophy": 0.15
    }
}
```

**Prompt Template**:
```
You are writing a tweet for {username}, a {user_description}.

Topic: {topic}

Writing style guidelines:
- Tone: {primary_tone}
- Length: {target_length} characters
- Structure: {sentence_structure}
- Voice: {voice_characteristics}

Example tweets from this user:
{style_examples}

Generate 3 variations of a tweet about the topic that matches this exact style.
Avoid:
- Corporate language
- Obvious AI patterns
- Hashtag spam
- Overly promotional tone

Output: JSON array of 3 tweet variations.
```

**Output**:
```json
{
  "variations": [
    {
      "content": "GPT-4 Vision just dropped. We're not ready for what comes next.",
      "tone": "reflective",
      "length": 68,
      "confidence": 0.89
    },
    {
      "content": "multimodal AI is here and it's going to change everything about how we build products. the question isn't if, it's how fast.",
      "tone": "opinion",
      "length": 134,
      "confidence": 0.92
    },
    {
      "content": "spent the morning testing GPT-4 Vision. this is the inflection point everyone's been talking about.",
      "tone": "informative",
      "length": 112,
      "confidence": 0.87
    }
  ]
}
```

### 3. Editor Agent

**Role**: Review, refine, and select the best content

**Responsibilities**:
- Evaluate tweet quality and authenticity
- Check for grammar and clarity
- Ensure brand consistency
- Predict engagement potential
- Select best variation or request revision

**Evaluation Criteria**:
```python
class TweetEvaluator:
    def evaluate(self, tweet: str, user_profile: dict) -> dict:
        scores = {
            "authenticity": self.check_authenticity(tweet, user_profile),
            "clarity": self.check_clarity(tweet),
            "engagement_potential": self.predict_engagement(tweet),
            "brand_safety": self.check_brand_safety(tweet),
            "grammar": self.check_grammar(tweet),
            "originality": self.check_originality(tweet)
        }
        
        overall_score = sum(scores.values()) / len(scores)
        
        return {
            "scores": scores,
            "overall": overall_score,
            "recommendation": "approve" if overall_score > 0.75 else "revise"
        }
```

**Quality Checks**:
1. **Authenticity Check**: Does it sound like the user?
2. **Clarity Check**: Is the message clear and concise?
3. **Engagement Check**: Will it resonate with the audience?
4. **Safety Check**: No controversial or risky content
5. **Grammar Check**: Proper spelling and punctuation
6. **Originality Check**: Not too similar to recent tweets

**Prompt Template**:
```
You are an editor reviewing tweets for {username}.

Tweet variations to evaluate:
{tweet_variations}

User's style profile:
{style_profile}

Recent tweets (avoid repetition):
{recent_tweets}

Evaluate each variation on:
1. Authenticity (sounds like the user)
2. Clarity (message is clear)
3. Engagement potential (will resonate)
4. Safety (no controversial content)
5. Grammar (correct spelling/punctuation)

Select the best variation or suggest improvements.

Output: JSON with selected tweet and reasoning.
```

### 4. Reply Agent

**Role**: Generate contextual responses to interactions

**Responsibilities**:
- Monitor mentions and replies
- Analyze conversation context
- Generate appropriate responses
- Maintain conversation coherence
- Respect mutual-only policy

**Context Analysis**:
```python
async def analyze_reply_context(tweet_id: str, user_id: str):
    # Get original tweet
    original = await twitter_api.get_tweet(tweet_id)
    
    # Get conversation thread
    thread = await twitter_api.get_conversation(tweet_id)
    
    # Check if author is mutual
    is_mutual = await check_mutual_status(original.author_id, user_id)
    
    # Analyze sentiment
    sentiment = analyze_sentiment(original.text)
    
    # Determine reply strategy
    strategy = determine_reply_strategy(
        is_mutual=is_mutual,
        sentiment=sentiment,
        thread_length=len(thread),
        user_history=await get_interaction_history(original.author_id)
    )
    
    return {
        "should_reply": strategy.should_reply,
        "tone": strategy.tone,
        "context": strategy.context
    }
```

**Reply Decision Logic**:
```python
def should_reply(interaction: dict, user_config: dict) -> bool:
    # Check if author is mutual
    if not interaction["is_mutual"]:
        return False
    
    # Check daily reply limit
    if daily_reply_count >= user_config["max_replies_per_day"]:
        return False
    
    # Check if already replied to this user today
    if interaction["author_id"] in today_replied_users:
        return False
    
    # Check sentiment (avoid negative interactions)
    if interaction["sentiment"] < -0.5:
        return False
    
    # Check relevance
    if interaction["relevance_score"] < 0.6:
        return False
    
    return True
```

**Prompt Template**:
```
You are replying to a tweet as {username}.

Original tweet:
"{original_tweet}"
Author: @{author_username}

Conversation context:
{thread_context}

Your relationship: {relationship_type}

Generate a thoughtful, authentic reply that:
- Adds value to the conversation
- Matches your typical tone: {user_tone}
- Is concise (max 1-2 sentences)
- Sounds natural, not robotic
- Avoids being promotional

Output: Single reply text (no JSON).
```

### 5. Decision Agent

**Role**: Determine when and what to post

**Responsibilities**:
- Evaluate posting timing
- Manage content queue
- Enforce rate limits
- Optimize for engagement
- Maintain natural posting patterns

**Decision Algorithm**:
```python
class PostingDecisionEngine:
    def should_post_now(self, user_id: str) -> dict:
        # Get current state
        last_post_time = get_last_post_time(user_id)
        time_since_last = now() - last_post_time
        daily_post_count = get_daily_post_count(user_id)
        current_hour = now().hour
        
        # Check constraints
        if time_since_last < timedelta(hours=2):
            return {"should_post": False, "reason": "too_soon"}
        
        if daily_post_count >= 8:
            return {"should_post": False, "reason": "daily_limit"}
        
        # Check optimal timing
        engagement_score = self.predict_engagement_by_time(current_hour)
        
        if engagement_score < 0.5:
            return {
                "should_post": False,
                "reason": "low_engagement_window",
                "suggested_time": self.next_optimal_time()
            }
        
        # Check content quality
        queued_content = get_queued_content(user_id)
        if not queued_content or queued_content[0].quality_score < 0.75:
            return {"should_post": False, "reason": "no_quality_content"}
        
        return {
            "should_post": True,
            "content_id": queued_content[0].id,
            "confidence": 0.85
        }
```

**Posting Schedule Optimization**:
```python
# Learn optimal posting times from historical data
def analyze_optimal_times(user_id: str):
    tweets = get_user_tweets_with_engagement(user_id)
    
    hourly_performance = {}
    for hour in range(24):
        hour_tweets = [t for t in tweets if t.posted_at.hour == hour]
        avg_engagement = mean([t.engagement_rate for t in hour_tweets])
        hourly_performance[hour] = avg_engagement
    
    # Find top 3 hours
    optimal_hours = sorted(
        hourly_performance.items(),
        key=lambda x: x[1],
        reverse=True
    )[:3]
    
    return optimal_hours
```

**Natural Randomness**:
```python
def add_human_randomness():
    # Random delay between 3-40 minutes
    delay = random.randint(180, 2400)
    
    # Occasionally skip a scheduled post (10% chance)
    if random.random() < 0.1:
        return None
    
    # Vary posting time slightly
    jitter = random.randint(-300, 300)  # ±5 minutes
    
    return delay + jitter
```

### 6. Image Generator Agent

**Role**: Create or source visual content

**Responsibilities**:
- Determine if tweet needs visual
- Generate AI images when appropriate
- Search for relevant stock photos
- Select from curated asset library
- Ensure visual consistency

**Visual Decision Logic**:
```python
def needs_visual(tweet: str, topic: str) -> bool:
    # Concepts and ideas benefit from visuals
    if topic in ["ai", "technology", "future", "design"]:
        return random.random() < 0.6  # 60% chance
    
    # News and opinions less likely
    if topic in ["news", "opinion", "personal"]:
        return random.random() < 0.2  # 20% chance
    
    # Check tweet length (longer tweets less likely)
    if len(tweet) > 200:
        return random.random() < 0.3
    
    return random.random() < 0.4  # Default 40%
```

**Image Generation Pipeline**:
```python
async def generate_image(tweet: str, style_profile: dict):
    # Generate image prompt from tweet
    prompt = await create_image_prompt(tweet, style_profile)
    
    # Add style modifiers
    full_prompt = f"{prompt}, {style_profile['visual_style']}"
    
    # Generate image
    if style_profile["image_provider"] == "dalle":
        image_url = await dalle_generate(full_prompt)
    elif style_profile["image_provider"] == "stable_diffusion":
        image_url = await sd_generate(full_prompt)
    
    # Store image
    stored_url = await upload_to_storage(image_url)
    
    return stored_url
```

**Prompt Generation**:
```python
async def create_image_prompt(tweet: str, style: dict):
    prompt_template = """
    Convert this tweet into a visual image prompt:
    "{tweet}"
    
    Visual style: {visual_style}
    
    Generate a concise image prompt (max 50 words) that:
    - Captures the essence of the tweet
    - Matches the visual style
    - Is suitable for {image_provider}
    
    Output: Just the prompt, no explanation.
    """
    
    response = await llm.generate(prompt_template.format(
        tweet=tweet,
        visual_style=style["visual_style"],
        image_provider=style["image_provider"]
    ))
    
    return response.strip()
```

## Agent Workflow

### Complete Content Generation Flow

```python
from langgraph.graph import StateGraph

# Define workflow
workflow = StateGraph(AgentState)

# Add nodes (agents)
workflow.add_node("research", research_agent)
workflow.add_node("write", writing_agent)
workflow.add_node("edit", editor_agent)
workflow.add_node("image", image_generator_agent)
workflow.add_node("decide", decision_agent)

# Define edges (flow)
workflow.set_entry_point("research")
workflow.add_edge("research", "write")
workflow.add_edge("write", "edit")

# Conditional routing from editor
workflow.add_conditional_edges(
    "edit",
    lambda state: "approve" if state["quality_score"] > 0.75 else "revise",
    {
        "approve": "image",
        "revise": "write"
    }
)

workflow.add_edge("image", "decide")
workflow.add_edge("decide", END)

# Compile workflow
app = workflow.compile()

# Execute
result = await app.ainvoke({
    "user_id": "user_123",
    "trends": current_trends
})
```

## Agent Communication

### State Sharing

Agents communicate through shared state:

```python
class AgentState(TypedDict):
    # Input
    user_id: str
    trigger: str  # "scheduled", "trend", "reply"
    
    # Research phase
    trends: List[dict]
    selected_topic: dict
    
    # Writing phase
    draft_tweets: List[dict]
    style_context: dict
    
    # Editing phase
    selected_tweet: str
    quality_scores: dict
    revision_count: int
    
    # Image phase
    needs_image: bool
    image_url: Optional[str]
    
    # Decision phase
    should_post: bool
    scheduled_time: Optional[datetime]
    
    # Metadata
    workflow_id: str
    created_at: datetime
    errors: List[str]
```

### Error Handling

```python
def handle_agent_error(agent_name: str, error: Exception, state: AgentState):
    logger.error(f"Agent {agent_name} failed: {error}")
    
    # Add to error log
    state["errors"].append({
        "agent": agent_name,
        "error": str(error),
        "timestamp": now()
    })
    
    # Retry logic
    if state.get("retry_count", 0) < 3:
        state["retry_count"] = state.get("retry_count", 0) + 1
        return "retry"
    
    # Fallback
    if agent_name == "image":
        # Continue without image
        state["needs_image"] = False
        return "continue"
    
    # Abort workflow
    return "abort"
```

## Agent Optimization

### Performance Monitoring

```python
class AgentMetrics:
    def track_agent_performance(self, agent_name: str, execution_time: float, success: bool):
        metrics.record({
            "agent": agent_name,
            "execution_time": execution_time,
            "success": success,
            "timestamp": now()
        })
    
    def get_agent_stats(self, agent_name: str, days: int = 7):
        data = metrics.query(agent_name, days)
        return {
            "avg_execution_time": mean(data["execution_time"]),
            "success_rate": sum(data["success"]) / len(data),
            "total_executions": len(data)
        }
```

### Continuous Learning

```python
async def update_style_profile(user_id: str):
    # Get recent tweets with engagement data
    recent_tweets = await get_recent_tweets(user_id, days=30)
    
    # Analyze high-performing tweets
    top_tweets = sorted(recent_tweets, key=lambda t: t.engagement_rate)[-10:]
    
    # Extract patterns
    patterns = extract_patterns(top_tweets)
    
    # Update style profile
    await update_user_style_profile(user_id, patterns)
    
    # Retrain embeddings
    await regenerate_embeddings(user_id)
```

---

This multi-agent design creates a robust, intelligent system capable of producing authentic content while maintaining the user's unique voice and personality.
