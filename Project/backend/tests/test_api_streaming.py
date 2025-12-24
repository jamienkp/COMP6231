"""
Tests for streaming API endpoints.
"""
import pytest
from unittest.mock import patch, MagicMock


@pytest.mark.integration
@pytest.mark.api
class TestStreamingEndpoint:
    """Test streaming URL endpoint."""
    
    @patch('main.get_cached_region_restriction')
    @patch('main.get_cached_track_metadata')
    @patch('main.run_query')
    @patch('main.generate_streaming_url')
    def test_get_streaming_url_success(
        self, mock_cdn, mock_query, mock_cached_metadata, mock_cached_restriction,
        client, auth_headers, sample_track_data, mock_cdn_service
    ):
        """Test successful streaming URL retrieval."""
        # Mock cached region restriction (allowed)
        mock_cached_restriction.return_value = True
        
        # Mock cached track metadata
        mock_cached_metadata.return_value = sample_track_data
        
        # Mock CDN service
        mock_cdn.return_value = {
            "cdn_url": "https://edge-toronto.streaming-service.com/v1/stream/ca/test_track_123.mp3",
            "edge_node": "edge-toronto.streaming-service.com",
            "region": "CA",
            "format": "mp3",
            "bitrate": "320kbps",
            "expires_at": 1234567890,
            "token": "abc123"
        }
        
        response = client.get(
            "/stream/test_track_123",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "streaming_url" in data
        assert "cdn_edge_node" in data
        assert data["track_id"] == "test_track_123"
        assert "edge-toronto" in data["cdn_edge_node"]
    
    @patch('main.get_cached_region_restriction')
    def test_get_streaming_url_region_restricted(
        self, mock_cached_restriction, client, auth_headers
    ):
        """Test streaming URL retrieval for region-restricted track."""
        # Mock cached region restriction (not allowed)
        mock_cached_restriction.return_value = False
        
        response = client.get(
            "/stream/restricted_track",
            headers=auth_headers
        )
        
        assert response.status_code == 403
        assert "not available in your region" in response.json()["detail"]
    
    @patch('main.get_cached_region_restriction')
    @patch('main.get_cached_track_metadata')
    @patch('main.run_query')
    def test_get_streaming_url_track_not_found(
        self, mock_query, mock_cached_metadata, mock_cached_restriction,
        client, auth_headers
    ):
        """Test streaming URL retrieval for non-existent track."""
        mock_cached_restriction.return_value = None
        mock_cached_metadata.return_value = None
        mock_query.return_value = None
        
        response = client.get(
            "/stream/nonexistent_track",
            headers=auth_headers
        )
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]
    
    def test_get_streaming_url_unauthorized(self, client):
        """Test streaming URL retrieval without authentication."""
        response = client.get("/stream/test_track_123")
        
        assert response.status_code == 401 or response.status_code == 403
    
    @patch('main.get_cached_region_restriction')
    @patch('main.get_cached_track_metadata')
    @patch('main.run_query')
    @patch('main.generate_streaming_url')
    @patch('main.get_current_user')
    def test_get_streaming_url_different_regions(
        self, mock_get_user, mock_cdn, mock_query, mock_cached_metadata, mock_cached_restriction,
        client, sample_track_data, auth_headers
    ):
        """Test streaming URL with different user regions."""
        mock_cached_restriction.return_value = None  # Not cached, will check
        mock_cached_metadata.return_value = None  # Not cached, will fetch
        mock_query.return_value = [{"result": sample_track_data}]
        
        # Test CA user
        from schemas import User
        ca_user = User(username="user1", region="CA")
        mock_get_user.return_value = ca_user
        mock_cdn.return_value = {
            "cdn_url": "https://edge-toronto.streaming-service.com/v1/stream/ca/track.mp3",
            "edge_node": "edge-toronto.streaming-service.com",
            "region": "CA",
            "format": "mp3",
            "bitrate": "320kbps",
            "expires_at": 1234567890,
            "token": "abc123"
        }
        
        response = client.get("/stream/test_track_123", headers=auth_headers)
        assert response.status_code == 200
        assert "edge-toronto" in response.json()["cdn_edge_node"]

