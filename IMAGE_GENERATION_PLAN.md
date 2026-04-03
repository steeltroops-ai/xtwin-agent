# Image Generation & Sourcing Strategy

## Executive Summary

This document outlines a comprehensive, cost-effective strategy for image generation and sourcing for the XTwin Agent. The approach combines multiple free and low-cost services to provide maximum flexibility while minimizing costs.

## Research Findings (2026)

### Free Stock Photo APIs

1. **Pexels API** [RECOMMENDED]
   - **Cost**: 100% FREE
   - **Rate Limit**: 200 requests/hour
   - **Content**: 4.5M+ high-quality photos and videos
   - **License**: Free for commercial use, no attribution required
   - **API Quality**: Excellent documentation, easy integration
   - **Use Case**: Primary source for stock photos

2. **Unsplash API**
   - **Cost**: FREE (Demo: 50 requests/hour)
   - **Rate Limit**: 50 requests/hour (demo), higher with approval
   - **Content**: 3M+ high-resolution photos
   - **License**: Free for commercial use
   - **API Quality**: Excellent, well-documented
   - **Use Case**: Secondary source for stock photos

3. **Pixabay API**
   - **Cost**: 100% FREE
   - **Rate Limit**: Generous (not publicly specified)
   - **Content**: 4.5M+ images, illustrations, vectors, videos
   - **License**: Creative Commons CC0 (public domain)
   - **API Quality**: Good documentation
   - **Use Case**: Tertiary source, good for illustrations

### AI Image Generation Options

#### Free/Low-Cost Options

1. **Hugging Face Inference API** [RECOMMENDED FOR FREE]
   - **Cost**: FREE tier with rate limits
   - **Models**: Stable Diffusion, FLUX, SDXL-Lightning
   - **Rate Limit**: Few hundred requests/hour (free), $9/mo PRO for higher limits
   - **Quality**: High quality, multiple model options
   - **Use Case**: Primary AI generation for free tier

2. **Replicate** [RECOMMENDED FOR PAID]
   - **Cost**: Pay-as-you-go, ~$0.003-0.01 per image
   - **Models**: Stable Diffusion ($0.0033/image), FLUX ($0.086/image)
   - **Quality**: Excellent, production-ready
   - **Use Case**: When budget allows, best quality/price ratio

3. **Stability AI (Stable Diffusion)**
   - **Cost**: FREE for <$1M revenue (self-hosted), API $10/mo (6,500 credits)
   - **Models**: SD 3.5, SD 3 2B (free core models)
   - **Quality**: Industry-leading
   - **Use Case**: Self-hosted option or paid API

4. **Microsoft Bing Image Creator**
   - **Cost**: 100% FREE
   - **Model**: DALL-E 3 powered
   - **Quality**: Excellent
   - **Limitation**: No official API, web-based
   - **Use Case**: Manual generation fallback

### Trending Image Detection

1. **Google Images Search** (via SerpAPI or similar)
   - Detect trending visual styles
   - Find popular memes and formats
   - Identify viral image patterns

2. **Twitter/X Image Analysis**
   - Analyze high-engagement tweets with images
   - Detect trending visual themes
   - Identify popular image formats

## Recommended Architecture

### Multi-Tier Image Strategy

```
┌─────────────────────────────────────────────────────┐
│           Image Request from Content Engine         │
└─────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────┐
│              Image Strategy Selector                │
│  (Determines best source based on requirements)     │
└─────────────────────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         ▼               ▼               ▼
┌────────────────┐ ┌──────────────┐ ┌──────────────┐
│  Stock Photos  │ │ AI Generated │ │   Trending   │
│   (Pexels)     │ │  (HF/Replic) │ │   (Search)   │
└────────────────┘ └──────────────┘ └──────────────┘
         │               │               │
         └───────────────┼───────────────┘
                         ▼
┌─────────────────────────────────────────────────────┐
│            Image Processing & Storage               │
│  (Resize, optimize, cache, store in database)      │
└─────────────────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────┐
│              Attach to Tweet & Post                 │
└─────────────────────────────────────────────────────┘
```

### Decision Tree

```
Is specific style/character needed?
├─ YES → AI Generation (Hugging Face/Replicate)
│   ├─ Anime/Character → Use FLUX or SD with style prompts
│   ├─ Custom concept → Use Stable Diffusion
│   └─ High quality needed → Use Replicate (paid)
│
└─ NO → Stock Photos (Pexels/Unsplash)
    ├─ Generic topic → Search Pexels
    ├─ Professional → Search Unsplash
    └─ Illustrations → Search Pixabay

Is trending topic?
└─ YES → Search for trending images + Generate similar
```

## Implementation Plan

### Phase 1: Stock Photo Integration (Week 9 - Day 1-2)

**Priority**: HIGH (Free, immediate value)

**Tasks**:
1. Create image sourcing service
2. Integrate Pexels API (primary)
3. Integrate Unsplash API (secondary)
4. Integrate Pixabay API (tertiary)
5. Implement search and caching
6. Create image storage system

**Files to Create**:
```
backend/app/features/images/
├── __init__.py
├── schemas.py
├── service.py
├── router.py
├── sources/
│   ├── __init__.py
│   ├── base.py
│   ├── pexels.py
│   ├── unsplash.py
│   └── pixabay.py
└── storage.py
```

**API Endpoints**:
- `POST /images/search` - Search stock photos
- `GET /images/{id}` - Get image details
- `POST /images/download` - Download and store image
- `GET /images/library` - List user's image library

### Phase 2: AI Image Generation (Week 9 - Day 3-4)

**Priority**: MEDIUM (Adds unique value)

**Tasks**:
1. Integrate Hugging Face Inference API (free tier)
2. Add Replicate integration (optional paid)
3. Create prompt engineering system
4. Implement style consistency
5. Add generation queue
6. Create image quality validation

**Files to Create**:
```
backend/app/features/images/
├── generators/
│   ├── __init__.py
│   ├── base.py
│   ├── huggingface.py
│   ├── replicate.py
│   └── prompts.py
└── quality.py
```

**API Endpoints**:
- `POST /images/generate` - Generate AI image
- `POST /images/generate/batch` - Generate multiple images
- `POST /images/generate/style` - Generate with specific style
- `GET /images/generate/status/{job_id}` - Check generation status

### Phase 3: Trending Image Detection (Week 9 - Day 5)

**Priority**: LOW (Nice to have)

**Tasks**:
1. Implement image trend detection
2. Create visual style analyzer
3. Add meme/format detection
4. Integrate with trend monitoring

**Files to Create**:
```
backend/app/features/images/
├── trends/
│   ├── __init__.py
│   ├── detector.py
│   └── analyzer.py
```

**API Endpoints**:
- `GET /images/trending` - Get trending image styles
- `POST /images/analyze-trend` - Analyze image trend

### Phase 4: Image Processing & Storage (Week 10 - Day 1-2)

**Priority**: HIGH (Required for all sources)

**Tasks**:
1. Create image processing pipeline
2. Implement resizing and optimization
3. Add format conversion
4. Create storage system (local/S3)
5. Implement caching layer
6. Add CDN integration (optional)

**Database Schema**:
```sql
CREATE TABLE images (
    id UUID PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    source VARCHAR(50), -- 'pexels', 'unsplash', 'ai_generated'
    source_id VARCHAR(255),
    url TEXT,
    local_path TEXT,
    width INTEGER,
    height INTEGER,
    format VARCHAR(10),
    size_bytes INTEGER,
    prompt TEXT, -- For AI generated
    style VARCHAR(100),
    tags TEXT[],
    is_trending BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE tweet_images (
    id UUID PRIMARY KEY,
    tweet_id INTEGER REFERENCES tweets(id),
    image_id UUID REFERENCES images(id),
    position INTEGER,
    created_at TIMESTAMP DEFAULT NOW()
);
```

### Phase 5: Integration with Content Engine (Week 10 - Day 3-4)

**Priority**: HIGH (Connects everything)

**Tasks**:
1. Update content generation to suggest images
2. Add image selection to tweet creation
3. Implement automatic image attachment
4. Create image-text coherence checker
5. Add A/B testing for images

**Updates to Existing Files**:
- `backend/app/features/content_generation/service.py`
- `backend/app/features/tweets/service.py`
- `backend/app/features/posting/twitter_client.py`

## Cost Analysis

### Free Tier Usage (Recommended Start)

**Monthly Costs**: $0

**Capabilities**:
- Unlimited stock photos (Pexels: 200/hour = 144,000/month)
- Limited AI generation (Hugging Face: ~few hundred/hour)
- No storage costs (local storage)

**Limitations**:
- Rate limits on AI generation
- No premium AI models
- Local storage only

### Low-Cost Tier ($10-20/month)

**Monthly Costs**: $10-20

**Includes**:
- Hugging Face PRO: $9/mo (higher rate limits + $2 credits)
- Replicate: ~$10/mo (3,000 images at $0.0033 each)
- Optional: Cloudflare R2 storage ($0.015/GB)

**Capabilities**:
- Higher AI generation limits
- Better quality AI models
- Cloud storage with CDN

### Production Tier ($50-100/month)

**Monthly Costs**: $50-100

**Includes**:
- Replicate: $50/mo (~5,000-15,000 images)
- Stability AI API: $30/mo (22,500 credits)
- Cloud storage: $10/mo
- CDN: $10/mo

**Capabilities**:
- High-volume AI generation
- Premium models (FLUX, SD 3.5)
- Global CDN delivery
- Advanced features

## Technical Specifications

### Image Requirements for Twitter

- **Formats**: JPG, PNG, GIF, WEBP
- **Max Size**: 5MB (photos), 15MB (GIFs)
- **Dimensions**: 
  - Minimum: 600x335px
  - Recommended: 1200x675px (16:9)
  - Maximum: 4096x4096px
- **Aspect Ratios**: 
  - Single image: 16:9 or 1:1
  - Multiple images: 2:1 or 1:1

### API Rate Limits

| Service | Free Tier | Paid Tier |
|---------|-----------|-----------|
| Pexels | 200/hour | Same |
| Unsplash | 50/hour | Higher with approval |
| Pixabay | Generous | Same |
| Hugging Face | Few hundred/hour | Unlimited (pay-as-you-go) |
| Replicate | N/A | Pay-per-use |

### Storage Strategy

**Development**:
- Local filesystem storage
- SQLite for metadata

**Production**:
- Cloudflare R2 (S3-compatible, cheaper)
- PostgreSQL for metadata
- Redis for caching
- Optional: CDN for delivery

## Prompt Engineering for AI Generation

### Style Templates

```python
STYLE_PROMPTS = {
    "professional": "professional, clean, modern, high quality, detailed",
    "anime": "anime style, vibrant colors, detailed, high quality, studio ghibli inspired",
    "minimalist": "minimalist, simple, clean lines, modern, elegant",
    "cyberpunk": "cyberpunk, neon lights, futuristic, detailed, high tech",
    "watercolor": "watercolor painting, soft colors, artistic, detailed",
    "3d_render": "3d render, octane render, highly detailed, photorealistic",
}

NEGATIVE_PROMPTS = {
    "default": "blurry, low quality, distorted, ugly, bad anatomy, watermark, text",
    "anime": "realistic, photograph, 3d, low quality, blurry",
    "professional": "cartoon, anime, sketch, low quality, amateur",
}
```

### Character Consistency

For consistent character generation:
1. Store character descriptions in user profile
2. Use same seed for similar generations
3. Implement LoRA fine-tuning (advanced)
4. Use reference images with img2img

## Security & Compliance

### Content Moderation

1. **Pre-generation filtering**:
   - Block NSFW prompts
   - Filter inappropriate keywords
   - Validate against content policy

2. **Post-generation validation**:
   - Use NSFW detection API
   - Check for copyrighted content
   - Validate image quality

3. **User controls**:
   - Content filtering preferences
   - Safe mode toggle
   - Report inappropriate content

### Licensing

- **Stock Photos**: All sources provide commercial-use licenses
- **AI Generated**: User owns generated images
- **Attribution**: Required for Unsplash (optional for others)

## Success Metrics

### Phase 1 (Stock Photos)
- [ ] 3 stock photo APIs integrated
- [ ] Image search working
- [ ] Caching implemented
- [ ] 200+ images/hour capacity

### Phase 2 (AI Generation)
- [ ] Hugging Face integration working
- [ ] Prompt engineering system complete
- [ ] Quality validation implemented
- [ ] 50+ AI images/hour capacity

### Phase 3 (Trending)
- [ ] Trend detection working
- [ ] Style analysis functional
- [ ] Integration with trend monitoring

### Phase 4 (Processing)
- [ ] Image optimization working
- [ ] Storage system complete
- [ ] Caching layer functional
- [ ] Twitter format compliance

### Phase 5 (Integration)
- [ ] Content engine suggests images
- [ ] Automatic image attachment
- [ ] Tweet-image coherence checking
- [ ] End-to-end workflow complete

## Risk Mitigation

### Rate Limiting
- Implement request queuing
- Cache aggressively
- Fallback between services
- User quotas

### Quality Control
- Automated quality checks
- User approval workflow
- A/B testing
- Feedback loop

### Cost Control
- Start with free tier
- Monitor usage closely
- Set spending limits
- Optimize prompts for efficiency

## Next Steps

1. **Immediate**: Implement Phase 1 (Stock Photos) - 100% free
2. **Week 9**: Add Phase 2 (AI Generation) with Hugging Face free tier
3. **Week 10**: Complete Phase 4 (Processing) and Phase 5 (Integration)
4. **Future**: Evaluate paid tiers based on usage and user feedback

## Conclusion

This strategy provides:
- **Zero-cost start** with stock photos
- **Scalable AI generation** from free to paid
- **Multiple fallback options** for reliability
- **Production-ready architecture** for growth

The free tier alone provides substantial value, with the option to scale to paid services as needed.

---

**Created**: 2026-03-10
**Status**: Ready for Implementation
**Estimated Cost**: $0-20/month (start), $50-100/month (production)
