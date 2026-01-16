# Discord Gemini 2.5 Bot (Premium)

A feature-rich Discord chatbot powered by Google's **Gemini 2.5 Flash & Pro** models (mapped to the latest available Gemini 1.5 infrastructure), featuring persistent memory, image generation, and easy Docker deployment.

## Features

- **Multi-Model Support**: Switch between **Gemini 2.5 Flash** (Fast/Lite) and **Gemini 2.5 Pro** (Premium/Smart).
- **Persistent Memory**: Remembers conversations across restarts using a local database (`aiosqlite`).
- **Rich Responses**: Uses Discord Embeds for a premium feel with Markdown formatting.
- **Image Generation**: Generate unlimited free images via `/imagine` (powered by Pollinations.ai).
- **Image Analysis**: Send images to the bot for analysis.
- **Dockerized**: Ready to deploy locally or on any server with `docker-compose`.

## Prerequisites

1.  **Docker & Docker Compose**: Ensure Docker is installed.
2.  **Discord Bot Token**:
    -   Get it from the [Discord Developer Portal](https://discord.com/developers/applications).
    -   Enable **Message Content Intent** in the Bot settings.
3.  **Google Gemini API Key**:
    -   Get it from [Google AI Studio](https://aistudio.google.com/).

## Installation & Setup (Docker)

### 1. Configure Environment Variables

1.  Rename `.env.example` to `.env` (or create it).
2.  Fill in your keys:

    ```ini
    DISCORD_TOKEN=your_token_here
    GOOGLE_API_KEY=your_key_here
    ```

### 2. Run the Bot

Run this command in the project folder:

```bash
docker-compose up --build -d
```

### 3. Usage

-   `/chat <message> [image]`: Chat with the AI (Indonesian & Smart).
-   `/imagine <prompt>`: Generate an image from text.
-   `/model`: Switch between **Flash Lite** and **Pro Premium**.
-   `/reset`: Clear memory for the channel.
-   `/info`: View bot status.

## Troubleshooting

-   **Container exits immediately?** Check `docker-compose logs`. You likely forgot the `.env` file or keys.
-   **"Application not responding"?** The bot might be restarting or the API is slow. Wait a moment.
