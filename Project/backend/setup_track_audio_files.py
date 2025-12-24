#!/usr/bin/env python3
"""
Script to map track IDs to existing audio files in the assets/audio folder.
Creates copies of audio files named by track ID for CDN serving.
"""

import shutil
from pathlib import Path

# Base path for audio assets
AUDIO_DIR = Path(__file__).parent / "assets" / "audio"

# Track ID to audio file mapping
TRACK_MAPPING = {
    # CA-only tracks
    "3rrSM5pN1PbHlT9iARZmji": "Green Grass.mp3",
    "1MMnc0bbDCg5V316szJp2A": "Sunday Night Blues [-fi7cDnU5jk].mp3",
    "1z8x5tbskkQUezCcu9ep1c": "Washingston and Lasalle [X1k7Et063Nk].mp3",
    "2n7bXNTMTA63c55y9GEp6M": "South Robertson.mp3",
    "0hgmJ4vtxmPyli3IgbspvN": "Run Fer the Hills.mp3",
    
    # US-only tracks
    "6oYFePyXtYdnzbSTaDCJGV": "Kickin' up a Fuss [Ks3-rXg7x2s].mp3",
    "2kvoH7zCeoEY3UsKx0JgnA": "Knockin' me Down [PL0423MhZNI].mp3",
    "4tBC7BVbOmpwDVzwzPx4gM": "Come Runnin'.mp3",
    "03pfTxtW478eCPJbMFmc5o": "Doctor Doohicky.mp3",
    "23A88YCUHtgG6MlTGlA9gE": "Baby Gotta Know.mp3",
}

def setup_track_audio_files():
    """Create track ID-named copies of audio files."""
    print("Setting up audio files for tracks...")
    print("=" * 80)
    
    if not AUDIO_DIR.exists():
        print(f"✗ Audio directory not found: {AUDIO_DIR}")
        return False
    
    success_count = 0
    error_count = 0
    
    for track_id, source_filename in TRACK_MAPPING.items():
        source_file = AUDIO_DIR / source_filename
        dest_file = AUDIO_DIR / f"{track_id}.mp3"
        
        if not source_file.exists():
            print(f"✗ Source file not found: {source_file}")
            error_count += 1
            continue
        
        try:
            # Copy the file (or create symlink - using copy for portability)
            shutil.copy2(source_file, dest_file)
            file_size_mb = dest_file.stat().st_size / (1024 * 1024)
            print(f"✓ Created: {track_id}.mp3 ({file_size_mb:.2f} MB) <- {source_filename}")
            success_count += 1
        except Exception as e:
            print(f"✗ Error copying {source_filename} to {track_id}.mp3: {e}")
            error_count += 1
    
    print("=" * 80)
    print(f"✓ Successfully set up {success_count} audio files")
    if error_count > 0:
        print(f"✗ {error_count} errors occurred")
    
    return success_count > 0

if __name__ == "__main__":
    setup_track_audio_files()
    print("\n✓ Audio files are now ready for CDN streaming!")
    print(f"  Files are located in: {AUDIO_DIR}")
    print("\nYou can now test streaming by:")
    print("  1. Starting the backend server")
    print("  2. Calling GET /stream/{track_id} with authentication")
    print("  3. The response will include a CDN URL pointing to /cdn/audio/{track_id}.mp3")

