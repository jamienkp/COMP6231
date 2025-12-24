"""
Tests for CDN service component.
"""
import pytest
from cdn_service import MockCDNService, generate_streaming_url, get_cdn_service


@pytest.mark.unit
@pytest.mark.cdn
class TestMockCDNService:
    """Test MockCDNService class."""
    
    def test_cdn_service_initialization(self):
        """Test CDN service initialization."""
        service = MockCDNService()
        assert service is not None
        assert hasattr(service, 'CDN_DOMAINS')
        assert hasattr(service, 'CDN_PATH_PREFIX')
    
    def test_select_edge_node_ca(self):
        """Test edge node selection for CA region."""
        service = MockCDNService()
        edge_node = service.select_edge_node("CA")
        assert edge_node in service.CDN_DOMAINS["CA"]
    
    def test_select_edge_node_us(self):
        """Test edge node selection for US region."""
        service = MockCDNService()
        edge_node = service.select_edge_node("US")
        assert edge_node in service.CDN_DOMAINS["US"]
    
    def test_select_edge_node_default(self):
        """Test edge node selection for unknown region."""
        service = MockCDNService()
        edge_node = service.select_edge_node("UK")
        assert edge_node in service.CDN_DOMAINS["default"]
    
    def test_select_edge_node_consistency(self):
        """Test that same region returns consistent edge node."""
        service = MockCDNService()
        edge_node1 = service.select_edge_node("CA")
        edge_node2 = service.select_edge_node("CA")
        assert edge_node1 == edge_node2
    
    def test_generate_cdn_url(self):
        """Test CDN URL generation."""
        service = MockCDNService()
        result = service.generate_cdn_url(
            track_id="test123",
            region_code="CA",
            username="testuser",
            format="mp3",
            bitrate="320kbps"
        )
        
        assert "cdn_url" in result
        assert "edge_node" in result
        assert "region" in result
        assert "format" in result
        assert "bitrate" in result
        assert "expires_at" in result
        assert "token" in result
        
        assert result["region"] == "CA"
        assert result["format"] == "mp3"
        assert result["bitrate"] == "320kbps"
        assert "test123" in result["cdn_url"]
        assert result["edge_node"] in service.CDN_DOMAINS["CA"]
    
    def test_generate_cdn_url_different_regions(self):
        """Test CDN URL generation for different regions."""
        service = MockCDNService()
        result_ca = service.generate_cdn_url("test123", "CA", "user")
        result_us = service.generate_cdn_url("test123", "US", "user")
        
        assert result_ca["edge_node"] != result_us["edge_node"]
        assert result_ca["region"] == "CA"
        assert result_us["region"] == "US"
    
    def test_get_cdn_metadata(self):
        """Test CDN metadata retrieval."""
        service = MockCDNService()
        metadata = service.get_cdn_metadata("test123", "CA")
        
        assert "track_id" in metadata
        assert "edge_node" in metadata
        assert "region" in metadata
        assert "available_formats" in metadata
        assert "available_bitrates" in metadata
        assert metadata["track_id"] == "test123"
        assert metadata["region"] == "CA"


@pytest.mark.unit
@pytest.mark.cdn
class TestCDNServiceFunctions:
    """Test CDN service convenience functions."""
    
    def test_get_cdn_service(self):
        """Test getting CDN service instance."""
        service1 = get_cdn_service()
        service2 = get_cdn_service()
        # Should return the same instance (singleton)
        assert service1 is service2
    
    def test_generate_streaming_url_function(self):
        """Test generate_streaming_url convenience function."""
        result = generate_streaming_url(
            track_id="test123",
            region_code="CA",
            username="testuser"
        )
        
        assert "cdn_url" in result
        assert "edge_node" in result
        assert result["region"] == "CA"

