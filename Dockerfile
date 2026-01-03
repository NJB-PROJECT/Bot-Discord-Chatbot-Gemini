# Use an official Python runtime as a parent image
FROM python:3.11-slim

# Set the working directory in the container
WORKDIR /app

# Install system dependencies (if any needed for Pillow/etc, though slim usually has basic libs)
# RUN apt-get update && apt-get install -y --no-install-recommends ...

# Copy the requirements file into the container
COPY requirements.txt .

# Install any needed packages specified in requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the application code
COPY src/ ./src/
# Copy environment example for reference (optional)
COPY .env.example .

# Create a volume for the database to persist data
VOLUME /app/data

# Set PYTHONPATH so python can find the modules in src/
ENV PYTHONPATH="${PYTHONPATH}:/app/src"

# Run bot.py when the container launches
CMD ["python", "src/bot.py"]
