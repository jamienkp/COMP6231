# CDN Audio Serving

This feature implements local audio file serving through a CDN endpoint, allowing the streaming service to serve actual MP3 files instead of mock URLs.

## Overview

The CDN audio serving system consists of:

1. **Audio Assets Directory** (`backend/assets/audio/`)
   - Stores MP3 files named by track ID
   - Example: `29CZwqHvc8DZjTuQinsQKg.mp3`

2. **CDN Endpoint** (`/cdn/audio/{track_id}.mp3`)
   - Serves audio files from the assets directory
   - Supports HTTP Range requests for streaming
   - Returns 404 if file doesn't exist

3. **Updated Streaming Endpoint** (`/stream/{track_id}`)
   - Checks if audio file exists for the track
   - Returns actual CDN URL if file exists
   - Falls back to mock CDN URL if file doesn't exist

## Setup

### 1. Add Audio Files

Place MP3 files in `backend/assets/audio/` directory, named using the track's `TrackId`:

```bash
# Example: For track ID "29CZwqHvc8DZjTuQinsQKg"
cp /path/to/song.mp3 backend/assets/audio/29CZwqHvc8DZjTuQinsQKg.mp3
```

Or use the helper script:

```bash
python setup_audio_files.py add /path/to/song.mp3 29CZwqHvc8DZjTuQinsQKg
```

### 2. List Audio Files

```bash
python setup_audio_files.py list
```

## API Endpoints

### GET `/cdn/audio/{track_id}.mp3`

Serves audio files with support for HTTP Range requests.

**Parameters:**
- `track_id`: Track ID (filename without .mp3 extension)

**Response:**
- `200 OK`: Full file or partial content (206)
- `404 Not Found`: Audio file doesn't exist
- `416 Range Not Satisfiable`: Invalid range request

**Headers:**
- `Accept-Ranges: bytes`
- `Content-Type: audio/mpeg`
- `Content-Range: bytes start-end/total` (for partial content)

**Example:**
```bash
curl -H "Range: bytes=0-1023" http://localhost:8000/cdn/audio/29CZwqHvc8DZjTuQinsQKg.mp3
```

### GET `/stream/{track_id}` (Updated)

Returns streaming URL for a track. Now checks for actual audio files first.

**Response (with audio file):**
```json
{
  "track_id": "29CZwqHvc8DZjTuQinsQKg",
  "track_name": "Home Stretch",
  "artist_name": "Aaron Kaplan",
  "album_name": "The Moonshine Music Co: New Orleans Brass",
  "streaming_url": "http://localhost:8000/cdn/audio/29CZwqHvc8DZjTuQinsQKg.mp3",
  "cdn_edge_node": "local-cdn",
  "region": "CA",
  "format": "mp3",
  "bitrate": "320kbps",
  "message": "CDN streaming URL generated. Audio file available for streaming."
}
```

**Response (without audio file - fallback to mock):**
```json
{
  "track_id": "29CZwqHvc8DZjTuQinsQKg",
  "streaming_url": "https://cdn-ca-01.streaming-service.com/v1/stream/ca/29CZwqHvc8DZjTuQinsQKg.mp3?token=...",
  "message": "CDN streaming URL generated. Audio file not found, using mock URL."
}
```

## Features

### HTTP Range Request Support

The CDN endpoint supports HTTP Range requests, enabling:
- **Seeking**: Users can jump to any position in the audio
- **Progressive Download**: Browsers can request specific byte ranges
- **Bandwidth Efficiency**: Only requested portions are transferred

**Example Range Request:**
```
GET /cdn/audio/track123.mp3 HTTP/1.1
Range: bytes=0-1023
```

**Response:**
```
HTTP/1.1 206 Partial Content
Content-Range: bytes 0-1023/5242880
Content-Length: 1024
Content-Type: audio/mpeg
```

### Automatic Fallback

If an audio file doesn't exist for a track:
- The `/stream/{track_id}` endpoint falls back to the mock CDN URL
- No errors are thrown - the system gracefully handles missing files
- Frontend can still attempt to play using preview URLs

## Testing

### Test CDN Endpoint Directly

```bash
# Full file
curl http://localhost:8000/cdn/audio/29CZwqHvc8DZjTuQinsQKg.mp3 -o test.mp3

# Range request (first 1KB)
curl -H "Range: bytes=0-1023" http://localhost:8000/cdn/audio/29CZwqHvc8DZjTuQinsQKg.mp3 -o test_partial.mp3
```

### Test Streaming Endpoint

```bash
# Get streaming URL (requires authentication)
curl -H "Authorization: Bearer YOUR_TOKEN" \
  http://localhost:8000/stream/29CZwqHvc8DZjTuQinsQKg
```

### Test in Frontend

1. Add an audio file for a track
2. Play the track from the frontend
3. The audio player should stream from the CDN endpoint
4. Check browser network tab to see Range requests

## File Structure

```
backend/
├── assets/
│   └── audio/
│       ├── README.md
│       ├── .gitkeep
│       └── {track_id}.mp3  # Audio files (gitignored)
├── setup_audio_files.py   # Helper script
└── main.py                # CDN endpoint implementation
```

## Notes

- Audio files are gitignored (see `.gitignore`)
- Only MP3 format is currently supported
- Files are served directly (no caching headers by default)
- Range requests are required for proper streaming behavior
- The CDN endpoint doesn't require authentication (public CDN simulation)

## Future Enhancements

- Support for multiple audio formats (FLAC, AAC)
- CDN caching headers (Cache-Control, ETag)
- Multiple bitrate support
- Audio file validation
- Automatic audio file discovery from database

