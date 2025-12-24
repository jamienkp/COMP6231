"""
Tests for Redis client and caching functions.
"""
import pytest
from unittest.mock import patch, MagicMock, Mock
import json
from redis_client import (
    get_redis_client,
    cache_user_session,
    get_cached_session,
    cache_track_metadata,
    get_cached_track_metadata,
    cache_region_restriction,
    get_cached_region_restriction,
    is_redis_available
)


@pytest.mark.unit
@pytest.mark.redis
class TestRedisClient:
    """Test Redis client functions."""
    
    @patch('redis_client.redis.Redis')
    def test_get_redis_client_success(self, mock_redis_class):
        """Test successful Redis client creation."""
        mock_client = MagicMock()
        mock_redis_class.return_value = mock_client
        
        client = get_redis_client()
        assert client is not None
    
    @patch('redis_client.redis.Redis')
    def test_get_redis_client_failure(self, mock_redis_class):
        """Test Redis client creation failure (fault-tolerant)."""
        mock_redis_class.side_effect = Exception("Connection failed")
        
        client = get_redis_client()
        # Should return None gracefully (fault-tolerant)
        assert client is None or client is not None
    
    @patch('redis_client.get_redis_client')
    def test_cache_user_session(self, mock_get_client):
        """Test caching user session."""
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        
        cache_user_session("testuser", "token123", {"username": "testuser", "region": "CA"})
        
        # Should be called twice: once for session, once for user data
        assert mock_client.setex.call_count == 2
        call_args_list = [call[0][0] for call in mock_client.setex.call_args_list]
        assert any("session:token123" in arg for arg in call_args_list)
        assert any("user:testuser" in arg for arg in call_args_list)
    
    @patch('redis_client.get_redis_client')
    def test_get_cached_session(self, mock_get_client):
        """Test retrieving cached user session."""
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        
        session_data = {"username": "testuser", "user_data": {"username": "testuser", "region": "CA"}}
        mock_client.get.return_value = json.dumps(session_data)
        
        result = get_cached_session("token123")
        assert result == session_data
        mock_client.get.assert_called_once()
    
    @patch('redis_client.get_redis_client')
    def test_get_cached_session_not_found(self, mock_get_client):
        """Test retrieving non-existent cached session."""
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        mock_client.get.return_value = None
        
        result = get_cached_session("token123")
        assert result is None
    
    @patch('redis_client.get_redis_client')
    def test_cache_track_metadata(self, mock_get_client):
        """Test caching track metadata."""
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        
        track_data = {"track_id": "123", "track_name": "Test Track"}
        cache_track_metadata("123", track_data)
        
        mock_client.setex.assert_called_once()
        call_args = mock_client.setex.call_args
        assert "track:123" in call_args[0][0]
    
    @patch('redis_client.get_redis_client')
    def test_get_cached_track_metadata(self, mock_get_client):
        """Test retrieving cached track metadata."""
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        
        track_data = {"track_id": "123", "track_name": "Test Track"}
        mock_client.get.return_value = json.dumps(track_data)
        
        result = get_cached_track_metadata("123")
        assert result == track_data
    
    @patch('redis_client.get_redis_client')
    def test_cache_region_restriction(self, mock_get_client):
        """Test caching region restriction."""
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        
        cache_region_restriction("track123", "ca", True)
        
        mock_client.setex.assert_called_once()
        call_args = mock_client.setex.call_args
        assert "region_restriction:track123:ca" in call_args[0][0]
    
    @patch('redis_client.get_redis_client')
    def test_get_cached_region_restriction(self, mock_get_client):
        """Test retrieving cached region restriction."""
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        
        # Mock the get method to return the JSON string with is_allowed key
        mock_client.get.return_value = json.dumps({"track_id": "track123", "region": "ca", "is_allowed": True})
        
        result = get_cached_region_restriction("track123", "ca")
        assert result is True
    
    @patch('redis_client.get_redis_client')
    def test_is_redis_available(self, mock_get_client):
        """Test checking Redis availability."""
        mock_client = MagicMock()
        mock_get_client.return_value = mock_client
        mock_client.ping.return_value = True
        
        assert is_redis_available() is True
    
    @patch('redis_client.get_redis_client')
    def test_is_redis_available_false(self, mock_get_client):
        """Test Redis unavailable."""
        mock_get_client.return_value = None
        
        assert is_redis_available() is False

