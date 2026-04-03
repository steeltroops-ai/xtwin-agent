"""Style learning service for analyzing and storing user writing style."""

import structlog
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ValidationError
from app.core.llm import cerebras_client, embedding_client
from app.models import StyleSample, User
from app.schemas.tweet import StyleSampleCreate
from app.utils.validators import validate_tweet_content

logger = structlog.get_logger()


class StyleLearningService:
    """Service for learning and analyzing user writing style."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize with database session."""
        self.db = db

    async def add_style_sample(
        self, user_id: int, sample_data: StyleSampleCreate
    ) -> StyleSample:
        """
        Add a style sample with embedding generation.

        Args:
            user_id: User ID
            sample_data: Style sample data

        Returns:
            Created style sample

        Raises:
            ValidationError: If validation fails
        """
        # Validate content
        validate_tweet_content(sample_data.content)

        # Generate embedding
        embedding = await embedding_client.create_embedding(sample_data.content)

        # Analyze tone and topics using Cerebras
        analysis = await self._analyze_content(sample_data.content)

        # Create style sample
        style_sample = StyleSample(
            user_id=user_id,
            content=sample_data.content,
            source=sample_data.source,
            twitter_id=sample_data.twitter_id,
            original_posted_at=sample_data.original_posted_at,
            likes_count=sample_data.likes_count,
            retweets_count=sample_data.retweets_count,
            replies_count=sample_data.replies_count,
            embedding=embedding,
            detected_tone=analysis.get("tone"),
            detected_topics=analysis.get("topics"),
        )

        self.db.add(style_sample)
        await self.db.commit()
        await self.db.refresh(style_sample)

        logger.info(
            "style_sample_added",
            user_id=user_id,
            sample_id=style_sample.id,
            source=sample_data.source,
        )

        return style_sample

    async def add_style_samples_batch(
        self, user_id: int, samples: list[StyleSampleCreate]
    ) -> list[StyleSample]:
        """
        Add multiple style samples in batch.

        Args:
            user_id: User ID
            samples: List of style sample data

        Returns:
            List of created style samples
        """
        # Validate all samples
        for sample in samples:
            validate_tweet_content(sample.content)

        # Generate embeddings in batch
        contents = [sample.content for sample in samples]
        embeddings = await embedding_client.create_embeddings_batch(contents)

        # Analyze all contents
        analyses = await self._analyze_contents_batch(contents)

        # Create style samples
        style_samples = []
        for i, sample_data in enumerate(samples):
            style_sample = StyleSample(
                user_id=user_id,
                content=sample_data.content,
                source=sample_data.source,
                twitter_id=sample_data.twitter_id,
                original_posted_at=sample_data.original_posted_at,
                likes_count=sample_data.likes_count,
                retweets_count=sample_data.retweets_count,
                replies_count=sample_data.replies_count,
                embedding=embeddings[i],
                detected_tone=analyses[i].get("tone"),
                detected_topics=analyses[i].get("topics"),
            )
            self.db.add(style_sample)
            style_samples.append(style_sample)

        await self.db.commit()

        logger.info(
            "style_samples_batch_added",
            user_id=user_id,
            count=len(style_samples),
        )

        return style_samples

    async def get_style_samples(
        self, user_id: int, limit: int = 100, offset: int = 0
    ) -> list[StyleSample]:
        """
        Get user's style samples.

        Args:
            user_id: User ID
            limit: Maximum number of samples
            offset: Number of samples to skip

        Returns:
            List of style samples
        """
        query = (
            select(StyleSample)
            .where(StyleSample.user_id == user_id)
            .order_by(StyleSample.created_at.desc())
            .limit(limit)
            .offset(offset)
        )

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def find_similar_samples(
        self, user_id: int, content: str, limit: int = 5
    ) -> list[tuple[StyleSample, float]]:
        """
        Find similar style samples using vector similarity.

        Args:
            user_id: User ID
            content: Content to find similar samples for
            limit: Maximum number of results

        Returns:
            List of (sample, similarity_score) tuples
        """
        # Generate embedding for content
        embedding = await embedding_client.create_embedding(content)

        # Query for similar samples using cosine similarity
        # pgvector uses <=> operator for cosine distance (1 - cosine similarity)
        query = f"""
            SELECT id, content, detected_tone, detected_topics,
                   1 - (embedding <=> :embedding) as similarity
            FROM style_samples
            WHERE user_id = :user_id
            ORDER BY embedding <=> :embedding
            LIMIT :limit
        """

        from sqlalchemy import text

        result = await self.db.execute(
            text(query),
            {"embedding": str(embedding), "user_id": user_id, "limit": limit},
        )

        similar_samples = []
        for row in result:
            # Fetch full StyleSample object
            sample_result = await self.db.execute(
                select(StyleSample).where(StyleSample.id == row.id)
            )
            sample = sample_result.scalar_one()
            similar_samples.append((sample, row.similarity))

        logger.info(
            "similar_samples_found",
            user_id=user_id,
            count=len(similar_samples),
        )

        return similar_samples

    async def build_style_profile(self, user_id: int) -> dict:
        """
        Build comprehensive style profile from samples.

        Args:
            user_id: User ID

        Returns:
            Style profile dictionary
        """
        samples = await self.get_style_samples(user_id, limit=1000)

        if not samples:
            return {
                "sample_count": 0,
                "common_tones": [],
                "common_topics": [],
                "avg_length": 0,
                "style_summary": "No samples available",
            }

        # Analyze samples
        tones = {}
        topics = {}
        lengths = []

        for sample in samples:
            # Count tones
            if sample.detected_tone:
                tones[sample.detected_tone] = tones.get(sample.detected_tone, 0) + 1

            # Count topics
            if sample.detected_topics:
                for topic in sample.detected_topics.split(","):
                    topic = topic.strip()
                    topics[topic] = topics.get(topic, 0) + 1

            # Track lengths
            lengths.append(len(sample.content))

        # Sort by frequency
        common_tones = sorted(tones.items(), key=lambda x: x[1], reverse=True)[:5]
        common_topics = sorted(topics.items(), key=lambda x: x[1], reverse=True)[:10]

        # Generate style summary using Cerebras
        style_summary = await self._generate_style_summary(
            samples[:20], common_tones, common_topics
        )

        profile = {
            "sample_count": len(samples),
            "common_tones": [{"tone": t, "count": c} for t, c in common_tones],
            "common_topics": [{"topic": t, "count": c} for t, c in common_topics],
            "avg_length": sum(lengths) / len(lengths) if lengths else 0,
            "min_length": min(lengths) if lengths else 0,
            "max_length": max(lengths) if lengths else 0,
            "style_summary": style_summary,
        }

        logger.info("style_profile_built", user_id=user_id, sample_count=len(samples))

        return profile

    async def delete_style_sample(self, user_id: int, sample_id: int) -> None:
        """
        Delete a style sample.

        Args:
            user_id: User ID
            sample_id: Sample ID
        """
        result = await self.db.execute(
            select(StyleSample).where(
                StyleSample.id == sample_id, StyleSample.user_id == user_id
            )
        )
        sample = result.scalar_one_or_none()

        if not sample:
            raise ValidationError("Style sample not found")

        await self.db.delete(sample)
        await self.db.commit()

        logger.info("style_sample_deleted", user_id=user_id, sample_id=sample_id)

    async def _analyze_content(self, content: str) -> dict:
        """
        Analyze content to detect tone and topics using Cerebras.

        Args:
            content: Content to analyze

        Returns:
            Analysis dictionary with tone and topics
        """
        system_prompt = """You are a writing style analyzer. Analyze the given text and respond with ONLY a JSON object containing:
- "tone": one word describing the tone (e.g., professional, casual, humorous, technical)
- "topics": comma-separated list of main topics (max 3)

Example response: {"tone": "professional", "topics": "AI, technology, innovation"}"""

        prompt = f"Analyze this text:\n\n{content}"

        try:
            response = await cerebras_client.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.3,
                max_tokens=100,
            )

            # Parse JSON response
            import json

            analysis = json.loads(response.strip())
            return analysis

        except Exception as e:
            logger.warning("content_analysis_failed", error=str(e))
            return {"tone": "unknown", "topics": ""}

    async def _analyze_contents_batch(self, contents: list[str]) -> list[dict]:
        """
        Analyze multiple contents in batch.

        Args:
            contents: List of contents to analyze

        Returns:
            List of analysis dictionaries
        """
        analyses = []
        for content in contents:
            analysis = await self._analyze_content(content)
            analyses.append(analysis)
        return analyses

    async def _generate_style_summary(
        self,
        samples: list[StyleSample],
        common_tones: list[tuple[str, int]],
        common_topics: list[tuple[str, int]],
    ) -> str:
        """
        Generate natural language style summary using Cerebras.

        Args:
            samples: Sample tweets
            common_tones: Common tones with counts
            common_topics: Common topics with counts

        Returns:
            Style summary text
        """
        system_prompt = """You are a writing style analyst. Create a brief, natural summary of the user's writing style based on their sample tweets. Focus on tone, topics, and distinctive characteristics. Keep it under 100 words."""

        sample_texts = "\n".join([f"- {s.content}" for s in samples[:10]])
        tones_text = ", ".join([f"{t} ({c})" for t, c in common_tones[:3]])
        topics_text = ", ".join([f"{t} ({c})" for t, c in common_topics[:5]])

        prompt = f"""Sample tweets:
{sample_texts}

Common tones: {tones_text}
Common topics: {topics_text}

Provide a brief style summary:"""

        try:
            summary = await cerebras_client.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                temperature=0.7,
                max_tokens=150,
            )
            return summary.strip()

        except Exception as e:
            logger.warning("style_summary_generation_failed", error=str(e))
            return "Unable to generate style summary at this time."
