# Image Engine

## Overview

The Image Engine handles all visual content for tweets, including AI-generated images, sourced photos from the internet, and curated asset libraries. It determines when visuals are needed and selects the most appropriate type and style for each tweet.

## Visual Content Strategy

### When to Add Images

Images increase engagement by 35-150% on Twitter. The system intelligently decides when to include visuals based on topic, tweet length, and user preferences.

**Decision Factors**:
- Topic type (conceptual vs factual)
- Tweet length (shorter tweets benefit more)
- User configuration
- Engagement optimization goals
- Budget constraints

### Image Type Selection

Three primary sources:
1. **AI Generation**: Custom images for concepts and ideas
2. **Stock Photos**: Real-world imagery from APIs
3. **Curated Library**: Pre-selected brand assets

## AI Image Generation

### DALL-E 3 Integration

**Note**: DALL-E 3 API will be deprecated May 12, 2026. Migration plan required.

**Implementation**:
```python
from openai import OpenAI

class DALLEGenerator:
    def __init__(self):
        self.client = OpenAI()
    
    async def generate_image(self, prompt: str) -> str:
        response = self.client.images.generate(
            model="dall-e-3",
            prompt=prompt,
            size="1024x1024",
            quality="standard",
            n=1
        )
        return response.data[0].url
```

**Pricing**: $0.040 per standard image, $0.080 per HD image

### Stable Diffusion Alternative

Self-hosted or API-based option for cost savings and customization.

**Replicate API**:
```python
import replicate

output = replicate.run(
    "stability-ai/sdxl",
    input={"prompt": prompt}
)
```

**Cost**: ~$0.0055 per image (vs $0.040 for DALL-E)

## Stock Photo Integration

### Unsplash API
- Free tier: 50 requests/hour
- High-quality photography
- Attribution required

### Pexels API
- Free tier: 200 requests/hour
- Commercial use allowed
- No attribution required

## Prompt Engineering

Convert tweet content into effective image prompts:

```python
async def create_image_prompt(tweet: str, style: dict) -> str:
    system_prompt = """
    Convert this tweet into a visual image prompt.
    Focus on visual elements, be specific about style.
    Keep under 50 words. Avoid text in images.
    """
    
    response = await llm.generate(
        f"Tweet: {tweet}\nStyle: {style['description']}"
    )
    
    return f"{response}, {style['modifiers']}"
```

**Visual Style Templates**:
- tech_minimal: Clean, white background, modern
- futuristic: Neon, cyberpunk, high-tech
- hand_drawn: Sketch style, artistic
- data_viz: Charts, infographics
- photorealistic: Natural lighting, realistic

## Animated Content

### GIF Generation
Create simple animations from static images:
- Zoom effects
- Pan movements
- Fade transitions

### Video Clips
Short 3-5 second videos using:
- Runway Gen-2
- Pika Labs
- Stable Video Diffusion

## Image Processing

### Optimization
- Resize to Twitter optimal dimensions
- Compress for faster loading
- Convert formats as needed
- Maximum 5MB file size

### Quality Control
- Perceptual hash for deduplication
- Content safety checks
- Brand consistency validation
- Engagement prediction

## Cost Management

**Monthly Budget Allocation**:
- AI generation: 5 images/day × 30 days × $0.04 = $6
- Stock photos: Free tier sufficient
- Storage: ~$1/month

**Cost Optimization**:
- Cache generated images
- Reuse high-performing visuals
- Mix free and paid sources
- Batch generation when possible

## Brand Consistency

Maintain visual identity across all images:
- Consistent color palette
- Recurring visual themes
- Optional logo overlay
- Style guidelines enforcement

---

The Image Engine balances quality, cost, and engagement to enhance tweet performance with appropriate visual content.
