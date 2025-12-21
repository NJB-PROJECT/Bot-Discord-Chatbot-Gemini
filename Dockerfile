# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY src/ ./src/

# Create a volume for the database to persist data
VOLUME /app/data

# Define environment variable for DB location (optional, if we want to move it)
# But our code assumes bot_memory.db in the current directory.
# We should probably adjust the code to use /app/data/bot_memory.db or mount . to /app
# For simplicity, we'll let the user mount the current directory or a volume.

# Run bot.py when the container launches
CMD ["python", "src/bot.py"]
