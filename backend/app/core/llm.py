"""LLM client integrations (Cerebras Cloud API and OpenAI for embeddings)."""

from typing import Any

import httpx
import structlog
from openai import AsyncOpenAI

from app.core.config import settings
from app.core.exceptions import ExternalServiceError

logger = structlog.get_logger()


class CerebrasClient:
    """
    Cerebras Cloud API client for text generation.
    
    Uses Cerebras Cloud API which is OpenAI-compatible.
    """

    def __init__(self) -> None:
        """Initialize Cerebras client."""
        self.api_key = settings.cerebras_api_key
        self.base_url = "https://api.cerebras.ai/v1"
        self.model = settings.cerebras_model
        self.max_tokens = settings.cerebras_max_tokens
        self.temperature = settings.cerebras_temperature
        self.max_retries = settings.cerebras_max_retries

    async def generate(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> str:
        """
        Generate text using Cerebras Cloud API.

        Args:
            prompt: User prompt
            system_prompt: System prompt (optional)
            temperature: Temperature override (optional)
            max_tokens: Max tokens override (optional)

        Returns:
            Generated text

        Raises:
            ExternalServiceError: If API call fails
        """
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature or self.temperature,
            "max_tokens": max_tokens or self.max_tokens,
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        for attempt in range(self.max_retries):
            try:
                async with httpx.AsyncClient(timeout=60.0) as client:
                    response = await client.post(
                        f"{self.base_url}/chat/completions",
                        json=payload,
                        headers=headers,
                    )
                    response.raise_for_status()
                    
                    data = response.json()
                    content = data["choices"][0]["message"]["content"]
                    
                    logger.info(
                        "cerebras_generation_success",
                        model=self.model,
                        prompt_length=len(prompt),
                        response_length=len(content),
                    )
                    
                    return content

            except httpx.HTTPStatusError as e:
                logger.warning(
                    "cerebras_api_error",
                    status_code=e.response.status_code,
                    attempt=attempt + 1,
                    error=str(e),
                )
                if attempt == self.max_retries - 1:
                    raise ExternalServiceError(
                        f"Cerebras API error: {e.response.status_code}"
                    ) from e

            except Exception as e:
                logger.error(
                    "cerebras_generation_failed",
                    attempt=attempt + 1,
                    error=str(e),
                )
                if attempt == self.max_retries - 1:
                    raise ExternalServiceError(
                        f"Cerebras generation failed: {str(e)}"
                    ) from e

        raise ExternalServiceError("Cerebras generation failed after retries")

    async def generate_with_context(
        self,
        prompt: str,
        context: list[dict[str, str]],
        system_prompt: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> str:
        """
        Generate text with conversation context.

        Args:
            prompt: User prompt
            context: Previous conversation messages
            system_prompt: System prompt (optional)
            temperature: Temperature override (optional)
            max_tokens: Max tokens override (optional)

        Returns:
            Generated text

        Raises:
            ExternalServiceError: If API call fails
        """
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        messages.extend(context)
        messages.append({"role": "user", "content": prompt})

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature or self.temperature,
            "max_tokens": max_tokens or self.max_tokens,
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.base_url}/chat/completions",
                    json=payload,
                    headers=headers,
                )
                response.raise_for_status()
                
                data = response.json()
                content = data["choices"][0]["message"]["content"]
                
                logger.info(
                    "cerebras_context_generation_success",
                    model=self.model,
                    context_length=len(context),
                )
                
                return content

        except Exception as e:
            logger.error("cerebras_context_generation_failed", error=str(e))
            raise ExternalServiceError(
                f"Cerebras context generation failed: {str(e)}"
            ) from e


class EmbeddingClient:
    """OpenAI client for embeddings only."""

    def __init__(self) -> None:
        """Initialize OpenAI client for embeddings."""
        self.client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_embedding_model
        self.max_retries = settings.openai_max_retries

    async def create_embedding(self, text: str) -> list[float]:
        """
        Create embedding for text.

        Args:
            text: Text to embed

        Returns:
            Embedding vector

        Raises:
            ExternalServiceError: If API call fails
        """
        for attempt in range(self.max_retries):
            try:
                response = await self.client.embeddings.create(
                    model=self.model,
                    input=text,
                )
                
                embedding = response.data[0].embedding
                
                logger.info(
                    "embedding_created",
                    model=self.model,
                    text_length=len(text),
                    embedding_dim=len(embedding),
                )
                
                return embedding

            except Exception as e:
                logger.warning(
                    "embedding_creation_failed",
                    attempt=attempt + 1,
                    error=str(e),
                )
                if attempt == self.max_retries - 1:
                    raise ExternalServiceError(
                        f"Embedding creation failed: {str(e)}"
                    ) from e

        raise ExternalServiceError("Embedding creation failed after retries")

    async def create_embeddings_batch(self, texts: list[str]) -> list[list[float]]:
        """
        Create embeddings for multiple texts.

        Args:
            texts: List of texts to embed

        Returns:
            List of embedding vectors

        Raises:
            ExternalServiceError: If API call fails
        """
        try:
            response = await self.client.embeddings.create(
                model=self.model,
                input=texts,
            )
            
            embeddings = [item.embedding for item in response.data]
            
            logger.info(
                "batch_embeddings_created",
                model=self.model,
                count=len(texts),
            )
            
            return embeddings

        except Exception as e:
            logger.error("batch_embedding_creation_failed", error=str(e))
            raise ExternalServiceError(
                f"Batch embedding creation failed: {str(e)}"
            ) from e


# Global instances
cerebras_client = CerebrasClient()
embedding_client = EmbeddingClient()
