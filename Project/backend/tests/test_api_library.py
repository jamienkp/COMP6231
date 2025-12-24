"""
Tests for library API endpoints.
"""
import pytest
from unittest.mock import patch, MagicMock


@pytest.mark.integration
@pytest.mark.api
class TestLibraryEndpoints:
    """Test library (saved tracks) endpoints."""
    
    @patch('main.run_query')
    def test_save_track_to_library(
        self, mock_query, client, auth_headers
    ):
        """Test saving a track to library."""
        # Mock track existence check
        mock_query.return_value = [{"t.TrackId": "track123", "t.TrackName": "Test Track"}]
        
        response = client.post(
            "/library/tracks/track123",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Track saved to library"
        assert data["track_id"] == "track123"
    
    @patch('main.run_query')
    def test_save_track_not_found(
        self, mock_query, client, auth_headers
    ):
        """Test saving non-existent track."""
        mock_query.return_value = None
        
        response = client.post(
            "/library/tracks/nonexistent",
            headers=auth_headers
        )
        
        assert response.status_code == 404
    
    @patch('main.run_query')
    def test_remove_track_from_library(
        self, mock_query, client, auth_headers
    ):
        """Test removing a track from library."""
        mock_query.return_value = [{"deleted": 1}]
        
        response = client.delete(
            "/library/tracks/track123",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "removed" in data["message"].lower()
    
    @patch('main.run_query')
    def test_get_library_tracks(
        self, mock_query, client, auth_headers, sample_search_results
    ):
        """Test getting user's library tracks."""
        mock_query.return_value = [
            {"result": sample_search_results[0]},
            {"result": sample_search_results[1]}
        ]
        
        response = client.get(
            "/library",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "results" in data  # API returns "results", not "tracks"
        assert len(data["results"]) == 2
    
    def test_library_endpoints_unauthorized(self, client):
        """Test library endpoints without authentication."""
        response1 = client.post("/library/tracks/track123")
        response2 = client.delete("/library/tracks/track123")
        response3 = client.get("/library")
        
        assert response1.status_code in [401, 403]
        assert response2.status_code in [401, 403]
        assert response3.status_code in [401, 403]

