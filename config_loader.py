"""Configuration module for reapin."""

import configparser
from pathlib import Path
import yaml

# Find the config file - look in the same directory as this module, or at the repo root
CONFIG_FILE = Path(__file__).parent / "reapin.conf"

def load_config():
    """Load configuration from reapin.conf."""
    config = configparser.ConfigParser()
    config.read(CONFIG_FILE)
    return config

def get_downloads_dir() -> Path:
    """Get the downloads directory path."""
    config = load_config()
    return Path(config.get("paths", "downloads_dir", fallback="/opt/reapin/downloads"))

def get_import_dir() -> Path:
    """Get the import directory path."""
    config = load_config()
    return Path(config.get("paths", "import_dir", fallback="/opt/reapin/import"))

def get_config_dir() -> Path:
    """Get the config directory path."""
    config = load_config()
    return Path(config.get("paths", "config_dir", fallback="/opt/reapin/config"))

def get_beets_config_file() -> Path:
    """Get the beets config file path."""
    config = load_config()
    return Path(config.get("beets", "config_file", fallback="/opt/reapin/config/beets/config.yaml"))

def get_beets_extra_params() -> str:
    """Get the beets extra parameters."""
    config = load_config()
    return config.get("beets", "extra_params", fallback="")

def get_beets_database() -> Path:
    """Get the beets database file path from the beets config."""
    beets_config_path = get_beets_config_file()
    try:
        with open(beets_config_path, 'r') as f:
            config = yaml.safe_load(f)
            # Extract library path from import section
            if config and 'import' in config and 'library' in config['import']:
                return Path(config['import']['library'])
    except Exception:
        pass
    # Fallback to default path
    return Path("/opt/reapin/data/musiclibrary.db")
