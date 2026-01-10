# Dockerfile
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies (if any needed for Pillow/sqlite)
# build-essential can be heavy, but sometimes needed.
# For now, slim python usually has enough for pure python wheels.
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first to leverage Docker cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application
COPY src/ src/
COPY .env.example .env.example
# Copy README just in case
COPY README.md .

# Create a directory for data persistence
RUN mkdir -p /app/data

# Environment variable for the data directory
ENV DATA_DIR=/app/data
ENV PYTHONPATH=/app/src

# Command to run the bot
CMD ["python", "src/bot.py"]
