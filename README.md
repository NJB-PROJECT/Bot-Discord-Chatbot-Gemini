# Discord Gemini 2.5 AI Bot (Premium & Free)

This is a rich, feature-packed Discord chatbot powered by Google's Gemini models (branded as Gemini 2.5 Flash Lite/Pro). It features persistent memory, image generation, and easy Docker deployment.

## Features

*   **Dual AI Models:** Switch between "Flash Lite" (Fast) and "Pro" (Smart) on the fly using `/model`.
*   **Persistent Memory:** Remembers conversations per-channel using a local SQLite database.
*   **Image Generation:** Generate premium-quality images for free using `/imagine` (powered by Pollinations.ai).
*   **Rich Formatting:** Responses are formatted with Markdown, headers, and bullet points.
*   **Multimodal:** Send images to the bot, and it can analyze them.
*   **Docker Ready:** Easy to deploy anywhere (VPS, Raspberry Pi, Local PC).

## Prerequisites

1.  **Discord Bot Token:**
    *   Go to [Discord Developer Portal](https://discord.com/developers/applications).
    *   Create a New Application -> Bot.
    *   Enable **Message Content Intent** in the Bot settings.
    *   Copy the Token.
2.  **Google Gemini API Key:**
    *   Go to [Google AI Studio](https://aistudio.google.com/).
    *   Create a free API key.

## Setup & Deployment (Docker)

This is the recommended way to run the bot 24/7.

1.  **Clone or Download this folder.**
2.  **Create a `.env` file:**
    Copy `.env.example` to `.env` and fill in your keys:
    ```bash
    cp .env.example .env
    nano .env
    ```
    Content of `.env`:
    ```env
    DISCORD_TOKEN=your_discord_bot_token_here
    GOOGLE_API_KEY=your_google_api_key_here
    ```
3.  **Run with Docker Compose:**
    ```bash
    docker-compose up -d --build
    ```
    The bot will start in the background. Memory will be saved in the `./data` folder.

## Commands

*   `/chat [message] [image]`: Chat with the AI.
*   `/imagine [prompt]`: Generate an image.
*   `/model`: Switch between Flash Lite and Pro models.
*   `/reset`: Clear the AI's memory of the current channel.
*   `/info`: View bot status.

## Troubleshooting

*   **Bot not responding?** Check logs: `docker-compose logs -f`
*   **Permission Error?** Ensure the bot has `Send Messages` and `Embed Links` permissions in your Discord server.
*   **Memory not saving?** Ensure the `./data` folder has write permissions if running locally (Docker handles this usually).
