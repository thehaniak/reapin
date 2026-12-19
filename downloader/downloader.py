#!/usr/bin/env python3

import os
import sys
import shutil
import tempfile
import random
from pathlib import Path
from typing import Optional
import requests
from mutagen.id3 import ID3, TIT2, TPE1, TALB, TRCK
from mutagen.mp3 import MP3

# Add parent directory to path to import config_loader
sys.path.insert(0, str(Path(__file__).parent.parent))
from config_loader import get_downloads_dir

# Assuming TrackMetadata is defined elsewhere
class TrackMetadata:
    """TrackMetadata class - should match the one from bandcamp module"""
    def __init__(self, track_number: int, name: str, artist: str, album: str):
        self.track_number = track_number
        self.name = name
        self.artist = artist
        self.album = album

def download_from_link(link: str) -> str:
    """
    Download file from the given link and save to temporary location.

    Args:
        link: URL to download from

    Returns:
        Path to the downloaded temporary file

    Raises:
        requests.RequestException: If download fails
        IOError: If file operations fail
    """
    try:
        # Download the file
        response = requests.get(link, stream=True)
        response.raise_for_status()

        # Generate random filename for temp file
        filename = random.randint(10000, 99999)

        # Use system temp directory (cross-platform equivalent of /tmp)
        temp_dir = tempfile.gettempdir()
        file_path = os.path.join(temp_dir, f"{filename}.mp3")

        # Write content to file
        with open(file_path, 'wb') as file:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    file.write(chunk)

        return file_path

    except requests.RequestException as e:
        raise Exception(f"Failed to download file: {e}")
    except IOError as e:
        raise Exception(f"Failed to write file: {e}")

def download_cover_art(link: str, metadata: TrackMetadata) -> Path:
    """Download album artwork as cover.jpg into the album's download directory."""
    album_dir = get_downloads_dir() / metadata.artist / metadata.album
    cover_path = album_dir / "cover.jpg"
    temporary_path = None

    try:
        album_dir.mkdir(parents=True, exist_ok=True)

        with requests.get(link, stream=True) as response:
            response.raise_for_status()
            with tempfile.NamedTemporaryFile(
                dir=album_dir, suffix=".jpg", delete=False
            ) as temporary_file:
                temporary_path = Path(temporary_file.name)
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        temporary_file.write(chunk)

        os.replace(temporary_path, cover_path)
        return cover_path

    except requests.RequestException as e:
        if temporary_path and temporary_path.exists():
            temporary_path.unlink()
        raise Exception(f"Failed to download cover art: {e}")
    except IOError as e:
        if temporary_path and temporary_path.exists():
            temporary_path.unlink()
        raise Exception(f"Failed to save cover art: {e}")

def move_and_tag_file(filename: str, metadata: TrackMetadata) -> None:
    """
    Add ID3 tags to the file and move it to the appropriate directory.

    Args:
        filename: Path to the temporary downloaded file
        metadata: Track metadata to add as tags

    Raises:
        Exception: If tagging or file operations fail
    """
    try:
        old_file = Path(filename)

        # Add ID3 tags to the file
        try:
            # Load existing tags or create new ones
            audio_file = MP3(filename)
            if audio_file.tags is None:
                audio_file.add_tags()

            # Set ID3v2 tags
            audio_file.tags.add(TIT2(encoding=3, text=metadata.name))          # Title
            audio_file.tags.add(TPE1(encoding=3, text=metadata.artist))        # Artist
            audio_file.tags.add(TALB(encoding=3, text=metadata.album))         # Album
            audio_file.tags.add(TRCK(encoding=3, text=str(metadata.track_number)))  # Track number

            # Save tags
            audio_file.save()

        except Exception as e:
            raise Exception(f"Failed to add ID3 tags: {e}")

        # Determine destination directory
        file_dir = get_downloads_dir() / metadata.artist / metadata.album

        # Create directory structure
        file_dir.mkdir(parents=True, exist_ok=True)

        # Create safe filename by escaping problematic characters
        safe_filename = f"{metadata.artist} - {metadata.album} - {metadata.track_number} {metadata.name}.mp3"
        # Replace forward slashes with pipes (as in original Rust code)
        safe_filename = safe_filename.replace('/', '|')
        # Also replace other problematic characters for cross-platform compatibility
        safe_filename = safe_filename.replace('\\', '|').replace(':', '_').replace('*', '_').replace('?', '_').replace('"', "'").replace('<', '_').replace('>', '_').replace('|', '_')

        destination_path = file_dir / safe_filename

        # Copy file to destination (equivalent to fs::copy in Rust)
        shutil.copy2(old_file, destination_path)

        # Remove temporary file (equivalent to fs::remove_file in Rust)
        old_file.unlink()

    except Exception as e:
        raise Exception(f"Failed to move and tag file: {e}")

def move_and_tag_file_alternative(filename: str, metadata: TrackMetadata) -> None:
    """
    Alternative implementation using eyed3 library instead of mutagen.
    Uncomment the eyed3 import and use this function if you prefer eyed3.
    """
    # import eyed3

    try:
        old_file = Path(filename)

        # Add ID3 tags using eyed3
        audiofile = eyed3.load(filename)
        if audiofile.tag is None:
            audiofile.initTag()

        audiofile.tag.title = metadata.name
        audiofile.tag.artist = metadata.artist
        audiofile.tag.album = metadata.album
        audiofile.tag.track_num = metadata.track_number
        audiofile.tag.save()

        # Rest of the function is the same as above...
        # [Directory creation and file moving code would go here]

    except Exception as e:
        raise Exception(f"Failed to move and tag file: {e}")
