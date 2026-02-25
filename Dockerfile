FROM python:3.12-slim

WORKDIR /app

# Install system dependencies for beets
RUN apt-get update && apt-get install -y \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir beets

# Copy app files
COPY *.py .
COPY templates/ templates/
COPY config.yaml /opt/reapin/config.yaml

ENV BEETSDIR=/opt/reapin/

VOLUME ["/opt/reapin/downloads", "/opt/reapin/import", "/opt/reapin/config.yaml"]

RUN mkdir -p /opt/reapin/downloads

EXPOSE 5000

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "5000"]