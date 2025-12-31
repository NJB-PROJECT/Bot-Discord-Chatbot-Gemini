# Discord Gemini 2.5 (Pro/Flash) Bot - Premium & Free

A high-end, feature-rich Discord chatbot powered by the latest **Gemini 1.5 Flash (Lite)** and **Gemini 1.5 Pro (Premium)** models. It features persistent memory, image generation, and easy Docker deployment for self-hosting.

## 🌟 Premium Features (100% Free)

-   **Dual Model System**: Switch between **Lite** (Flash - Fast) and **Premium** (Pro - Smart) modes instantly.
-   **Conversation Memory**: The bot remembers what you said previously in the channel (persistent across restarts).
-   **Image Generation**: Create high-quality AI images using `/imagine`.
-   **Rich Responses**: Beautifully formatted Discord Embeds with markdown support.
-   **Image Analysis**: Send images to the chat and the AI will analyze them.
-   **Docker Ready**: Deploy easily on any machine (VPS, Raspberry Pi, Laptop).

## 🚀 Quick Start (Docker)

You don't need paid hosting. You can run this on your own computer or a cheap VPS.

### 1. Prerequisites
-   [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed.
-   **Discord Bot Token**: Get it from the [Discord Developer Portal](https://discord.com/developers/applications). (Enable "Message Content Intent"!).
-   **Google API Key**: Get it for free from [Google AI Studio](https://aistudio.google.com/).

### 2. Setup

1.  Clone or download this code.
2.  Create a file named `.env` in the root folder.
3.  Add your keys to `.env`:

    ```ini
    DISCORD_TOKEN=your_discord_token_here
    GOOGLE_API_KEY=your_google_api_key_here
    ```

### 3. Run

Open a terminal/command prompt in the folder and run:

```bash
docker-compose up --build -d
```

The bot will start in the background.

## 🎮 Commands

| Command | Description |
| :--- | :--- |
| `/chat [message] [image]` | Chat with the AI. Attach an image to analyze it. |
| `/imagine [prompt]` | Generate a high-quality AI image (Free). |
| `/model [type]` | Switch between **Flash (Lite)** and **Pro (Premium)**. |
| `/reset` | Clear the AI's memory of the current conversation. |
| `/info` | View current model and system status. |

## 🛠 Troubleshooting

**"The container is exiting..."**
-   Check your `.env` file. Did you save it? Are the keys correct?
-   Run `docker-compose logs` to see the error.

**"Application did not respond"**
-   The bot might be restarting or taking a moment to sync commands. Wait a few seconds and try again.

## 📂 Data

Conversation history is saved in the `data/` folder (created automatically). This ensures the bot remembers you even if you restart your computer.
