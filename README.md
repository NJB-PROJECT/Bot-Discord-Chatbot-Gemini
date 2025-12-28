# Discord Gemini Premium Bot

A feature-rich, "Free Premium" Discord chatbot powered by Google's Gemini Models and Pollinations.ai. Designed for Docker deployment.

## Features 🌟

*   **Dual AI Models**:
    *   **Gemini Flash (Lite)**: Fast, efficient, and great for quick chats.
    *   **Gemini Pro (Premium)**: Highly intelligent, capable of complex reasoning.
*   **Image Generation**: `/imagine` command to generate free unlimited images.
*   **Persistent Memory**: Remembers your conversations (stored in a local database) even after restarts.
*   **Vision Capabilities**: Send images to the bot, and it can analyze them!
*   **Rich Formatting**: Beautiful Discord Embeds, Markdown, and Emojis.
*   **Language Support**: Fluent in Indonesian (and many other languages).
*   **Docker Ready**: Easy to self-host without complex setup.

## Prerequisites 🛠️

1.  **Docker Desktop**: [Download here](https://www.docker.com/products/docker-desktop/).
2.  **Discord Bot Token**:
    *   Create a bot at [Discord Developer Portal](https://discord.com/developers/applications).
    *   **Enable Message Content Intent** in the "Bot" tab.
3.  **Google Gemini API Key**:
    *   Get a free key at [Google AI Studio](https://aistudio.google.com/).

## Quick Start (Docker) 🚀

Since you don't have hosting, running this via Docker on your local computer is the best way.

### 1. Setup Environment
1.  Rename `.env.example` to `.env`.
2.  Open `.env` and paste your keys:
    ```ini
    DISCORD_TOKEN=your_token_here
    GOOGLE_API_KEY=your_key_here
    ```

### 2. Run the Bot
Open your terminal in this folder and run:

```bash
docker-compose up --build -d
```

That's it! The bot should be online.

### 3. Usage
*   `/chat <message>`: Talk to the AI. You can also drag and drop an image!
*   `/imagine <prompt>`: Generate an image (e.g., `/imagine cat in space suit`).
*   `/model`: Switch between Flash (Lite) and Pro (Premium) models.
*   `/reset`: Forget previous messages in the channel.

### 4. Stopping/Updating
*   Stop: `docker-compose down`
*   Update Code: Edit files, then run `docker-compose up --build -d` again.

## Data Persistence 💾
Your chat history is saved in the `data/` folder. This folder is mapped to the Docker container, so your database (`bot_memory.db`) survives even if you delete the container.
