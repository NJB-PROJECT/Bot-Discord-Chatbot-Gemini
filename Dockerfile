# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Install system dependencies (needed for Pillow/images sometimes)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy the requirements file into the container
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY src/ ./src/

# Ensure the data directory exists (though volume mount handles this usually)
RUN mkdir -p /app/data

# Define environment variable for DB location
ENV DATA_DIR=/app/data

# Run bot.py when the container launches
CMD ["python", "src/bot.py"]
