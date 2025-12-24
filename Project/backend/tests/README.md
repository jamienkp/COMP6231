# Testing Guide

This directory contains comprehensive tests for the streaming service backend.

## Test Structure

```
tests/
├── __init__.py
├── conftest.py              # Pytest fixtures and configuration
├── test_auth.py             # Authentication utilities tests
├── test_cdn_service.py      # CDN service tests
├── test_redis_client.py     # Redis client tests
├── test_api_auth.py         # Authentication API tests
├── test_api_search.py       # Search API tests
├── test_api_streaming.py    # Streaming API tests
├── test_api_library.py      # Library API tests
├── test_api_top_tracks.py   # Top tracks API tests
└── test_api_collections.py  # Collections API tests
```

## Running Tests

### Install Dependencies

```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

### Run All Tests

```bash
pytest
```

### Run Specific Test Categories

```bash
# Unit tests only
pytest -m unit

# Integration tests only
pytest -m integration

# API tests only
pytest -m api

# CDN service tests
pytest -m cdn

# Redis tests
pytest -m redis

# Authentication tests
pytest -m auth
```

### Run Specific Test File

```bash
pytest tests/test_api_streaming.py
```

### Run with Coverage

```bash
pytest --cov=. --cov-report=html
```

Coverage report will be generated in `htmlcov/index.html`

### Run with Verbose Output

```bash
pytest -v
```

## Test Markers

Tests are organized using pytest markers:

- `@pytest.mark.unit` - Unit tests for individual components
- `@pytest.mark.integration` - Integration tests for API endpoints
- `@pytest.mark.api` - API endpoint tests
- `@pytest.mark.cdn` - CDN service tests
- `@pytest.mark.redis` - Redis client tests
- `@pytest.mark.auth` - Authentication tests

## Test Fixtures

Common fixtures available in `conftest.py`:

- `client` - FastAPI test client
- `mock_user` - Mock user object
- `auth_token` - Authentication token
- `auth_headers` - Authorization headers
- `mock_neo4j_query` - Mock Neo4j query execution
- `mock_redis_client` - Mock Redis client
- `sample_track_data` - Sample track data
- `sample_search_results` - Sample search results
- `mock_cdn_service` - Mock CDN service

## Environment Variables

Tests use environment variables for configuration. Set these if needed:

```bash
export NEO4J_URI="neo4j://localhost:7687"
export NEO4J_USER="neo4j"
export NEO4J_PASSWORD="password"
export REDIS_HOST="localhost"
export REDIS_PORT="6379"
export SECRET_KEY="test-secret-key"
```

## Mocking

Tests use mocking extensively to avoid dependencies on:
- Neo4j database (mocked with `mock_neo4j_query`)
- Redis server (mocked with `mock_redis_client`)
- External services

This allows tests to run quickly without requiring actual database/Redis connections.

## Writing New Tests

1. Create a new test file in `tests/` directory
2. Import necessary fixtures from `conftest.py`
3. Use appropriate pytest markers
4. Follow the existing test structure

Example:

```python
import pytest
from unittest.mock import patch

@pytest.mark.integration
@pytest.mark.api
class TestNewEndpoint:
    """Test new endpoint."""
    
    def test_new_endpoint_success(self, client, auth_headers):
        """Test successful request."""
        response = client.get("/new-endpoint", headers=auth_headers)
        assert response.status_code == 200
```

## Continuous Integration

Tests can be integrated into CI/CD pipelines:

```yaml
# Example GitHub Actions
- name: Run tests
  run: |
    cd backend
    pip install -r requirements.txt
    pytest --cov=. --cov-report=xml
```

