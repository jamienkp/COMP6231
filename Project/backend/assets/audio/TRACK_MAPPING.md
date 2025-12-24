# Track ID to Audio File Mapping

This document maps track IDs to their corresponding audio files for CDN streaming.

## CA-Only Tracks (5 tracks)

| Track ID | Track Name | Artist | Audio File |
|----------|------------|--------|------------|
| `3rrSM5pN1PbHlT9iARZmji` | Green Grass | Aaron Kaplan | `3rrSM5pN1PbHlT9iARZmji.mp3` |
| `1MMnc0bbDCg5V316szJp2A` | Sunday Night Blues | Aaron Kaplan | `1MMnc0bbDCg5V316szJp2A.mp3` |
| `1z8x5tbskkQUezCcu9ep1c` | Washingston and Lasalle | Aaron Kaplan | `1z8x5tbskkQUezCcu9ep1c.mp3` |
| `2n7bXNTMTA63c55y9GEp6M` | South Robertson | Aaron Kaplan | `2n7bXNTMTA63c55y9GEp6M.mp3` |
| `0hgmJ4vtxmPyli3IgbspvN` | Run Fer the Hills | Aaron Kaplan | `0hgmJ4vtxmPyli3IgbspvN.mp3` |

## US-Only Tracks (5 tracks)

| Track ID | Track Name | Artist | Audio File |
|----------|------------|--------|------------|
| `6oYFePyXtYdnzbSTaDCJGV` | Kickin' up a Fuss | Aaron Kaplan | `6oYFePyXtYdnzbSTaDCJGV.mp3` |
| `2kvoH7zCeoEY3UsKx0JgnA` | Knockin' me Down | Aaron Kaplan | `2kvoH7zCeoEY3UsKx0JgnA.mp3` |
| `4tBC7BVbOmpwDVzwzPx4gM` | Come Runnin' | Aaron Kaplan | `4tBC7BVbOmpwDVzwzPx4gM.mp3` |
| `03pfTxtW478eCPJbMFmc5o` | Doctor Doohicky | Aaron Kaplan | `03pfTxtW478eCPJbMFmc5o.mp3` |
| `23A88YCUHtgG6MlTGlA9gE` | Baby Gotta Know | Aaron Kaplan | `23A88YCUHtgG6MlTGlA9gE.mp3` |

## How It Works

1. When a user requests `/stream/{track_id}`, the backend checks if an audio file exists for that track ID.
2. If the file exists in `backend/assets/audio/{track_id}.mp3`, it returns a CDN URL: `http://localhost:8000/cdn/audio/{track_id}.mp3`
3. The frontend can then stream the audio from this CDN endpoint.
4. The CDN endpoint supports HTTP Range requests for proper audio streaming.

## Testing

To test a track:
1. Start the backend server: `uvicorn main:app --reload`
2. Authenticate and get a token
3. Call `GET /stream/{track_id}` with the track ID from above
4. The response will include `streaming_url` pointing to the CDN endpoint
5. The frontend audio player can use this URL to play the track

## Notes

- All tracks are by Aaron Kaplan
- CA users can only stream CA-only tracks
- US users can only stream US-only tracks
- Tracks with `AllowedRegions = "CA,US"` are available to both regions

