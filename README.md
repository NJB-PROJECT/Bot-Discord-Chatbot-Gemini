# Discord Gemini 2.5 Bot (Premium & Free)

Bot Discord canggih berbasis Python yang menggunakan model **Google Gemini 1.5** (dibranding sebagai "Gemini 2.5" sesuai permintaan) dan **Pollinations.ai** untuk fitur gambar. Bot ini 100% gratis, mendukung percakapan dalam Bahasa Indonesia, memiliki ingatan (memory), dan mudah dideploy menggunakan Docker.

## Fitur Utama

*   **Model Ganda**: Pilih antara "Gemini 2.5 Lite" (Cepat) dan "Gemini 2.5 Premium" (Pintar).
*   **Ingatan (Memory)**: Bot mengingat percakapan sebelumnya (disimpan di database SQLite lokal).
*   **Rich Response**: Jawaban menggunakan format Markdown yang rapi dan Embeds Discord yang cantik.
*   **Image Generation**: Buat gambar berkualitas tinggi gratis dengan perintah `/imagine`.
*   **Vision Capable**: Bisa melihat dan menganalisa gambar yang kamu kirim di chat.
*   **Docker Ready**: Siap dijalankan di mana saja (VPS, Laptop, Server Rumah) tanpa ribet.

## Persiapan (Wajib)

Sebelum menjalankan, kamu perlu 2 hal ini (Gratis):

1.  **Discord Bot Token**:
    *   Buka [Discord Developer Portal](https://discord.com/developers/applications).
    *   Buat aplikasi baru -> Masuk ke menu "Bot" -> Klik "Reset Token" untuk dapat Token.
    *   Di menu "Bot", scroll ke bawah dan aktifkan **MESSAGE CONTENT INTENT**.
    *   Invite bot ke servermu melalui menu "OAuth2" -> "URL Generator" -> Pilih scope `bot` & `applications.commands` -> Pilih permission `Administrator` (atau `Send Messages`, `Embed Links`, `Attach Files`).

2.  **Google AI API Key**:
    *   Buka [Google AI Studio](https://aistudio.google.com/app/apikey).
    *   Login dan klik "Create API Key".

## Cara Install & Jalan (Menggunakan Docker)

Cara termudah dan paling direkomendasikan. Pastikan kamu sudah install [Docker Desktop](https://www.docker.com/products/docker-desktop/) atau Docker Engine.

1.  **Download/Clone kode ini** ke folder di komputermu.

2.  **Buat file `.env`**:
    Buat file baru bernama `.env` di folder yang sama dengan `docker-compose.yml`, lalu isi:
    ```env
    DISCORD_TOKEN=masukan_token_discord_disini
    GOOGLE_API_KEY=masukan_api_key_google_disini
    ```

3.  **Jalankan Bot**:
    Buka terminal/CMD di folder tersebut, lalu ketik:
    ```bash
    docker compose up -d --build
    ```

    Bot akan berjalan di background. Untuk melihat log:
    ```bash
    docker compose logs -f
    ```

4.  **Selesai!** Coba ketik `/chat halo` atau `/imagine futuristic city` di Discordmu.

## Perintah (Slash Commands)

*   `/chat [pesan] [gambar]`: Ngobrol dengan AI. Bisa sambil upload gambar.
*   `/imagine [prompt]`: Membuat gambar AI (Gratis).
*   `/model`: Ganti model antara Lite dan Premium.
*   `/reset`: Hapus ingatan bot di channel tersebut.
*   `/info`: Cek status bot.

## Struktur Folder

*   `src/`: Kode sumber Python.
*   `data/`: Folder ini akan otomatis terbuat untuk menyimpan database ingatan (`bot_memory.db`). Jangan dihapus jika ingin ingatan tetap ada.

## Troubleshooting

*   **Error: DISCORD_TOKEN not found**: Pastikan file `.env` sudah dibuat dan isinya benar.
*   **Bot tidak merespon**: Cek log dengan `docker compose logs -f`. Pastikan "Message Content Intent" sudah dinyalakan di Discord Developer Portal.
