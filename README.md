# Discord Gemini Bot - Premium Self-Hosted Edition

This is a rich, feature-packed Discord Chatbot powered by Google Gemini 1.5 (Lite/Flash & Premium/Pro). It includes persistent memory, image analysis, and image generation, all deployable via Docker for free.

## Features

- **Dual AI Models**: Switch between **Lite (Flash)** for speed and **Premium (Pro)** for complex tasks.
- **Persistent Memory**: Remembers your conversation (stored locally via SQLite).
- **Rich Responses**: Uses Discord Embeds, Markdown, and polite/premium persona.
- **Image Analysis**: Drag and drop images into chat to ask the AI about them.
- **Image Generation**: Use `/imagine <prompt>` to generate images for free.
- **Docker Ready**: Easy deployment for self-hosting.

## Prerequisites

1.  **Discord Bot Token**:
    -   Go to [Discord Developer Portal](https://discord.com/developers/applications).
    -   Create a new Application -> Bot.
    -   Reset Token and copy it.
    -   Enable **Message Content Intent** in the Bot settings.
2.  **Google Gemini API Key**:
    -   Go to [Google AI Studio](https://aistudio.google.com/app/apikey).
    -   Create an API Key (Free tier is generous).

## Installation & Deployment (Docker)

This is the recommended method.

### 1. Clone or Download this code
Ensure you have the files on your server/machine.

### 2. Configure Environment
Create a `.env` file in the root directory:

```bash
touch .env
```

Edit `.env` and add your keys:

```env
DISCORD_TOKEN=your_discord_bot_token_here
GOOGLE_API_KEY=your_google_api_key_here
```

### 3. Run with Docker Compose

```bash
docker compose up -d
```

That's it! The bot should be online.
The database will be saved in the `./data` folder on your host machine, so memory persists even if you restart the container.

## Commands

-   `/chat <message> [attachment]`: Talk to the AI. You can attach an image to analyze it.
-   `/imagine <prompt>`: Generate an image based on your text.
-   `/model`: Switch between **Lite** (Flash) and **Premium** (Pro) models.
-   `/reset`: Clear the AI's memory of the current channel.
-   `/info`: Show bot status.

## Troubleshooting

-   **Bot not responding?** Check logs: `docker compose logs -f`
-   **"Privileged Intents" Error?** Make sure "Message Content Intent" is enabled in the Discord Developer Portal.
