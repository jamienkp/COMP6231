#!/usr/bin/env python3
"""
Helper script to set up audio files for CDN streaming.

This script helps you add audio files to the assets/audio directory
for testing the CDN audio serving functionality.
"""

import os
import shutil
from pathlib import Path

# Path to audio assets directory
AUDIO_DIR = Path(__file__).parent / "assets" / "audio"

def setup_audio_directory():
    """Create the audio directory if it doesn't exist."""
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    print(f"✓ Audio directory ready: {AUDIO_DIR}")

def add_audio_file(source_path: str, track_id: str):
    """
    Add an audio file to the assets directory.
    
    Args:
        source_path: Path to the source audio file
        track_id: Track ID (will be used as filename)
    """
    if not os.path.exists(source_path):
        print(f"✗ Error: Source file not found: {source_path}")
        return False
    
    # Destination file
    dest_file = AUDIO_DIR / f"{track_id}.mp3"
    
    try:
        shutil.copy2(source_path, dest_file)
        print(f"✓ Added audio file: {dest_file}")
        return True
    except Exception as e:
        print(f"✗ Error copying file: {e}")
        return False

def list_audio_files():
    """List all audio files in the assets directory."""
    audio_files = list(AUDIO_DIR.glob("*.mp3"))
    
    if not audio_files:
        print("No audio files found in assets/audio/")
        return []
    
    print(f"\nFound {len(audio_files)} audio file(s):")
    for audio_file in audio_files:
        size_mb = audio_file.stat().st_size / (1024 * 1024)
        print(f"  - {audio_file.name} ({size_mb:.2f} MB)")
    
    return audio_files

if __name__ == "__main__":
    print("Audio Files Setup Script")
    print("=" * 50)
    
    setup_audio_directory()
    
    print("\nTo add an audio file, use:")
    print("  python setup_audio_files.py add <source_file> <track_id>")
    print("\nExample:")
    print("  python setup_audio_files.py add /path/to/song.mp3 29CZwqHvc8DZjTuQinsQKg")
    print("\nTo list existing files:")
    print("  python setup_audio_files.py list")
    
    import sys
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "add" and len(sys.argv) == 4:
            source = sys.argv[2]
            track_id = sys.argv[3]
            add_audio_file(source, track_id)
        elif command == "list":
            list_audio_files()
        else:
            print("\nInvalid command or arguments")

