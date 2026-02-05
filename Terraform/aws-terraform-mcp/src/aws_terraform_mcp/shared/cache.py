"""Caching utilities using diskcache."""

import os
from pathlib import Path
from typing import Any, Optional
from functools import wraps
import diskcache
from ..config import settings


class CacheManager:
    """Manager for disk-based caching."""
    
    def __init__(self, cache_dir: Optional[str] = None):
        """
        Initialize cache manager.
        
        Args:
            cache_dir: Directory for cache storage (default: ~/.aws-terraform-mcp/cache)
        """
        if cache_dir is None:
            cache_dir = os.path.join(
                Path.home(),
                ".aws-terraform-mcp",
                "cache"
            )
        
        self.cache_dir = cache_dir
        self._cache = diskcache.Cache(cache_dir)
    
    def get(self, key: str) -> Optional[Any]:
        """
        Get value from cache.
        
        Args:
            key: Cache key
            
        Returns:
            Cached value or None if not found/expired
        """
        return self._cache.get(key)
    
    def set(self, key: str, value: Any, ttl_hours: Optional[int] = None) -> None:
        """
        Set value in cache.
        
        Args:
            key: Cache key
            value: Value to cache
            ttl_hours: Time-to-live in hours (default: from settings)
        """
        if ttl_hours is None:
            ttl_hours = settings.pricing_cache_ttl_hours
        
        ttl_seconds = ttl_hours * 3600
        self._cache.set(key, value, expire=ttl_seconds)
    
    def delete(self, key: str) -> None:
        """Delete key from cache."""
        self._cache.delete(key)
    
    def clear(self) -> None:
        """Clear all cache entries."""
        self._cache.clear()
    
    def pricing_key(
        self,
        service: str,
        resource_type: str,
        region: str,
        **attributes
    ) -> str:
        """
        Generate a cache key for pricing data.
        
        Args:
            service: AWS service (e.g., 'ec2', 'rds')
            resource_type: Resource type (e.g., 'instance', 'db_instance')
            region: AWS region
            **attributes: Additional attributes (e.g., instance_type='t3.medium')
            
        Returns:
            Cache key string
        """
        attr_str = ":".join(f"{k}={v}" for k, v in sorted(attributes.items()))
        return f"pricing:{service}:{resource_type}:{region}:{attr_str}"
    
    def cost_key(self, *parts: str) -> str:
        """
        Generate a cache key for cost data.
        
        Args:
            *parts: Key components
            
        Returns:
            Cache key string
        """
        return f"cost:{':'.join(parts)}"


# Global cache manager instance
_cache_manager: Optional[CacheManager] = None


def get_cache() -> CacheManager:
    """Get the global cache manager instance."""
    global _cache_manager
    if _cache_manager is None:
        _cache_manager = CacheManager()
    return _cache_manager


def cached(ttl_hours: Optional[int] = None, key_prefix: str = ""):
    """
    Decorator for caching function results.
    
    Args:
        ttl_hours: Time-to-live in hours
        key_prefix: Prefix for cache key
        
    Returns:
        Decorated function
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Generate cache key from function name and arguments
            key_parts = [key_prefix, func.__name__]
            key_parts.extend(str(arg) for arg in args)
            key_parts.extend(f"{k}={v}" for k, v in sorted(kwargs.items()))
            cache_key = ":".join(key_parts)
            
            # Try to get from cache
            cache = get_cache()
            result = cache.get(cache_key)
            
            if result is not None:
                return result
            
            # Execute function and cache result
            result = func(*args, **kwargs)
            cache.set(cache_key, result, ttl_hours=ttl_hours)
            
            return result
        
        return wrapper
    return decorator
