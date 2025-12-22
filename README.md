# Discord Gemini Bot

A premium, feature-rich Discord chatbot powered by Google's **Gemini 1.5 Flash** and **Gemini 1.5 Pro** models. This bot is designed to be free, self-hostable, and easy to deploy using Docker.

## ✨ Features

-   **Dual-Model Support**:
    -   ⚡ **Gemini 1.5 Flash**: Fast, efficient, and great for quick chats.
    -   🧠 **Gemini 1.5 Pro**: Deep reasoning, complex coding, and creative writing.
-   **Persistent Memory**: Remembers your conversation history using a local database.
-   **Visual Intelligence**: Send images to the bot, and it will analyze and describe them.
-   **Premium Formatting**: Beautiful Discord Embeds with markdown support.
-   **Docker Ready**: 100% self-contained deployment. No paid hosting required if you run it on your own PC or a free tier VPS.

## 🚀 Setup Guide (Step-by-Step)

### 1. Prerequisites
Before you start, make sure you have these:
1.  **Docker Desktop** installed. ([Download Here](https://www.docker.com/products/docker-desktop/))
2.  A **Discord Bot Token**.
    -   Go to [Discord Developer Portal](https://discord.com/developers/applications).
    -   Create App -> Bot -> Reset Token -> Copy Token.
    -   **Important**: Scroll down in the Bot tab and enable **"Message Content Intent"**.
3.  A **Google Gemini API Key**.
    -   Go to [Google AI Studio](https://aistudio.google.com/).
    -   Create API Key (Free tier is sufficient).

### 2. Configuration
1.  In the project folder, locate the file named `.env.example`.
2.  Rename it to `.env` (just `.env`, no `.txt` extension).
3.  Open `.env` with Notepad or any text editor.
4.  Paste your keys:

    ```ini
    DISCORD_TOKEN=your_copied_discord_token
    GOOGLE_API_KEY=your_copied_google_api_key
    ```
    *(Do not remove the `DATA_DIR` line if it exists)*

### 3. Running with Docker
Open your terminal (Command Prompt or PowerShell) inside this folder.

**Start the bot:**
```bash
docker-compose up -d --build
```
*Wait a moment for it to build and start.*

**Check if it's working:**
```bash
docker-compose logs -f
```
You should see: `Logged in as YourBotName`. Press `Ctrl+C` to exit logs (bot stays running).

**Stop the bot:**
```bash
docker-compose down
```

## 🎮 Commands

| Command | Description |
| :--- | :--- |
| `/chat [message] [image]` | Main command. Chat with the bot. Attach an image to analyze it. |
| `/model` | Switch between **Flash** (Fast) and **Pro** (Smart). |
| `/reset` | Clear the conversation memory for the current channel. |
| `/info` | Show current model, status, and features. |

## 🛠️ Troubleshooting

-   **"Application did not respond"**: The bot might be restarting or crashed. Check logs.
-   **"Container exited"**: Usually implies a missing API key. Check your `.env` file again.
-   **"Privileged Intent" Error**: You forgot to enable "Message Content Intent" in the Discord Developer Portal.

## 📂 Data & Privacy
-   Chat history is stored locally in `data/bot_memory.db`.
-   If you delete the `data` folder, the bot forgets everything.
-   Your API keys stay on your machine.
