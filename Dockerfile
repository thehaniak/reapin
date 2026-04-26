FROM python:3.12-slim

WORKDIR /app

# Install system dependencies for beets
RUN apt-get update && apt-get install -y beets \
    && rm -rf /var/lib/apt/lists/*

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Create volume directories
RUN mkdir -p /opt/reapin/downloads /opt/reapin/import /opt/reapin/config/beets /opt/reapin/data
RUN touch /opt/reapin/data/musiclibrary.db

# Copy app files
COPY *.py .
COPY downloader/ downloader/
COPY templates/ templates/
COPY config.yaml /opt/reapin/config/beets
#COPY reapin.conf /opt/reapin/config

# Declare volumes
VOLUME ["/opt/reapin", "/opt/reapin/downloads", "/opt/reapin/import", "/opt/reapin/config"]

EXPOSE 5000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "5000"]