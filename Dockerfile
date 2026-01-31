# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Set environment variables
ENV PYTHONPATH=/app
ENV DATA_DIR=/app/data

# Copy the requirements file into the container
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY src/ ./src/

# Create a volume for the database to persist data
VOLUME /app/data

# Run bot.py when the container launches
CMD ["python", "src/bot.py"]
