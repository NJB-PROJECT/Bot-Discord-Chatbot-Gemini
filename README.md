# Gemini 2.5 Discord Bot 🤖

Bot Discord canggih berbasis Google Gemini 1.5 (Branded as 2.5) dengan fitur memori percakapan, analisis gambar, dan generasi gambar. Dibuat untuk pengalaman pengguna yang premium, gratis, dan mudah di-deploy menggunakan Docker.

## ✨ Fitur

- **Model AI Canggih**: Pilihan antara **Gemini 2.5 Flash Lite** (Cepat) dan **Gemini 2.5 Pro Premium** (Cerdas).
- **Memori Percakapan**: Bot mengingat percakapan sebelumnya di channel (Persistent Memory dengan SQLite).
- **Analisis Gambar**: Kirim gambar ke bot, dan bot bisa melihat serta menganalisisnya.
- **Generasi Gambar**: Perintah `/imagine` untuk membuat gambar AI secara gratis (via Pollinations.ai).
- **Tampilan Premium**: Respons menggunakan format Markdown yang rapi dan Discord Embeds.
- **100% Gratis**: Menggunakan Free Tier dari Google Gemini API.

## 🚀 Cara Install & Deploy (Docker)

Metode termudah untuk menjalankan bot ini adalah menggunakan Docker. Anda tidak perlu menginstall Python secara manual.

### Prasyarat

1.  **Docker Desktop** (jika di Windows/Mac) atau **Docker Engine** (jika di Linux).
2.  **API Key Google Gemini**: Dapatkan gratis di [Google AI Studio](https://aistudio.google.com/app/apikey).
3.  **Discord Bot Token**: Buat bot di [Discord Developer Portal](https://discord.com/developers/applications).

### Langkah-Langkah

1.  **Download Code**
    Download atau clone repository ini ke komputer Anda.

2.  **Konfigurasi Environment**
    Buat file bernama `.env` di folder utama proyek. Salin isi dari `.env.example` atau isi manual:

    ```env
    DISCORD_TOKEN=token_bot_discord_anda
    GOOGLE_API_KEY=api_key_gemini_anda
    ```

3.  **Build Docker Image**
    Buka terminal/CMD di folder proyek, lalu jalankan:

    ```bash
    docker build -t gemini-bot .
    ```

4.  **Jalankan Bot**
    Jalankan perintah berikut untuk menghidupkan bot:

    ```bash
    docker run -d --name gemini-bot --restart unless-stopped --env-file .env -v $(pwd)/data:/app/data gemini-bot
    ```

    *Catatan: `-v $(pwd)/data:/app/data` digunakan agar memori bot (database) tidak hilang saat bot dimatikan.*

5.  **Bot Siap!**
    Bot sekarang seharusnya sudah online di server Discord Anda.

## 🛠️ Perintah (Slash Commands)

- `/chat [pesan] [gambar optional]`: Mengobrol dengan bot.
- `/imagine [prompt]`: Membuat gambar berdasarkan deskripsi teks.
- `/model`: Mengganti model AI (Flash Lite vs Pro Premium).
- `/reset`: Menghapus ingatan bot di channel saat ini.
- `/info`: Melihat status dan info bot.

## 📂 Struktur Folder

- `src/bot.py`: Kode utama bot Discord.
- `src/ai_handler.py`: Logika untuk menghubungi Google Gemini API.
- `src/memory.py`: Sistem database SQLite.
- `Dockerfile`: Konfigurasi deployment Docker.

---
Dibuat dengan ❤️ menggunakan Python & Google Gemini.
