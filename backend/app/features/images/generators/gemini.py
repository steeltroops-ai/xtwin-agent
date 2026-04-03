"""Google Gemini (Nano Banana) image generator."""

import base64
from typing import Any

import httpx
import structlog

from app.core.exceptions import ExternalServiceError

logger = structlog.get_logger()


class GeminiImageGenerator:
    """
    Google Gemini image generator (Nano Banana).
    Free tier: ~20 images/day at 1024x1024.
    """

    BASE_URL = "https://generativelanguage.googleapis.com/v1beta"

    def __init__(self, api_key: str):
        """
        Initialize Gemini generator.

        Args:
            api_key: Google AI API key
        """
        self.api_key = api_key
        self.model = "gemini-2.0-flash-exp"  # Supports image generation

    async def generate(
        self,
        prompt: str,
        negative_prompt: str | None = None,
        width: int = 1024,
        height: int = 1024,
        style: str | None = None,
    ) -> dict[str, Any]:
        """
        Generate image using Gemini.

        Args:
            prompt: Generation prompt
            negative_prompt: Negative prompt (things to avoid)
            width: Image width
            height: Image height
            style: Style preset

        Returns:
            Generated image data

        Raises:
            ExternalServiceError: If generation fails
        """
        # Build enhanced prompt with style
        full_prompt = self._build_prompt(prompt, style, negative_prompt)

        # Gemini API request
        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": f"Generate an image: {full_prompt}"
                        }
                    ]
                }
            ],
            "generationConfig": {
                "temperature": 0.8,
                "topK": 40,
                "topP": 0.95,
                "maxOutputTokens": 8192,
            }
        }

        headers = {
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    f"{self.BASE_URL}/models/{self.model}:generateContent?key={self.api_key}",
                    json=payload,
                    headers=headers,
                )
                response.raise_for_status()

                data = response.json()

                # Extract image from response
                # Note: Gemini returns image data in the response
                if "candidates" in data and len(data["candidates"]) > 0:
                    candidate = data["candidates"][0]
                    if "content" in candidate:
                        # Extract image data
                        # This is a simplified version - actual implementation
                        # may need to handle different response formats
                        
                        logger.info(
                            "gemini_generation_success",
                            prompt_length=len(prompt),
                        )

                        return {
                            "success": True,
                            "image_data": candidate["content"],
                            "prompt": full_prompt,
                            "model": self.model,
                        }

                raise ExternalServiceError("No image generated in response")

        except httpx.HTTPStatusError as e:
            logger.error(
                "gemini_generation_failed",
                status_code=e.response.status_code,
                error=str(e),
            )
            raise ExternalServiceError(f"Gemini API error: {e.response.status_code}")

        except Exception as e:
            logger.error("gemini_generation_error", error=str(e))
            raise ExternalServiceError(f"Gemini generation failed: {str(e)}")

    def _build_prompt(
        self,
        base_prompt: str,
        style: str | None,
        negative_prompt: str | None,
    ) -> str:
        """
        Build enhanced prompt with style and negative prompts.

        Args:
            base_prompt: Base prompt
            style: Style preset
            negative_prompt: Negative prompt

        Returns:
            Enhanced prompt
        """
        parts = [base_prompt]

        # Add style modifiers
        if style:
            style_prompts = {
                "professional": "professional, clean, modern, high quality, detailed, corporate",
                "anime": "anime style, vibrant colors, detailed, high quality, manga inspired",
                "minimalist": "minimalist, simple, clean lines, modern, elegant, minimal details",
                "cyberpunk": "cyberpunk, neon lights, futuristic, detailed, high tech, sci-fi",
                "watercolor": "watercolor painting, soft colors, artistic, detailed, painted",
                "3d_render": "3d render, octane render, highly detailed, photorealistic, CGI",
            }
            if style in style_prompts:
                parts.append(style_prompts[style])

        # Add quality enhancers
        parts.append("high quality, detailed, 4k resolution")

        # Build final prompt
        prompt = ", ".join(parts)

        # Add negative prompt
        if negative_prompt:
            prompt += f" | Avoid: {negative_prompt}"
        else:
            # Default negative prompt
            prompt += " | Avoid: blurry, low quality, distorted, ugly, bad anatomy, watermark, text, signature"

        return prompt

    async def generate_for_tweet(
        self,
        tweet_content: str,
        style: str = "professional",
        character_profile: dict | None = None,
    ) -> dict[str, Any]:
        """
        Generate image specifically for tweet content.

        Args:
            tweet_content: Tweet text
            style: Image style
            character_profile: Character consistency profile

        Returns:
            Generated image data
        """
        # Use AI to create optimal prompt from tweet
        from app.core.llm import cerebras_client

        system_prompt = """
        You are an expert at creating image generation prompts.
        Given a tweet, create a detailed, visual prompt for generating
        a relevant, engaging image.
        
        Focus on:
        - Visual metaphors for abstract concepts
        - Composition and framing
        - Color palette matching mood
        - Specific details that make the image interesting
        
        Output only the prompt, no explanations.
        """

        user_prompt = f"""
        Tweet: "{tweet_content}"
        Style: {style}
        
        Create an image generation prompt (max 150 words).
        """

        try:
            ai_prompt = await cerebras_client.generate(
                prompt=user_prompt,
                system_prompt=system_prompt,
                temperature=0.7,
                max_tokens=200,
            )

            # Add character if specified
            if character_profile:
                ai_prompt = f"{character_profile.get('description', '')}, {ai_prompt}"

            # Generate image
            return await self.generate(
                prompt=ai_prompt,
                style=style,
            )

        except Exception as e:
            logger.error("tweet_image_generation_failed", error=str(e))
            raise ExternalServiceError(f"Failed to generate image for tweet: {str(e)}")
