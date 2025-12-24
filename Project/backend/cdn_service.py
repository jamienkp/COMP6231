"""
Mock CDN Service Component

Simulates a Content Delivery Network (CDN) for streaming audio files.
Generates realistic CDN URLs with edge node selection, region-based routing,
and proper CDN structure without requiring actual audio files.
"""

import hashlib
import urllib.parse
from datetime import datetime
from typing import Optional, Dict, Any


class MockCDNService:
    """
    Mock CDN service that generates realistic CDN URLs for audio streaming.
    Simulates edge node selection, region-based routing, and CDN structure.
    """
    
    # CDN base domains (simulating different CDN providers)
    CDN_DOMAINS = {
        "CA": [
            "cdn-ca-01.streaming-service.com",
            "cdn-ca-02.streaming-service.com",
            "edge-toronto.streaming-service.com",
            "edge-vancouver.streaming-service.com"
        ],
        "US": [
            "cdn-us-01.streaming-service.com",
            "cdn-us-02.streaming-service.com",
            "edge-nyc.streaming-service.com",
            "edge-la.streaming-service.com",
            "edge-chicago.streaming-service.com"
        ],
        "default": [
            "cdn-global-01.streaming-service.com",
            "cdn-global-02.streaming-service.com"
        ]
    }
    
    # CDN path structure
    CDN_PATH_PREFIX = "/v1/stream"
    
    def __init__(self):
        """Initialize the mock CDN service."""
        pass
    
    def select_edge_node(self, region_code: str) -> str:
        """
        Select an edge node based on user region for optimal latency.
        
        Args:
            region_code: User's region code (e.g., "CA", "US")
            
        Returns:
            Selected CDN domain/edge node
        """
        region_code_upper = region_code.upper()
        
        # Get region-specific edge nodes
        edge_nodes = self.CDN_DOMAINS.get(region_code_upper, self.CDN_DOMAINS["default"])
        
        # Use track_id hash to consistently select the same edge node for the same track
        # This simulates CDN routing logic
        node_index = hash(region_code_upper) % len(edge_nodes)
        
        return edge_nodes[node_index]
    
    def generate_cdn_url(
        self,
        track_id: str,
        region_code: str,
        username: str,
        format: str = "mp3",
        bitrate: str = "320kbps"
    ) -> Dict[str, Any]:
        """
        Generate a realistic CDN URL for streaming a track.
        
        Args:
            track_id: Unique track identifier
            region_code: User's region code
            username: Username for authentication/tracking
            format: Audio format (mp3, flac, etc.)
            bitrate: Audio bitrate
            
        Returns:
            Dictionary containing CDN URL and metadata
        """
        # Select optimal edge node based on region
        edge_node = self.select_edge_node(region_code)
        
        # Generate secure token (simulating CDN authentication)
        timestamp = int(datetime.now().timestamp())
        token_data = f"{track_id}:{username}:{timestamp}:{region_code}"
        secure_token = hashlib.sha256(token_data.encode()).hexdigest()[:32]
        
        # Build CDN path
        # Format: /v1/stream/{region}/{track_id}.{format}
        cdn_path = f"{self.CDN_PATH_PREFIX}/{region_code.lower()}/{track_id}.{format}"
        
        # Build query parameters
        query_params = {
            "token": secure_token,
            "ts": str(timestamp),
            "user": urllib.parse.quote(username),
            "region": region_code,
            "format": format,
            "bitrate": bitrate,
            "expires": str(timestamp + 3600)  # 1 hour expiration
        }
        
        # Construct full CDN URL
        query_string = urllib.parse.urlencode(query_params)
        cdn_url = f"https://{edge_node}{cdn_path}?{query_string}"
        
        return {
            "cdn_url": cdn_url,
            "edge_node": edge_node,
            "region": region_code,
            "format": format,
            "bitrate": bitrate,
            "expires_at": timestamp + 3600,
            "token": secure_token
        }
    
    def get_cdn_metadata(self, track_id: str, region_code: str) -> Dict[str, Any]:
        """
        Get CDN metadata for a track (simulating CDN API response).
        
        Args:
            track_id: Unique track identifier
            region_code: User's region code
            
        Returns:
            CDN metadata including available formats, bitrates, etc.
        """
        edge_node = self.select_edge_node(region_code)
        
        return {
            "track_id": track_id,
            "edge_node": edge_node,
            "region": region_code,
            "available_formats": ["mp3", "flac", "aac"],
            "available_bitrates": ["128kbps", "256kbps", "320kbps"],
            "cdn_provider": "streaming-service-cdn",
            "cache_status": "HIT",  # Simulating cache hit
            "latency_ms": 45,  # Simulated latency
            "bandwidth_mbps": 100  # Simulated bandwidth
        }


# Global CDN service instance
_cdn_service: Optional[MockCDNService] = None


def get_cdn_service() -> MockCDNService:
    """
    Get or create the global CDN service instance.
    
    Returns:
        MockCDNService instance
    """
    global _cdn_service
    if _cdn_service is None:
        _cdn_service = MockCDNService()
    return _cdn_service


def generate_streaming_url(
    track_id: str,
    region_code: str,
    username: str,
    format: str = "mp3",
    bitrate: str = "320kbps"
) -> Dict[str, Any]:
    """
    Convenience function to generate a CDN streaming URL.
    
    Args:
        track_id: Unique track identifier
        region_code: User's region code
        username: Username for authentication
        format: Audio format
        bitrate: Audio bitrate
        
    Returns:
        Dictionary containing CDN URL and metadata
    """
    cdn_service = get_cdn_service()
    return cdn_service.generate_cdn_url(track_id, region_code, username, format, bitrate)

