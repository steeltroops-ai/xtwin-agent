# LLM Integration Guide

## Overview

XTwin Agent uses Cerebras Cloud API as the primary LLM provider for text generation and OpenAI for embeddings only.

## Architecture

### Cerebras Cloud API (Primary LLM)
- **Purpose**: Text generation, content creation, tweet writing
- **Model**: llama3.1-8b (configurable)
- **API**: OpenAI-compatible REST API
- **Endpoint**: https://api.cerebras.ai/v1

### OpenAI (Embeddings Only)
- **Purpose**: Text embeddings for style learning and similarity search
- **Model**: text-embedding-3-small
- **Dimension**: 1536

## Configuration

### Environment Variables

```env
# Cerebras Cloud API (Primary LLM)
CEREBRAS_API_KEY=your-cerebras-api-key-here
CEREBRAS_MODEL=llama3.1-8b
CEREBRAS_MAX_TOKENS=4096
CEREBRAS_TEMPERATURE=0.7
CEREBRAS_MAX_RETRIES=3

# OpenAI (Embeddings Only)
OPENAI_API_KEY=your-openai-api-key-here
OPENAI_EMBEDDING_MODEL=text-embedding-3-small
OPENAI_MAX_RETRIES=3
```

### Available Cerebras Models

- `llama3.1-8b` - Fast, efficient, good for most tasks
- `llama3.1-70b` - More capable, slower, higher quality

## Usage

### Text Generation

```python
from app.core.llm import cerebras_client

# Simple generation
response = await cerebras_client.generate(
    prompt="Write a tweet about AI advancements",
    system_prompt="You are a professional tech writer",
    temperature=0.7,
    max_tokens=280,
)

# Generation with context
context = [
    {"role": "user", "content": "What's trending in AI?"},
    {"role": "assistant", "content": "LLMs and multimodal models are trending."},
]

response = await cerebras_client.generate_with_context(
    prompt="Write a tweet about that",
    context=context,
    system_prompt="You are a tech influencer",
)
```

### Embeddings

```python
from app.core.llm import embedding_client

# Single embedding
embedding = await embedding_client.create_embedding(
    text="This is a sample tweet about AI"
)
# Returns: list[float] with 1536 dimensions

# Batch embeddings
texts = [
    "First tweet about AI",
    "Second tweet about ML",
    "Third tweet about tech",
]

embeddings = await embedding_client.create_embeddings_batch(texts)
# Returns: list[list[float]]
```

## Error Handling

Both clients implement automatic retry logic with exponential backoff:

```python
try:
    response = await cerebras_client.generate(prompt="...")
except ExternalServiceError as e:
    logger.error("LLM generation failed", error=str(e))
    # Handle error (fallback, notify user, etc.)
```

## Rate Limiting

### Cerebras Cloud API
- Rate limits depend on your plan
- Implement application-level rate limiting if needed
- Use Redis for distributed rate limiting

### OpenAI Embeddings
- Tier-based rate limits
- Batch requests when possible
- Cache embeddings to reduce API calls

## Best Practices

### Text Generation

1. **Use System Prompts**: Always provide context via system prompts
2. **Temperature Control**: 
   - 0.7-0.9 for creative content
   - 0.3-0.5 for factual content
3. **Token Limits**: Set appropriate max_tokens for your use case
4. **Prompt Engineering**: Be specific and clear in prompts

### Embeddings

1. **Batch Processing**: Use batch API for multiple texts
2. **Caching**: Cache embeddings in database
3. **Normalization**: Embeddings are already normalized
4. **Similarity Search**: Use cosine similarity for vector search

## Cost Optimization

### Cerebras Cloud API
- Use smaller models (llama3.1-8b) when possible
- Implement caching for repeated queries
- Set reasonable max_tokens limits
- Monitor usage via API dashboard

### OpenAI Embeddings
- Cache embeddings in database
- Batch requests to reduce API calls
- Use text-embedding-3-small (cheaper than ada-002)
- Only re-embed when content changes

## Monitoring

### Logging

All LLM calls are logged with structured logging:

```python
logger.info(
    "cerebras_generation_success",
    model=self.model,
    prompt_length=len(prompt),
    response_length=len(content),
)
```

### Metrics to Track

1. **API Latency**: Response time for each call
2. **Token Usage**: Track tokens consumed
3. **Error Rate**: Failed API calls
4. **Cost**: Daily/monthly API costs
5. **Cache Hit Rate**: Embedding cache effectiveness

## Testing

### Unit Tests

```python
import pytest
from app.core.llm import cerebras_client, embedding_client

@pytest.mark.asyncio
async def test_cerebras_generation():
    response = await cerebras_client.generate(
        prompt="Say hello",
        max_tokens=10,
    )
    assert len(response) > 0

@pytest.mark.asyncio
async def test_embedding_creation():
    embedding = await embedding_client.create_embedding("test text")
    assert len(embedding) == 1536
```

### Integration Tests

Test with actual API keys in integration environment:

```bash
# Set test API keys
export CEREBRAS_API_KEY=test-key
export OPENAI_API_KEY=test-key

# Run integration tests
pytest tests/integration/test_llm.py -v
```

## Fallback Strategy

If Cerebras API is unavailable, implement fallback:

```python
async def generate_with_fallback(prompt: str) -> str:
    try:
        return await cerebras_client.generate(prompt)
    except ExternalServiceError:
        logger.warning("Cerebras unavailable, using fallback")
        # Implement fallback logic
        # Could use Anthropic or return cached content
        raise
```

## Migration from OpenAI

If migrating from OpenAI to Cerebras:

1. **Update Configuration**: Change API keys and endpoints
2. **Test Prompts**: Cerebras models may respond differently
3. **Adjust Parameters**: Fine-tune temperature and max_tokens
4. **Monitor Quality**: Compare output quality
5. **Update Documentation**: Document any prompt changes

## API Comparison

| Feature | Cerebras | OpenAI |
|---------|----------|--------|
| Text Generation | Yes (Primary) | No (Not used) |
| Embeddings | No | Yes (Only use) |
| API Format | OpenAI-compatible | Native |
| Models | Llama 3.1 | GPT-4, etc. |
| Cost | Lower | Higher |
| Speed | Fast | Variable |

## Troubleshooting

### Common Issues

**Issue**: Cerebras API returns 401 Unauthorized
**Solution**: Check CEREBRAS_API_KEY is set correctly

**Issue**: Embeddings fail with rate limit error
**Solution**: Implement exponential backoff or reduce batch size

**Issue**: Generated content is low quality
**Solution**: Adjust temperature, improve system prompt, or use larger model

**Issue**: High latency
**Solution**: Check network, use smaller model, or implement caching

## References

- [Cerebras Cloud API Documentation](https://inference-docs.cerebras.ai/)
- [OpenAI Embeddings Guide](https://platform.openai.com/docs/guides/embeddings)
- [Llama 3.1 Model Card](https://ai.meta.com/llama/)

## Support

For Cerebras API issues:
- Documentation: https://inference-docs.cerebras.ai/
- Support: support@cerebras.ai

For OpenAI Embeddings issues:
- Documentation: https://platform.openai.com/docs
- Support: https://help.openai.com/
