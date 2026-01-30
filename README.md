# 🤖 Gemini 2.5 Discord Bot (Premium & Gratis)

Bot Discord canggih berbasis Google Gemini 1.5 (dengan branding Gemini 2.5) yang kaya fitur, gratis, dan mendukung deployment via Docker.

## ✨ Fitur Utama
*   **Gemini 2.5 Flash Lite**: Model cepat dan efisien untuk percakapan sehari-hari.
*   **Gemini 2.5 Pro Premium**: Model cerdas untuk analisis mendalam.
*   **Generasi Gambar (/imagine)**: Buat gambar keren gratis tanpa batas (via Pollinations.ai).
*   **Memori Percakapan**: Bot mengingat percakapan sebelumnya (Persistent Memory dengan SQLite).
*   **Rich Formatting**: Jawaban rapi dengan Markdown, Embeds, dan Emojis.
*   **Mata AI**: Kirim gambar ke chat, dan bot bisa melihat/menganalisanya.
*   **Docker Ready**: Siap deploy di mana saja (VPS, Local PC, dll).

## 🚀 Persiapan

Sebelum memulai, pastikan kamu punya:
1.  **Discord Bot Token**: Buat di [Discord Developer Portal](https://discord.com/developers/applications).
2.  **Google Gemini API Key**: Ambil gratis di [Google AI Studio](https://aistudio.google.com/).
3.  **Docker & Docker Compose**: Terinstall di komputer/server kamu.

## 🛠️ Cara Install & Jalankan (Docker)

Ini adalah cara termudah dan direkomendasikan.

1.  **Clone / Download** repository ini.
2.  **Buat file `.env`**:
    Copy file `.env.example` menjadi `.env` dan isi token kamu.
    ```bash
    cp .env.example .env
    ```
    Isi file `.env`:
    ```ini
    DISCORD_TOKEN=token_bot_discord_kamu_disini
    GOOGLE_API_KEY=api_key_google_kamu_disini
    ```
3.  **Jalankan dengan Docker Compose**:
    ```bash
    docker-compose up -d --build
    ```
    Bot akan berjalan di background.

4.  **Cek Logs (Opsional)**:
    ```bash
    docker-compose logs -f
    ```

## 🎮 Cara Pakai (Commands)

*   `/chat [pesan] [gambar]`: Ngobrol dengan AI. Bisa lampirkan gambar juga!
*   `/imagine [prompt]`: Buat gambar dari teks. Contoh: `/imagine prompt:kucing cyberpunk neon`
*   `/model`: Ganti model antara **Flash Lite** (Cepat) atau **Pro Premium** (Pintar).
*   `/reset`: Hapus ingatan bot di channel tersebut.
*   `/info`: Lihat status bot.

## 📁 Struktur Folder
*   `src/`: Kode sumber Python.
*   `data/`: Database memori tersimpan di sini (jangan dihapus agar bot tidak lupa).
*   `docker-compose.yml`: Konfigurasi Docker.

## ⚠️ Catatan
*   Bot ini **100% Gratis** menggunakan Free Tier dari Google Gemini dan Pollinations.ai.
*   Jika bot tidak merespon, cek apakah API Key limit tercapai (jarang terjadi untuk penggunaan pribadi).

---
*Dibuat dengan ❤️ oleh Jules*
