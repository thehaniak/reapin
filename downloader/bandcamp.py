#!/usr/bin/env python3

import json
import re
import requests
from bs4 import BeautifulSoup
from typing import List, Optional, Tuple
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

def extract_album_data(
    page_link: str,
) -> Tuple[List[Tuple[str, TrackMetadata]], Optional[str]]:
    """
    Extract audio download links, metadata, and cover art URL from a Bandcamp page.

    Args:
        page_link: URL of the Bandcamp page to scrape

    Returns:
        A tuple containing (download links with track metadata, cover art URL)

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

        # Extract artist, album, and cover art information
        artist = data.get('artist', '')
        current = data.get('current', {})
        album_title = current.get('title', '')

        # Bandcamp links the default cover image to its full-size version.
        cover_element = soup.find(id='tralbumArt')
        if cover_element and cover_element.name == 'img':
            cover_link = cover_element.find_parent('a', href=True)
        else:
            cover_link = cover_element.find('a', href=True) if cover_element else None
        if cover_link:
            cover_art_url = cover_link.get('href')
        else:
            cover_art_url = None

        art_id = current.get('art_id') or data.get('art_id')
        if not cover_art_url and art_id:
            art_id = str(art_id)
            if not art_id.startswith('a'):
                art_id = f'a{int(art_id):010d}'
            cover_art_url = f"https://f4.bcbits.com/img/{art_id}_10.jpg"
        elif not cover_art_url:
            image_element = soup.find('meta', {'property': 'og:image'})
            if image_element:
                cover_art_url = image_element.get('content')
                if cover_art_url:
                    cover_art_url = re.sub(
                        r'_\d+(?=\.[a-zA-Z0-9]+(?:\?.*)?$)',
                        '_10',
                        cover_art_url,
                    )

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

        return links, cover_art_url

    except requests.RequestException as e:
        raise Exception(f"Failed to fetch page: {e}")
    except (ValueError, KeyError) as e:
        raise Exception(f"Parsing failed: {e}")
    except Exception as e:
        raise Exception(f"Unexpected error during extraction: {e}")

def extract_audio_links(page_link: str) -> List[Tuple[str, TrackMetadata]]:
    """Extract audio download links and metadata from a Bandcamp page."""
    links, _ = extract_album_data(page_link)
    return links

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