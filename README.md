# Discord Gemini Bot

A feature-rich, premium Discord chatbot powered by Google's Gemini 1.5 Flash and Pro models. This bot is designed to be self-hosted easily using Docker, perfect for users without paid hosting.

## Features ✨

-   **Dual AI Models**: Switch between **Gemini 1.5 Flash** (Fast/Lite) and **Gemini 1.5 Pro** (Powerful) on the fly.
-   **Persistent Memory**: Remembers your conversations even after the bot restarts (uses SQLite).
-   **Image Generation**: Generate unlimited free images using the `/imagine` command.
-   **Vision Capabilities**: Send images to the bot, and it can analyze/discuss them.
-   **Premium Persona**: The bot acts as a helpful, intelligent assistant fluent in Indonesian and English.
-   **Docker Ready**: 100% ready for deployment on any machine with Docker.

## Prerequisites

1.  **Docker Desktop**: [Download here](https://www.docker.com/products/docker-desktop/).
2.  **Discord Bot Token**:
    -   Create a bot at [Discord Developer Portal](https://discord.com/developers/applications).
    -   Enable **Message Content Intent** in the "Bot" tab.
3.  **Google Gemini API Key**:
    -   Get a free key at [Google AI Studio](https://aistudio.google.com/).

## Installation (Docker) 🐳

1.  **Prepare Environment Variables**:
    -   Rename `.env.example` to `.env`.
    -   Edit `.env` and paste your keys:
        ```ini
        DISCORD_TOKEN=your_token_here
        GOOGLE_API_KEY=your_key_here
        ```

2.  **Run the Bot**:
    Open a terminal/command prompt in this folder and run:
    ```bash
    docker-compose up --build -d
    ```

3.  **Stop the Bot**:
    ```bash
    docker-compose down
    ```

## Commands 🎮

| Command | Description |
| :--- | :--- |
| `/chat <msg> [img]` | Chat with the AI. You can attach an image for analysis. |
| `/imagine <prompt>` | Generate an image from text (Free & Unlimited). |
| `/model <type>` | Switch between `flash` (fast) and `pro` (smart). |
| `/reset` | Clear the conversation memory for the current channel. |
| `/info` | Show bot status and settings. |

## Troubleshooting

-   **"Container exited with code 1"**: Check your `.env` file. The keys might be missing.
-   **Permission Errors**: Ensure the `data` folder is writable. Docker usually handles this automatically.

## Structure

-   `src/`: Python source code.
-   `data/`: Stores the conversation history (`bot_memory.db`).
