"""
Distributed Key-Value Store Client (Redis)
Handles caching for user sessions, region restrictions, and music metadata.
Fault-tolerant: Gracefully handles Redis connection failures.
"""
import redis
import json
import os
from typing import Optional, Any, Dict
from datetime import timedelta
import logging

# Configure logging
logger = logging.getLogger(__name__)

# Redis connection configuration
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", None)
REDIS_DB = int(os.getenv("REDIS_DB", 0))
REDIS_SOCKET_TIMEOUT = int(os.getenv("REDIS_SOCKET_TIMEOUT", 5))
REDIS_SOCKET_CONNECT_TIMEOUT = int(os.getenv("REDIS_SOCKET_CONNECT_TIMEOUT", 5))

# Key prefixes for different cache types
CACHE_PREFIX_SESSION = "session:"
CACHE_PREFIX_USER = "user:"
CACHE_PREFIX_TRACK = "track:"
CACHE_PREFIX_REGION_RESTRICTION = "region_restriction:"
CACHE_PREFIX_SEARCH = "search:"
CACHE_PREFIX_COLLECTION = "collection:"

# Cache TTLs (Time To Live) in seconds
TTL_SESSION = 3600 * 24  # 24 hours
TTL_USER_DATA = 3600  # 1 hour
TTL_TRACK_METADATA = 3600 * 6  # 6 hours
TTL_REGION_RESTRICTION = 3600 * 12  # 12 hours
TTL_SEARCH_RESULTS = 300  # 5 minutes
TTL_COLLECTION = 1800  # 30 minutes

# Global Redis client instance
_redis_client: Optional[redis.Redis] = None
_redis_available = False


def get_redis_client() -> Optional[redis.Redis]:
    """
    Get or create Redis client instance.
    Returns None if Redis is unavailable (fault-tolerant).
    """
    global _redis_client, _redis_available
    
    if _redis_client is not None:
        return _redis_client if _redis_available else None
    
    try:
        _redis_client = redis.Redis(
            host=REDIS_HOST,
            port=REDIS_PORT,
            password=REDIS_PASSWORD,
            db=REDIS_DB,
            socket_timeout=REDIS_SOCKET_TIMEOUT,
            socket_connect_timeout=REDIS_SOCKET_CONNECT_TIMEOUT,
            decode_responses=True,  # Automatically decode bytes to strings
            retry_on_timeout=True,
            health_check_interval=30
        )
        
        # Test connection
        _redis_client.ping()
        _redis_available = True
        logger.info(f"Redis connected successfully to {REDIS_HOST}:{REDIS_PORT}")
        return _redis_client
        
    except (redis.ConnectionError, redis.TimeoutError, Exception) as e:
        logger.warning(f"Redis connection failed: {e}. Continuing without cache (fault-tolerant mode).")
        _redis_available = False
        _redis_client = None
        return None


def is_redis_available() -> bool:
    """Check if Redis is available."""
    client = get_redis_client()
    if client is None:
        return False
    try:
        client.ping()
        return True
    except:
        return False


def _safe_operation(operation, *args, **kwargs):
    """
    Safely execute Redis operation with error handling.
    Returns None if Redis is unavailable or operation fails.
    """
    try:
        client = get_redis_client()
        if client is None:
            return None
        return operation(client, *args, **kwargs)
    except (redis.ConnectionError, redis.TimeoutError, redis.RedisError) as e:
        logger.warning(f"Redis operation failed: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected Redis error: {e}")
        return None


# -----------------------------
# USER SESSION CACHING
# -----------------------------

def cache_user_session(username: str, token: str, user_data: Dict[str, Any], ttl: int = TTL_SESSION) -> bool:
    """
    Cache user session data.
    Returns True if cached successfully, False otherwise.
    """
    try:
        session_key = f"{CACHE_PREFIX_SESSION}{token}"
        user_key = f"{CACHE_PREFIX_USER}{username}"
        
        session_data = {
            "username": username,
            "user_data": user_data,
            "token": token
        }
        
        def _cache(client):
            # Cache session by token
            client.setex(
                session_key,
                ttl,
                json.dumps(session_data)
            )
            # Cache user data by username
            client.setex(
                user_key,
                ttl,
                json.dumps(user_data)
            )
            return True
        
        return _safe_operation(_cache) or False
    except Exception as e:
        logger.error(f"Failed to cache user session: {e}")
        return False


def get_cached_session(token: str) -> Optional[Dict[str, Any]]:
    """Get cached user session by token."""
    session_key = f"{CACHE_PREFIX_SESSION}{token}"
    
    def _get(client):
        data = client.get(session_key)
        if data:
            return json.loads(data)
        return None
    
    return _safe_operation(_get)


def get_cached_user(username: str) -> Optional[Dict[str, Any]]:
    """Get cached user data by username."""
    user_key = f"{CACHE_PREFIX_USER}{username}"
    
    def _get(client):
        data = client.get(user_key)
        if data:
            return json.loads(data)
        return None
    
    return _safe_operation(_get)


def invalidate_user_session(token: str, username: str = None) -> bool:
    """Invalidate user session cache."""
    try:
        def _invalidate(client):
            session_key = f"{CACHE_PREFIX_SESSION}{token}"
            client.delete(session_key)
            
            if username:
                user_key = f"{CACHE_PREFIX_USER}{username}"
                client.delete(user_key)
            return True
        
        return _safe_operation(_invalidate) or False
    except Exception as e:
        logger.error(f"Failed to invalidate session: {e}")
        return False


# -----------------------------
# TRACK METADATA CACHING
# -----------------------------

def cache_track_metadata(track_id: str, track_data: Dict[str, Any], ttl: int = TTL_TRACK_METADATA) -> bool:
    """Cache track metadata."""
    track_key = f"{CACHE_PREFIX_TRACK}{track_id}"
    
    def _cache(client):
        client.setex(
            track_key,
            ttl,
            json.dumps(track_data)
        )
        return True
    
    return _safe_operation(_cache) or False


def get_cached_track_metadata(track_id: str) -> Optional[Dict[str, Any]]:
    """Get cached track metadata."""
    track_key = f"{CACHE_PREFIX_TRACK}{track_id}"
    
    def _get(client):
        data = client.get(track_key)
        if data:
            return json.loads(data)
        return None
    
    return _safe_operation(_get)


def invalidate_track_cache(track_id: str) -> bool:
    """Invalidate track metadata cache."""
    track_key = f"{CACHE_PREFIX_TRACK}{track_id}"
    
    def _delete(client):
        client.delete(track_key)
        return True
    
    return _safe_operation(_delete) or False


# -----------------------------
# REGION RESTRICTION CACHING
# -----------------------------

def cache_region_restriction(track_id: str, region: str, is_allowed: bool, ttl: int = TTL_REGION_RESTRICTION) -> bool:
    """Cache region restriction for a track."""
    restriction_key = f"{CACHE_PREFIX_REGION_RESTRICTION}{track_id}:{region.lower()}"
    
    def _cache(client):
        client.setex(
            restriction_key,
            ttl,
            json.dumps({"track_id": track_id, "region": region, "is_allowed": is_allowed})
        )
        return True
    
    return _safe_operation(_cache) or False


def get_cached_region_restriction(track_id: str, region: str) -> Optional[bool]:
    """Get cached region restriction. Returns True if allowed, False if restricted, None if not cached."""
    restriction_key = f"{CACHE_PREFIX_REGION_RESTRICTION}{track_id}:{region.lower()}"
    
    def _get(client):
        data = client.get(restriction_key)
        if data:
            restriction = json.loads(data)
            return restriction.get("is_allowed")
        return None
    
    return _safe_operation(_get)


# -----------------------------
# SEARCH RESULTS CACHING
# -----------------------------

def cache_search_results(query: str, results: list, ttl: int = TTL_SEARCH_RESULTS) -> bool:
    """Cache search results."""
    # Normalize query for cache key
    normalized_query = query.lower().strip()
    search_key = f"{CACHE_PREFIX_SEARCH}{normalized_query}"
    
    def _cache(client):
        client.setex(
            search_key,
            ttl,
            json.dumps(results)
        )
        return True
    
    return _safe_operation(_cache) or False


def get_cached_search_results(query: str) -> Optional[list]:
    """Get cached search results."""
    normalized_query = query.lower().strip()
    search_key = f"{CACHE_PREFIX_SEARCH}{normalized_query}"
    
    def _get(client):
        data = client.get(search_key)
        if data:
            return json.loads(data)
        return None
    
    return _safe_operation(_get)


# -----------------------------
# COLLECTION CACHING
# -----------------------------

def cache_collection(genre: str, results: list, ttl: int = TTL_COLLECTION) -> bool:
    """Cache collection/genre results."""
    collection_key = f"{CACHE_PREFIX_COLLECTION}{genre.lower()}"
    
    def _cache(client):
        client.setex(
            collection_key,
            ttl,
            json.dumps(results)
        )
        return True
    
    return _safe_operation(_cache) or False


def get_cached_collection(genre: str) -> Optional[list]:
    """Get cached collection results."""
    collection_key = f"{CACHE_PREFIX_COLLECTION}{genre.lower()}"
    
    def _get(client):
        data = client.get(collection_key)
        if data:
            return json.loads(data)
        return None
    
    return _safe_operation(_get)


# -----------------------------
# CACHE INVALIDATION
# -----------------------------

def invalidate_all_cache() -> bool:
    """Invalidate all cache (use with caution)."""
    def _flush(client):
        # Only flush current database, not all databases
        client.flushdb()
        return True
    
    return _safe_operation(_flush) or False


def get_cache_stats() -> Dict[str, Any]:
    """Get cache statistics."""
    try:
        client = get_redis_client()
        if client is None:
            return {"available": False, "message": "Redis not available"}
        
        info = client.info()
        return {
            "available": True,
            "connected_clients": info.get("connected_clients", 0),
            "used_memory_human": info.get("used_memory_human", "0B"),
            "keyspace_hits": info.get("keyspace_hits", 0),
            "keyspace_misses": info.get("keyspace_misses", 0),
            "total_keys": client.dbsize()
        }
    except Exception as e:
        logger.error(f"Failed to get cache stats: {e}")
        return {"available": False, "error": str(e)}

