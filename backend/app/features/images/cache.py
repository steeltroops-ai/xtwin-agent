"""Caching system for image selection analysis and results.

Provides in-memory caching with TTL, size limits, and metrics tracking.
"""

import hashlib
import json
import logging
import time
from collections import OrderedDict
from dataclasses import dataclass
from typing import Any, Generic, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar('T')


@dataclass
class CacheMetrics:
    """Cache performance metrics."""
    hits: int = 0
    misses: int = 0
    evictions: int = 0
    invalidations: int = 0
    
    @property
    def hit_rate(self) -> float:
        """Calculate cache hit rate."""
        total = self.hits + self.misses
        return self.hits / total if total > 0 else 0.0
    
    def reset(self) -> None:
        """Reset all metrics to zero."""
        self.hits = 0
        self.misses = 0
        self.evictions = 0
        self.invalidations = 0


@dataclass
class CacheEntry(Generic[T]):
    """Cache entry with value and metadata."""
    value: T
    created_at: float
    ttl: int
    
    def is_expired(self) -> bool:
        """Check if entry has expired."""
        return time.time() > (self.created_at + self.ttl)


class AnalysisCache:
    """In-memory cache for image analysis results.
    
    Features:
    - TTL-based expiration
    - LRU eviction when size limit reached
    - User-scoped caching
    - Cache key generation from content hash
    - Metrics tracking (hits, misses, evictions)
    """
    
    def __init__(
        self,
        max_size: int = 1000,
        default_ttl: int = 3600
    ):
        """Initialize cache.
        
        Args:
            max_size: Maximum number of entries per user
            default_ttl: Default TTL in seconds (1 hour)
        """
        self.max_size = max_size
        self.default_ttl = default_ttl
        self._cache: dict[str, OrderedDict[str, CacheEntry]] = {}
        self._metrics = CacheMetrics()
        
        logger.info(
            f"Initialized AnalysisCache: max_size={max_size}, ttl={default_ttl}s"
        )
    
    def generate_key(
        self,
        user_id: int,
        tweet_content: str,
        trending_context: dict[str, Any] | None = None
    ) -> str:
        """Generate cache key from content.
        
        Args:
            user_id: User ID for scoping
            tweet_content: Tweet text
            trending_context: Optional trending context
            
        Returns:
            Cache key string
        """
        # Create deterministic hash of content
        content_parts = [
            str(user_id),
            tweet_content.strip().lower()
        ]
        
        if trending_context:
            # Sort keys for deterministic hashing
            context_str = json.dumps(trending_context, sort_keys=True)
            content_parts.append(context_str)
        
        combined = "|".join(content_parts)
        content_hash = hashlib.sha256(combined.encode()).hexdigest()[:16]
        
        return f"analysis:{user_id}:{content_hash}"
    
    def get(self, key: str) -> Any | None:
        """Retrieve value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found/expired
        """
        user_id = self._extract_user_id(key)
        
        if user_id not in self._cache:
            self._metrics.misses += 1
            return None
        
        user_cache = self._cache[user_id]
        
        if key not in user_cache:
            self._metrics.misses += 1
            return None
        
        entry = user_cache[key]
        
        # Check expiration
        if entry.is_expired():
            logger.debug(f"Cache entry expired: {key}")
            del user_cache[key]
            self._metrics.misses += 1
            return None
        
        # Move to end (LRU)
        user_cache.move_to_end(key)
        
        self._metrics.hits += 1
        logger.debug(f"Cache hit: {key}")
        return entry.value
    
    def set(
        self,
        key: str,
        value: Any,
        ttl: int | None = None
    ) -> None:
        """Store value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl: Optional TTL override (seconds)
        """
        user_id = self._extract_user_id(key)
        
        if user_id not in self._cache:
            self._cache[user_id] = OrderedDict()
        
        user_cache = self._cache[user_id]
        
        # Check size limit and evict if needed
        if len(user_cache) >= self.max_size and key not in user_cache:
            # Remove oldest entry (LRU)
            oldest_key = next(iter(user_cache))
            del user_cache[oldest_key]
            self._metrics.evictions += 1
            logger.debug(f"Evicted oldest entry: {oldest_key}")
        
        # Create entry
        entry = CacheEntry(
            value=value,
            created_at=time.time(),
            ttl=ttl or self.default_ttl
        )
        
        user_cache[key] = entry
        user_cache.move_to_end(key)
        
        logger.debug(f"Cached entry: {key} (ttl={entry.ttl}s)")
    
    def invalidate(self, key: str) -> bool:
        """Invalidate specific cache entry.
        
        Args:
            key: Cache key to invalidate
            
        Returns:
            True if entry was found and removed
        """
        user_id = self._extract_user_id(key)
        
        if user_id not in self._cache:
            return False
        
        user_cache = self._cache[user_id]
        
        if key in user_cache:
            del user_cache[key]
            self._metrics.invalidations += 1
            logger.debug(f"Invalidated cache entry: {key}")
            return True
        
        return False
    
    def invalidate_user(self, user_id: int) -> int:
        """Invalidate all cache entries for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            Number of entries invalidated
        """
        user_id_str = str(user_id)
        
        if user_id_str not in self._cache:
            return 0
        
        count = len(self._cache[user_id_str])
        del self._cache[user_id_str]
        self._metrics.invalidations += count
        
        logger.info(f"Invalidated {count} cache entries for user {user_id}")
        return count
    
    def clear(self) -> int:
        """Clear all cache entries.
        
        Returns:
            Number of entries cleared
        """
        total = sum(len(cache) for cache in self._cache.values())
        self._cache.clear()
        self._metrics.invalidations += total
        
        logger.info(f"Cleared {total} cache entries")
        return total
    
    def cleanup_expired(self) -> int:
        """Remove all expired entries.
        
        Returns:
            Number of entries removed
        """
        removed = 0
        
        for user_id, user_cache in list(self._cache.items()):
            expired_keys = [
                key for key, entry in user_cache.items()
                if entry.is_expired()
            ]
            
            for key in expired_keys:
                del user_cache[key]
                removed += 1
            
            # Remove empty user caches
            if not user_cache:
                del self._cache[user_id]
        
        if removed > 0:
            logger.info(f"Cleaned up {removed} expired cache entries")
        
        return removed
    
    def get_metrics(self) -> CacheMetrics:
        """Get cache performance metrics.
        
        Returns:
            CacheMetrics object
        """
        return self._metrics
    
    def reset_metrics(self) -> None:
        """Reset cache metrics."""
        self._metrics.reset()
        logger.info("Cache metrics reset")
    
    def get_size(self, user_id: int | None = None) -> int:
        """Get cache size.
        
        Args:
            user_id: Optional user ID to get size for specific user
            
        Returns:
            Number of cached entries
        """
        if user_id is not None:
            user_id_str = str(user_id)
            return len(self._cache.get(user_id_str, {}))
        
        return sum(len(cache) for cache in self._cache.values())
    
    def _extract_user_id(self, key: str) -> str:
        """Extract user ID from cache key.
        
        Args:
            key: Cache key (format: "analysis:user_id:hash")
            
        Returns:
            User ID string
        """
        parts = key.split(":")
        return parts[1] if len(parts) >= 2 else "0"


# Global cache instance
_cache_instance: AnalysisCache | None = None


def get_cache(
    max_size: int = 1000,
    default_ttl: int = 3600
) -> AnalysisCache:
    """Get or create global cache instance.
    
    Args:
        max_size: Maximum cache size
        default_ttl: Default TTL in seconds
        
    Returns:
        AnalysisCache instance
    """
    global _cache_instance
    
    if _cache_instance is None:
        _cache_instance = AnalysisCache(
            max_size=max_size,
            default_ttl=default_ttl
        )
    
    return _cache_instance
