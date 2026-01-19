# Discord Gemini Bot (Gemini 2.5 Premium)

A feature-rich, premium Discord chatbot powered by **Gemini 2.5 Flash Lite** and **Gemini 2.5 Pro** (via Google Gemini API), featuring persistent memory, image generation, and easy Docker deployment. 100% Free to use with free tier APIs.

## Features

- **Multi-Model Support**: Switch between **Gemini 2.5 Flash Lite** (Fast) and **Gemini 2.5 Pro** (Powerful).
- **Persistent Memory**: Remembers conversations across restarts using a local database.
- **Image Generation**: Generate AI images using `/imagine` (powered by Pollinations.ai).
- **Rich Responses**: Uses Discord Embeds and Markdown for a premium look.
- **Image Analysis**: Send images to the bot for analysis.
- **Dockerized**: Ready to deploy on any server (or self-hosted) with Docker.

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

If the container stops immediately, it usually means an error occurred (like a missing API key). To see what happened, run:

```bash
docker-compose logs -f
```

This will show you the output of the bot. If you see "Error: DISCORD_TOKEN... not found", check your `.env` file.

## Commands

-   `/chat <message> [image]`: Chat with the bot. You can attach an image.
-   `/imagine <prompt>`: Generate an image from text.
-   `/model <type>`: Switch between `flash` (Lite) and `pro` models.
-   `/reset`: Clear the conversation memory for the current channel.
-   `/info`: View current bot status.

## Troubleshooting

If you see a message like "The container is no longer running":

1.  **The container crashed**: This usually happens if the `.env` file is missing or incorrect.
2.  **Fix**:
    -   Ensure your `.env` file exists and has the correct keys.
    -   Run `docker-compose logs` to see the exact error message.
    -   Restart with `docker-compose up -d`.

## Directory Structure

-   `src/`: Source code.
-   `data/`: Database storage (created automatically).
-   `docker-compose.yml`: Docker configuration.
