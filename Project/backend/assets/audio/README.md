# Audio Assets

This directory contains audio files for CDN streaming.

## File Naming Convention

Audio files should be named using the track ID from the database:
- Format: `{track_id}.mp3`
- Example: `29CZwqHvc8DZjTuQinsQKg.mp3`

## Adding Audio Files

1. Place MP3 files in this directory
2. Name them using the track's `TrackId` from Neo4j
3. Supported formats: MP3 (recommended), FLAC, AAC

## Sample Files

For testing purposes, you can:
- Use royalty-free music samples
- Create short test audio files
- Use placeholder files (the CDN will return 404 if file doesn't exist)

## Notes

- Files are served directly by the FastAPI CDN endpoint
- Range requests are supported for streaming
- Files are not cached by default (can be configured)

