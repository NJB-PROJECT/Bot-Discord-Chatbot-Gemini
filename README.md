# Discord Gemini Bot

A feature-rich Discord chatbot powered by Google's Gemini models (branded as **Gemini 2.5**), featuring persistent memory, image analysis, image generation, and easy Docker deployment.

## Features

- **Multi-Model Support**: Switch between **Gemini 2.5 Flash Lite** (Fast) and **Gemini 2.5 Pro** (Powerful).
- **Persistent Memory**: Remembers conversations across restarts using a local database.
- **Rich Responses**: Uses Discord Embeds and Markdown for a premium feel.
- **Image Generation**: Generate images using `/imagine`.
- **Image Analysis**: Send images to the bot for analysis.
- **Dockerized**: Easy to deploy with `docker-compose`.

## Prerequisites

1.  **Docker & Docker Compose**: Ensure Docker is installed on your machine.
    - [Download Docker Desktop](https://www.docker.com/products/docker-desktop/) (Windows/Mac/Linux)
2.  **Discord Bot Token**:
    - Go to the [Discord Developer Portal](https://discord.com/developers/applications).
    - Create a new Application -> Bot.
    - Reset/Copy the Token.
    - **Important**: Enable "Message Content Intent" under the Bot settings.
3.  **Google Gemini API Key**:
    - Go to [Google AI Studio](https://aistudio.google.com/).
    - Create an API Key.

## Installation & Setup (Docker)

This is the recommended way to run the bot.

### 1. Configure Environment Variables

1.  Look for the file named `.env.example` in this folder.
2.  Rename it to `.env` (or create a copy named `.env`).
3.  Open `.env` in a text editor (Notepad, VS Code, etc.) and fill in your keys:

    ```ini
    DISCORD_TOKEN=your_actual_discord_token_here
    GOOGLE_API_KEY=your_actual_google_api_key_here
    ```

### 2. Run the Bot

Open a terminal (Command Prompt, PowerShell, or Terminal) in this folder and run:

```bash
docker-compose up --build -d
```

-   `up`: Starts the containers.
-   `--build`: Rebuilds the image (useful if you changed code).
-   `-d`: Detached mode (runs in the background).

### 3. Check Logs (Troubleshooting)

If the container stops immediately (as seen in your screenshot), it usually means an error occurred (like a missing API key). To see what happened, run:

```bash
docker-compose logs -f
```

This will show you the output of the bot. If you see "Error: DISCORD_TOKEN... not found", check your `.env` file.

## Commands

-   `/chat <message> [image]`: Chat with the bot. You can attach an image.
-   `/imagine <prompt>`: Generate an image from a text description.
-   `/model <type>`: Switch between `flash` and `pro` models.
-   `/reset`: Clear the conversation memory for the current channel.
-   `/info`: View current bot status.

## Troubleshooting "Container No Longer Running"

If you see a message like "The container is no longer running" when trying to view files or logs in Docker Desktop:

1.  **The container crashed**: This usually happens if the `.env` file is missing or incorrect. The bot tries to start, fails to find the keys, prints an error, and exits.
2.  **Fix**:
    -   Ensure your `.env` file exists and has the correct keys.
    -   Run `docker-compose logs` to see the exact error message.
    -   Restart with `docker-compose up -d`.

## Directory Structure

-   `src/`: Source code.
-   `data/`: Database storage (created automatically).
-   `docker-compose.yml`: Docker configuration.
