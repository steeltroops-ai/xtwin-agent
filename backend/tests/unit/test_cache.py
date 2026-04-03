"""Unit tests for AnalysisCache."""

import time
import pytest

import sys
from pathlib import Path
backend_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(backend_path))

from app.features.images.cache import AnalysisCache, CacheMetrics


@pytest.fixture
def cache():
    """Create fresh cache instance."""
    return AnalysisCache(max_size=5, default_ttl=2)


class TestCacheKeyGeneration:
    """Test cache key generation."""
    
    def test_generate_key_basic(self, cache):
        """Test basic key generation."""
        key = cache.generate_key(123, "Hello world")
        
        assert key.startswith("analysis:123:")
        assert len(key.split(":")) == 3
    
    def test_generate_key_deterministic(self, cache):
        """Test that same input generates same key."""
        key1 = cache.generate_key(123, "Hello world")
        key2 = cache.generate_key(123, "Hello world")
        
        assert key1 == key2
    
    def test_generate_key_case_insensitive(self, cache):
        """Test that keys are case-insensitive."""
        key1 = cache.generate_key(123, "Hello World")
        key2 = cache.generate_key(123, "hello world")
        
        assert key1 == key2
    
    def test_generate_key_whitespace_normalized(self, cache):
        """Test that whitespace is normalized."""
        key1 = cache.generate_key(123, "  Hello   world  ")
        key2 = cache.generate_key(123, "hello world")
        
        assert key1 == key2
    
    def test_generate_key_with_trending_context(self, cache):
        """Test key generation with trending context."""
        context = {"topic": "AI", "volume": 1000}
        key1 = cache.generate_key(123, "AI news", context)
        key2 = cache.generate_key(123, "AI news", context)
        
        assert key1 == key2
    
    def test_generate_key_different_users(self, cache):
        """Test that different users get different keys."""
        key1 = cache.generate_key(123, "Hello")
        key2 = cache.generate_key(456, "Hello")
        
        assert key1 != key2


class TestCacheStorage:
    """Test cache storage operations."""
    
    def test_set_and_get(self, cache):
        """Test basic set and get operations."""
        key = cache.generate_key(123, "test")
        value = {"result": "data"}
        
        cache.set(key, value)
        retrieved = cache.get(key)
        
        assert retrieved == value
    
    def test_get_nonexistent_key(self, cache):
        """Test getting non-existent key returns None."""
        key = cache.generate_key(123, "nonexistent")
        result = cache.get(key)
        
        assert result is None
    
    def test_set_overwrites_existing(self, cache):
        """Test that set overwrites existing value."""
        key = cache.generate_key(123, "test")
        
        cache.set(key, "value1")
        cache.set(key, "value2")
        
        assert cache.get(key) == "value2"
    
    def test_user_scoped_cache(self, cache):
        """Test that cache is user-scoped."""
        key1 = cache.generate_key(123, "test")
        key2 = cache.generate_key(456, "test")
        
        cache.set(key1, "user123")
        cache.set(key2, "user456")
        
        assert cache.get(key1) == "user123"
        assert cache.get(key2) == "user456"


class TestCacheTTL:
    """Test TTL expiration."""
    
    def test_entry_expires_after_ttl(self, cache):
        """Test that entries expire after TTL."""
        key = cache.generate_key(123, "test")
        cache.set(key, "value", ttl=1)
        
        # Should be available immediately
        assert cache.get(key) == "value"
        
        # Wait for expiration
        time.sleep(1.1)
        
        # Should be expired
        assert cache.get(key) is None
    
    def test_custom_ttl(self, cache):
        """Test custom TTL override."""
        key = cache.generate_key(123, "test")
        cache.set(key, "value", ttl=10)
        
        # Should still be available after default TTL
        time.sleep(2.1)
        assert cache.get(key) == "value"
    
    def test_cleanup_expired(self, cache):
        """Test cleanup of expired entries."""
        key1 = cache.generate_key(123, "test1")
        key2 = cache.generate_key(123, "test2")
        
        cache.set(key1, "value1", ttl=1)
        cache.set(key2, "value2", ttl=10)
        
        time.sleep(1.1)
        
        removed = cache.cleanup_expired()
        
        assert removed == 1
        assert cache.get(key1) is None
        assert cache.get(key2) == "value2"


class TestCacheSizeLimits:
    """Test cache size limits and LRU eviction."""
    
    def test_size_limit_enforced(self, cache):
        """Test that size limit is enforced."""
        # Cache max_size is 5
        for i in range(6):
            key = cache.generate_key(123, f"test{i}")
            cache.set(key, f"value{i}")
        
        # Should have exactly 5 entries
        assert cache.get_size(123) == 5
    
    def test_lru_eviction(self, cache):
        """Test that oldest entry is evicted (LRU)."""
        # Fill cache
        keys = []
        for i in range(5):
            key = cache.generate_key(123, f"test{i}")
            keys.append(key)
            cache.set(key, f"value{i}")
        
        # Add one more (should evict first)
        new_key = cache.generate_key(123, "test5")
        cache.set(new_key, "value5")
        
        # First key should be evicted
        assert cache.get(keys[0]) is None
        # Others should still exist
        assert cache.get(keys[1]) == "value1"
        assert cache.get(new_key) == "value5"
    
    def test_access_updates_lru(self, cache):
        """Test that accessing entry updates LRU order."""
        # Fill cache
        keys = []
        for i in range(5):
            key = cache.generate_key(123, f"test{i}")
            keys.append(key)
            cache.set(key, f"value{i}")
        
        # Access first key (moves to end)
        cache.get(keys[0])
        
        # Add new entry (should evict second, not first)
        new_key = cache.generate_key(123, "test5")
        cache.set(new_key, "value5")
        
        assert cache.get(keys[0]) == "value0"  # Still exists
        assert cache.get(keys[1]) is None  # Evicted


class TestCacheInvalidation:
    """Test cache invalidation."""
    
    def test_invalidate_single_entry(self, cache):
        """Test invalidating single entry."""
        key = cache.generate_key(123, "test")
        cache.set(key, "value")
        
        result = cache.invalidate(key)
        
        assert result is True
        assert cache.get(key) is None
    
    def test_invalidate_nonexistent_entry(self, cache):
        """Test invalidating non-existent entry."""
        key = cache.generate_key(123, "nonexistent")
        result = cache.invalidate(key)
        
        assert result is False
    
    def test_invalidate_user(self, cache):
        """Test invalidating all entries for a user."""
        # Add entries for user 123
        for i in range(3):
            key = cache.generate_key(123, f"test{i}")
            cache.set(key, f"value{i}")
        
        # Add entry for user 456
        key456 = cache.generate_key(456, "test")
        cache.set(key456, "value456")
        
        # Invalidate user 123
        count = cache.invalidate_user(123)
        
        assert count == 3
        assert cache.get_size(123) == 0
        assert cache.get(key456) == "value456"
    
    def test_clear_all(self, cache):
        """Test clearing all cache entries."""
        # Add entries for multiple users
        for user_id in [123, 456, 789]:
            key = cache.generate_key(user_id, "test")
            cache.set(key, f"value{user_id}")
        
        count = cache.clear()
        
        assert count == 3
        assert cache.get_size() == 0


class TestCacheMetrics:
    """Test cache metrics tracking."""
    
    def test_hit_tracking(self, cache):
        """Test cache hit tracking."""
        key = cache.generate_key(123, "test")
        cache.set(key, "value")
        
        cache.get(key)
        cache.get(key)
        
        metrics = cache.get_metrics()
        assert metrics.hits == 2
    
    def test_miss_tracking(self, cache):
        """Test cache miss tracking."""
        key = cache.generate_key(123, "nonexistent")
        
        cache.get(key)
        cache.get(key)
        
        metrics = cache.get_metrics()
        assert metrics.misses == 2
    
    def test_eviction_tracking(self, cache):
        """Test eviction tracking."""
        # Fill cache beyond limit
        for i in range(6):
            key = cache.generate_key(123, f"test{i}")
            cache.set(key, f"value{i}")
        
        metrics = cache.get_metrics()
        assert metrics.evictions == 1
    
    def test_invalidation_tracking(self, cache):
        """Test invalidation tracking."""
        key = cache.generate_key(123, "test")
        cache.set(key, "value")
        
        cache.invalidate(key)
        
        metrics = cache.get_metrics()
        assert metrics.invalidations == 1
    
    def test_hit_rate_calculation(self, cache):
        """Test hit rate calculation."""
        key = cache.generate_key(123, "test")
        cache.set(key, "value")
        
        cache.get(key)  # Hit
        cache.get(cache.generate_key(123, "miss"))  # Miss
        
        metrics = cache.get_metrics()
        assert metrics.hit_rate == 0.5
    
    def test_reset_metrics(self, cache):
        """Test resetting metrics."""
        key = cache.generate_key(123, "test")
        cache.set(key, "value")
        cache.get(key)
        
        cache.reset_metrics()
        
        metrics = cache.get_metrics()
        assert metrics.hits == 0
        assert metrics.misses == 0


class TestCacheSize:
    """Test cache size queries."""
    
    def test_get_total_size(self, cache):
        """Test getting total cache size."""
        for user_id in [123, 456]:
            for i in range(2):
                key = cache.generate_key(user_id, f"test{i}")
                cache.set(key, f"value{i}")
        
        assert cache.get_size() == 4
    
    def test_get_user_size(self, cache):
        """Test getting size for specific user."""
        for i in range(3):
            key = cache.generate_key(123, f"test{i}")
            cache.set(key, f"value{i}")
        
        assert cache.get_size(123) == 3
        assert cache.get_size(456) == 0
