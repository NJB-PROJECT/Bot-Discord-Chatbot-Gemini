# Discord Gemini Chatbot (Dockerized)

A premium, rich-feature Discord chatbot powered by Google Gemini 1.5 (Flash & Pro), deployable via Docker for free.

## Features

- **Dual AI Models**: Switch between `Gemini 1.5 Flash` (Fast/Lite) and `Gemini 1.5 Pro` (Powerful) on the fly.
- **Premium Experience**: Rich Markdown formatting, embed-based responses, and helpful persona.
- **Persistent Memory**: Remembers conversations (per channel) even after restarts (using SQLite).
- **Image Generation**: Generate images for free using `/imagine` (powered by Pollinations.ai).
- **Vision Capabilities**: Send images to the bot, and it can analyze them.
- **Docker Ready**: Easy deployment for self-hosting.

## Prerequisites

- **Discord Bot Token**: Get one from the [Discord Developer Portal](https://discord.com/developers/applications).
- **Google API Key**: Get one from [Google AI Studio](https://aistudio.google.com/).
- **Docker & Docker Compose**: Installed on your machine.

## Quick Start (Docker)

1.  **Clone the repository** (or download the files).
2.  **Create a `.env` file** in the root directory:
    ```env
    DISCORD_TOKEN=your_discord_bot_token_here
    GOOGLE_API_KEY=your_google_api_key_here
    ```
3.  **Run with Docker Compose**:
    ```bash
    docker-compose up -d --build
    ```

The bot should now be online!

## Commands

- `/chat [message] [image]`: Chat with the AI. Attach an image to analyze it.
- `/imagine [prompt]`: Generate an image based on your prompt.
- `/model [choice]`: Switch between Flash and Pro models.
- `/reset`: Clear the chat memory for the current channel.
- `/info`: View current bot status.

## Data Persistence

Chat history is stored in `data/bot_memory.db`. The `docker-compose.yml` file maps this folder to the container, so your data persists even if you restart the container.

## Troubleshooting

- **Bot not responding?** Check logs: `docker-compose logs -f`.
- **"400 Bad Request" from Gemini?** The content might be blocked by safety settings (though this bot uses default settings).
- **Image generation failed?** It relies on a third-party free API, which might have occasional downtime.
