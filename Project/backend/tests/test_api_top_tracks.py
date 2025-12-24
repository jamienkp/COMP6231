"""
Tests for top tracks API endpoints.
"""
import pytest
from unittest.mock import patch, MagicMock
from datetime import datetime


@pytest.mark.integration
@pytest.mark.api
class TestTopTracksEndpoint:
    """Test top tracks endpoint."""
    
    @patch('main.get_cached_search_results')
    @patch('main.run_query')
    def test_get_top_tracks(
        self, mock_query, mock_cached, client, auth_headers, sample_search_results
    ):
        """Test getting user's top tracks."""
        mock_cached.return_value = None
        
        # Mock top tracks query with play count
        top_track = sample_search_results[0].copy()
        top_track["play_count"] = 10
        top_track["last_played"] = datetime.now().isoformat()
        
        mock_query.return_value = [{"result": top_track}]
        
        response = client.get(
            "/top-tracks?limit=10",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "results" in data  # API returns "results", not "tracks"
        assert len(data["results"]) == 1
        assert "play_count" in data["results"][0]
    
    @patch('main.get_cached_search_results')
    @patch('main.run_query')
    def test_get_top_tracks_empty(
        self, mock_query, mock_cached, client, auth_headers
    ):
        """Test getting top tracks when user has no listening history."""
        mock_cached.return_value = None
        mock_query.return_value = []
        
        response = client.get(
            "/top-tracks",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 0
        assert len(data["results"]) == 0  # API returns "results", not "tracks"
    
    @patch('main.run_query')
    def test_record_track_play(
        self, mock_query, client, auth_headers
    ):
        """Test recording a track play."""
        # First call checks if track exists, second call records the play, third gets play info
        mock_query.side_effect = [
            [{"t.TrackId": "track123", "t.TrackName": "Test Track"}],  # Track exists
            [{"r": {"play_count": 1}}],  # Play recorded
            [{"play_count": 1, "last_played": "2025-01-01T00:00:00"}]  # Get play info (note: keys without "r." prefix)
        ]
        
        response = client.post(
            "/tracks/track123/play",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "play_count" in data or "message" in data
    
    @patch('main.run_query')
    def test_record_track_play_not_found(
        self, mock_query, client, auth_headers
    ):
        """Test recording play for non-existent track."""
        mock_query.return_value = None
        
        response = client.post(
            "/tracks/nonexistent/play",
            headers=auth_headers
        )
        
        assert response.status_code == 404
    
    def test_top_tracks_unauthorized(self, client):
        """Test top tracks endpoint without authentication."""
        response = client.get("/top-tracks")
        assert response.status_code in [401, 403]

