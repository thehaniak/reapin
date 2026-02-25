#!/usr/bin/env python3

import json
import requests
from bs4 import BeautifulSoup
from typing import List, Tuple
from dataclasses import dataclass

@dataclass
class TrackMetadata:
    """
    Metadata for a track from Bandcamp
    """
    name: str
    track_number: int
    artist: str
    album: str

def extract_audio_links(page_link: str) -> List[Tuple[str, TrackMetadata]]:
    """
    Extract audio download links and metadata from a Bandcamp page.

    Args:
        page_link: URL of the Bandcamp page to scrape

    Returns:
        List of tuples containing (download_url, track_metadata)

    Raises:
        requests.RequestException: If HTTP request fails
        ValueError: If parsing fails
        Exception: For other parsing errors
    """
    try:
        # Fetch the HTML page
        response = requests.get(page_link)
        response.raise_for_status()
        html_page = response.text

        # Parse the HTML document
        soup = BeautifulSoup(html_page, 'html.parser')

        # Find the script element with data-tralbum attribute
        script_element = soup.find('script', {'data-tralbum': True})

        if script_element is None:
            raise ValueError("Could not find script element with data-tralbum attribute - parsing failed")

        # Get the data-tralbum attribute value
        tralbum_data = script_element.get('data-tralbum')

        if not tralbum_data:
            raise ValueError("data-tralbum attribute is empty")

        # Parse the JSON data
        try:
            data = json.loads(tralbum_data.strip())
        except json.JSONDecodeError as e:
            raise ValueError(f"Failed to parse JSON data: {e}")

        # Extract artist and album information
        artist = data.get('artist', '')
        album_title = data.get('current', {}).get('title', '')

        # Extract track information
        trackinfo = data.get('trackinfo', [])

        if not trackinfo:
            raise ValueError("No track information found")

        links = []

        for track in trackinfo:
            # Extract download URL (mp3-128 format)
            file_info = track.get('file', {})
            download_url = file_info.get('mp3-128', '')

            if not download_url:
                # Skip tracks without download links
                continue

            # Extract track metadata
            track_title = track.get('title', '')
            track_num_str = track.get('track_num', '0')

            # Convert track number to integer
            try:
                track_number = int(track_num_str)
            except (ValueError, TypeError):
                track_number = 0

            # Create TrackMetadata object
            metadata = TrackMetadata(
                name=track_title,
                track_number=track_number,
                artist=artist,
                album=album_title
            )

            links.append((download_url, metadata))

        if not links:
            raise ValueError("No downloadable tracks found")

        return links

    except requests.RequestException as e:
        raise Exception(f"Failed to fetch page: {e}")
    except (ValueError, KeyError) as e:
        raise Exception(f"Parsing failed: {e}")
    except Exception as e:
        raise Exception(f"Unexpected error during extraction: {e}")

def extract_audio_links_alternative(page_link: str) -> List[Tuple[str, TrackMetadata]]:
    """
    Alternative implementation using lxml for faster parsing.
    Requires: pip install lxml

    This version more closely mimics the Rust scraper library approach.
    """
    try:
        from lxml import html as lxml_html

        # Fetch the HTML page
        response = requests.get(page_link)
        response.raise_for_status()
        html_page = response.text

        # Parse the HTML document with lxml
        dom = lxml_html.fromstring(html_page)

        # Find script elements with data-tralbum attribute using XPath
        script_elements = dom.xpath('//script[@data-tralbum]')

        if not script_elements:
            raise ValueError("Could not find script element with data-tralbum attribute")

        element = script_elements[0]
        tralbum_data = element.get('data-tralbum')

        if not tralbum_data:
            raise ValueError("data-tralbum attribute is empty")

        # Parse JSON and extract data (same as above)
        data = json.loads(tralbum_data.strip())
        artist = data.get('artist', '')
        album_title = data.get('current', {}).get('title', '')
        trackinfo = data.get('trackinfo', [])

        links = []
        for track in trackinfo:
            file_info = track.get('file', {})
            download_url = file_info.get('mp3-128', '')

            if not download_url:
                continue

            track_title = track.get('title', '')
            track_number = int(track.get('track_num', 0))

            metadata = TrackMetadata(
                name=track_title,
                track_number=track_number,
                artist=artist,
                album=album_title
            )

            links.append((download_url, metadata))

        return links

    except ImportError:
        raise Exception("lxml not installed. Install with: pip install lxml")
    except Exception as e:
        raise Exception(f"Failed to extract audio links: {e}")

# Example usage and testing
if __name__ == "__main__":
    # Test the function (replace with actual Bandcamp URL)
    test_url = "https://example.bandcamp.com/album/test-album"

    try:
        links = extract_audio_links(test_url)
        print(f"Found {len(links)} tracks:")

        for url, metadata in links:
            print(f"  Track {metadata.track_number}: {metadata.name}")
            print(f"    Artist: {metadata.artist}")
            print(f"    Album: {metadata.album}")
            print(f"    URL: {url[:50]}...")
            print()

    except Exception as e:
        print(f"Error: {e}")