"""
Tests for collections API endpoints.
"""
import pytest
from unittest.mock import patch, MagicMock


@pytest.mark.integration
@pytest.mark.api
class TestCollectionsEndpoints:
    """Test collections (genre-based) endpoints."""
    
    @patch('main.run_query')
    def test_get_collections(
        self, mock_query, client, auth_headers
    ):
        """Test getting available collections."""
        mock_query.return_value = [
            {"genre_name": "rock"},
            {"genre_name": "pop"},
            {"genre_name": "jazz"}
        ]
        
        response = client.get(
            "/collections",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "genres" in data  # API returns "genres", not "collections"
        assert len(data["genres"]) == 3
    
    @patch('main.get_cached_collection')
    @patch('main.run_query')
    def test_get_collection_by_genre(
        self, mock_query, mock_cached, client, auth_headers, sample_search_results
    ):
        """Test getting tracks by genre."""
        mock_cached.return_value = None
        mock_query.return_value = [
            {"result": sample_search_results[0]},
            {"result": sample_search_results[1]}
        ]
        
        response = client.get(
            "/collections/rock",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "genre" in data
        assert "results" in data  # API returns "results", not "tracks"
        assert data["genre"] == "rock"
        assert len(data["results"]) == 2
    
    @patch('main.get_cached_collection')
    @patch('main.run_query')
    def test_get_collection_not_found(
        self, mock_query, mock_cached, client, auth_headers
    ):
        """Test getting collection for non-existent genre."""
        mock_cached.return_value = None
        mock_query.return_value = []
        
        response = client.get(
            "/collections/nonexistent",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 0
    
    def test_collections_unauthorized(self, client):
        """Test collections endpoints without authentication."""
        response1 = client.get("/collections")
        response2 = client.get("/collections/rock")
        
        assert response1.status_code in [401, 403]
        assert response2.status_code in [401, 403]

