"""
Tests for search API endpoints.
"""
import pytest
from unittest.mock import patch, MagicMock


@pytest.mark.integration
@pytest.mark.api
class TestSearchEndpoint:
    """Test search music endpoint."""
    
    @patch('main.get_cached_search_results')
    @patch('main.run_query')
    @patch('main.cache_search_results')
    def test_search_success(
        self, mock_cache, mock_query, mock_cached_results,
        client, auth_headers, sample_search_results
    ):
        """Test successful search."""
        # Mock cached results (cache miss)
        mock_cached_results.return_value = None
        
        # Mock Neo4j query
        mock_query.return_value = [
            {"result": sample_search_results[0]},
            {"result": sample_search_results[1]}
        ]
        
        response = client.get(
            "/search?q=test",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "query" in data
        assert "count" in data
        assert "results" in data
        assert data["query"] == "test"
        assert data["count"] == 2
        assert len(data["results"]) == 2
    
    @patch('main.get_cached_search_results')
    def test_search_cached_results(
        self, mock_cached_results, client, auth_headers, sample_search_results
    ):
        """Test search with cached results."""
        mock_cached_results.return_value = sample_search_results
        
        response = client.get(
            "/search?q=test",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 2
    
    @patch('main.get_cached_search_results')
    @patch('main.run_query')
    def test_search_no_results(
        self, mock_query, mock_cached_results, client, auth_headers
    ):
        """Test search with no results."""
        mock_cached_results.return_value = None
        mock_query.return_value = []
        
        response = client.get(
            "/search?q=nonexistent",
            headers=auth_headers
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["count"] == 0
        assert len(data["results"]) == 0
    
    def test_search_unauthorized(self, client):
        """Test search without authentication."""
        response = client.get("/search?q=test")
        
        assert response.status_code == 401 or response.status_code == 403
    
    @patch('main.get_cached_search_results')
    @patch('main.run_query')
    def test_search_empty_query(
        self, mock_query, mock_cached_results, client, auth_headers
    ):
        """Test search with empty query."""
        mock_cached_results.return_value = None
        mock_query.return_value = []
        
        response = client.get(
            "/search?q=",
            headers=auth_headers
        )
        
        # API returns 400 for empty query
        assert response.status_code == 400

