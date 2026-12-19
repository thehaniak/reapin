# Reapin 🎵

A web-based music downloader and library manager with a modern, intuitive interface. Reapin automates the process of downloading music from URLs, organizing it using [Beets](https://beets.io/), and managing your personal music library.

## Features

- **URL-Based Downloads**: Paste a URL and download music directly from the web
- **Tree View Browsing**:
  - **List Downloads**: View downloaded files organized in a tree structure with file counts
  - **View Library**: Browse your imported and organized music collection
- **Automated Music Import**: Automatically tag and organize downloaded music using Beets
- **Library Management**: Delete downloads or reset your entire music database
- **Persistent Storage**: All data persists on your host filesystem via Docker volumes
- **Streaming Output**: Real-time console output for download and import operations
- **Dark Modern UI**: Clean, responsive web interface with real-time status indicators

## Tech Stack

- **Backend**: FastAPI (Python)
- **Frontend**: HTML5 + Vanilla JavaScript
- **Music Tagging**: Beets
- **Containerization**: Docker & Docker Compose
- **Database**: SQLite (music library metadata)

## How It Works

1. **Download**: Users paste a music URL into the web interface. The app executes a downloader script that fetches the audio file
2. **Organize**: Downloaded files are stored in `/opt/reapin/downloads`
3. **Import**: Beets scans the downloads folder, tags the music with metadata, and imports it to `/opt/reapin/import`
4. **Manage**: View your library at any time, check file counts, and delete downloads as needed
5. **Persist**: Everything is stored on the host filesystem through Docker volumes

## Directory Structure

```
/opt/reapin/
├── downloads/      # Raw downloaded files
├── import/         # Imported and organized music library
└── data/           # Persistent data (musiclibrary.db)
```

## Installation & Setup

### Prerequisites
- Docker & Docker Compose installed on your system

### Steps

1. Clone the repository:
   ```bash
   git clone https://github.com/thehaniak/reapin.git
   cd reapin
   ```

2. Build and start the container:
   ```bash
   docker-compose up -d --build
   ```

3. Access the web interface:
   ```
   http://localhost:5000
   ```

## Usage

### Downloading Music
1. Copy a music URL (supports various formats depending on your downloader)
2. Paste it into the URL input field
3. Click **Download →**
4. Watch the real-time console output as the download progresses
5. Bandcamp album downloads include the cover art as `cover.jpg` in the album folder

### Viewing Your Library
- **List Downloads** - See all downloaded but not yet imported files
- **View Library** - Browse your organized music library with file counts per artist/album

### Importing to Library
1. After downloads are complete, click **Import**
2. Beets will tag and organize the music automatically
3. Files move from downloads to the imports directory
4. Watch the import console for any tagging conflicts or issues

### Cleaning Up

**Delete Downloads**
- Click **Delete Downloads** to remove all files from the downloads folder
- Useful when you've imported everything and want to free up space
- Requires confirmation before deletion

**Delete Database**
- Click **Delete Database** to reset your music library completely
- This deletes the SQLite database file (`musiclibrary.db`), removing all library metadata
- Use this when you want to start fresh with a clean library
- Requires confirmation before deletion
- Note: This does NOT delete your actual music files in the import directory, only the library metadata

## Configuration

### Beets Configuration
Edit `config.yaml` to customize Beets behavior:
- Set `default_action` to control how conflicts are handled
- Adjust duplicate handling with `duplicate_action`
- Modify import behavior with other Beets settings

### Database
The music library database is stored at `./reapin-data/musiclibrary.db` on your host system.

## Architecture

```
┌─────────────────────────────────────┐
│      Web Browser (Port 5000)        │
│    Modern Dark UI with Controls     │
└──────────────┬──────────────────────┘
               │
               ├─── Download ─────────────────────┐
               ├─── Import (Beets) ────────────────┤
               ├─── List Downloads ────────────────┼──> FastAPI Backend
               ├─── View Library ──────────────────┤
               ├─── Delete Downloads ──────────────┤
               └─── Delete Database ───────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    │               │               │
                ┌───────┐  ┌──────────────┐  ┌──────────────┐
                │ Music │  │   Beets      │  │   SQLite DB  │
                │ Files │  │   Tagger     │  │   (Library)  │
                └───────┘  └──────────────┘  └──────────────┘
```

## Volume Mappings

- `./reapin-data/downloads` → `/opt/reapin/downloads`
- `./reapin-data/import` → `/opt/reapin/import`
- `./reapin-data/data` → `/opt/reapin/data` (includes musiclibrary.db)
- `./config.yaml` → `/opt/reapin/config/beets/config.yaml`
- `./reapin.conf` → `/opt/reapin/config/reapin.conf`

## Development

### Project Structure
```
reapin/
├── app.py                 # FastAPI application
├── downloader/
│   ├── main.py           # Download entry point
│   ├── downloader.py     # Download implementation
│   └── bandcamp.py       # Bandcamp-specific downloader
├── templates/
│   └── index.html        # Web UI
├── config.yaml           # Beets configuration
├── docker-compose.yml    # Docker Compose setup
├── Dockerfile            # Container definition
└── requirements.txt      # Python dependencies
```

### Running Locally (without Docker)
```bash
# Install dependencies
pip install -r requirements.txt

# Run the FastAPI server
uvicorn app:app --reload
```

## License

MIT License - Feel free to use and modify as needed.
